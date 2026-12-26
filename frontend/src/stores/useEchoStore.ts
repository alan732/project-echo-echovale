import { create } from "zustand";
import type { LocationDef, NavSection, Vec3, WorldSnapshot } from "../types/echo";

interface EchoStore {
  connected: boolean;
  world: WorldSnapshot | null;
  locations: LocationDef[];
  activeSection: NavSection;
  selectedResidentId: string | null;
  showLabels: boolean;
  activeLocationKey: string;
  cameraFocus: { position: Vec3; target: Vec3; nonce: number } | null;

  setConnected: (c: boolean) => void;
  setWorld: (w: WorldSnapshot) => void;
  setLocations: (l: LocationDef[]) => void;
  setActiveSection: (s: NavSection) => void;
  selectResident: (id: string | null, focusCam?: boolean) => void;
  setShowLabels: (v: boolean) => void;
  focusLocation: (loc: LocationDef) => void;
  focusOverview: () => void;
}

export const useEchoStore = create<EchoStore>((set, get) => ({
  connected: false,
  world: null,
  locations: [],
  activeSection: "world",
  selectedResidentId: null,
  showLabels: true,
  activeLocationKey: "overview",
  cameraFocus: null,

  setConnected: (connected) => set({ connected }),
  setWorld: (world) =>
    set((s) => ({
      world,
      selectedResidentId:
        s.selectedResidentId && world.residents.some((r) => r.id === s.selectedResidentId)
          ? s.selectedResidentId
          : world.residents[0]?.id ?? null,
    })),
  setLocations: (locations) => set({ locations }),
  setActiveSection: (activeSection) => set({ activeSection }),
  selectResident: (id, focusCam = false) => {
    const w = get().world;
    let nextFocus = get().cameraFocus;
    if (id && focusCam && w) {
      const r = w.residents.find((x) => x.id === id);
      if (r) {
        nextFocus = {
          position: { x: r.position.x + 8, y: 7.5, z: r.position.z + 9 },
          target: { x: r.position.x, y: 1.0, z: r.position.z },
          nonce: Date.now(),
        };
      }
    }
    set({ selectedResidentId: id, cameraFocus: nextFocus });
  },
  setShowLabels: (showLabels) => set({ showLabels }),
  focusLocation: (loc) =>
    set({
      activeLocationKey: loc.key,
      cameraFocus: { position: loc.cam_pos, target: loc.cam_target, nonce: Date.now() },
    }),
  focusOverview: () =>
    set({
      activeLocationKey: "overview",
      cameraFocus: { position: { x: 24, y: 19, z: 26 }, target: { x: 0, y: 0.6, z: 0 }, nonce: Date.now() },
    }),
}));
