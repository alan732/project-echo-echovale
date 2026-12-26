export type NavSection =
  | "world"
  | "residents"
  | "social"
  | "memories"
  | "economy"
  | "civilization"
  | "discoveries"
  | "history"
  | "godmode"
  | "experiments"
  | "universes"
  | "research"
  | "expansion"
  | "conflict"
  | "settings";

export interface Vec3 {
  x: number;
  y: number;
  z: number;
}

export interface ResidentSummary {
  id: string;
  char_key: string;
  name: string;
  profession: string;
  bio: string;
  home_location: string;
  work_location: string;
  current_location: string;
  position: Vec3;
  facing_angle: number;
  is_moving: boolean;
  is_alive: boolean;
  age_years: number;
  life_stage: string;
  currency: number;
  current_activity: string;
  activity_label: string;
  intent_summary: string;
  last_decision_source: "deterministic" | "ai" | "fallback";
  speech_bubble: string | null;
  appearance: {
    skin: string;
    hair: string;
    primary_color: string;
    secondary_color: string;
    accent_color: string;
    hat_style: string;
    prop_style: string;
    height_scale: number;
    has_beard: boolean;
  };
  mood: string;
  short_term_goal: string;
  long_term_goal: string;
  needs: Record<string, number>;
  emotions: Record<string, number | string>;
  traits: Record<string, number>;
}

export interface ResourceItem {
  key: string;
  quantity: number;
  max_capacity: number;
  market_price: number;
}

export interface BuildingItem {
  id: string;
  type: string;
  name: string;
  pos_x: number;
  pos_z: number;
  location_id: string;
}

export interface WorldSnapshot {
  world_id: string;
  timeline_id: string;
  timeline_name: string;
  status: "running" | "paused";
  speed: 1 | 5 | 20;
  sim_tick: number;
  sim_time: number;
  day: number;
  minute_of_day: number;
  time_label: string;
  season: "spring" | "summer" | "autumn" | "winter";
  weather: "clear" | "golden" | "rain" | "storm" | "drought" | "overcast";
  temperature_c: number;
  wind_kph: number;
  crop_modifier: number;
  ai_queue_depth: number;
  ai_active_requests: number;
  tick_latency_ms: number;
  resources: ResourceItem[];
  buildings: BuildingItem[];
  residents: ResidentSummary[];
}

export interface LocationDef {
  key: string;
  name: string;
  category: string;
  description: string;
  x: number;
  y: number;
  z: number;
  cam_pos: Vec3;
  cam_target: Vec3;
}
