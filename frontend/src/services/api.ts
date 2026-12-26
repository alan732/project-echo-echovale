import type { LocationDef, WorldSnapshot } from "../types/echo";
import { standaloneHandle, startStandaloneLoop } from "./standaloneEngine";

const API_BASE = (import.meta.env.VITE_API_BASE || "").replace(/\/$/, "");
let useStandalone = false;

export function isStandaloneMode() {
  return useStandalone;
}

async function req<T>(path: string, init?: RequestInit): Promise<T> {
  if (useStandalone) {
    const body = init?.body ? JSON.parse(String(init.body)) : undefined;
    return standaloneHandle(path, init?.method || "GET", body) as T;
  }
  try {
    const res = await fetch(`${API_BASE}${path}`, {
      headers: { "Content-Type": "application/json" },
      ...init,
    });
    const ct = res.headers.get("content-type") || "";
    if (!res.ok || !ct.includes("application/json")) {
      throw new Error(`Non-API response (${res.status})`);
    }
    return (await res.json()) as T;
  } catch {
    // Graceful static hosting fallback (e.g. Vercel without external FastAPI backend)
    useStandalone = true;
    const body = init?.body ? JSON.parse(String(init.body)) : undefined;
    return standaloneHandle(path, init?.method || "GET", body) as T;
  }
}

export const echoApi = {
  getWorld: () => req<WorldSnapshot>("/api/world"),
  getLocations: () => req<{ locations: LocationDef[]; building_catalogue: Record<string, { name: string; materials: Record<string, number>; description: string }> }>("/api/locations"),
  getMetrics: () => req<Record<string, number>>("/api/metrics"),
  pause: () => req<WorldSnapshot>("/api/simulation/pause", { method: "POST" }),
  resume: () => req<WorldSnapshot>("/api/simulation/resume", { method: "POST" }),
  setSpeed: (speed: 1 | 5 | 20) => req<WorldSnapshot>("/api/simulation/speed", { method: "POST", body: JSON.stringify({ speed }) }),
  step: (minutes = 30) => req<WorldSnapshot>(`/api/simulation/step?minutes=${minutes}`, { method: "POST" }),
  getResident: (id: string, includeSecrets = true) => req<any>(`/api/residents/${id}?include_secrets=${includeSecrets}`),
  chatResident: (id: string, message: string) => req<{ reply: string; tone: string; source: string }>(`/api/residents/${id}/chat`, { method: "POST", body: JSON.stringify({ message }) }),
  getMemories: (characterId?: string, eventType?: string) => {
    const p = new URLSearchParams();
    if (characterId) p.set("character_id", characterId);
    if (eventType && eventType !== "all") p.set("event_type", eventType);
    return req<{ memories: any[] }>(`/api/memories?${p.toString()}`);
  },
  getSocial: () => req<any>("/api/social"),
  getEconomy: () => req<any>("/api/economy"),
  proposeBuild: (building_type: string, reason: string) => req<any>("/api/construction/propose", { method: "POST", body: JSON.stringify({ building_type, reason }) }),
  getCivilizations: () => req<any>("/api/civilizations"),
  expandRegion: () => req<any>("/api/regions/expand", { method: "POST" }),
  getHistory: (category?: string) => req<any>(`/api/history${category && category !== "all" ? `?category=${category}` : ""}`),
  getCausality: () => req<any>("/api/causality"),
  getUniverses: () => req<any>("/api/universes"),
  createUniverse: (name: string, seed: number) => req<any>("/api/universes", { method: "POST", body: JSON.stringify({ name, seed }) }),
  createSnapshot: (label: string) => req<any>(`/api/snapshots?label=${encodeURIComponent(label)}`, { method: "POST" }),
  branchTimeline: (name: string, notes = "", seed_override?: number) => req<any>("/api/timelines/branch", { method: "POST", body: JSON.stringify({ name, notes, seed_override }) }),
  activateTimeline: (id: string) => req<WorldSnapshot>(`/api/timelines/${id}/activate`, { method: "POST" }),
  compareTimelines: (a: string, b: string) => req<any>(`/api/timelines/compare?a=${encodeURIComponent(a)}&b=${encodeURIComponent(b)}`),
  intervene: (action_type: string, parameters: Record<string, unknown>, note = "") => req<any>("/api/godmode/intervene", { method: "POST", body: JSON.stringify({ action_type, parameters, note }) }),
  getGodModeLogs: () => req<any>("/api/godmode/logs"),
  getExperiments: () => req<any>("/api/experiments"),
  createExperiment: (payload: { name: string; hypothesis: string; duration_sim_minutes: number; num_runs: number; weather_override?: string; food_delta?: number }) => req<any>("/api/experiments", { method: "POST", body: JSON.stringify(payload) }),
  runExperiment: (id: string) => req<any>(`/api/experiments/${id}/run`, { method: "POST" }),
  getResearch: () => req<any>("/api/research"),
  generateReport: (category = "overview") => req<any>(`/api/research/generate?category=${category}`, { method: "POST" }),
  getAIProfiles: () => req<any>("/api/ai/profiles"),
  updateAIProfile: (id: string, payload: Record<string, unknown>) => req<any>(`/api/ai/profiles/${id}`, { method: "PUT", body: JSON.stringify(payload) }),
  testAIProfile: (id: string) => req<any>(`/api/ai/profiles/${id}/test`, { method: "POST" }),
};

export function openEchoSocket(onWorld: (w: WorldSnapshot) => void, onStatus: (ok: boolean) => void) {
  let ws: WebSocket | null = null;
  let closed = false;
  let stopLocal: (() => void) | null = null;
  let openedOnce = false;

  const isLocalHost = window.location.hostname === "127.0.0.1" || window.location.hostname === "localhost";
  const configuredWs = import.meta.env.VITE_WS_URL || "";

  if (!configuredWs && !isLocalHost) {
    // Hosted statically (Vercel preview) with no external backend configured -> instant live browser sandbox!
    useStandalone = true;
    onStatus(true);
    return startStandaloneLoop(onWorld);
  }

  const wsUrl = configuredWs || `${window.location.protocol === "https:" ? "wss:" : "ws:"}//${window.location.host}/ws`;
  try {
    ws = new WebSocket(wsUrl);
  } catch {
    useStandalone = true;
    onStatus(true);
    return startStandaloneLoop(onWorld);
  }

  ws.onopen = () => {
    openedOnce = true;
    onStatus(true);
  };
  ws.onmessage = (ev) => {
    try {
      const msg = JSON.parse(ev.data);
      if (msg.type === "world_state") onWorld(msg.payload as WorldSnapshot);
    } catch {
      // ignore
    }
  };
  ws.onclose = () => {
    if (!openedOnce && !closed) {
      useStandalone = true;
      onStatus(true);
      stopLocal = startStandaloneLoop(onWorld);
    } else {
      onStatus(false);
    }
  };
  ws.onerror = () => ws?.close();

  return () => {
    closed = true;
    if (stopLocal) stopLocal();
    ws?.close();
  };
}
