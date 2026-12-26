import { useEffect, useState } from "react";
import { Compass, X } from "@phosphor-icons/react";
import { echoApi } from "../../services/api";
import { useEchoStore } from "../../stores/useEchoStore";

export function CivilizationPanel({ initialFocus = "civ" }: { initialFocus?: "civ" | "discoveries" }) {
  const setActiveSection = useEchoStore((s) => s.setActiveSection);
  const [data, setData] = useState<any | null>(null);
  const [msg, setMsg] = useState("");

  const load = () => echoApi.getCivilizations().then(setData).catch(console.error);
  useEffect(() => {
    load();
  }, []);

  const expand = async () => {
    const res = await echoApi.expandRegion();
    setMsg(res.created ? `Discovered ${res.region.name} (${res.region.biome})!` : res.message);
    load();
  };

  return (
    <div className="fixed inset-y-4 left-[76px] right-4 z-30 echo-panel rounded-2xl flex flex-col overflow-hidden shadow-2xl">
      <div className="p-4 border-b border-white/10 flex items-center justify-between">
        <div>
          <h2 className="title-2 text-[#f5f3ee]">
            {initialFocus === "discoveries" ? "Collective Knowledge & Discoveries" : "Civilizations, Regions & Generations"}
          </h2>
          <p className="caption-5 text-white/55">Diplomacy, procedural expansion, discoveries, family trees &amp; preserved legacies</p>
        </div>
        <div className="flex items-center gap-2">
          <button type="button" onClick={expand} className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#e8a849] text-[#131209] button-xsm">
            <Compass size={14} /> Chart New Region
          </button>
          <button type="button" aria-label="Close panel" onClick={() => setActiveSection("world")} className="p-2 rounded-lg bg-[#1f1f1f] border border-white/10 text-white/65 hover:text-white"><X size={16} /></button>
        </div>
      </div>

      {data && (
        <div className="flex-1 overflow-y-auto p-4 flex flex-col gap-4">
          {msg && <p className="caption-4 text-[#e8a849]">{msg}</p>}

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <div className="echo-card rounded-xl p-4 flex flex-col gap-2">
              <h3 className="title-3 text-[#f5f3ee]">Civilizations &amp; Diplomacy</h3>
              {data.civilizations.map((c: any) => (
                <div key={c.id} className="p-3 rounded-lg bg-[#272727] border border-white/5">
                  <div className="flex justify-between">
                    <span className="title-4" style={{ color: c.color }}>{c.name}</span>
                    <span className="caption-5 font-mono text-white/75">{c.governance} · {Math.round(c.treasury)} cr</span>
                  </div>
                  <p className="caption-5 text-white/70 mt-1">{c.culture_summary}</p>
                </div>
              ))}
              {data.diplomacy.map((d: any, i: number) => (
                <div key={i} className="p-2.5 rounded-lg bg-[#181818] border border-white/5 caption-5">
                  <div className="flex justify-between text-white/90">
                    <span>{d.a} ↔ {d.b}</span>
                    <span className="text-[#e8a849] uppercase font-mono">{d.stance.replace("_", " ")} (Trust {d.trust})</span>
                  </div>
                  <p className="text-white/60 mt-0.5">{d.summary}</p>
                </div>
              ))}
            </div>

            <div className="echo-card rounded-xl p-4 flex flex-col gap-2">
              <h3 className="title-3 text-[#f5f3ee]">Discoveries &amp; Regions</h3>
              {data.discoveries.map((d: any) => (
                <div key={d.id} className="p-2.5 rounded-lg bg-[#272727] border border-white/5 caption-5">
                  <div className="flex justify-between">
                    <span className="text-emerald-300 font-medium">{d.name}</span>
                    <span className="text-white/45 capitalize">{d.category}</span>
                  </div>
                  <p className="text-white/75">{d.effect} — by {d.discoverer}</p>
                </div>
              ))}
              <div className="grid grid-cols-2 gap-2 pt-2">
                {data.regions.map((r: any) => (
                  <div key={r.id} className="p-2.5 rounded-lg bg-[#181818] border border-white/5 caption-5">
                    <div className="text-[#f5f3ee] font-medium">{r.name}</div>
                    <div className="text-white/50 capitalize">{r.biome} · {r.climate}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          <div className="echo-card rounded-xl p-4 flex flex-col gap-2">
            <h3 className="title-3 text-[#f5f3ee]">Families &amp; Preserved Legacies</h3>
            <div className="flex flex-wrap gap-2">
              {data.families.map((f: any) => (
                <span key={f.id} className="caption-5 px-2.5 py-1 rounded-lg bg-[#272727] border border-white/10 text-white/85">House {f.surname}</span>
              ))}
            </div>
            {data.family_links.map((l: any, i: number) => (
              <p key={i} className="caption-5 text-white/70">{l.from} ↔ {l.to} ({l.relation})</p>
            ))}
            {data.legacies.length === 0 ? (
              <p className="caption-5 text-white/45">No departed residents yet — historical legacies are permanently preserved here as residents age.</p>
            ) : data.legacies.map((leg: any, i: number) => (
              <div key={i} className="p-2.5 rounded-lg bg-[#181818] border border-amber-500/20 caption-5 text-white/80">
                <strong className="text-[#e8a849]">{leg.name}</strong> ({leg.profession}) — {leg.summary}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
