import { useEffect, useState } from "react";
import { CheckCircle, WarningCircle, X } from "@phosphor-icons/react";
import { api } from "../api/client";
import type { AIStats } from "../types/simulation";
import { useWorldStore } from "../store/useWorldStore";

export function AIControlCenter() {
  const setActiveModal = useWorldStore((s) => s.setActiveModal);

  const [baseUrl, setBaseUrl] = useState("");
  const [apiKeyInput, setApiKeyInput] = useState("");
  const [keySet, setKeySet] = useState(false);
  const [keyHint, setKeyHint] = useState("");
  const [modelName, setModelName] = useState("gpt-4o-mini");
  const [temperature, setTemperature] = useState(0.7);
  const [maxTokens, setMaxTokens] = useState(320);
  const [maxConcurrency, setMaxConcurrency] = useState(2);
  const [cooldown, setCooldown] = useState(18);
  const [aiEnabled, setAiEnabled] = useState(false);
  const [stats, setStats] = useState<AIStats | null>(null);

  const [saving, setSaving] = useState(false);
  const [testing, setTesting] = useState(false);
  const [statusMsg, setStatusMsg] = useState<{ ok: boolean; text: string } | null>(null);

  useEffect(() => {
    api
      .getAIConfig()
      .then(({ config, stats: st }) => {
        setBaseUrl(config.api_base_url);
        setKeySet(config.api_key_set);
        setKeyHint(config.api_key_hint);
        setModelName(config.model_name);
        setTemperature(config.temperature);
        setMaxTokens(config.max_tokens);
        setMaxConcurrency(config.max_concurrency);
        setCooldown(config.decision_cooldown_seconds);
        setAiEnabled(config.ai_enabled);
        setStats(st);
      })
      .catch((e) => setStatusMsg({ ok: false, text: (e as Error).message }));
  }, []);

  const handleSave = async () => {
    setSaving(true);
    setStatusMsg(null);
    try {
      const payload: Record<string, unknown> = {
        api_base_url: baseUrl,
        model_name: modelName,
        temperature,
        max_tokens: maxTokens,
        max_concurrency: maxConcurrency,
        decision_cooldown_seconds: cooldown,
        ai_enabled: aiEnabled,
      };
      if (apiKeyInput.trim()) {
        payload.api_key = apiKeyInput.trim();
      }
      const res = await api.updateAIConfig(payload);
      setKeySet(res.config.api_key_set);
      setKeyHint(res.config.api_key_hint);
      setApiKeyInput("");
      setStats(res.stats);
      setStatusMsg({ ok: true, text: "Provider settings saved securely on the backend." });
    } catch (e) {
      setStatusMsg({ ok: false, text: (e as Error).message });
    } finally {
      setSaving(false);
    }
  };

  const handleTest = async () => {
    setTesting(true);
    setStatusMsg(null);
    try {
      // Save edits first so test checks what the user entered
      await handleSave();
      const res = await api.testAIConnection();
      setStatusMsg({
        ok: res.ok,
        text: `${res.message} (${res.latency_ms} ms)`,
      });
    } catch (e) {
      setStatusMsg({ ok: false, text: (e as Error).message });
    } finally {
      setTesting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-40 flex items-center justify-center bg-black/65 backdrop-blur-sm p-4">
      <div className="w-full max-w-xl max-h-[90vh] echo-panel rounded-2xl flex flex-col overflow-hidden shadow-2xl">
        <div className="p-4 border-b border-white/10 flex items-center justify-between">
          <div>
            <h2 className="title-2 text-[#f5f3ee]">AI Control Center</h2>
            <p className="caption-5 text-white/55">
              Connect any OpenAI compatible endpoint. Keys stay masked on the backend and never enter the browser bundle.
            </p>
          </div>
          <button
            type="button"
            aria-label="Close AI control center"
            onClick={() => setActiveModal("none")}
            className="p-2 rounded-lg bg-[#1f1f1f] border border-white/10 text-white/65 hover:text-white hover:bg-[#313131]"
          >
            <X size={16} />
          </button>
        </div>

        <div className="flex-1 overflow-y-auto p-4 flex flex-col gap-3">
          {/* Telemetry strip */}
          {stats && (
            <div className="grid grid-cols-4 gap-2">
              {[
                ["Status", stats.provider_status.toUpperCase()],
                ["Queue", `${stats.queue_depth} / ${stats.active_requests}`],
                ["Calls OK", `${stats.successful_requests}/${stats.total_requests}`],
                ["Fallbacks", String(stats.fallback_decisions)],
              ].map(([k, v]) => (
                <div key={k} className="echo-card rounded-xl p-2.5">
                  <div className="caption-5 text-white/45">{k}</div>
                  <div className="caption-3 font-mono text-[#e8a849] mt-0.5">{v}</div>
                </div>
              ))}
            </div>
          )}

          <label className="flex items-center justify-between echo-card rounded-xl px-3 py-2.5 cursor-pointer">
            <div>
              <div className="title-4 text-[#f5f3ee]">Enable AI Agent Reasoning</div>
              <div className="caption-5 text-white/55">
                When off or unreachable, Echovale runs on deterministic rules with zero pauses.
              </div>
            </div>
            <input
              type="checkbox"
              checked={aiEnabled}
              onChange={(e) => setAiEnabled(e.target.checked)}
              className="w-4 h-4 accent-[#e8a849]"
            />
          </label>

          <div className="grid grid-cols-1 gap-3">
            <label className="flex flex-col gap-1">
              <span className="caption-4 text-white/70">API Base URL</span>
              <input
                type="text"
                value={baseUrl}
                onChange={(e) => setBaseUrl(e.target.value)}
                placeholder="https://api.openai.com/v1 or http://localhost:11434/v1"
                className="bg-[#1f1f1f] border border-white/10 rounded-lg px-3 py-2 font-mono body-6 text-[#f5f3ee] placeholder:text-white/30 focus:outline-none focus:border-[#e8a849]"
              />
            </label>

            <label className="flex flex-col gap-1">
              <span className="caption-4 text-white/70">
                API Key {keySet ? `(stored: ${keyHint})` : "(optional for local servers)"}
              </span>
              <input
                type="password"
                value={apiKeyInput}
                onChange={(e) => setApiKeyInput(e.target.value)}
                placeholder={keySet ? "Leave blank to keep stored key" : "Enter provider API key"}
                className="bg-[#1f1f1f] border border-white/10 rounded-lg px-3 py-2 font-mono body-6 text-[#f5f3ee] placeholder:text-white/30 focus:outline-none focus:border-[#e8a849]"
              />
            </label>

            <label className="flex flex-col gap-1">
              <span className="caption-4 text-white/70">Model Name</span>
              <input
                type="text"
                value={modelName}
                onChange={(e) => setModelName(e.target.value)}
                placeholder="gpt-4o-mini, llama3.2, qwen2.5, etc."
                className="bg-[#1f1f1f] border border-white/10 rounded-lg px-3 py-2 font-mono body-6 text-[#f5f3ee] focus:outline-none focus:border-[#e8a849]"
              />
            </label>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            <label className="flex flex-col gap-1">
              <span className="caption-5 text-white/60">Temperature</span>
              <input
                type="number"
                step="0.1"
                min={0}
                max={2}
                value={temperature}
                onChange={(e) => setTemperature(Number(e.target.value))}
                className="bg-[#1f1f1f] border border-white/10 rounded-lg px-2.5 py-1.5 font-mono caption-4 text-[#f5f3ee]"
              />
            </label>
            <label className="flex flex-col gap-1">
              <span className="caption-5 text-white/60">Max Tokens</span>
              <input
                type="number"
                min={64}
                max={2048}
                value={maxTokens}
                onChange={(e) => setMaxTokens(Number(e.target.value))}
                className="bg-[#1f1f1f] border border-white/10 rounded-lg px-2.5 py-1.5 font-mono caption-4 text-[#f5f3ee]"
              />
            </label>
            <label className="flex flex-col gap-1">
              <span className="caption-5 text-white/60">Concurrency</span>
              <input
                type="number"
                min={1}
                max={8}
                value={maxConcurrency}
                onChange={(e) => setMaxConcurrency(Number(e.target.value))}
                className="bg-[#1f1f1f] border border-white/10 rounded-lg px-2.5 py-1.5 font-mono caption-4 text-[#f5f3ee]"
              />
            </label>
            <label className="flex flex-col gap-1">
              <span className="caption-5 text-white/60">Cooldown (s)</span>
              <input
                type="number"
                min={4}
                max={180}
                value={cooldown}
                onChange={(e) => setCooldown(Number(e.target.value))}
                className="bg-[#1f1f1f] border border-white/10 rounded-lg px-2.5 py-1.5 font-mono caption-4 text-[#f5f3ee]"
              />
            </label>
          </div>

          {statusMsg && (
            <div
              className={`rounded-xl p-3 border flex items-center gap-2 caption-4 ${
                statusMsg.ok
                  ? "bg-emerald-500/10 border-emerald-400/30 text-emerald-300"
                  : "bg-rose-500/10 border-rose-400/30 text-rose-300"
              }`}
            >
              {statusMsg.ok ? <CheckCircle size={16} /> : <WarningCircle size={16} />}
              <span>{statusMsg.text}</span>
            </div>
          )}

          <div className="flex items-center justify-end gap-2 pt-2">
            <button
              type="button"
              disabled={testing}
              onClick={handleTest}
              className="button-sm px-3 py-2 rounded-lg bg-[#272727] border border-white/10 text-[#f5f3ee] hover:bg-[#313131] disabled:opacity-50"
            >
              {testing ? "Testing..." : "Test Connection"}
            </button>
            <button
              type="button"
              disabled={saving}
              onClick={handleSave}
              className="button-sm px-4 py-2 rounded-lg bg-[#e8a849] text-[#131209] hover:bg-[#f2b85f] disabled:opacity-50"
            >
              {saving ? "Saving..." : "Save Configuration"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
