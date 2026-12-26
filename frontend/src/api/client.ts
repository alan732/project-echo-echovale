import type {
  AIConfigPublic,
  AIStats,
  LocationDef,
  RelationshipGraph,
  ResidentDetailResponse,
  TimelineEvent,
  WorldEventType,
  WorldState,
} from "../types/simulation";

const API_BASE = import.meta.env.VITE_API_BASE || "";

async function req<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`API ${res.status}: ${text.slice(0, 180)}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  getWorld: () => req<WorldState>("/api/world"),
  getLocations: () => req<{ locations: LocationDef[] }>("/api/locations"),
  getEvents: (limit = 120, category?: string) =>
    req<{ events: TimelineEvent[] }>(
      `/api/events?limit=${limit}${category && category !== "all" ? `&category=${category}` : ""}`
    ),
  getResidentDetail: (id: string) => req<ResidentDetailResponse>(`/api/residents/${id}`),
  getRelationships: () => req<RelationshipGraph>("/api/relationships"),
  startSim: () => req<WorldState>("/api/simulation/start", { method: "POST" }),
  pauseSim: () => req<WorldState>("/api/simulation/pause", { method: "POST" }),
  resumeSim: () => req<WorldState>("/api/simulation/resume", { method: "POST" }),
  resetSim: () => req<WorldState>("/api/simulation/reset", { method: "POST" }),
  setSpeed: (speed: 1 | 5 | 20) =>
    req<WorldState>("/api/simulation/speed", {
      method: "POST",
      body: JSON.stringify({ speed }),
    }),
  injectEvent: (payload: {
    event_type: WorldEventType;
    severity: "low" | "medium" | "high";
    duration_minutes: number;
    title?: string;
    description?: string;
    location_id?: string;
  }) => req<{ event: unknown; world: WorldState }>("/api/events/inject", {
    method: "POST",
    body: JSON.stringify(payload),
  }),
  getAIConfig: () => req<{ config: AIConfigPublic; stats: AIStats }>("/api/ai/config"),
  updateAIConfig: (payload: Partial<{
    api_base_url: string;
    api_key: string;
    model_name: string;
    temperature: number;
    max_tokens: number;
    ai_enabled: boolean;
    max_concurrency: number;
    request_timeout_seconds: number;
    decision_cooldown_seconds: number;
  }>) =>
    req<{ config: AIConfigPublic; stats: AIStats }>("/api/ai/config", {
      method: "PUT",
      body: JSON.stringify(payload),
    }),
  testAIConnection: () =>
    req<{ ok: boolean; message: string; latency_ms: number; sample?: string }>("/api/ai/test", {
      method: "POST",
    }),
};

export function createWorldSocket(handlers: {
  onWorldState: (state: WorldState) => void;
  onTimelineSeed: (events: TimelineEvent[]) => void;
  onTimelineEvent: (event: TimelineEvent) => void;
  onStatus: (connected: boolean) => void;
}) {
  let ws: WebSocket | null = null;
  let closedByUser = false;
  let retryTimer: number | null = null;
  let pingTimer: number | null = null;

  const connect = () => {
    const proto = window.location.protocol === "https:" ? "wss:" : "ws:";
    const wsUrl =
      import.meta.env.VITE_WS_URL || `${proto}//${window.location.host}/ws`;
    ws = new WebSocket(wsUrl);

    ws.onopen = () => {
      handlers.onStatus(true);
      pingTimer = window.setInterval(() => {
        if (ws?.readyState === WebSocket.OPEN) {
          ws.send("ping");
        }
      }, 20000);
    };

    ws.onmessage = (ev) => {
      try {
        const msg = JSON.parse(ev.data);
        if (msg.type === "world_state") {
          handlers.onWorldState(msg.payload as WorldState);
        } else if (msg.type === "timeline_seed") {
          handlers.onTimelineSeed(msg.payload as TimelineEvent[]);
        } else if (msg.type === "timeline_event") {
          handlers.onTimelineEvent(msg.payload as TimelineEvent);
        }
      } catch {
        // Ignore malformed payloads
      }
    };

    ws.onclose = () => {
      handlers.onStatus(false);
      if (pingTimer) {
        clearInterval(pingTimer);
        pingTimer = null;
      }
      if (!closedByUser) {
        retryTimer = window.setTimeout(connect, 1800);
      }
    };

    ws.onerror = () => {
      ws?.close();
    };
  };

  connect();

  return () => {
    closedByUser = true;
    if (retryTimer) clearTimeout(retryTimer);
    if (pingTimer) clearInterval(pingTimer);
    ws?.close();
  };
}
