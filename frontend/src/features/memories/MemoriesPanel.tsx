import { useEffect, useState } from "react";
import { X } from "@phosphor-icons/react";
import { echoApi } from "../../services/api";
import { useEchoStore } from "../../stores/useEchoStore";

export function MemoriesPanel() {
  const setActiveSection = useEchoStore((s) => s.setActiveSection);
  const world = useEchoStore((s) => s.world);
  const [charFilter, setCharFilter] = useState("");
  const [memories, setMemories] = useState<any[]>([]);

  useEffect(() => {
    echoApi.getMemories(charFilter || undefined).then((r) => setMemories(r.memories)).catch(console.error);
  }, [charFilter]);

  return (
    <div className="fixed inset-y-4 left-[76px] right-4 z-30 echo-panel rounded-2xl flex flex-col overflow-hidden shadow-2xl">
      <div className="p-4 border-b border-white/10 flex items-center justify-between">
        <div>
          <h2 className="title-2 text-[#f5f3ee]">Memory Explorer</h2>
          <p className="caption-5 text-white/55">Structured episodic memories with strength decay, confidence &amp; recall reinforcement</p>
        </div>
        <div className="flex items-center gap-2">
          <select value={charFilter} onChange={(e) => setCharFilter(e.target.value)} className="bg-[#1f1f1f] border border-white/10 rounded-lg px-2.5 py-1.5 caption-4 text-[#f5f3ee]">
            <option value="">All residents</option>
            {world?.residents.map((r) => <option key={r.id} value={r.id}>{r.name}</option>)}
          </select>
          <button type="button" aria-label="Close panel" onClick={() => setActiveSection("world")} className="p-2 rounded-lg bg-[#1f1f1f] border border-white/10 text-white/65 hover:text-white"><X size={16} /></button>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-4 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3 content-start">
        {memories.map((m) => (
          <div key={m.id} className="echo-card rounded-xl p-3 flex flex-col gap-2">
            <div className="flex justify-between items-start gap-2">
              <span className="title-5 text-[#e8a849]">{m.character_name}</span>
              <span className="caption-5 font-mono text-white/45 capitalize">{m.event_type.replace("_", " ")}</span>
            </div>
            <p className="caption-4 text-white/85">{m.summary}</p>
            <div className="flex flex-col gap-1 pt-1">
              <div className="flex justify-between caption-5 text-white/55">
                <span>Memory Strength</span>
                <span className="font-mono">{Math.round(m.memory_strength * 100)}%</span>
              </div>
              <div className="h-1.5 rounded-full bg-[#313131] overflow-hidden">
                <div className="h-full rounded-full bg-emerald-400" style={{ width: `${Math.round(m.memory_strength * 100)}%` }} />
              </div>
            </div>
            <div className="flex justify-between caption-5 font-mono text-white/45">
              <span>Imp {m.importance}</span>
              <span>Conf {Math.round(m.confidence * 100)}%</span>
              <span>Recalls {m.recall_count}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
