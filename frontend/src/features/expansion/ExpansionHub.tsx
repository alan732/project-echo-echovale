import { useEffect, useState } from "react";
import { X } from "@phosphor-icons/react";
import { extApi } from "../../services/expansionApi";
import { useEchoStore } from "../../stores/useEchoStore";

type Tab = "perception" | "planning" | "governance" | "diplomacy" | "ecology" | "infrastructure" | "migration" | "workshop" | "observatory" | "resilience";

const TABS: { id: Tab; label: string }[] = [
  { id: "perception", label: "Beliefs" },
  { id: "planning", label: "Planning" },
  { id: "governance", label: "Governance" },
  { id: "diplomacy", label: "Diplomacy" },
  { id: "ecology", label: "Ecology" },
  { id: "infrastructure", label: "Logistics" },
  { id: "migration", label: "Migration" },
  { id: "workshop", label: "Workshop" },
  { id: "observatory", label: "Observatory" },
  { id: "resilience", label: "Resilience" },
];

export function ExpansionHub() {
  const setActiveSection = useEchoStore((s) => s.setActiveSection);
  const world = useEchoStore((s) => s.world);
  const [tab, setTab] = useState<Tab>("perception");
  const [data, setData] = useState<any | null>(null);
  const [msg, setMsg] = useState("");
  const [planChar, setPlanChar] = useState("");
  const [propTitle, setPropTitle] = useState("");

  const load = async (t: Tab = tab) => {
    try {
      const res =
        t === "perception" ? await extApi.perception()
          : t === "planning" ? await extApi.plans()
            : t === "governance" ? await extApi.governance()
              : t === "diplomacy" ? await extApi.diplomacy()
                : t === "ecology" ? await extApi.ecology()
                  : t === "infrastructure" ? await extApi.infrastructure()
                    : t === "migration" ? await extApi.migrations()
                      : t === "workshop" ? await extApi.templates()
                        : t === "observatory" ? await extApi.decisions()
                          : await extApi.resilience();
      setData(res);
    } catch (e) { setMsg(String(e)); }
  };

  const switchTab = (next: Tab) => {
    setData(null);
    setMsg("");
    setTab(next);
  };

  useEffect(() => {
    let active = true;
    (async () => {
      try {
        const res =
          tab === "perception" ? await extApi.perception()
            : tab === "planning" ? await extApi.plans()
              : tab === "governance" ? await extApi.governance()
                : tab === "diplomacy" ? await extApi.diplomacy()
                  : tab === "ecology" ? await extApi.ecology()
                    : tab === "infrastructure" ? await extApi.infrastructure()
                      : tab === "migration" ? await extApi.migrations()
                        : tab === "workshop" ? await extApi.templates()
                          : tab === "observatory" ? await extApi.decisions()
                            : await extApi.resilience();
        if (active) setData(res);
      } catch (e) {
        if (active) setMsg(String(e));
      }
    })();
    if (!planChar && world?.residents?.length) setPlanChar(world.residents[0].id);
    return () => { active = false; };
  }, [tab]);

  return (
    <div className="fixed inset-y-4 left-[76px] right-4 z-30 echo-panel rounded-2xl flex flex-col overflow-hidden shadow-2xl">
      <div className="p-4 border-b border-white/10 flex items-center justify-between gap-2">
        <div>
          <h2 className="title-2 text-[#f5f3ee]">Civilization Expansion Systems (Features 26–35)</h2>
          <p className="caption-5 text-white/55">Perception, multi-step planning, governance, diplomacy, ecology, logistics, migration, templates &amp; resilience</p>
        </div>
        <button type="button" aria-label="Close panel" onClick={() => setActiveSection("world")} className="p-2 rounded-lg bg-[#1f1f1f] border border-white/10 text-white/65 hover:text-white"><X size={16} /></button>
      </div>

      <div className="px-3 py-2 border-b border-white/10 flex gap-1 overflow-x-auto">
        {TABS.map((t) => (
          <button key={t.id} type="button" onClick={() => switchTab(t.id)} className={`px-2.5 py-1 rounded-lg caption-4 shrink-0 border echo-transition ${tab === t.id ? "bg-[#e8a849] text-[#131209] border-[#e8a849]" : "bg-[#1f1f1f] text-white/75 border-white/10 hover:bg-[#313131]"}`}>
            {t.label}
          </button>
        ))}
      </div>

      <div className="flex-1 overflow-y-auto p-4 flex flex-col gap-3">
        {msg && <div className="p-2 rounded-lg bg-[#272727] border border-amber-400/30 caption-4 text-[#e8a849]">{msg}</div>}
        {!data ? <p className="caption-4 text-white/50">Loading...</p> : tab === "perception" ? (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-3">
            <div className="echo-card rounded-xl p-3 flex flex-col gap-2">
              <h3 className="title-4 text-[#f5f3ee]">Beliefs &amp; Epistemic Status ({data.beliefs?.length ?? 0})</h3>
              {(data.beliefs ?? []).slice(0, 15).map((b: any) => (
                <div key={b.id} className="p-2 rounded-lg bg-[#272727] border border-white/5 caption-5">
                  <div className="flex justify-between"><span className="text-[#e8a849]">{b.character}</span><span className="font-mono text-white/50">{b.status} · {Math.round(b.confidence * 100)}%</span></div>
                  <p className="text-white/85 mt-0.5">{b.statement}</p>
                </div>
              ))}
            </div>
            <div className="echo-card rounded-xl p-3 flex flex-col gap-2">
              <h3 className="title-4 text-[#f5f3ee]">Observations ({data.observations?.length ?? 0})</h3>
              {(data.observations ?? []).slice(0, 15).map((o: any) => (
                <div key={o.id} className="p-2 rounded-lg bg-[#272727] border border-white/5 caption-5">
                  <div className="flex justify-between"><span className="text-sky-300">{o.observer} ({o.mode})</span><span className="font-mono text-white/45">rel {Math.round(o.reliability * 100)}%</span></div>
                  <p className="text-white/75 mt-0.5">{o.interpretation}</p>
                </div>
              ))}
            </div>
          </div>
        ) : tab === "planning" ? (
          <div className="flex flex-col gap-3">
            <div className="echo-card rounded-xl p-3 flex gap-2">
              <select value={planChar} onChange={(e) => setPlanChar(e.target.value)} className="bg-[#181818] border border-white/10 rounded-lg px-2.5 py-1.5 caption-4 text-[#f5f3ee]">
                {world?.residents.map((r) => <option key={r.id} value={r.id}>{r.name}</option>)}
              </select>
              <button type="button" onClick={async () => { await extApi.createPlan(planChar, "establish_business"); setMsg("Created multi-step business plan."); load(); }} className="px-3 py-1.5 rounded-lg bg-[#e8a849] text-[#131209] button-xsm">Launch Business Plan</button>
            </div>
            {(data.plans ?? []).map((p: any) => (
              <div key={p.id} className="echo-card rounded-xl p-3 flex flex-col gap-2">
                <div className="flex justify-between items-center">
                  <div><div className="title-4 text-[#f5f3ee]">{p.title}</div><div className="caption-5 text-white/55">{p.status} · {Math.round(p.progress_pct)}%</div></div>
                  {p.status !== "completed" && <button type="button" onClick={async () => { await extApi.advancePlan(p.id); load(); }} className="px-2.5 py-1 rounded bg-[#272727] border border-white/10 caption-5 text-[#e8a849]">Advance Step</button>}
                </div>
                <div className="grid grid-cols-1 md:grid-cols-5 gap-1.5">
                  {p.steps.map((s: any) => (
                    <div key={s.key} className={`p-2 rounded border caption-5 ${s.status === "completed" ? "bg-emerald-500/15 border-emerald-400/30 text-emerald-200" : s.status === "blocked" ? "bg-rose-500/15 border-rose-400/30 text-rose-200" : "bg-[#181818] border-white/5 text-white/70"}`}>
                      <div className="font-mono uppercase">{s.status}</div>
                      <div>{s.description}</div>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        ) : tab === "governance" ? (
          <div className="flex flex-col gap-3">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {(data.profiles ?? []).map((p: any) => (
                <div key={p.civ_id} className="echo-card rounded-xl p-3">
                  <div className="title-4 text-[#e8a849]">{p.civ} ({p.system_type})</div>
                  <div className="caption-5 text-white/75">Leader: {p.leader} · Approval {p.approval}% · Stability {p.stability}%</div>
                </div>
              ))}
            </div>
            <div className="echo-card rounded-xl p-3 flex gap-2">
              <input value={propTitle} onChange={(e) => setPropTitle(e.target.value)} placeholder="New law proposal title..." className="flex-1 bg-[#181818] border border-white/10 rounded-lg px-2.5 py-1.5 caption-4 text-[#f5f3ee]" />
              <button type="button" onClick={async () => { if (!propTitle.trim()) return; await extApi.newProposal(propTitle, "law", "Community civic regulation"); setPropTitle(""); load(); }} className="px-3 py-1.5 rounded-lg bg-[#e8a849] text-[#131209] button-xsm">Propose Law</button>
            </div>
            {(data.proposals ?? []).map((pr: any) => (
              <div key={pr.id} className="echo-card rounded-xl p-3 flex justify-between items-center caption-4">
                <div><div className="text-[#f5f3ee]">{pr.title}</div><div className="caption-5 text-white/55">For {pr.for} / Against {pr.against} · {pr.status}</div></div>
                {pr.status === "open" && <button type="button" onClick={async () => { await extApi.voteProposal(pr.id); load(); }} className="px-2.5 py-1 rounded bg-[#272727] border border-white/10 caption-5 text-[#e8a849]">Hold Vote</button>}
              </div>
            ))}
            <div className="echo-card rounded-xl p-3">
              <h3 className="title-4 text-[#f5f3ee] mb-1">Active Laws</h3>
              {(data.laws ?? []).map((l: any) => <div key={l.id} className="caption-5 text-white/80">• {l.title} (compliance {Math.round(l.compliance * 100)}%)</div>)}
            </div>
          </div>
        ) : tab === "diplomacy" ? (
          <div className="flex flex-col gap-3">
            <div className="flex gap-2">
              {["alliance", "sanctions", "peace_treaty"].map((ty) => (
                <button key={ty} type="button" onClick={async () => { await extApi.signTreaty(ty); setMsg(`Enacted ${ty}.`); load(); }} className="px-3 py-1.5 rounded-lg bg-[#272727] border border-white/10 caption-4 text-[#f5f3ee] capitalize">Sign {ty.replace("_", " ")}</button>
              ))}
            </div>
            {(data.treaties ?? []).map((t: any) => <div key={t.id} className="echo-card rounded-xl p-3 caption-4 text-[#e8a849] capitalize">{t.type.replace("_", " ")} · {t.status}</div>)}
            {(data.agreements ?? []).map((a: any) => <div key={a.id} className="echo-card rounded-xl p-3 caption-5 text-white/85">{a.title} ({a.type}) — {a.status}</div>)}
          </div>
        ) : tab === "ecology" ? (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-3">
            {(data.regions ?? []).map((r: any) => (
              <div key={r.region} className="echo-card rounded-xl p-3 flex flex-col gap-1 caption-4">
                <div className="title-4 text-emerald-300">{r.region}</div>
                <div>Forest: <span className="font-mono">{r.forest_cover}%</span> · Soil: <span className="font-mono">{r.soil_fertility}%</span></div>
                <div>Biomass: <span className="font-mono">{r.biomass}</span> · Water: <span className="font-mono">{r.water_quality}%</span> · Balance: <span className="font-mono">{r.balance}</span></div>
              </div>
            ))}
            <div className="echo-card rounded-xl p-3 flex flex-col gap-1.5">
              <h3 className="title-4 text-[#f5f3ee]">Wildlife Populations</h3>
              {(data.wildlife ?? []).map((w: any, i: number) => <div key={i} className="flex justify-between caption-5 text-white/80"><span>{w.species} ({w.role}) — {w.region}</span><span className="font-mono">{w.population}/{w.capacity}</span></div>)}
            </div>
          </div>
        ) : tab === "infrastructure" ? (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-3">
            <div className="echo-card rounded-xl p-3 flex flex-col gap-2">
              <h3 className="title-4 text-[#f5f3ee]">Roads, Bridges &amp; Warehouses</h3>
              {(data.nodes ?? []).map((n: any) => (
                <div key={n.id} className="p-2 rounded bg-[#272727] flex justify-between items-center caption-5">
                  <div><div className="text-[#f5f3ee]">{n.name}</div><div className="text-white/55">{n.condition}% · {n.status}</div></div>
                  <button type="button" onClick={async () => { await extApi.repairNode(n.id); load(); }} className="px-2 py-1 rounded bg-[#e8a849] text-[#131209]">Repair</button>
                </div>
              ))}
            </div>
            <div className="echo-card rounded-xl p-3 flex flex-col gap-2">
              <h3 className="title-4 text-[#f5f3ee]">Supply Routes &amp; Bottlenecks</h3>
              {(data.routes ?? []).map((r: any) => (
                <div key={r.id} className="p-2 rounded bg-[#272727] caption-5">
                  <div className="text-[#f5f3ee]">{r.name}</div>
                  <div className="font-mono text-white/60">Quality {Math.round(r.quality * 100)}% · Cost {r.travel_cost}x · Bottleneck {Math.round(r.bottleneck * 100)}%</div>
                </div>
              ))}
            </div>
          </div>
        ) : tab === "migration" ? (
          <div className="flex flex-col gap-3">
            <div className="echo-card rounded-xl p-3 flex gap-2">
              <select value={planChar} onChange={(e) => setPlanChar(e.target.value)} className="bg-[#181818] border border-white/10 rounded-lg px-2.5 py-1.5 caption-4 text-[#f5f3ee]">
                {world?.residents.map((r) => <option key={r.id} value={r.id}>{r.name}</option>)}
              </select>
              <button type="button" onClick={async () => { const res = await extApi.migrate(planChar, "Seeking trade opportunities at Sunstone"); setMsg(`Migrated ${res.character} to ${res.to_civ}.`); load(); }} className="px-3 py-1.5 rounded-lg bg-[#e8a849] text-[#131209] button-xsm">Relocate Resident</button>
            </div>
            {(data.migrations ?? []).map((m: any, i: number) => <div key={i} className="echo-card rounded-xl p-3 caption-5 text-white/85">{m.character} — {m.reason} ({m.motivation})</div>)}
          </div>
        ) : tab === "workshop" ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {(data.templates ?? []).map((t: any) => (
              <div key={t.id} className="echo-card rounded-xl p-4 flex flex-col gap-2">
                <div className="title-4 text-[#f5f3ee]">{t.name} <span className="font-mono caption-5 text-white/45">v{t.version}</span></div>
                <p className="caption-5 text-white/70">{t.description}</p>
                <button type="button" onClick={async () => { const g = await extApi.generateWorld(t.id, `World from ${t.name.split(" ")[0]}`); setMsg(`Generated isolated universe '${g.name}'. Switch to it inside Universes!`); }} className="self-start px-3 py-1.5 rounded-lg bg-[#e8a849] text-[#131209] button-xsm">Generate World</button>
              </div>
            ))}
          </div>
        ) : tab === "observatory" ? (
          <div className="flex flex-col gap-2">
            {(data.decisions ?? []).slice(0, 20).map((d: any) => (
              <div key={d.id} className="echo-card rounded-xl p-3 caption-5">
                <div className="flex justify-between"><span className="text-[#e8a849] font-medium">{d.character} → {d.selected_action}</span><span className="font-mono text-white/45">{d.validation_passed ? "VALIDATED" : "REJECTED"} · {d.source}</span></div>
                <p className="text-white/80 mt-0.5">{d.rationale_summary}</p>
                <p className="text-white/45 mt-0.5">Options: {d.available_actions?.join(", ")}</p>
              </div>
            ))}
          </div>
        ) : (
          <div className="flex flex-col gap-3">
            <div className="grid grid-cols-2 md:grid-cols-5 gap-2">
              {Object.entries(data.latest ?? {}).map(([k, v]) => (
                <div key={k} className="echo-card rounded-xl p-3"><div className="caption-5 text-white/50 capitalize">{k.replace("_", " ")}</div><div className="title-3 font-mono text-emerald-300">{String(v)}</div></div>
              ))}
            </div>
            {(data.crises ?? []).map((c: any) => (
              <div key={c.id} className="echo-card rounded-xl p-3 flex justify-between items-center caption-4">
                <div><div className="text-rose-300">{c.title} ({c.status})</div><div className="caption-5 text-white/70">{c.plan}</div></div>
                {c.status === "active" && <button type="button" onClick={async () => { await extApi.respondCrisis(c.id); load(); }} className="px-3 py-1.5 rounded bg-[#e8a849] text-[#131209] button-xsm">Execute Recovery</button>}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
