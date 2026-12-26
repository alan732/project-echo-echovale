export interface Vec3 {
  x: number;
  y: number;
  z: number;
}

export interface Personality {
  curiosity: number;
  sociability: number;
  empathy: number;
  conscientiousness: number;
  independence: number;
  risk_tolerance: number;
}

export interface Needs {
  hunger: number; // 0 full, 100 hungry
  energy: number; // 0 tired, 100 rested
  social: number; // 0 lonely, 100 connected
}

export type HatStyle =
  | "tophat_goggles"
  | "headband"
  | "wide_brim"
  | "bandana"
  | "chef_cap"
  | "hood"
  | "flat_cap"
  | "scholar_beret";

export type PropStyle =
  | "wrench"
  | "satchel"
  | "staff"
  | "hammer"
  | "basket"
  | "compass"
  | "mallet"
  | "scroll";

export interface ResidentAppearance {
  skin: string;
  hair: string;
  primary_color: string;
  secondary_color: string;
  accent_color: string;
  hat_style: HatStyle;
  prop_style: PropStyle;
  height_scale: number;
  has_beard: boolean;
}

export interface ResidentState {
  id: string;
  name: string;
  profession: string;
  bio: string;
  home_location: string;
  work_location: string;
  personality: Personality;
  motivations: string[];
  short_term_goal: string;
  long_term_goal: string;
  needs: Needs;
  mood: string;
  appearance: ResidentAppearance;
  position: Vec3;
  target_position: Vec3 | null;
  facing_angle: number;
  current_location: string;
  current_activity: string;
  activity_label: string;
  activity_target_resident: string | null;
  activity_target_location: string | null;
  action_remaining_min: number;
  is_moving: boolean;
  path_waypoints: Vec3[];
  speech_bubble: string | null;
  speech_expires_sim_min: number;
  last_decision_source: "deterministic" | "ai" | "fallback";
  intent_summary: string;
  inventory: Record<string, number>;
}

export interface MemoryRecord {
  id: number;
  resident_id: string;
  sim_time: number;
  day: number;
  event_type: string;
  summary: string;
  related_resident_id: string | null;
  location_id: string | null;
  importance: number;
  emotional_valence: number;
  resolved: boolean;
  score: number | null;
}

export interface MemorySummary {
  resident_id: string;
  summary_text: string;
  key_promises: string[];
  updated_sim_time: number;
  memory_count_at_update: number;
}

export interface SharedExperience {
  sim_time: number;
  day: number;
  summary: string;
  impact: number;
}

export interface RelationshipRecord {
  from_id: string;
  to_id: string;
  trust: number;
  familiarity: number;
  affinity: number;
  respect: number;
  shared_experiences_count: number;
  recent_experiences: SharedExperience[];
  last_interaction_sim_time: number;
}

export interface RelationshipGraphNode {
  id: string;
  name: string;
  profession: string;
  color: string;
  accent: string;
  location: string;
}

export interface RelationshipGraphEdge {
  source: string;
  target: string;
  strength: number;
  trust: number;
  familiarity: number;
  affinity: number;
  respect: number;
  shared_experiences_count: number;
  recent_experiences: SharedExperience[];
  sentiment: "bond" | "warm" | "neutral" | "tense";
}

export interface RelationshipGraph {
  nodes: RelationshipGraphNode[];
  edges: RelationshipGraphEdge[];
  directional: RelationshipRecord[];
}

export interface ResourceState {
  key: string;
  label: string;
  quantity: number;
  max_capacity: number;
  unit: string;
}

export type WorldEventType =
  | "rainfall"
  | "resource_shortage"
  | "opportunity"
  | "lost_object"
  | "community_gathering";

export interface WorldEventRecord {
  id: string;
  event_type: WorldEventType;
  title: string;
  description: string;
  severity: "low" | "medium" | "high";
  location_id: string | null;
  started_sim_time: number;
  ends_sim_time: number;
  active: boolean;
  metadata: Record<string, unknown>;
}

export interface TimelineEvent {
  id: number;
  sim_time: number;
  day: number;
  time_label: string;
  category:
    | "conversation"
    | "decision"
    | "resource"
    | "relationship"
    | "world_event"
    | "memory"
    | "system";
  title: string;
  details: string;
  resident_ids: string[];
  location_id: string | null;
  source: "deterministic" | "ai" | "fallback" | "user" | "system";
  importance: number;
}

export interface LocationDef {
  id: string;
  name: string;
  category: string;
  description: string;
  center: Vec3;
  camera_position: Vec3;
  camera_target: Vec3;
  stand_spots: Vec3[];
  indoor: boolean;
  shelter_quality: number;
}

export interface WorldState {
  status: "running" | "paused";
  speed: 1 | 5 | 20;
  sim_time: number;
  day: number;
  minute_of_day: number;
  time_label: string;
  weather: "clear" | "rain" | "overcast" | "golden";
  active_world_events: WorldEventRecord[];
  lost_object_location: string | null;
  lost_object_position: Vec3 | null;
  lost_object_found: boolean;
  gathering_active: boolean;
  ai_queue_depth: number;
  ai_active_requests: number;
  resources: ResourceState[];
  residents: ResidentState[];
}

export interface AIConfigPublic {
  api_base_url: string;
  api_key_set: boolean;
  api_key_hint: string;
  model_name: string;
  temperature: number;
  max_tokens: number;
  ai_enabled: boolean;
  max_concurrency: number;
  request_timeout_seconds: number;
  decision_cooldown_seconds: number;
}

export interface AIStats {
  enabled: boolean;
  configured: boolean;
  provider_status: "unconfigured" | "ready" | "degraded" | "error";
  last_error: string | null;
  last_success_ts: number | null;
  total_requests: number;
  successful_requests: number;
  failed_requests: number;
  fallback_decisions: number;
  avg_latency_ms: number;
  queue_depth: number;
  active_requests: number;
}

export interface ResidentDetailResponse {
  resident: ResidentState;
  memory_summary: MemorySummary;
  memories: MemoryRecord[];
  relationships: RelationshipRecord[];
}
