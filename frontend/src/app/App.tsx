import { useEffect } from "react";
import {
  Brain, ClockCounterClockwise, Coins, Flask, Gear, Globe, Graph,
  Lightbulb, Lightning, Microscope, Planet, Users, Buildings, Compass, Fire,
} from "@phosphor-icons/react";
import { ErrorBoundary } from "../components/ErrorBoundary";
import { echoApi, openEchoSocket } from "../services/api";
import { useEchoStore } from "../stores/useEchoStore";
import { EchovaleCanvas } from "../three/EchovaleCanvas";
import { WorldHUD } from "../features/world/WorldHUD";
import { ResidentsPanel } from "../features/characters/ResidentsPanel";
import { SocialPanel } from "../features/relationships/SocialPanel";
import { MemoriesPanel } from "../features/memories/MemoriesPanel";
import { EconomyPanel } from "../features/economy/EconomyPanel";
import { CivilizationPanel } from "../features/civilizations/CivilizationPanel";
import { HistoryPanel, UniversesPanel } from "../features/timelines/HistoryAndMultiverse";
import { ExperimentsPanel, GodModePanel, ResearchLabPanel, SettingsPanel } from "../features/experiments/ExperimentsAndLab";
import { ExpansionHub } from "../features/expansion/ExpansionHub";
import { ConflictHub } from "../features/conflict/ConflictHub";
import type { NavSection } from "../types/echo";

const NAV_ITEMS: { id: NavSection; label: string; icon: typeof Globe }[] = [
  { id: "world", label: "World", icon: Globe },
  { id: "residents", label: "Residents", icon: Users },
  { id: "social", label: "Social", icon: Graph },
  { id: "memories", label: "Memories", icon: Brain },
  { id: "economy", label: "Economy", icon: Coins },
  { id: "civilization", label: "Civilization", icon: Buildings },
  { id: "discoveries", label: "Discoveries", icon: Lightbulb },
  { id: "history", label: "History", icon: ClockCounterClockwise },
  { id: "godmode", label: "God Mode", icon: Lightning },
  { id: "experiments", label: "Experiments", icon: Flask },
  { id: "universes", label: "Universes", icon: Planet },
  { id: "research", label: "Research Lab", icon: Microscope },
  { id: "expansion", label: "Systems 26-35", icon: Compass },
  { id: "conflict", label: "Conflict 36-45", icon: Fire },
  { id: "settings", label: "Settings", icon: Gear },
];

export function App() {
  const activeSection = useEchoStore((s) => s.activeSection);
  const setActiveSection = useEchoStore((s) => s.setActiveSection);
  const setWorld = useEchoStore((s) => s.setWorld);
  const setLocations = useEchoStore((s) => s.setLocations);
  const setConnected = useEchoStore((s) => s.setConnected);

  useEffect(() => {
    echoApi.getLocations().then((r) => setLocations(r.locations)).catch(console.error);
    echoApi.getWorld().then(setWorld).catch(console.error);
    const close = openEchoSocket(setWorld, setConnected);
    return close;
  }, [setWorld, setLocations, setConnected]);

  return (
    <ErrorBoundary>
      <main className="relative w-screen h-screen overflow-hidden bg-[#000000]">
        {/* Always-live 3D Echovale Canvas */}
        <EchovaleCanvas />

        {/* Slim 13-section Observation Rail */}
        <nav
          aria-label="Project Echo Navigation"
          className="fixed top-3 bottom-3 left-3 w-12 z-40 echo-panel rounded-2xl py-2 flex flex-col items-center gap-1 overflow-y-auto shadow-2xl"
        >
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const active = activeSection === item.id;
            return (
              <button
                key={item.id}
                type="button"
                title={item.label}
                aria-label={item.label}
                onClick={() => setActiveSection(item.id)}
                className={`w-9 h-9 rounded-xl flex items-center justify-center shrink-0 echo-transition ${
                  active
                    ? "bg-[#e8a849] text-[#131209]"
                    : "text-white/60 hover:text-white hover:bg-[#313131]"
                }`}
              >
                <Icon size={18} weight={active ? "fill" : "regular"} />
              </button>
            );
          })}
        </nav>

        {/* World HUD always accessible over 3D */}
        {activeSection === "world" && <WorldHUD />}

        {/* Focused Observation Panels */}
        {activeSection === "residents" && <ResidentsPanel />}
        {activeSection === "social" && <SocialPanel />}
        {activeSection === "memories" && <MemoriesPanel />}
        {activeSection === "economy" && <EconomyPanel />}
        {activeSection === "civilization" && <CivilizationPanel initialFocus="civ" />}
        {activeSection === "discoveries" && <CivilizationPanel initialFocus="discoveries" />}
        {activeSection === "history" && <HistoryPanel />}
        {activeSection === "godmode" && <GodModePanel />}
        {activeSection === "experiments" && <ExperimentsPanel />}
        {activeSection === "universes" && <UniversesPanel />}
        {activeSection === "research" && <ResearchLabPanel />}
        {activeSection === "expansion" && <ExpansionHub />}
        {activeSection === "conflict" && <ConflictHub />}
        {activeSection === "settings" && <SettingsPanel />}
      </main>
    </ErrorBoundary>
  );
}

export default App;
