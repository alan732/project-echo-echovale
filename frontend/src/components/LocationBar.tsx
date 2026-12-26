import { Compass } from "@phosphor-icons/react";
import { useWorldStore } from "../store/useWorldStore";

export function LocationBar() {
  const locations = useWorldStore((s) => s.locations);
  const world = useWorldStore((s) => s.world);
  const selectedId = useWorldStore((s) => s.selectedResidentId);
  const activeLocationId = useWorldStore((s) => s.activeLocationId);
  const focusLocation = useWorldStore((s) => s.focusLocation);
  const focusOverview = useWorldStore((s) => s.focusOverview);
  const selectResident = useWorldStore((s) => s.selectResident);

  return (
    <div className="fixed bottom-3 left-3 z-20 flex flex-col gap-2 max-w-[calc(100vw-380px)]">
      {/* Compact resource ticker */}
      {world && (
        <div className="echo-panel rounded-xl px-3 py-1.5 flex items-center gap-3 overflow-x-auto self-start">
          {world.resources.map((r) => (
            <div key={r.key} className="flex items-center gap-1.5 shrink-0">
              <span className="caption-5 text-white/50">{r.label.split(" ")[1] ?? r.label}</span>
              <span
                className={`caption-4 font-mono ${
                  r.quantity < r.max_capacity * 0.28 ? "text-rose-400" : "text-[#f5f3ee]"
                }`}
              >
                {Math.round(r.quantity)}
              </span>
            </div>
          ))}
        </div>
      )}

      {/* Quick resident selector strip */}
      {world && (
        <div className="echo-panel rounded-xl p-1.5 flex items-center gap-1 overflow-x-auto self-start">
          {world.residents.map((r) => {
            const sel = selectedId === r.id;
            return (
              <button
                key={r.id}
                type="button"
                onClick={() => selectResident(r.id, true)}
                className={`flex items-center gap-1.5 px-2 py-1 rounded-lg caption-4 shrink-0 echo-transition border ${
                  sel
                    ? "bg-[#e8a849] text-[#131209] border-[#e8a849]"
                    : "bg-[#1f1f1f] text-white/80 border-white/5 hover:bg-[#313131]"
                }`}
                title={`${r.name} — ${r.profession}`}
              >
                <span
                  className="w-2 h-2 rounded-full shrink-0"
                  style={{ backgroundColor: sel ? "#131209" : r.appearance.accent_color }}
                />
                <span>{r.name.split(" ")[0]}</span>
              </button>
            );
          })}
        </div>
      )}

      {/* Camera Location Jumps */}
      <div className="echo-panel rounded-xl p-1.5 flex items-center gap-1 overflow-x-auto self-start">
        <button
          type="button"
          onClick={focusOverview}
          className={`flex items-center gap-1 px-2.5 py-1 rounded-lg border caption-4 shrink-0 echo-transition ${
            activeLocationId === "overview"
              ? "bg-[#e8a849] text-[#131209] border-[#e8a849]"
              : "bg-[#1f1f1f] text-white/75 border-white/5 hover:bg-[#313131] hover:text-white"
          }`}
        >
          <Compass size={13} />
          <span>Overview</span>
        </button>
        {locations.map((loc) => {
          const isActive = activeLocationId === loc.id;
          return (
            <button
              key={loc.id}
              type="button"
              onClick={() => focusLocation(loc)}
              className={`px-2.5 py-1 rounded-lg border caption-4 shrink-0 echo-transition ${
                isActive
                  ? "bg-[#e8a849] text-[#131209] border-[#e8a849]"
                  : "bg-[#1f1f1f] border-white/5 text-white/75 hover:bg-[#313131] hover:text-white"
              }`}
            >
              {loc.name
                .replace("Echovale ", "")
                .replace("Tinker & Forge ", "")
                .replace("Bakery & ", "")
                .replace("Brook ", "")}
            </button>
          );
        })}
      </div>
    </div>
  );
}
