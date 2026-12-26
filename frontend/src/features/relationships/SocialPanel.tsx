import { useEffect, useMemo, useState } from "react";
import { X } from "@phosphor-icons/react";
import { echoApi } from "../../services/api";
import { useEchoStore } from "../../stores/useEchoStore";

function bondColor(label: string) {
  if (label === "close_friend" || label === "ally") return "#34d399";
  if (label === "friend") return "#e8a849";
  if (label === "rival") return "#f87171";
  return "#71717a";
}

export function SocialPanel() {
  const setActiveSection = useEchoStore((s) => s.setActiveSection);
  const [data, setData] = useState<any | null>(null);
  const [tab, setTab] = useState<"graph" | "rumors" | "culture">("graph");
  const [selEdge, setSelEdge] = useState<any | null>(null);

  useEffect(() => {
    const load = () => echoApi.getSocial().then(setData).catch(console.error);
    load();
    const t = window.setInterval(load, 4000);
    return () => clearInterval(t);
  }, []);

  const layout = useMemo(() => {
    if (!data) return {};
    const m: Record<string, { x: number; y: number; lx: number; ly: number }> = {};
    const cx = 280, cy = 220, r = 135;
    data.nodes.forEach((n: any, i: number) => {
      const a = (i / data.nodes.length) * Math.PI * 2 - Math.PI / 2;
      m[n.id] = { x: cx + Math.cos(a) * r, y: cy + Math.sin(a) * r, lx: Math.cos(a) * 44, ly: Math.sin(a) * 40 };
    });
    return m;
  }, [data]);

  const nameOf = (id: string) => data?.nodes.find((n: any) => n.id === id)?.name ?? id;

  return (
    <div className="fixed inset-y-4 left-[76px] right-4 z-30 echo-panel rounded-2xl flex flex-col overflow-hidden shadow-2xl">
      <div className="p-4 border-b border-white/10 flex items-center justify-between">
        <div>
          <h2 className="title-2 text-[#f5f3ee]">Social Network, Rumors &amp; Culture</h2>
          <p className="caption-5 text-white/55">Directional friendships, rivalries, gossip distortion, emergent vocabulary &amp; traditions</p>
        </div>
        <div className="flex items-center gap-2">
          {(["graph", "rumors", "culture"] as const).map((t) => (
            <button key={t} type="button" onClick={() => setTab(t)} className={`px-3 py-1.5 rounded-lg caption-4 capitalize border ${tab === t ? "bg-[#e8a849] text-[#131209] border-[#e8a849]" : "bg-[#1f1f1f] text-white/75 border-white/10"}`}>
              {t}
            </button>
          ))}
          <button type="button" aria-label="Close panel" onClick={() => setActiveSection("world")} className="p-2 rounded-lg bg-[#1f1f1f] border border-white/10 text-white/65 hover:text-white"><X size={16} /></button>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-4">
        {!data ? <p className="caption-4 text-white/50">Loading social graph...</p> : tab === "graph" ? (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
            <div className="lg:col-span-7 echo-card rounded-2xl p-4 flex items-center justify-center">
              <svg viewBox="0 0 560 440" className="w-full max-w-[520px] h-auto">
                {data.edges.map((e: any) => {
                  const a = layout[e.source], b = layout[e.target];
                  if (!a || !b) return null;
                  return (
                    <line
                      key={`${e.source}-${e.target}`}
                      x1={a.x} y1={a.y} x2={b.x} y2={b.y}
                      stroke={bondColor(e.label)}
                      strokeWidth={selEdge === e ? 4 : 1.4 + (e.strength / 100) * 2}
                      strokeOpacity={selEdge === e ? 1 : 0.45}
                      className="cursor-pointer"
                      onClick={() => setSelEdge(e)}
                    />
                  );
                })}
                {data.nodes.map((n: any) => {
                  const p = layout[n.id];
                  return (
                    <g key={n.id} transform={`translate(${p.x},${p.y})`}>
                      <circle r={22} fill={n.color} stroke="rgba(255,255,255,0.28)" strokeWidth={1.5} />
                      <text textAnchor="middle" dy="4" fill="#f5f3ee" fontSize="11" fontWeight="600">{n.name.split(" ")[0]}</text>
                      <text textAnchor="middle" x={p.lx} y={p.ly + 4} fill="rgba(255,255,255,0.58)" fontSize="9">{n.profession}</text>
                    </g>
                  );
                })}
              </svg>
            </div>
            <div className="lg:col-span-5 flex flex-col gap-3">
              {selEdge ? (
                <div className="echo-card rounded-2xl p-4 flex flex-col gap-2">
                  <h3 className="title-3 text-[#f5f3ee]">{nameOf(selEdge.source)} &amp; {nameOf(selEdge.target)}</h3>
                  <span className="caption-4 text-[#e8a849] capitalize">{selEdge.label.replace("_", " ")} · Strength {selEdge.strength}</span>
                  <div className="grid grid-cols-2 gap-2 pt-2 caption-4">
                    <div>Trust: <span className="font-mono">{selEdge.trust}</span></div>
                    <div>Affinity: <span className="font-mono">{selEdge.affinity}</span></div>
                    <div>Familiarity: <span className="font-mono">{selEdge.familiarity}</span></div>
                    <div>Respect: <span className="font-mono">{selEdge.respect}</span></div>
                    <div className="text-rose-300">Suspicion: <span className="font-mono">{selEdge.suspicion}</span></div>
                    <div className="text-emerald-300">Gratitude: <span className="font-mono">{selEdge.gratitude}</span></div>
                  </div>
                </div>
              ) : <p className="caption-4 text-white/55">Click any connection line to inspect all 6 relationship dimensions.</p>}
            </div>
          </div>
        ) : tab === "rumors" ? (
          <div className="flex flex-col gap-3">
            {data.rumors.map((rm: any) => (
              <div key={rm.id} className="echo-card rounded-xl p-4 flex flex-col gap-2">
                <div className="flex justify-between">
                  <span className="title-4 text-[#f5f3ee]">Origin: {rm.origin}</span>
                  <span className="caption-4 font-mono text-[#e8a849]">Spread: {rm.spread_count} · Truth: {Math.round(rm.truth_value * 100)}%</span>
                </div>
                <p className="body-6 text-white/85">{rm.original_claim}</p>
                {rm.versions.map((v: any) => (
                  <div key={v.version} className="p-2 rounded-lg bg-[#181818] border border-white/5 caption-5 text-white/75">
                    v{v.version} (distortion {Math.round(v.distortion * 100)}%): {v.claim}
                  </div>
                ))}
              </div>
            ))}
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="echo-card rounded-xl p-4 flex flex-col gap-2">
              <h3 className="title-3 text-[#f5f3ee]">Emergent Vocabulary</h3>
              {data.language_terms.map((t: any) => (
                <div key={t.term} className="p-2.5 rounded-lg bg-[#272727] border border-white/5 flex justify-between">
                  <div>
                    <div className="title-5 text-[#e8a849]">{t.term}</div>
                    <div className="caption-5 text-white/70">{t.meaning}</div>
                  </div>
                  <span className="caption-5 font-mono text-white/50">{t.adoption_count} uses</span>
                </div>
              ))}
            </div>
            <div className="echo-card rounded-xl p-4 flex flex-col gap-2">
              <h3 className="title-3 text-[#f5f3ee]">Traditions &amp; Culture</h3>
              {data.traditions.map((tr: any) => (
                <div key={tr.id} className="p-2.5 rounded-lg bg-[#272727] border border-white/5">
                  <div className="flex justify-between">
                    <span className="title-5 text-[#f5f3ee]">{tr.name}</span>
                    <span className="caption-5 font-mono text-emerald-400">{Math.round(tr.adoption_rate * 100)}%</span>
                  </div>
                  <p className="caption-5 text-white/70 mt-1">{tr.description}</p>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
