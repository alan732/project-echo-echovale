"""Multi-model OpenAI-compatible AI provider abstraction with queue, validation & usage tracking."""
from __future__ import annotations

import asyncio
import itertools
import json
import re
import time
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable, Literal, Type, TypeVar

import httpx
from pydantic import BaseModel, Field, ValidationError
from sqlalchemy.orm import Session

from app.database.models import AIProviderProfileRow, AIRequestLogRow

T = TypeVar("T", bound=BaseModel)


class AIDecisionSchema(BaseModel):
    intent_summary: str = Field(min_length=4, max_length=180)
    action: Literal[
        "work", "gather_resource", "eat", "rest", "socialize", "converse",
        "share_info", "help_resident", "pursue_goal", "build", "shelter", "explore", "reflect",
    ]
    target_location: str = Field(min_length=2, max_length=48)
    activity_label: str = Field(min_length=3, max_length=90)
    speech_line: str | None = Field(default=None, max_length=150)


class AIChatReplySchema(BaseModel):
    reply: str = Field(min_length=2, max_length=320)
    tone: Literal["warm", "curious", "guarded", "proud", "worried", "playful", "neutral"] = "warm"
    memory_note: str | None = Field(default=None, max_length=160)


def mask_key(raw: str) -> str:
    if not raw:
        return ""
    if len(raw) <= 6:
        return "••••"
    return f"••••{raw[-4:]}"


def extract_json_obj(text: str) -> dict[str, Any]:
    cleaned = text.strip()
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, flags=re.DOTALL)
    if m:
        cleaned = m.group(1).strip()
    else:
        s, e = cleaned.find("{"), cleaned.rfind("}")
        if s != -1 and e != -1 and e > s:
            cleaned = cleaned[s : e + 1]
    data = json.loads(cleaned)
    if not isinstance(data, dict):
        raise ValueError("Response JSON must be an object.")
    return data


def normalize_base_url(url: str) -> str:
    u = url.strip().rstrip("/")
    if u.endswith("/chat/completions"):
        return u[: -len("/chat/completions")]
    return u


def serialize_profile(p: AIProviderProfileRow) -> dict:
    return {
        "id": p.id,
        "name": p.name,
        "role": p.role,
        "api_base_url": p.api_base_url,
        "api_key_set": bool(p.api_key),
        "api_key_hint": mask_key(p.api_key),
        "model_name": p.model_name,
        "temperature": p.temperature,
        "max_tokens": p.max_tokens,
        "request_timeout_s": p.request_timeout_s,
        "max_concurrency": p.max_concurrency,
        "decision_cooldown_s": p.decision_cooldown_s,
        "enabled": p.enabled,
        "is_default": p.is_default,
    }


def resolve_profile(sess: Session, role: str) -> AIProviderProfileRow | None:
    prof = sess.query(AIProviderProfileRow).filter_by(role=role, enabled=True).first()
    if prof and prof.api_base_url and prof.model_name:
        return prof
    fallback = sess.query(AIProviderProfileRow).filter_by(is_default=True, enabled=True).first()
    if fallback and fallback.api_base_url and fallback.model_name:
        return fallback
    return None


async def call_structured_json(
    sess_factory,
    profile_data: dict[str, Any],
    *,
    system_prompt: str,
    user_prompt: str,
    schema_cls: Type[T],
    timeline_id: str | None,
    character_id: str | None,
    task_kind: str,
) -> T | None:
    """Isolated OpenAI-compatible HTTP call with strict Pydantic validation & token logging."""
    base = normalize_base_url(profile_data.get("api_base_url", ""))
    model = profile_data.get("model_name", "").strip()
    if not base or not model or not profile_data.get("enabled"):
        return None

    headers = {"Content-Type": "application/json"}
    if profile_data.get("api_key"):
        headers["Authorization"] = f"Bearer {profile_data['api_key']}"

    payload: dict[str, Any] = {
        "model": model,
        "temperature": float(profile_data.get("temperature", 0.7)),
        "max_tokens": int(profile_data.get("max_tokens", 360)),
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "response_format": {"type": "json_object"},
    }
    timeout = float(profile_data.get("request_timeout_s", 20.0))
    t0 = time.perf_counter()
    p_tok = c_tok = 0
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.post(f"{base}/chat/completions", headers=headers, json=payload)
            if resp.status_code == 400 and "response_format" in resp.text.lower():
                payload.pop("response_format", None)
                resp = await client.post(f"{base}/chat/completions", headers=headers, json=payload)
        lat = (time.perf_counter() - t0) * 1000.0
        if resp.status_code >= 400:
            _log(sess_factory, timeline_id, profile_data.get("id"), character_id, task_kind, model, "error", lat, 0, 0, f"HTTP {resp.status_code}")
            return None
        body = resp.json()
        usage = body.get("usage") or {}
        p_tok = int(usage.get("prompt_tokens") or 0)
        c_tok = int(usage.get("completion_tokens") or 0)
        content = body["choices"][0]["message"]["content"]
        parsed = schema_cls.model_validate(extract_json_obj(content))
        _log(sess_factory, timeline_id, profile_data.get("id"), character_id, task_kind, model, "ok", lat, p_tok, c_tok, None)
        return parsed
    except (httpx.HTTPError, KeyError, IndexError, ValueError, json.JSONDecodeError, ValidationError) as exc:
        lat = (time.perf_counter() - t0) * 1000.0
        _log(sess_factory, timeline_id, profile_data.get("id"), character_id, task_kind, model, "fallback", lat, p_tok, c_tok, f"{type(exc).__name__}: {str(exc)[:180]}")
        return None


