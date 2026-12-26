import {
  ArrowCounterClockwise,
  CloudRain,
  CloudSun,
  Cpu,
  Graph,
  Lightning,
  ListBullets,
  Pause,
  Play,
  Sun,
  Moon,
  Tag,
  UserCircle,
  Cloud,
} from "@phosphor-icons/react";
import { api } from "../api/client";
import { useWorldStore } from "../store/useWorldStore";

function WeatherIcon({ weather, minute }: { weather: string; minute: number }) {
  const isNight = minute < 360 || minute > 1170;
  if (weather === "rain") return <CloudRain size={15} weight="duotone" className="text-sky-400" />;
  if (weather === "overcast") return <Cloud size={15} weight="duotone" className="text-zinc-400" />;
  if (isNight) return <Moon size={15} weight="duotone" className="text-indigo-300" />;
  if (weather === "golden") return <CloudSun size={15} weight="duotone" className="text-[#e8a849]" />;
  return <Sun size={15} weight="duotone" className="text-amber-300" />;
}

export function TopBar() {
  const world = useWorldStore((s) => s.world);
  const connected = useWorldStore((s) => s.connected);
  const sidePanel = useWorldStore((s) => s.sidePanel);
  const activeModal = useWorldStore((s) => s.activeModal);
  const showLabels = useWorldStore((s) => s.showLabels);
  const setWorld = useWorldStore((s) => s.setWorld);
  const setSidePanel = useWorldStore((s) => s.setSidePanel);
  const setActiveModal = useWorldStore((s) => s.setActiveModal);
  const setShowLabels = useWorldStore((s) => s.setShowLabels);

  const isRunning = world?.status === "running";
  const speed = world?.speed ?? 1;

  const toggleRun = async () => {
    try {
      const next = isRunning ? await api.pauseSim() : await api.resumeSim();
      setWorld(next);
    } catch (e) {
      console.error(e);
    }
  };

  const changeSpeed = async (s: 1 | 5 | 20) => {
    try {
      const next = await api.setSpeed(s);
      setWorld(next);
    } catch (e) {
      console.error(e);
    }
  };

  const handleReset = async () => {
    try {
      const next = await api.resetSim();
      setWorld(next);
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <header className="fixed top-3 left-1/2 -translate-x-1/2 z-30 w-fit max-w-[98vw]">
      <div className="echo-panel rounded-2xl px-2.5 py-1.5 flex items-center gap-2 shadow-2xl whitespace-nowrap">
        {/* Identity */}
        <div className="flex items-center gap-2 pr-2 border-r border-white/10 shrink-0">
          <div className="w-6 h-6 rounded-lg bg-[#e8a849]/20 border border-[#e8a849]/40 flex items-center justify-center">
            <div className="w-2 h-2 rounded-full bg-[#e8a849]" />
          </div>
          <span className="title-4 text-[#f5f3ee] tracking-wide">ECHOVALE</span>
          <span
            title={connected ? "Live backend link active" : "Reconnecting"}
            className={`w-1.5 h-1.5 rounded-full ${connected ? "bg-emerald-400" : "bg-rose-400"}`}
          />
        </div>

        {/* Clock & Weather */}
        <div className="flex items-center gap-1.5 px-2 py-1 rounded-lg bg-[#1f1f1f] border border-white/10 shrink-0">
          <WeatherIcon weather={world?.weather ?? "golden"} minute={world?.minute_of_day ?? 510} />
          <span className="caption-3 font-mono text-[#f5f3ee]">
            {world ? world.time_label.replace(" · ", " ") : "Day 1 08:00"}
          </span>
        </div>

        {/* Simulation Playback */}
        <div className="flex items-center gap-1 bg-[#1f1f1f] border border-white/10 rounded-lg p-0.5 shrink-0">
          <button
            type="button"
            onClick={toggleRun}
            aria-label={isRunning ? "Pause simulation" : "Resume simulation"}
            className="flex items-center gap-1 px-2 py-1 rounded-md button-xsm echo-transition hover:bg-[#313131] text-[#f5f3ee]"
            title={isRunning ? "Pause simulation" : "Resume simulation"}
          >
            {isRunning ? <Pause size={13} weight="fill" /> : <Play size={13} weight="fill" className="text-emerald-400" />}
            <span className="hidden lg:inline">{isRunning ? "Pause" : "Resume"}</span>
          </button>

          {([1, 5, 20] as const).map((spd) => (
            <button
              key={spd}
              type="button"
              onClick={() => changeSpeed(spd)}
              className={`px-1.5 py-1 rounded-md caption-3 font-mono echo-transition ${
                speed === spd
                  ? "bg-[#e8a849] text-[#131209]"
                  : "text-white/65 hover:text-white hover:bg-[#313131]"
              }`}
            >
              {spd}x
            </button>
          ))}

          <button
            type="button"
            onClick={handleReset}
            aria-label="Reset Echovale to Day 1"
            className="p-1 rounded-md text-white/60 hover:text-rose-300 hover:bg-[#313131] echo-transition"
            title="Reset Echovale to Day 1"
          >
            <ArrowCounterClockwise size={14} />
          </button>
        </div>

        {/* Observer Modals */}
        <div className="flex items-center gap-1 shrink-0">
          <button
            type="button"
            onClick={() => setActiveModal(activeModal === "relationships" ? "none" : "relationships")}
            className={`flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg button-xsm echo-transition border ${
              activeModal === "relationships"
                ? "bg-[#e8a849] text-[#131209] border-[#e8a849]"
                : "bg-[#1f1f1f] text-white/85 border-white/10 hover:bg-[#313131]"
            }`}
          >
            <Graph size={14} />
            <span>Relations</span>
          </button>

          <button
            type="button"
            onClick={() => setActiveModal(activeModal === "events" ? "none" : "events")}
            className={`flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg button-xsm echo-transition border ${
              activeModal === "events"
                ? "bg-[#e8a849] text-[#131209] border-[#e8a849]"
                : "bg-[#1f1f1f] text-white/85 border-white/10 hover:bg-[#313131]"
            }`}
          >
            <Lightning size={14} />
            <span>Inject Event</span>
          </button>

          <button
            type="button"
            onClick={() => setActiveModal(activeModal === "ai" ? "none" : "ai")}
            className={`flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg button-xsm echo-transition border ${
              activeModal === "ai"
                ? "bg-[#e8a849] text-[#131209] border-[#e8a849]"
                : "bg-[#1f1f1f] text-white/85 border-white/10 hover:bg-[#313131]"
            }`}
          >
            <Cpu size={14} />
            <span>AI Lab</span>
            {(world?.ai_active_requests ?? 0) > 0 && (
              <span className="w-1.5 h-1.5 rounded-full bg-violet-400 animate-pulse" />
            )}
          </button>
        </div>

        {/* Labels & Side Panel Toggle */}
        <div className="flex items-center gap-0.5 bg-[#1f1f1f] border border-white/10 rounded-lg p-0.5 shrink-0">
          <button
            type="button"
            aria-label="Toggle 3D name tags"
            onClick={() => setShowLabels(!showLabels)}
            className={`p-1.5 rounded-md echo-transition ${
              showLabels ? "bg-[#313131] text-[#e8a849]" : "text-white/50 hover:text-white"
            }`}
            title="Toggle 3D name tags"
          >
            <Tag size={14} />
          </button>
          <button
            type="button"
            aria-label="Character inspector"
            onClick={() => setSidePanel(sidePanel === "inspector" ? "none" : "inspector")}
            className={`p-1.5 rounded-md echo-transition ${
              sidePanel === "inspector" ? "bg-[#313131] text-[#f5f3ee]" : "text-white/55 hover:text-white"
            }`}
            title="Character inspector"
          >
            <UserCircle size={14} />
          </button>
          <button
            type="button"
            aria-label="Live event timeline"
            onClick={() => setSidePanel(sidePanel === "timeline" ? "none" : "timeline")}
            className={`p-1.5 rounded-md echo-transition ${
              sidePanel === "timeline" ? "bg-[#313131] text-[#f5f3ee]" : "text-white/55 hover:text-white"
            }`}
            title="Live event timeline"
          >
            <ListBullets size={14} />
          </button>
        </div>
      </div>

      {/* Active World Event Banners */}
      {world && world.active_world_events.length > 0 && (
        <div className="mt-2 flex flex-wrap justify-center gap-2 pointer-events-none">
          {world.active_world_events.map((ev) => (
            <div
              key={ev.id}
              className="echo-panel px-3 py-1 rounded-full flex items-center gap-2 caption-4 text-[#e8a849]"
            >
              <Lightning size={12} weight="fill" />
              <span>{ev.title}</span>
            </div>
          ))}
        </div>
      )}
    </header>
  );
}
