import {
  CloudRain, CloudSun, Compass, FastForward, Pause, Play, Sun, Moon, Tag, Cloud, Fire,
} from "@phosphor-icons/react";
import { echoApi } from "../../services/api";
import { useEchoStore } from "../../stores/useEchoStore";

function WeatherGlyph({ weather, minute }: { weather: string; minute: number }) {
  const isNight = minute < 360 || minute > 1170;
  if (weather === "rain" || weather === "storm") return <CloudRain size={15} className="text-sky-400" />;
  if (weather === "drought") return <Fire size={15} className="text-amber-500" />;
  if (weather === "overcast") return <Cloud size={15} className="text-zinc-400" />;
  if (isNight) return <Moon size={15} className="text-indigo-300" />;
  if (weather === "golden") return <CloudSun size={15} className="text-[#e8a849]" />;
  return <Sun size={15} className="text-amber-300" />;
}

export function WorldHUD() {
  const world = useEchoStore((s) => s.world);
  const connected = useEchoStore((s) => s.connected);
  const locations = useEchoStore((s) => s.locations);
  const activeLocationKey = useEchoStore((s) => s.activeLocationKey);
  const showLabels = useEchoStore((s) => s.showLabels);
  const selectedId = useEchoStore((s) => s.selectedResidentId);
  const setWorld = useEchoStore((s) => s.setWorld);
  const setShowLabels = useEchoStore((s) => s.setShowLabels);
  const focusLocation = useEchoStore((s) => s.focusLocation);
  const focusOverview = useEchoStore((s) => s.focusOverview);
  const selectResident = useEchoStore((s) => s.selectResident);
  const setActiveSection = useEchoStore((s) => s.setActiveSection);

  const running = world?.status === "running";

  const toggleRun = async () => {
    try {
      setWorld(running ? await echoApi.pause() : await echoApi.resume());
    } catch (e) { console.error(e); }
  };

  return (
    <>
      {/* Top Floating Simulation Control Bar */}
      <header className="fixed top-3 left-1/2 -translate-x-1/2 z-30 w-fit max-w-[calc(100vw-96px)]">
        <div className="echo-panel rounded-2xl px-3 py-1.5 flex items-center gap-2 shadow-2xl whitespace-nowrap">
          <div className="flex items-center gap-2 pr-2 border-r border-white/10">
            <span className={`w-2 h-2 rounded-full ${connected ? "bg-emerald-400" : "bg-rose-400"}`} />
            <span className="title-4 text-[#f5f3ee]">PROJECT ECHO</span>
            <span className="caption-5 text-[#e8a849] font-mono">{world?.timeline_name ?? "Echovale"}</span>
          </div>

          <div className="flex items-center gap-1.5 px-2 py-1 rounded-lg bg-[#1f1f1f] border border-white/10">
            <WeatherGlyph weather={world?.weather ?? "golden"} minute={world?.minute_of_day ?? 510} />
            <span className="caption-3 font-mono text-[#f5f3ee]">{world ? world.time_label.replace(" · ", " ") : "Day 1 08:00"}</span>
            <span className="caption-5 text-white/50 capitalize">{world?.season ?? "spring"} · {world?.temperature_c ?? 18}°C</span>
          </div>

          <div className="flex items-center gap-0.5 bg-[#1f1f1f] border border-white/10 rounded-lg p-0.5">
            <button
              type="button"
              onClick={toggleRun}
              aria-label={running ? "Pause simulation" : "Resume simulation"}
              className="px-2 py-1 rounded-md button-xsm hover:bg-[#313131] flex items-center gap-1 echo-transition"
            >
              {running ? <Pause size={13} weight="fill" /> : <Play size={13} weight="fill" className="text-emerald-400" />}
              <span className="hidden lg:inline">{running ? "Pause" : "Resume"}</span>
            </button>
            {([1, 5, 20] as const).map((spd) => (
              <button
                key={spd}
                type="button"
                onClick={() => echoApi.setSpeed(spd).then(setWorld).catch(console.error)}
                className={`px-1.5 py-1 rounded-md caption-3 font-mono echo-transition ${
                  world?.speed === spd ? "bg-[#e8a849] text-[#131209]" : "text-white/65 hover:bg-[#313131] hover:text-white"
                }`}
              >
                {spd}x
              </button>
            ))}
            <button
              type="button"
              title="Advance 30 simulation minutes"
              aria-label="Step forward 30 minutes"
              onClick={() => echoApi.step(30).then(setWorld).catch(console.error)}
              className="p-1 rounded-md text-white/65 hover:text-[#e8a849] hover:bg-[#313131] echo-transition"
            >
              <FastForward size={13} />
            </button>
          </div>

          <button
            type="button"
            aria-label="Toggle 3D name tags"
            onClick={() => setShowLabels(!showLabels)}
            className={`p-1.5 rounded-lg border echo-transition ${
              showLabels ? "bg-[#272727] text-[#e8a849] border-[#e8a849]/40" : "bg-[#1f1f1f] text-white/55 border-white/10"
            }`}
          >
            <Tag size={14} />
          </button>
        </div>
      </header>

      {/* Bottom Dock: Resources, Quick Residents, Camera Locations */}
      <div className="fixed bottom-3 left-[76px] z-20 flex flex-col gap-1.5 max-w-[calc(100vw-96px)]">
        {world && (
          <div className="echo-panel rounded-xl px-3 py-1.5 flex items-center gap-3 overflow-x-auto self-start">
            {world.resources.map((r) => (
              <div key={r.key} className="flex items-center gap-1.5 shrink-0">
                <span className="caption-5 text-white/50 capitalize">{r.key.replace("_", " ")}</span>
                <span className={`caption-4 font-mono ${r.quantity < r.max_capacity * 0.25 ? "text-rose-400" : "text-[#f5f3ee]"}`}>
                  {Math.round(r.quantity)}
                </span>
              </div>
            ))}
            <span className="caption-5 text-white/40 pl-2 border-l border-white/10 font-mono">
              Crop x{world.crop_modifier.toFixed(2)}
            </span>
          </div>
        )}

        {world && (
          <div className="echo-panel rounded-xl p-1 flex items-center gap-1 overflow-x-auto self-start">
            {world.residents.filter((r) => r.is_alive).map((r) => (
              <button
                key={r.id}
                type="button"
                onClick={() => {
                  selectResident(r.id, true);
                  setActiveSection("residents");
                }}
                className={`flex items-center gap-1.5 px-2 py-1 rounded-lg caption-4 shrink-0 border echo-transition ${
                  selectedId === r.id ? "bg-[#e8a849] text-[#131209] border-[#e8a849]" : "bg-[#1f1f1f] text-white/80 border-white/5 hover:bg-[#313131]"
                }`}
              >
                <span className="w-1.5 h-1.5 rounded-full" style={{ backgroundColor: selectedId === r.id ? "#131209" : r.appearance.accent_color }} />
                <span>{r.name.split(" ")[0]}</span>
              </button>
            ))}
          </div>
        )}

        <div className="echo-panel rounded-xl p-1 flex items-center gap-1 overflow-x-auto self-start">
          <button
            type="button"
            onClick={focusOverview}
            className={`flex items-center gap-1 px-2.5 py-1 rounded-lg caption-4 border shrink-0 echo-transition ${
              activeLocationKey === "overview" ? "bg-[#e8a849] text-[#131209] border-[#e8a849]" : "bg-[#1f1f1f] text-white/75 border-white/5 hover:bg-[#313131]"
            }`}
          >
            <Compass size={13} />
            <span>Overview</span>
          </button>
          {locations.map((loc) => (
            <button
              key={loc.key}
              type="button"
              onClick={() => focusLocation(loc)}
              className={`px-2.5 py-1 rounded-lg caption-4 border shrink-0 echo-transition ${
                activeLocationKey === loc.key ? "bg-[#e8a849] text-[#131209] border-[#e8a849]" : "bg-[#1f1f1f] text-white/75 border-white/5 hover:bg-[#313131]"
              }`}
            >
              {loc.name.replace("Brook ", "")}
            </button>
          ))}
        </div>
      </div>
    </>
  );
}
