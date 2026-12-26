import { useEffect, useState } from "react";
import { X } from "@phosphor-icons/react";
import { echoApi } from "../../services/api";
import { useEchoStore } from "../../stores/useEchoStore";

export function GodModePanel() {
  const setActiveSection = useEchoStore((s) => s.setActiveSection);
  const setWorld = useEchoStore((s) => s.setWorld);
  const [logsData, setLogsData] = useState<any | null>(null);
  const [weather, setWeather] = useState("rain");
  const [resKey, setResKey] = useState("food");
  const [resAmt, setResAmt] = useState(20);
  const [newName, setNewName] = useState("");
  const [newProf, setNewProf] = useState("Gatherer");
  const [feedback, setFeedback] = useState("");

  const load = () => echoApi.getGodModeLogs().then(setLogsData).catch(console.error);
  useEffect(() => { load(); }, []);

  const act = async (action: string, params: Record<string, unknown>, confirmMsg?: string) => {
    if (confirmMsg && !window.confirm(confirmMsg)) return;
    const res = await echoApi.intervene(action, params);
    setWorld(res.world);
    setFeedback(res.summary);
    load();
  };

  return (
    <div className="fixed inset-y-4 left-[76px] right-4 z-30 echo-panel rounded-2xl flex flex-col overflow-hidden shadow-2xl">
      <div className="p-4 border-b border-white/10 flex items-center justify-between">
        <div>
          <h2 className="title-2 text-[#f5f3ee]">God Mode &amp; Observer Interventions</h2>
          <p className="caption-5 text-white/55">Every intervention is validated, executed atomically, and recorded in the audit log</p>
        </div>
        <button type="button" aria-label="Close panel" onClick={() => setActiveSection("world")} className="p-2 rounded-lg bg-[#1f1f1f] border border-white/10 text-white/65 hover:text-white"><X size={16} /></button>
      </div>

      <div className="flex-1 overflow-y-auto p-4 grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="flex flex-col gap-3">
          {feedback && <div className="p-2.5 rounded-lg bg-amber-500/15 border border-amber-400/30 caption-4 text-[#e8a849]">{feedback}</div>}
          <div className="echo-card rounded-xl p-3 flex gap-2 items-center">
            <select value={weather} onChange={(e) => setWeather(e.target.value)} className="flex-1 bg-[#181818] border border-white/10 rounded-lg px-2.5 py-1.5 caption-4 text-[#f5f3ee]">
              {["clear", "golden", "rain", "storm", "drought", "overcast"].map((w) => <option key={w} value={w}>{w}</option>)}
            </select>
            <button type="button" onClick={() => act("set_weather", { weather })} className="px-3 py-1.5 rounded-lg bg-[#e8a849] text-[#131209] button-xsm">Set Weather</button>
          </div>
          <div className="echo-card rounded-xl p-3 flex gap-2 items-center">
            <select value={resKey} onChange={(e) => setResKey(e.target.value)} className="bg-[#181818] border border-white/10 rounded-lg px-2 py-1.5 caption-4 text-[#f5f3ee]">
              {["food", "wood", "stone", "currency", "tools", "clothing", "building_materials"].map((k) => <option key={k} value={k}>{k}</option>)}
            </select>
            <input type="number" value={resAmt} onChange={(e) => setResAmt(Number(e.target.value))} className="w-20 bg-[#181818] border border-white/10 rounded-lg px-2 py-1.5 caption-4 font-mono text-[#f5f3ee]" />
            <button type="button" onClick={() => act("give_resource", { resource_key: resKey, amount: resAmt })} className="px-3 py-1.5 rounded-lg bg-[#272727] border border-white/10 text-[#f5f3ee] button-xsm">Adjust Stock</button>
          </div>
          <div className="echo-card rounded-xl p-3 flex gap-2 items-center">
            <input value={newName} onChange={(e) => setNewName(e.target.value)} placeholder="New resident name..." className="flex-1 bg-[#181818] border border-white/10 rounded-lg px-2.5 py-1.5 caption-4 text-[#f5f3ee]" />
            <select value={newProf} onChange={(e) => setNewProf(e.target.value)} className="bg-[#181818] border border-white/10 rounded-lg px-2 py-1.5 caption-4 text-[#f5f3ee]">
              {["Gatherer", "Farmer", "Builder", "Merchant", "Inventor", "Craftsman", "Cook", "Researcher"].map((p) => <option key={p}>{p}</option>)}
            </select>
            <button type="button" onClick={() => { act("spawn_resident", { name: newName || undefined, profession: newProf }); setNewName(""); }} className="px-3 py-1.5 rounded-lg bg-emerald-500/20 border border-emerald-400/30 text-emerald-300 button-xsm">Spawn</button>
          </div>
          <div className="echo-card rounded-xl p-3 flex flex-col gap-2">
            <h3 className="title-4 text-[#f5f3ee]">Inspect &amp; Disclose Secrets</h3>
            {logsData?.secrets.map((s: any) => (
              <div key={s.id} className="p-2 rounded-lg bg-[#272727] border border-white/5 flex justify-between items-center gap-2 caption-5">
                <div className="min-w-0">
                  <div className="text-[#e8a849]">{s.owner}: {s.title}</div>
                  <div className="text-white/65 truncate">{s.content}</div>
                </div>
                {!s.disclosed ? (
                  <button type="button" onClick={() => act("disclose_secret", { secret_id: s.id }, `Publicly reveal ${s.owner}'s secret '${s.title}' to all of Echovale?`)} className="px-2 py-1 rounded bg-rose-500/20 text-rose-300 border border-rose-400/30 shrink-0">Reveal</button>
                ) : <span className="text-emerald-400 shrink-0">Public</span>}
              </div>
            ))}
          </div>
        </div>

        <div className="echo-card rounded-xl p-4 flex flex-col gap-2">
          <h3 className="title-3 text-[#f5f3ee]">Intervention Audit Log</h3>
          {logsData?.logs.map((l: any) => (
            <div key={l.id} className="p-2 rounded-lg bg-[#272727] border border-white/5 caption-5">
              <span className="text-[#e8a849] font-mono mr-2">{l.action}</span>
              <span className="text-white/80">{l.note}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export function ExperimentsPanel() {
  const setActiveSection = useEchoStore((s) => s.setActiveSection);
  const [exps, setExps] = useState<any[]>([]);
  const [name, setName] = useState("Drought Resilience Study");
  const [hypothesis, setHypothesis] = useState("Higher initial food buffers trust during drought.");
  const [weather, setWeather] = useState("drought");
  const [busy, setBusy] = useState(false);

  const load = () => echoApi.getExperiments().then((r) => setExps(r.experiments)).catch(console.error);
  useEffect(() => { load(); }, []);

  const createAndRun = async () => {
    setBusy(true);
    try {
      const exp = await echoApi.createExperiment({ name, hypothesis, duration_sim_minutes: 360, num_runs: 2, weather_override: weather });
      await echoApi.runExperiment(exp.id);
      load();
    } finally { setBusy(false); }
  };

  return (
    <div className="fixed inset-y-4 left-[76px] right-4 z-30 echo-panel rounded-2xl flex flex-col overflow-hidden shadow-2xl">
      <div className="p-4 border-b border-white/10 flex items-center justify-between">
        <div>
          <h2 className="title-2 text-[#f5f3ee]">Experiment Creator</h2>
          <p className="caption-5 text-white/55">Reproducible multi-run counterfactual experiments branching from saved snapshots</p>
        </div>
        <button type="button" aria-label="Close panel" onClick={() => setActiveSection("world")} className="p-2 rounded-lg bg-[#1f1f1f] border border-white/10 text-white/65 hover:text-white"><X size={16} /></button>
      </div>
      <div className="flex-1 overflow-y-auto p-4 flex flex-col gap-4">
        <div className="echo-card rounded-xl p-4 grid grid-cols-1 md:grid-cols-4 gap-2">
          <input value={name} onChange={(e) => setName(e.target.value)} className="bg-[#181818] border border-white/10 rounded-lg px-2.5 py-2 caption-4 text-[#f5f3ee]" />
          <input value={hypothesis} onChange={(e) => setHypothesis(e.target.value)} className="bg-[#181818] border border-white/10 rounded-lg px-2.5 py-2 caption-4 text-[#f5f3ee]" />
          <select value={weather} onChange={(e) => setWeather(e.target.value)} className="bg-[#181818] border border-white/10 rounded-lg px-2.5 py-2 caption-4 text-[#f5f3ee]">
            <option value="drought">Drought</option><option value="rain">Rain</option><option value="storm">Storm</option><option value="clear">Clear</option>
          </select>
          <button type="button" disabled={busy} onClick={createAndRun} className="px-3 py-2 rounded-lg bg-[#e8a849] text-[#131209] button-xsm disabled:opacity-50">
            {busy ? "Running 2 Seeds..." : "Create & Run 2x"}
          </button>
        </div>
        {exps.map((e) => (
          <div key={e.id} className="echo-card rounded-xl p-4 flex flex-col gap-2">
            <div className="flex justify-between">
              <span className="title-4 text-[#f5f3ee]">{e.name}</span>
              <span className="caption-5 font-mono uppercase text-emerald-400">{e.status}</span>
            </div>
            <p className="caption-5 text-white/65">{e.hypothesis}</p>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
              {e.runs.map((r: any) => (
                <div key={r.id} className="p-2.5 rounded-lg bg-[#272727] border border-white/5 caption-5 font-mono flex flex-wrap gap-3">
                  <span className="text-[#e8a849]">Run #{r.run_index} (seed {r.seed})</span>
                  <span>Food {r.metrics?.food_final}</span>
                  <span>Trust {r.metrics?.avg_trust}</span>
                  <span>Events {r.metrics?.events_total}</span>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export function ResearchLabPanel() {
  const setActiveSection = useEchoStore((s) => s.setActiveSection);
  const [data, setData] = useState<any | null>(null);

  const load = () => echoApi.getResearch().then(setData).catch(console.error);
  useEffect(() => { load(); }, []);

  return (
    <div className="fixed inset-y-4 left-[76px] right-4 z-30 echo-panel rounded-2xl flex flex-col overflow-hidden shadow-2xl">
      <div className="p-4 border-b border-white/10 flex items-center justify-between">
        <div>
          <h2 className="title-2 text-[#f5f3ee]">Autonomous AI Research Lab (Read Only)</h2>
          <p className="caption-5 text-white/55">Evidence-grounded analysis &amp; hypotheses without altering simulation rules</p>
        </div>
        <div className="flex gap-2">
          <button type="button" onClick={() => echoApi.generateReport("overview").then(load)} className="px-3 py-1.5 rounded-lg bg-[#e8a849] text-[#131209] button-xsm">Generate Report</button>
          <button type="button" aria-label="Close panel" onClick={() => setActiveSection("world")} className="p-2 rounded-lg bg-[#1f1f1f] border border-white/10 text-white/65 hover:text-white"><X size={16} /></button>
        </div>
      </div>
      <div className="flex-1 overflow-y-auto p-4 grid grid-cols-1 lg:grid-cols-12 gap-4">
        <div className="lg:col-span-8 flex flex-col gap-3">
          {data?.reports.map((rep: any) => (
            <div key={rep.id} className="echo-card rounded-xl p-4 flex flex-col gap-2">
              <h3 className="title-4 text-[#f5f3ee]">{rep.title}</h3>
              <p className="caption-5 text-white/65">{rep.summary}</p>
              {rep.findings.map((f: any, i: number) => (
                <div key={i} className="p-2 rounded-lg bg-[#272727] border border-white/5 caption-5">
                  <span className={`font-mono uppercase mr-2 ${f.kind === "anomaly" ? "text-rose-400" : "text-emerald-400"}`}>{f.kind}</span>
                  <span className="text-white/85">{f.text}</span>
                </div>
              ))}
              <div className="pt-1 caption-5 text-[#e8a849]">Recommendations: {rep.recommendations.join(" · ")}</div>
            </div>
          ))}
        </div>
        <div className="lg:col-span-4 flex flex-col gap-2">
          <h3 className="title-4 text-[#f5f3ee]">Tracked Hypotheses</h3>
          {data?.hypotheses.map((h: any) => (
            <div key={h.id} className="echo-card rounded-xl p-3 caption-5">
              <span className="text-violet-300 uppercase font-mono">{h.status} · conf {Math.round(h.confidence * 100)}%</span>
              <p className="text-white/80 mt-1">{h.statement}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export function SettingsPanel() {
  const setActiveSection = useEchoStore((s) => s.setActiveSection);
  const [ai, setAi] = useState<any | null>(null);
  const [metrics, setMetrics] = useState<Record<string, number> | null>(null);
  const [edits, setEdits] = useState<Record<string, any>>({});
  const [msg, setMsg] = useState("");

  const load = () => {
    echoApi.getAIProfiles().then(setAi).catch(console.error);
    echoApi.getMetrics().then(setMetrics).catch(console.error);
  };
  useEffect(() => {
    load();
    const t = window.setInterval(() => echoApi.getMetrics().then(setMetrics).catch(() => undefined), 3000);
    return () => clearInterval(t);
  }, []);

  const saveProfile = async (id: string) => {
    await echoApi.updateAIProfile(id, edits[id] || {});
    setMsg(`Saved profile ${id}.`);
    load();
  };

  const testProfile = async (id: string) => {
    if (edits[id]) await echoApi.updateAIProfile(id, edits[id]);
    const res = await echoApi.testAIProfile(id);
    setMsg(`${res.ok ? "OK" : "ERR"}: ${res.message} (${res.latency_ms} ms)`);
    load();
  };

  return (
    <div className="fixed inset-y-4 left-[76px] right-4 z-30 echo-panel rounded-2xl flex flex-col overflow-hidden shadow-2xl">
      <div className="p-4 border-b border-white/10 flex items-center justify-between">
        <div>
          <h2 className="title-2 text-[#f5f3ee]">AI Settings &amp; System Telemetry</h2>
          <p className="caption-5 text-white/55">Multi-model OpenAI-compatible routing, masked keys, token usage &amp; live hardware metrics</p>
        </div>
        <button type="button" aria-label="Close panel" onClick={() => setActiveSection("world")} className="p-2 rounded-lg bg-[#1f1f1f] border border-white/10 text-white/65 hover:text-white"><X size={16} /></button>
      </div>

      <div className="flex-1 overflow-y-auto p-4 flex flex-col gap-4">
        {metrics && (
          <div className="grid grid-cols-2 md:grid-cols-6 gap-2">
            {[
              ["Backend RAM", `${metrics.ram_mb} MB`],
              ["Sys RAM Used", `${metrics.system_ram_pct}%`],
              ["SQLite DB", `${metrics.db_size_kb} KB`],
              ["Tick Time", `${metrics.tick_latency_ms} ms`],
              ["AI Tokens", `${metrics.ai_tokens_prompt + metrics.ai_tokens_completion}`],
              ["Total Events", `${metrics.timeline_events}`],
            ].map(([k, v]) => (
              <div key={k} className="echo-card rounded-xl p-2.5">
                <div className="caption-5 text-white/45">{k}</div>
                <div className="caption-3 font-mono text-[#e8a849]">{v}</div>
              </div>
            ))}
          </div>
        )}

        {msg && <div className="p-2.5 rounded-lg bg-[#272727] border border-white/10 caption-4 text-[#e8a849]">{msg}</div>}

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-3">
          {ai?.profiles.map((p: any) => {
            const e = edits[p.id] || {};
            return (
              <div key={p.id} className="echo-card rounded-xl p-3 flex flex-col gap-2">
                <div className="flex justify-between items-center">
                  <span className="title-4 text-[#f5f3ee]">{p.name}</span>
                  <label className="caption-5 flex items-center gap-1 text-white/75">
                    <input type="checkbox" checked={e.enabled ?? p.enabled} onChange={(ev) => setEdits({ ...edits, [p.id]: { ...e, enabled: ev.target.checked } })} /> Enabled
                  </label>
                </div>
                <input placeholder="API Base URL (OpenAI compatible)" defaultValue={p.api_base_url} onChange={(ev) => setEdits({ ...edits, [p.id]: { ...e, api_base_url: ev.target.value } })} className="bg-[#181818] border border-white/10 rounded px-2 py-1.5 font-mono caption-5 text-[#f5f3ee]" />
                <input type="password" placeholder={p.api_key_set ? `Stored ${p.api_key_hint}` : "API Key (optional locally)"} onChange={(ev) => setEdits({ ...edits, [p.id]: { ...e, api_key: ev.target.value } })} className="bg-[#181818] border border-white/10 rounded px-2 py-1.5 font-mono caption-5 text-[#f5f3ee]" />
                <input placeholder="Model Name" defaultValue={p.model_name} onChange={(ev) => setEdits({ ...edits, [p.id]: { ...e, model_name: ev.target.value } })} className="bg-[#181818] border border-white/10 rounded px-2 py-1.5 font-mono caption-5 text-[#f5f3ee]" />
                <div className="flex gap-2">
                  <button type="button" onClick={() => testProfile(p.id)} className="flex-1 py-1.5 rounded bg-[#272727] border border-white/10 caption-5 text-[#f5f3ee]">Test</button>
                  <button type="button" onClick={() => saveProfile(p.id)} className="flex-1 py-1.5 rounded bg-[#e8a849] text-[#131209] button-xsm">Save</button>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
