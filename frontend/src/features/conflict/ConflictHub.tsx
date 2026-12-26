import { useEffect, useState } from "react";
import { X } from "@phosphor-icons/react";
import { extApi } from "../../services/expansionApi";
import { useEchoStore } from "../../stores/useEchoStore";

type CTab = "overview" | "emotions" | "conflicts" | "factions" | "war" | "justice" | "story";

export function ConflictHub() {
  const setActiveSection = useEchoStore((s) => s.setActiveSection);
  const world = useEchoStore((s) => s.world);
  const [tab, setTab] = useState<CTab>("overview");
  const [ov, setOv] = useState<any | null>(null);
  const [just, setJust] = useState<any | null>(null);
  const [story, setStory] = useState<any | null>(null);
  const [msg, setMsg] = useState("");
  const [fighterA, setFighterA] = useState("");
  const [fighterB, setFighterB] = useState("");

  const load = async () => {
    const [o, j, s] = await Promise.all([extApi.conflictOverview(), extApi.justice(), extApi.storyDirector()]);
    setOv(o); setJust(j); setStory(s);
    if (!fighterA && world?.residents && world.residents.length >= 2) {
      setFighterA(world.residents[0].id);
      setFighterB(world.residents[1].id);
    }
  };

  useEffect(() => { load(); }, []);

  return (
    <div className="fixed inset-y-4 left-[76px] right-4 z-30 echo-panel rounded-2xl flex flex-col overflow-hidden shadow-2xl">
      <div className="p-4 border-b border-white/10 flex items-center justify-between gap-2">
        <div>
          <h2 className="title-2 text-[#f5f3ee]">Conflict, War &amp; Human Drama (Features 36–45)</h2>
          <p className="caption-5 text-white/55">20 cause-driven emotions, personal conflicts, factions, abstracted warfare, justice, reputation &amp; Story Director</p>
        </div>
        <button type="button" aria-label="Close panel" onClick={() => setActiveSection("world")} className="p-2 rounded-lg bg-[#1f1f1f] border border-white/10 text-white/65 hover:text-white"><X size={16} /></button>
      </div>

      <div className="px-3 py-2 border-b border-white/10 flex gap-1 overflow-x-auto">
        {(["overview", "emotions", "conflicts", "factions", "war", "justice", "story"] as CTab[]).map((t) => (
          <button key={t} type="button" onClick={() => setTab(t)} className={`px-2.5 py-1 rounded-lg caption-4 capitalize shrink-0 border echo-transition ${tab === t ? "bg-[#e8a849] text-[#131209] border-[#e8a849]" : "bg-[#1f1f1f] text-white/75 border-white/10"}`}>{t}</button>
        ))}
      </div>

      <div className="flex-1 overflow-y-auto p-4 flex flex-col gap-3">
        {msg && <div className="p-2 rounded-lg bg-[#272727] border border-amber-400/30 caption-4 text-[#e8a849]">{msg}</div>}
        {!ov ? <p className="caption-4 text-white/50">Loading...</p> : tab === "overview" ? (
          <div className="flex flex-col gap-3">
            <div className="echo-card rounded-xl p-4 flex flex-col gap-2">
              <h3 className="title-3 text-[#f5f3ee]">Conflict Balancing Preset (Active: {ov.preset.preset})</h3>
              <div className="flex gap-2">
                {(["PEACEFUL", "BALANCED", "CHAOTIC"] as const).map((pr) => (
                  <button key={pr} type="button" onClick={async () => { await extApi.setPreset(pr); setMsg(`Set world conflict preset to ${pr}.`); load(); }} className={`px-3 py-1.5 rounded-lg button-xsm border ${ov.preset.preset === pr ? "bg-[#e8a849] text-[#131209] border-[#e8a849]" : "bg-[#272727] text-white/80 border-white/10"}`}>{pr}</button>
                ))}
              </div>
              <p className="caption-5 text-white/60">Frequency {ov.preset.personal_freq} · Lethality {ov.preset.lethality} · War Likelihood {ov.preset.war_likelihood} · Peace Prob {ov.preset.peace_prob}</p>
            </div>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
              <div className="echo-card rounded-xl p-3"><div className="caption-5 text-white/50">Conflicts</div><div className="title-3 font-mono text-[#e8a849]">{ov.conflicts.length}</div></div>
              <div className="echo-card rounded-xl p-3"><div className="caption-5 text-white/50">Factions</div><div className="title-3 font-mono text-sky-300">{ov.factions.length}</div></div>
              <div className="echo-card rounded-xl p-3"><div className="caption-5 text-white/50">Active Wars</div><div className="title-3 font-mono text-rose-400">{ov.wars.filter((w: any) => w.status === "active").length}</div></div>
              <div className="echo-card rounded-xl p-3"><div className="caption-5 text-white/50">Memorials</div><div className="title-3 font-mono text-emerald-300">{ov.memorials.length}</div></div>
            </div>
          </div>
        ) : tab === "emotions" ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {ov.emotions.map((c: any) => (
              <div key={c.id} className="echo-card rounded-xl p-3">
                <div className="title-4 text-[#e8a849] mb-2">{c.name}</div>
                <div className="grid grid-cols-2 gap-x-3 gap-y-1 caption-5">
                  {Object.entries(c.emotions).map(([ek, ev]) => (
                    <div key={ek} className="flex justify-between"><span className="text-white/60 capitalize">{ek}</span><span className="font-mono text-white/90">{Math.round(Number(ev))}</span></div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        ) : tab === "conflicts" ? (
          <div className="flex flex-col gap-3">
            <div className="echo-card rounded-xl p-3 flex flex-wrap gap-2">
              <select value={fighterA} onChange={(e) => setFighterA(e.target.value)} className="bg-[#181818] border border-white/10 rounded px-2 py-1.5 caption-4 text-[#f5f3ee]">
                {world?.residents.map((r) => <option key={r.id} value={r.id}>{r.name}</option>)}
              </select>
              <select value={fighterB} onChange={(e) => setFighterB(e.target.value)} className="bg-[#181818] border border-white/10 rounded px-2 py-1.5 caption-4 text-[#f5f3ee]">
                {world?.residents.map((r) => <option key={r.id} value={r.id}>{r.name}</option>)}
              </select>
              <button type="button" onClick={async () => { if (!fighterA || !fighterB || fighterA === fighterB) return; const res = await extApi.escalateConflict(fighterA, fighterB, "Disputed trade agreement"); setMsg(`Conflict stage: ${res.stage}`); load(); }} className="px-3 py-1.5 rounded bg-rose-500/20 border border-rose-400/30 text-rose-300 button-xsm">Escalate Dispute</button>
            </div>
            {ov.conflicts.map((c: any) => (
              <div key={c.id} className="echo-card rounded-xl p-3 caption-5"><strong className="text-[#e8a849]">{c.initiator} vs {c.target}</strong> ({c.stage}) — {c.cause}</div>
            ))}
            {ov.injuries.map((i: any, idx: number) => (
              <div key={idx} className="echo-card rounded-xl p-3 caption-5 text-rose-300">Injury: {i.character} ({i.type}, {i.hours_left}h left)</div>
            ))}
          </div>
        ) : tab === "factions" ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {ov.factions.map((f: any) => (
              <div key={f.id} className="echo-card rounded-xl p-4 flex flex-col gap-1">
                <div className="flex justify-between"><span className="title-4 text-[#e8a849]">{f.name}</span><span className="font-mono caption-5 text-white/60">Inf {f.influence}% · {f.members} members</span></div>
                <div className="caption-5 text-white/75">Leader: {f.leader} · Ideology: {f.ideology}</div>
                <p className="caption-5 text-white/60">{f.grievance}</p>
              </div>
            ))}
          </div>
        ) : tab === "war" ? (
          <div className="flex flex-col gap-3">
            <button type="button" onClick={async () => { const r = await extApi.declareWar("Highland tariff breakdown"); setMsg(`War started: ${r.first_battle}`); load(); }} className="self-start px-3 py-1.5 rounded bg-rose-500/20 border border-rose-400/30 text-rose-300 button-xsm">Simulate Border War Escalation</button>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {ov.military.map((m: any, i: number) => (
                <div key={i} className="echo-card rounded-xl p-3 caption-5">
                  <div className="title-4 text-[#f5f3ee]">{m.name}</div>
                  <div className="text-white/65">Readiness {m.readiness} · Morale {m.morale} · Supply {m.supply}</div>
                </div>
              ))}
            </div>
            {ov.wars.map((w: any) => (
              <div key={w.id} className="echo-card rounded-xl p-3 flex justify-between items-center caption-4">
                <div><span className="text-rose-300">{w.aggressor} vs {w.defender}</span> ({w.status}) — Exhaust {w.agg_exhaust}/{w.def_exhaust}</div>
                {w.status === "active" && <button type="button" onClick={async () => { await extApi.peaceWar(w.id); setMsg("Peace signed & memorial erected."); load(); }} className="px-2.5 py-1 rounded bg-emerald-500/20 text-emerald-300 border border-emerald-400/30 caption-5">Sign Peace</button>}
              </div>
            ))}
            {ov.memorials.map((m: any, i: number) => <div key={i} className="echo-card rounded-xl p-3 caption-5 text-emerald-300">Memorial: {m.title} — {m.description}</div>)}
          </div>
        ) : tab === "justice" ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            <div className="echo-card rounded-xl p-3 flex flex-col gap-1.5">
              <h3 className="title-4 text-[#f5f3ee]">Public Reputation (Echovale)</h3>
              {just?.reputations.map((r: any, i: number) => <div key={i} className="flex justify-between caption-5 text-white/80"><span>{r.character}</span><span className="font-mono">Trust {r.trustworthiness} · Pop {r.popularity}</span></div>)}
            </div>
            <div className="echo-card rounded-xl p-3 flex flex-col gap-1.5">
              <h3 className="title-4 text-[#f5f3ee]">Cases &amp; Reconciliation</h3>
              {just?.cases.map((c: any) => <div key={c.id} className="caption-5 text-rose-300">{c.accused}: {c.verdict} {c.penalty}</div>)}
              {just?.reconciliations.map((rc: any, i: number) => <div key={i} className="caption-5 text-white/75">{rc.actor} → {rc.target} ({rc.kind}: {rc.outcome})</div>)}
            </div>
          </div>
        ) : (
          <div className="flex flex-col gap-2">
            {story?.events.length ? story.events.map((s: any) => (
              <div key={s.id} className="echo-card rounded-xl p-3 caption-5">
                <div className="flex justify-between"><span className="title-4 text-[#e8a849]">{s.title}</span><span className="font-mono text-white/45">{s.pattern}</span></div>
                <p className="text-white/80 mt-0.5">{s.rationale}</p>
              </div>
            )) : <p className="caption-4 text-white/50">Story Director currently detects calm conditions.</p>}
          </div>
        )}
      </div>
    </div>
  );
}
