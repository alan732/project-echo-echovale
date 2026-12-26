import { isStandaloneMode } from "./api";
import { standaloneHandle } from "./standaloneEngine";

const API_BASE = (import.meta.env.VITE_API_BASE || "").replace(/\/$/, "");

async function ereq<T>(path: string, init?: RequestInit): Promise<T> {
  if (isStandaloneMode()) {
    const body = init?.body ? JSON.parse(String(init.body)) : undefined;
    return standaloneHandle(path, init?.method || "GET", body) as T;
  }
  try {
    const res = await fetch(`${API_BASE}${path}`, { headers: { "Content-Type": "application/json" }, ...init });
    const ct = res.headers.get("content-type") || "";
    if (!res.ok || !ct.includes("application/json")) throw new Error(`HTTP ${res.status}`);
    return (await res.json()) as T;
  } catch {
    const body = init?.body ? JSON.parse(String(init.body)) : undefined;
    return standaloneHandle(path, init?.method || "GET", body) as T;
  }
}

export const extApi = {
  perception: () => ereq<any>("/api/ext/perception"),
  plans: () => ereq<any>("/api/ext/plans"),
  createPlan: (character_id: string, goal_type: string) =>
    ereq<any>("/api/ext/plans", { method: "POST", body: JSON.stringify({ character_id, goal_type }) }),
  advancePlan: (id: string) => ereq<any>(`/api/ext/plans/${id}/advance`, { method: "POST" }),
  governance: () => ereq<any>("/api/ext/governance"),
  newProposal: (title: string, proposal_type: string, description: string) =>
    ereq<any>("/api/ext/governance/proposals", { method: "POST", body: JSON.stringify({ title, proposal_type, description }) }),
  voteProposal: (id: string) => ereq<any>(`/api/ext/governance/proposals/${id}/vote`, { method: "POST" }),
  diplomacy: () => ereq<any>("/api/ext/diplomacy"),
  signTreaty: (type: string) => ereq<any>(`/api/ext/treaties/${type}`, { method: "POST" }),
  ecology: () => ereq<any>("/api/ext/ecology"),
  infrastructure: () => ereq<any>("/api/ext/infrastructure"),
  repairNode: (id: string) => ereq<any>(`/api/ext/infrastructure/${id}/repair`, { method: "POST" }),
  migrations: () => ereq<any>("/api/ext/migrations"),
  migrate: (characterId: string, reason: string) =>
    ereq<any>(`/api/ext/migrations/${characterId}?reason=${encodeURIComponent(reason)}`, { method: "POST" }),
  templates: () => ereq<any>("/api/ext/workshop/templates"),
  generateWorld: (tplId: string, name: string) =>
    ereq<any>(`/api/ext/workshop/templates/${tplId}/generate?world_name=${encodeURIComponent(name)}`, { method: "POST" }),
  decisions: () => ereq<any>("/api/ext/decisions"),
  resilience: () => ereq<any>("/api/ext/resilience"),
  respondCrisis: (id: string) => ereq<any>(`/api/ext/resilience/crises/${id}/respond`, { method: "POST" }),
  conflictOverview: () => ereq<any>("/api/ext/conflict/overview"),
  setPreset: (preset: "PEACEFUL" | "BALANCED" | "CHAOTIC") =>
    ereq<any>(`/api/ext/conflict/preset/${preset}`, { method: "POST" }),
  escalateConflict: (initiator_id: string, target_id: string, cause: string) =>
    ereq<any>("/api/ext/conflict/escalate", { method: "POST", body: JSON.stringify({ initiator_id, target_id, cause }) }),
  declareWar: (cause: string) => ereq<any>(`/api/ext/wars/declare?cause=${encodeURIComponent(cause)}`, { method: "POST" }),
  peaceWar: (warId: string) => ereq<any>(`/api/ext/wars/${warId}/peace`, { method: "POST" }),
  justice: () => ereq<any>("/api/ext/justice"),
  storyDirector: () => ereq<any>("/api/ext/story-director"),
};
