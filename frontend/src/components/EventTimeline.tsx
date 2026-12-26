import {
  ChatCircleText,
  Coins,
  Cpu,
  Handshake,
  Lightning,
  Sparkle,
  X,
} from "@phosphor-icons/react";
import { useWorldStore } from "../store/useWorldStore";

const FILTERS = [
  { id: "all", label: "All" },
  { id: "conversation", label: "Chat" },
  { id: "decision", label: "AI" },
  { id: "relationship", label: "Bonds" },
  { id: "resource", label: "Stock" },
  { id: "world_event", label: "Events" },
];

function CategoryIcon({ category }: { category: string }) {
  switch (category) {
    case "conversation":
      return <ChatCircleText size={14} className="text-sky-400" />;
    case "decision":
      return <Cpu size={14} className="text-violet-400" />;
    case "relationship":
      return <Handshake size={14} className="text-emerald-400" />;
    case "resource":
      return <Coins size={14} className="text-[#e8a849]" />;
    case "world_event":
      return <Lightning size={14} className="text-amber-400" />;
    default:
      return <Sparkle size={14} className="text-white/55" />;
  }
}

export function EventTimeline() {
  const timeline = useWorldStore((s) => s.timeline);
  const filter = useWorldStore((s) => s.timelineFilter);
  const setFilter = useWorldStore((s) => s.setTimelineFilter);
  const selectResident = useWorldStore((s) => s.selectResident);
  const setSidePanel = useWorldStore((s) => s.setSidePanel);

  const visible =
    filter === "all" ? timeline : timeline.filter((e) => e.category === filter);

  return (
    <aside className="fixed top-20 right-3 bottom-3 w-[348px] max-w-[92vw] z-20 echo-panel rounded-2xl flex flex-col overflow-hidden shadow-2xl">
      <div className="p-4 border-b border-white/10 flex items-center justify-between">
        <div>
          <h2 className="title-3 text-[#f5f3ee]">Live Event Timeline</h2>
          <p className="caption-5 text-white/50">{visible.length} recorded moments</p>
        </div>
        <button
          type="button"
          aria-label="Close timeline"
          onClick={() => setSidePanel("none")}
          className="p-1.5 rounded-lg bg-[#1f1f1f] text-white/60 border border-white/10 hover:bg-[#313131] hover:text-white echo-transition"
        >
          <X size={14} />
        </button>
      </div>

      {/* Filters */}
      <div className="px-3 py-2 border-b border-white/10 flex items-center gap-1 overflow-x-auto">
        {FILTERS.map((f) => (
          <button
            key={f.id}
            type="button"
            onClick={() => setFilter(f.id)}
            className={`px-2 py-1 rounded-md caption-4 shrink-0 echo-transition ${
              filter === f.id
                ? "bg-[#e8a849] text-[#131209]"
                : "bg-[#1f1f1f] text-white/65 hover:text-white hover:bg-[#313131]"
            }`}
          >
            {f.label}
          </button>
        ))}
      </div>

      <div className="flex-1 overflow-y-auto p-3 flex flex-col gap-2">
        {visible.length === 0 ? (
          <p className="caption-5 text-white/45 text-center py-8">
            No events matching this filter yet.
          </p>
        ) : (
          visible.map((ev) => (
            <div
              key={`${ev.id}-${ev.sim_time}`}
              className="echo-card rounded-xl p-3 flex flex-col gap-1.5"
            >
              <div className="flex items-center justify-between gap-2">
                <div className="flex items-center gap-1.5 min-w-0">
                  <CategoryIcon category={ev.category} />
                  <span className="caption-3 text-[#f5f3ee] truncate">{ev.title}</span>
                </div>
                <span className="caption-5 font-mono text-white/45 shrink-0">
                  {ev.time_label.split(" · ")[1] ?? ev.time_label}
                </span>
              </div>
              <p className="caption-5 text-white/75 leading-relaxed">{ev.details}</p>
              <div className="flex items-center justify-between gap-2 pt-0.5">
                <div className="flex flex-wrap gap-1">
                  {ev.resident_ids.map((rid) => (
                    <button
                      key={rid}
                      type="button"
                      onClick={() => selectResident(rid, true)}
                      className="caption-5 px-1.5 py-0.5 rounded bg-[#272727] border border-white/10 text-white/80 hover:text-[#e8a849] capitalize"
                    >
                      {rid}
                    </button>
                  ))}
                </div>
                <span className="caption-5 text-white/35 uppercase font-mono">
                  {ev.source}
                </span>
              </div>
            </div>
          ))
        )}
      </div>
    </aside>
  );
}
