import { create } from "zustand";
import type {
  LocationDef,
  ResidentDetailResponse,
  TimelineEvent,
  Vec3,
  WorldState,
} from "../types/simulation";

export type SidePanelTab = "inspector" | "timeline" | "none";
export type ActiveModal = "none" | "relationships" | "events" | "ai";

interface CameraFocus {
  position: Vec3;
  target: Vec3;
  nonce: number;
}

interface WorldStore {
  connected: boolean;
  world: WorldState | null;
  locations: LocationDef[];
  timeline: TimelineEvent[];
  selectedResidentId: string | null;
  selectedDetail: ResidentDetailResponse | null;
  sidePanel: SidePanelTab;
  activeModal: ActiveModal;
  timelineFilter: string;
  showLabels: boolean;
  followSelected: boolean;
  cameraFocus: CameraFocus | null;
  activeLocationId: string;

  setConnected: (c: boolean) => void;
  setWorld: (w: WorldState) => void;
  setLocations: (l: LocationDef[]) => void;
  setTimelineSeed: (events: TimelineEvent[]) => void;
  prependTimelineEvent: (event: TimelineEvent) => void;
  selectResident: (id: string | null, focusCamera?: boolean) => void;
  setSelectedDetail: (detail: ResidentDetailResponse | null) => void;
  setSidePanel: (tab: SidePanelTab) => void;
  setActiveModal: (modal: ActiveModal) => void;
  setTimelineFilter: (f: string) => void;
  setShowLabels: (v: boolean) => void;
  setFollowSelected: (v: boolean) => void;
  focusLocation: (loc: LocationDef) => void;
  focusOverview: () => void;
}

export const useWorldStore = create<WorldStore>((set, get) => ({
  connected: false,
  world: null,
  locations: [],
  timeline: [],
  selectedResidentId: "rowan",
  selectedDetail: null,
  sidePanel: "inspector",
  activeModal: "none",
  timelineFilter: "all",
  showLabels: true,
  followSelected: false,
  cameraFocus: null,
  activeLocationId: "overview",

  setConnected: (connected) => set({ connected }),
  setWorld: (world) => set({ world }),
  setLocations: (locations) => set({ locations }),
  setTimelineSeed: (events) => set({ timeline: [...events].reverse().slice(0, 160) }),
  prependTimelineEvent: (event) =>
    set((s) => ({
      timeline: [event, ...s.timeline.filter((e) => e.id !== event.id)].slice(0, 180),
    })),

  selectResident: (id, focusCamera = false) => {
    const state = get();
    let nextFocus = state.cameraFocus;
    if (id && focusCamera && state.world) {
      const r = state.world.residents.find((res) => res.id === id);
      if (r) {
        nextFocus = {
          position: { x: r.position.x + 8, y: 7.5, z: r.position.z + 9 },
          target: { x: r.position.x, y: 1.0, z: r.position.z },
          nonce: Date.now(),
        };
      }
    }
    set({
      selectedResidentId: id,
      sidePanel: id ? "inspector" : state.sidePanel,
      cameraFocus: nextFocus,
      followSelected: id ? state.followSelected : false,
    });
  },

  setSelectedDetail: (selectedDetail) => set({ selectedDetail }),
  setSidePanel: (sidePanel) => set({ sidePanel }),
  setActiveModal: (activeModal) => set({ activeModal }),
  setTimelineFilter: (timelineFilter) => set({ timelineFilter }),
  setShowLabels: (showLabels) => set({ showLabels }),
  setFollowSelected: (followSelected) => set({ followSelected }),

  focusLocation: (loc) =>
    set({
      followSelected: false,
      activeLocationId: loc.id,
      cameraFocus: {
        position: loc.camera_position,
        target: loc.camera_target,
        nonce: Date.now(),
      },
    }),

  focusOverview: () =>
    set({
      followSelected: false,
      activeLocationId: "overview",
      cameraFocus: {
        position: { x: 24, y: 19, z: 26 },
        target: { x: 0, y: 0.5, z: 0 },
        nonce: Date.now(),
      },
    }),
}));
