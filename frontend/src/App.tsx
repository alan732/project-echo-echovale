import { useEffect } from "react";
import { api, createWorldSocket } from "./api/client";
import { useWorldStore } from "./store/useWorldStore";
import { ErrorBoundary } from "./components/ErrorBoundary";
import { WorldCanvas } from "./scene/WorldCanvas";
import { TopBar } from "./components/TopBar";
import { CharacterInspector } from "./components/CharacterInspector";
import { EventTimeline } from "./components/EventTimeline";
import { RelationshipExplorer } from "./components/RelationshipExplorer";
import { EventInjectorModal } from "./components/EventInjectorModal";
import { AIControlCenter } from "./components/AIControlCenter";
import { LocationBar } from "./components/LocationBar";

export function App() {
  const sidePanel = useWorldStore((s) => s.sidePanel);
  const activeModal = useWorldStore((s) => s.activeModal);
  const setWorld = useWorldStore((s) => s.setWorld);
  const setLocations = useWorldStore((s) => s.setLocations);
  const setTimelineSeed = useWorldStore((s) => s.setTimelineSeed);
  const prependTimelineEvent = useWorldStore((s) => s.prependTimelineEvent);
  const setConnected = useWorldStore((s) => s.setConnected);

  useEffect(() => {
    api.getLocations().then((r) => setLocations(r.locations)).catch(console.error);
    api.getWorld().then(setWorld).catch(console.error);
    api.getEvents(80).then((r) => setTimelineSeed([...r.events].reverse())).catch(console.error);

    const disconnect = createWorldSocket({
      onWorldState: setWorld,
      onTimelineSeed: setTimelineSeed,
      onTimelineEvent: prependTimelineEvent,
      onStatus: setConnected,
    });

    const onKeyDown = (e: KeyboardEvent) => {
      if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) return;
      if (e.code === "Escape") {
        useWorldStore.getState().setActiveModal("none");
      } else if (e.code === "Space") {
        e.preventDefault();
        const w = useWorldStore.getState().world;
        if (!w) return;
        (w.status === "running" ? api.pauseSim() : api.resumeSim())
          .then(setWorld)
          .catch(console.error);
      }
    };
    window.addEventListener("keydown", onKeyDown);

    return () => {
      disconnect();
      window.removeEventListener("keydown", onKeyDown);
    };
  }, [setWorld, setLocations, setTimelineSeed, prependTimelineEvent, setConnected]);

  return (
    <ErrorBoundary>
      <main className="relative w-screen h-screen overflow-hidden bg-[#000000]">
        <WorldCanvas />
        <TopBar />
        <LocationBar />
        {sidePanel === "inspector" && <CharacterInspector />}
        {sidePanel === "timeline" && <EventTimeline />}
        {activeModal === "relationships" && <RelationshipExplorer />}
        {activeModal === "events" && <EventInjectorModal />}
        {activeModal === "ai" && <AIControlCenter />}
      </main>
    </ErrorBoundary>
  );
}

export default App;
