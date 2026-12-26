import { useEffect, useState } from "react";
import { X } from "@phosphor-icons/react";
import { echoApi } from "../../services/api";
import { useEchoStore } from "../../stores/useEchoStore";

export function HistoryPanel() {
  const setActiveSection = useEchoStore((s) => s.setActiveSection);
  const [data, setData] = useState<any | null>(null);
  const [causal, setCausal] = useState<any | null>(null);
  const [cat, setCat] = useState("all");

  useEffect(() => {
    echoApi.getHistory(cat).then(setData).catch(console.error);
    echoApi.getCausality().then(setCausal).catch(console.error);
  }, [cat]);

  return (
    <div className="fixed inset-y-4 left-[76px] right-4 z-30 echo-panel rounded-2xl flex flex-col overflow-hidden shadow-2xl">
      <div className="p-4 border-b border-white/10 flex items-center justify-between">
        <div>
          <h2 className="title-2 text-[#f5f3ee]">World History &amp; Causal Time Machine</h2>
          <p className="caption-5 text-white/55">Append-only event archive separating recorded causes from inferred relationships</p>
        </div>
        <div className="flex items-center gap-2">
          <select value={cat} onChange={(e) => setCat(e.target.value)} className="bg-[#1f1f1f] border border-white/10 rounded-lg px-2.5 py-1.5 caption-4 text-[#f5f3ee]">
            {["all", "conversation", "decision", "economy", "construction", "discovery", "world_event", "environment", "civilization", "system"].map((c) => (
              <option key={c} value={c}>{c.replace("_", " ")}</option>
            ))}
          </select>
          <button type="button" aria-label="Close panel" onClick={() => setActiveSection("world")} className="p-2 rounded-lg bg-[#1f1f1f] border border-white/10 text-white/65 hover:text-white"><X size={16} /></button>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-4 grid grid-cols-1 lg:grid-cols-12 gap-4">
        <div className="lg:col-span-8 flex flex-col gap-2">
          {data?.events.map((e: any) => (
            <div key={e.id} className="echo-card rounded-xl p-3 flex flex-col gap-1">
              <div className="flex justify-between gap-2">
                <span className="caption-3 text-[#f5f3ee]">#{e.seq} · {e.title}</span>
                <span className="caption-5 font-mono text-[#e8a849]">Day {e.day} · {e.source_mode}</span>
              </div>
              <p className="caption-5 text-white/75">{e.details}</p>
            </div>
          ))}
        </div>
        <div className="lg:col-span-4 flex flex-col gap-3">
          <div className="echo-card rounded-xl p-3 flex flex-col gap-2">
            <h3 className="title-4 text-[#f5f3ee]">Causal Links ({causal?.edges?.length ?? 0})</h3>
            {causal?.edges?.length ? causal.edges.slice(0, 12).map((ln: any) => (
              <div key={ln.id} className="p-2 rounded-lg bg-[#272727] border border-white/5 caption-5">
                <span className="text-emerald-300 uppercase font-mono">{ln.link_kind}</span>
                <p className="text-white/75 mt-0.5">{ln.note}</p>
              </div>
            )) : <p className="caption-5 text-white/45">Causal links accumulate automatically when events trigger consequences.</p>}
          </div>
          <div className="echo-card rounded-xl p-3 flex flex-col gap-1.5">
            <h3 className="title-4 text-[#f5f3ee]">Weather History</h3>
            {data?.weather_history.slice(0, 8).map((w: any, i: number) => (
              <div key={i} className="flex justify-between caption-5 text-white/70">
                <span className="capitalize">{w.season} · {w.condition}</span>
                <span className="font-mono">{w.temp_c}°C · x{w.crop_modifier}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

export function UniversesPanel() {
  const setActiveSection = useEchoStore((s) => s.setActiveSection);
  const setWorld = useEchoStore((s) => s.setWorld);
  const [data, setData] = useState<any | null>(null);
  const [branchName, setBranchName] = useState("Alternate Branch");
  const [newUniName, setNewUniName] = useState("");
  const [cmpA, setCmpA] = useState("");
  const [cmpB, setCmpB] = useState("");
  const [cmpRes, setCmpRes] = useState<any | null>(null);

  const load = () =>
    echoApi.getUniverses().then((d) => {
      setData(d);
      if (d.timelines.length >= 1 && !cmpA) setCmpA(d.timelines[0].id);
      if (d.timelines.length >= 2 && !cmpB) setCmpB(d.timelines[1].id);
    }).catch(console.error);

  useEffect(() => { load(); }, []);

  const branch = async () => {
    await echoApi.branchTimeline(branchName.trim() || "Forked Timeline");
    load();
  };

  const createUni = async () => {
    if (!newUniName.trim()) return;
    await echoApi.createUniverse(newUniName.trim(), Math.floor(Math.random() * 9999));
    setNewUniName("");
    load();
  };

  const compare = async () => {
    if (!cmpA || !cmpB) return;
    setCmpRes(await echoApi.compareTimelines(cmpA, cmpB));
  };

  return (
    <div className="fixed inset-y-4 left-[76px] right-4 z-30 echo-panel rounded-2xl flex flex-col overflow-hidden shadow-2xl">
      <div className="p-4 border-b border-white/10 flex items-center justify-between">
        <div>
          <h2 className="title-2 text-[#f5f3ee]">Parallel Universes &amp; Butterfly Effect</h2>
          <p className="caption-5 text-white/55">Isolated snapshot branching &amp; side-by-side timeline comparison</p>
        </div>
        <button type="button" aria-label="Close panel" onClick={() => setActiveSection("world")} className="p-2 rounded-lg bg-[#1f1f1f] border border-white/10 text-white/65 hover:text-white"><X size={16} /></button>
      </div>

      {data && (
        <div className="flex-1 overflow-y-auto p-4 flex flex-col gap-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            <div className="echo-card rounded-xl p-3 flex gap-2">
              <input value={branchName} onChange={(e) => setBranchName(e.target.value)} className="flex-1 bg-[#181818] border border-white/10 rounded-lg px-2.5 py-1.5 caption-4 text-[#f5f3ee]" />
              <button type="button" onClick={branch} className="px-3 py-1.5 rounded-lg bg-[#e8a849] text-[#131209] button-xsm shrink-0">Branch Active</button>
            </div>
            <div className="echo-card rounded-xl p-3 flex gap-2">
              <input value={newUniName} onChange={(e) => setNewUniName(e.target.value)} placeholder="New parallel universe name..." className="flex-1 bg-[#181818] border border-white/10 rounded-lg px-2.5 py-1.5 caption-4 text-[#f5f3ee]" />
              <button type="button" onClick={createUni} className="px-3 py-1.5 rounded-lg bg-[#272727] border border-white/10 text-[#f5f3ee] button-xsm shrink-0">Create Universe</button>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            {data.timelines.map((tl: any) => {
              const active = tl.id === data.active_timeline_id;
              return (
                <div key={tl.id} className={`echo-card rounded-xl p-3 flex flex-col gap-1.5 ${active ? "border-[#e8a849]" : ""}`}>
                  <div className="flex justify-between">
                    <span className="title-4 text-[#f5f3ee]">{tl.name}</span>
                    <span className="caption-5 font-mono text-[#e8a849]">Day {tl.day}</span>
                  </div>
                  <p className="caption-5 text-white/55 capitalize">{tl.season} · {tl.weather} · hash {tl.state_hash || "live"}</p>
                  {!active && (
                    <button
                      type="button"
                      onClick={() => echoApi.activateTimeline(tl.id).then((w) => { setWorld(w); load(); })}
                      className="self-start mt-1 px-2.5 py-1 rounded bg-[#272727] border border-white/10 caption-5 text-[#f5f3ee] hover:border-[#e8a849]"
                    >
                      Switch Active
                    </button>
                  )}
                </div>
              );
            })}
          </div>

          <div className="echo-card rounded-xl p-4 flex flex-col gap-3">
            <h3 className="title-3 text-[#f5f3ee]">Butterfly Effect Comparison</h3>
            <div className="flex flex-wrap gap-2">
              <select value={cmpA} onChange={(e) => setCmpA(e.target.value)} className="bg-[#181818] border border-white/10 rounded-lg px-2.5 py-1.5 caption-4 text-[#f5f3ee]">
                {data.timelines.map((t: any) => <option key={t.id} value={t.id}>{t.name}</option>)}
              </select>
              <select value={cmpB} onChange={(e) => setCmpB(e.target.value)} className="bg-[#181818] border border-white/10 rounded-lg px-2.5 py-1.5 caption-4 text-[#f5f3ee]">
                {data.timelines.map((t: any) => <option key={t.id} value={t.id}>{t.name}</option>)}
              </select>
              <button type="button" onClick={compare} className="px-3 py-1.5 rounded-lg bg-[#e8a849] text-[#131209] button-xsm">Compare Side-by-Side</button>
            </div>
            {cmpRes && (
              <div className="grid grid-cols-3 gap-3 caption-4">
                {[cmpRes.timeline_a, cmpRes.timeline_b].map((t: any, i: number) => (
                  <div key={i} className="p-3 rounded-lg bg-[#272727] border border-white/5 flex flex-col gap-1">
                    <div className="title-4 text-[#e8a849]">{t.name}</div>
                    <div>Day {t.day} · {t.weather}</div>
                    <div>Avg Trust: <span className="font-mono">{t.avg_trust}</span></div>
                    <div>Buildings: <span className="font-mono">{t.buildings_count}</span></div>
                    <div>Discoveries: <span className="font-mono">{t.discoveries_count}</span></div>
                    <div>Events: <span className="font-mono">{t.events_count}</span></div>
                  </div>
                ))}
                <div className="p-3 rounded-lg bg-[#181818] border border-white/10 flex flex-col gap-1">
                  <div className="title-4 text-emerald-400">Deltas (B − A)</div>
                  <div>Trust: <span className="font-mono">{cmpRes.deltas.avg_trust_delta}</span></div>
                  <div>Buildings: <span className="font-mono">{cmpRes.deltas.buildings_delta}</span></div>
                  <div>Discoveries: <span className="font-mono">{cmpRes.deltas.discoveries_delta}</span></div>
                  <div>Events: <span className="font-mono">{cmpRes.deltas.events_delta}</span></div>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