async def test_profile_connection(profile: AIProviderProfileRow) -> dict[str, Any]:
    base = normalize_base_url(profile.api_base_url)
    if not base or not profile.model_name:
        return {"ok": False, "message": "Set API Base URL and Model Name before testing.", "latency_ms": 0.0}
    headers = {"Content-Type": "application/json"}
    if profile.api_key:
        headers["Authorization"] = f"Bearer {profile.api_key}"
    payload = {
        "model": profile.model_name,
        "temperature": 0.0,
        "max_tokens": 32,
        "messages": [
            {"role": "system", "content": 'Reply with JSON only: {"status":"ok"}'},
            {"role": "user", "content": "Ping Echovale."},
        ],
    }
    t0 = time.perf_counter()
    try:
        async with httpx.AsyncClient(timeout=min(profile.request_timeout_s, 15.0)) as client:
            resp = await client.post(f"{base}/chat/completions", headers=headers, json=payload)
        lat = round((time.perf_counter() - t0) * 1000.0, 1)
        if resp.status_code >= 400:
            return {"ok": False, "message": f"HTTP {resp.status_code} returned by endpoint.", "latency_ms": lat}
        sample = resp.json().get("choices", [{}])[0].get("message", {}).get("content", "")
        return {"ok": True, "message": f"Connected to {profile.model_name}", "sample": str(sample)[:120], "latency_ms": lat}
    except Exception as exc:
        lat = round((time.perf_counter() - t0) * 1000.0, 1)
        return {"ok": False, "message": f"{type(exc).__name__}: {str(exc)[:160]}", "latency_ms": lat}


def _log(sess_factory, tl_id, prof_id, char_id, kind, model, status, lat, pt, ct, err) -> None:
    try:
        with sess_factory() as sess:
            sess.add(AIRequestLogRow(
                timeline_id=tl_id, profile_id=prof_id, character_id=char_id,
                task_kind=kind, model_name=model, status=status, latency_ms=round(lat, 1),
                prompt_tokens=pt, completion_tokens=ct, error_message=err,
            ))
    except Exception:
        pass


@dataclass(order=True)
class AIJob:
    priority: int
    seq: int
    key: str = field(compare=False)
    factory: Callable[[], Awaitable[None]] = field(compare=False)


class AIQueue:
    def __init__(self, max_concurrency: int = 2):
        self._max_concurrency = max(1, min(8, max_concurrency))
        self._q: asyncio.PriorityQueue[AIJob] = asyncio.PriorityQueue(maxsize=40)
        self._seq = itertools.count()
        self._pending: set[str] = set()
        self._workers: list[asyncio.Task] = []
        self._active = 0
        self._running = False

    @property
    def depth(self) -> int:
        return self._q.qsize()

    @property
    def active(self) -> int:
        return self._active

    def start(self) -> None:
        if self._running:
            return
        self._running = True
        for _ in range(self._max_concurrency):
            self._workers.append(asyncio.create_task(self._worker()))

    async def stop(self) -> None:
        self._running = False
        for w in self._workers:
            w.cancel()
        for w in self._workers:
            try:
                await w
            except asyncio.CancelledError:
                pass
        self._workers.clear()
        self._pending.clear()

    def enqueue(self, key: str, priority: int, factory: Callable[[], Awaitable[None]]) -> bool:
        if not self._running or key in self._pending or self._q.full():
            return False
        try:
            self._q.put_nowait(AIJob(priority=priority, seq=next(self._seq), key=key, factory=factory))
            self._pending.add(key)
            return True
        except asyncio.QueueFull:
            return False

    async def _worker(self) -> None:
        while self._running:
            try:
                job = await self._q.get()
            except asyncio.CancelledError:
                return
            self._active += 1
            try:
                await job.factory()
            finally:
                self._active -= 1
                self._pending.discard(job.key)
                self._q.task_done()
