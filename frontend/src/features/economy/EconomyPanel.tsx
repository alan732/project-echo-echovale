import { useEffect, useState } from "react";
import { X } from "@phosphor-icons/react";
import { echoApi } from "../../services/api";
import { useEchoStore } from "../../stores/useEchoStore";

export function EconomyPanel() {
  const setActiveSection = useEchoStore((s) => s.setActiveSection);
  const [data, setData] = useState<any | null>(null);
  const [buildType, setBuildType] = useState("granary");
  const [note, setNote] = useState("");

  const load = () => echoApi.getEconomy().then(setData).catch(console.error);
  useEffect(() => {
    load();
    const t = window.setInterval(load, 4000);
    return () => clearInterval(t);
  }, []);

  const propose = async () => {
    await echoApi.proposeBuild(buildType, note || "Observer-endorsed village expansion");
    setNote("");
    load();
  };

  return (
    <div className="fixed inset-y-4 left-[76px] right-4 z-30 echo-panel rounded-2xl flex flex-col overflow-hidden shadow-2xl">
      <div className="p-4 border-b border-white/10 flex items-center justify-between">
        <div>
          <h2 className="title-2 text-[#f5f3ee]">Economy, Businesses &amp; Construction</h2>
          <p className="caption-5 text-white/55">Dynamic supply/demand prices, atomic trades, ownership &amp; 9-stage construction</p>
        </div>
        <button type="button" aria-label="Close panel" onClick={() => setActiveSection("world")} className="p-2 rounded-lg bg-[#1f1f1f] border border-white/10 text-white/65 hover:text-white"><X size={16} /></button>
      </div>

      {data && (
        <div className="flex-1 overflow-y-auto p-4 flex flex-col gap-4">
          <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-7 gap-2">
            {data.resources.map((r: any) => (
              <div key={r.key} className="echo-card rounded-xl p-3">
                <div className="caption-5 text-white/55 capitalize">{r.key.replace("_", " ")}</div>
                <div className="title-3 font-mono text-[#f5f3ee] mt-0.5">{Math.round(r.quantity)}</div>
                <div className="caption-5 font-mono text-[#e8a849]">{r.market_price} cr</div>
              </div>
            ))}
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <div className="echo-card rounded-xl p-4 flex flex-col gap-2">
              <h3 className="title-3 text-[#f5f3ee]">Operating Businesses &amp; Properties</h3>
              {data.businesses.map((b: any) => (
                <div key={b.id} className="p-2.5 rounded-lg bg-[#272727] border border-white/5 flex justify-between">
                  <div>
                    <div className="title-5 text-[#f5f3ee]">{b.name}</div>
                    <div className="caption-5 text-white/55">Owner: {b.owner} · Produces {b.produces}</div>
                  </div>
                  <div className="text-right font-mono caption-4 text-emerald-400">{Math.round(b.treasury)} cr</div>
                </div>
              ))}
            </div>

            <div className="echo-card rounded-xl p-4 flex flex-col gap-2.5">
              <h3 className="title-3 text-[#f5f3ee]">Autonomous Construction</h3>
              <div className="flex gap-2">
                <select value={buildType} onChange={(e) => setBuildType(e.target.value)} className="bg-[#181818] border border-white/10 rounded-lg px-2 py-1.5 caption-4 text-[#f5f3ee]">
                  {Object.entries(data.catalogue).map(([k, v]: [string, any]) => <option key={k} value={k}>{v.name}</option>)}
                </select>
                <input value={note} onChange={(e) => setNote(e.target.value)} placeholder="Purpose..." className="flex-1 bg-[#181818] border border-white/10 rounded-lg px-2 py-1.5 caption-4 text-[#f5f3ee]" />
                <button type="button" onClick={propose} className="px-3 py-1.5 rounded-lg bg-[#e8a849] text-[#131209] button-xsm">Propose</button>
              </div>
              {data.projects.length === 0 ? <p className="caption-5 text-white/45">No active construction projects yet.</p> : data.projects.map((p: any) => (
                <div key={p.id} className="p-2.5 rounded-lg bg-[#272727] border border-white/5 flex flex-col gap-1">
                  <div className="flex justify-between caption-4">
                    <span className="text-[#f5f3ee]">{p.name}</span>
                    <span className="text-[#e8a849] uppercase font-mono">{p.stage} ({Math.round(p.progress_pct)}%)</span>
                  </div>
                  <div className="h-1.5 rounded-full bg-[#313131] overflow-hidden"><div className="h-full bg-[#e8a849]" style={{ width: `${p.progress_pct}%` }} /></div>
                </div>
              ))}
            </div>
          </div>

          <div className="echo-card rounded-xl p-4 flex flex-col gap-2">
            <h3 className="title-3 text-[#f5f3ee]">Recent Atomic Trade Ledger</h3>
            <div className="flex flex-col gap-1.5 max-h-48 overflow-y-auto">
              {data.trades.map((t: any) => (
                <div key={t.id} className="p-2 rounded-lg bg-[#272727] border border-white/5 flex justify-between caption-5">
                  <span className="text-white/85">{t.buyer} bought {t.qty} {t.resource}</span>
                  <span className="font-mono text-[#e8a849]">{t.total} cr</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
