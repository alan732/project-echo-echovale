/**
 * Standalone Browser Simulation Fallback (activates ONLY when no FastAPI backend is reachable,
 * e.g. on static Vercel preview deployments without VITE_API_BASE configured).
 */
import type { LocationDef, ResidentSummary, WorldSnapshot } from "../types/echo";

export const STANDALONE_LOCATIONS: LocationDef[] = [
  { key: "town_square", name: "Town Square", category: "plaza", description: "Cobblestone heart of Echovale around the fountain.", x: 0, y: 0, z: 0, cam_pos: { x: 16.5, y: 13.5, z: 18.5 }, cam_target: { x: 0, y: 1.8, z: -1.5 } },
  { key: "guild_hall", name: "Clock Hall", category: "civic", description: "Council hall and clock tower archive.", x: 0, y: 0, z: -14.2, cam_pos: { x: 11.5, y: 11, z: -1 }, cam_target: { x: 0, y: 3, z: -13.5 } },
  { key: "workshop", name: "Workshop", category: "craft", description: "Inventor bench, forge hearth, and carpentry yard.", x: 13, y: 0, z: -7, cam_pos: { x: 21, y: 9.5, z: 5.5 }, cam_target: { x: 12.5, y: 1.5, z: -6.5 } },
  { key: "marketplace", name: "Marketplace", category: "commerce", description: "Bakery and trading awning.", x: -10.2, y: 0, z: -8.8, cam_pos: { x: 0, y: 9.5, z: 2.5 }, cam_target: { x: -9.6, y: 1.5, z: -8.2 } },
  { key: "gardens", name: "Gardens", category: "agriculture", description: "Raised heirloom vegetable and herb beds.", x: 11.5, y: 0, z: 9.2, cam_pos: { x: 3.5, y: 11.5, z: 19.5 }, cam_target: { x: 11.8, y: 0.9, z: 9.8 } },
  { key: "residential", name: "Residential Area", category: "residential", description: "Quiet timber-framed cottages.", x: -3.2, y: 0, z: 12.6, cam_pos: { x: 8.5, y: 10, z: 23.5 }, cam_target: { x: -3, y: 1.5, z: 12.2 } },
  { key: "bridge_dock", name: "Brook Bridge & Dock", category: "nature", description: "Arched stone bridge crossing the clear brook.", x: -15.8, y: 0, z: 3.2, cam_pos: { x: -4.5, y: 9, z: 14.5 }, cam_target: { x: -16, y: 0.6, z: 3 } },
];

const SPOTS: Record<string, { x: number; z: number }[]> = {
  town_square: [{ x: 4.5, z: 1.2 }, { x: -4.5, z: 1.4 }, { x: 2.2, z: 4.6 }, { x: -2.2, z: 4.6 }],
  guild_hall: [{ x: -1.4, z: -8.6 }, { x: 1.4, z: -8.6 }, { x: 0, z: -7.5 }],
  workshop: [{ x: 8.4, z: -4.8 }, { x: 9.8, z: -3.2 }, { x: 7.8, z: -7.2 }],
  marketplace: [{ x: -6.8, z: -5.5 }, { x: -8.8, z: -4.0 }, { x: -5.2, z: -7.0 }],
  gardens: [{ x: 8.2, z: 6.2 }, { x: 11.6, z: 5.8 }, { x: 11.2, z: 9.6 }],
  residential: [{ x: -5.6, z: 8.8 }, { x: 1.8, z: 9.8 }, { x: -2.2, z: 9.4 }],
  bridge_dock: [{ x: -12, z: 3.2 }, { x: -13.2, z: -1 }, { x: -15.6, z: 3.2 }],
};

function mkResident(
  key: string, name: string, profession: string, bio: string, work: string, pos: [number, number],
  appearance: ResidentSummary["appearance"], goal: string, curiosity: number, sociability: number
): ResidentSummary {
  return {
    id: `local_${key}`, char_key: key, name, profession, bio,
    home_location: "residential", work_location: work, current_location: work,
    position: { x: pos[0], y: 0, z: pos[1] }, facing_angle: 0, is_moving: false, is_alive: true,
    age_years: 24 + (key.length % 16), life_stage: "adult", currency: 28 + (key.length * 4),
    current_activity: "work", activity_label: goal, intent_summary: `Practicing ${profession.toLowerCase()} craft.`,
    last_decision_source: "deterministic", speech_bubble: null, appearance,
    mood: curiosity > 0.8 ? "curious" : "content", short_term_goal: goal,
    long_term_goal: `Strengthen Echovale through ${profession.toLowerCase()} mastery.`,
    needs: { hunger: 22, energy: 84, social: 66, shelter: 92, purpose: 75 },
    emotions: { happiness: 70, sadness: 10, frustration: 8, fear: 8, excitement: 38, curiosity: curiosity * 90, belonging: 68, achievement: 50, security: 76, autonomy: 72, dominant_mood: "content" },
    traits: { curiosity, sociability, empathy: 0.72, conscientiousness: 0.76, independence: 0.65, risk_tolerance: 0.55, honesty: 0.8, ambition: 0.66 },
  };
}

const state: {
  world: WorldSnapshot;
  targets: Record<string, { x: number; z: number; loc: string }>;
  events: any[];
  preset: "PEACEFUL" | "BALANCED" | "CHAOTIC";
  chats: Record<string, { speaker: string; content: string; sim_time: number }[]>;
  plans: any[];
  proposals: any[];
  projects: any[];
  wars: any[];
  conflicts: any[];
  reports: any[];
  timelines: any[];
  timer: number | null;
} = {
  world: {
    world_id: "w_sandbox", timeline_id: "tl_prime", timeline_name: "Browser Sandbox",
    status: "running", speed: 1, sim_tick: 0, sim_time: 510, day: 1, minute_of_day: 510,
    time_label: "Day 1 · 08:30", season: "spring", weather: "golden", temperature_c: 18.5,
    wind_kph: 7.0, crop_modifier: 1.24, ai_queue_depth: 0, ai_active_requests: 0, tick_latency_ms: 0.4,
    resources: [
      { key: "food", quantity: 82, max_capacity: 220, market_price: 4.0 },
      { key: "wood", quantity: 64, max_capacity: 200, market_price: 3.5 },
      { key: "stone", quantity: 50, max_capacity: 180, market_price: 5.0 },
      { key: "currency", quantity: 145, max_capacity: 1000, market_price: 1.0 },
      { key: "tools", quantity: 20, max_capacity: 80, market_price: 14.0 },
      { key: "clothing", quantity: 18, max_capacity: 80, market_price: 9.0 },
      { key: "building_materials", quantity: 28, max_capacity: 120, market_price: 11.0 },
    ],
    buildings: [
      { id: "b1", type: "civic", name: "Clock Hall", pos_x: 0, pos_z: -14.2, location_id: "guild_hall" },
      { id: "b2", type: "workshop", name: "Workshop", pos_x: 13.2, pos_z: -7.2, location_id: "workshop" },
    ],
    residents: [
      mkResident("elias", "Elias Vance", "Inventor", "Horologist calibrating brass chimes and storm gauges.", "workshop", [8.4, -4.8], { skin: "#eabfa0", hair: "#4b3222", primary_color: "#5c3d2e", secondary_color: "#3b261b", accent_color: "#d9a441", hat_style: "tophat_goggles", prop_style: "wrench", height_scale: 1.02, has_beard: false }, "Calibrate the rain-vane chime", 0.94, 0.56),
      mkResident("mira", "Mira Osei", "Merchant", "Warm trader coordinating village supplies and alliances.", "marketplace", [-6.8, -5.5], { skin: "#6f452d", hair: "#1c1614", primary_color: "#295ea3", secondary_color: "#1d3c66", accent_color: "#eab308", hat_style: "headband", prop_style: "satchel", height_scale: 0.99, has_beard: false }, "Balance morning market prices", 0.66, 0.92),
      mkResident("rowan", "Rowan Bramwell", "Farmer", "Silver-bearded steward of heirloom beds and seeds.", "gardens", [11.2, 9.2], { skin: "#d8b093", hair: "#d9dde2", primary_color: "#4b6344", secondary_color: "#6e5339", accent_color: "#c69c59", hat_style: "wide_brim", prop_style: "staff", height_scale: 0.98, has_beard: true }, "Tend raised herb rows", 0.72, 0.54),
      mkResident("aria", "Aria Lindholm", "Researcher", "Chronicler keeping Echovale's almanac at Clock Hall.", "guild_hall", [0, -8.6], { skin: "#efd2c2", hair: "#c8a96e", primary_color: "#475573", secondary_color: "#e5e0d5", accent_color: "#a78bfa", hat_style: "scholar_beret", prop_style: "scroll", height_scale: 0.98, has_beard: false }, "Log seasonal rainfall readings", 0.96, 0.60),
      mkResident("theo", "Theo Mercer", "Builder", "Energetic mason turning blueprints into landmarks.", "town_square", [2.2, 4.9], { skin: "#e6bc9c", hair: "#9b6734", primary_color: "#b67a31", secondary_color: "#49535e", accent_color: "#e2e8f0", hat_style: "flat_cap", prop_style: "mallet", height_scale: 0.96, has_beard: false }, "Inspect plaza benches", 0.68, 0.78),
      mkResident("nora", "Nora Solis", "Cook", "Baker warming neighbors with hearth loaves and soup.", "marketplace", [-8.8, -4.0], { skin: "#e6b79a", hair: "#3b261d", primary_color: "#b85a3a", secondary_color: "#f3ece1", accent_color: "#e8b86d", hat_style: "chef_cap", prop_style: "basket", height_scale: 0.97, has_beard: false }, "Bake morning herb loaves", 0.50, 0.90),
      mkResident("silas", "Silas Takahashi", "Gatherer", "Scout mapping ridges and hauling timber past the brook.", "bridge_dock", [-12.0, 3.2], { skin: "#ebd0b5", hair: "#1c222e", primary_color: "#1f6466", secondary_color: "#2a343b", accent_color: "#e0c078", hat_style: "hood", prop_style: "compass", height_scale: 0.99, has_beard: false }, "Survey the western brook bank", 0.92, 0.46),
      mkResident("lyra", "Lyra Flint", "Craftsman", "Blacksmith forging durable lanterns and tools.", "workshop", [9.8, -3.2], { skin: "#dfa987", hair: "#7a321d", primary_color: "#35383e", secondary_color: "#5c3824", accent_color: "#d97706", hat_style: "bandana", prop_style: "hammer", height_scale: 1.04, has_beard: false }, "Forge iron lamp brackets", 0.48, 0.44),
    ],
  },
  targets: {},
  events: [
    { id: "se1", seq: 1, day: 1, sim_time: 510, event_type: "WORLD_FOUNDED", category: "system", title: "Echovale Browser Sandbox Active", details: "Running client-side simulation engine. Connect VITE_API_BASE for full persistent FastAPI + 101-table SQLAlchemy mode.", participants: [], source_mode: "system", importance: 7 },
  ],
  preset: "BALANCED",
  chats: {},
  plans: [],
  proposals: [],
  projects: [],
  wars: [],
  conflicts: [],
  reports: [],
  timelines: [{ id: "tl_prime", world_id: "w_sandbox", name: "Browser Sandbox", parent_timeline_id: null, status: "running", day: 1, season: "spring", weather: "golden", state_hash: "sandbox-001", notes: "Live client-side preview" }],
  timer: null,
};

const LINES = [
  "Morning breeze feels crisp by the fountain.",
  "Checking supply crates before midday.",
  "Did you see those clouds past Sunstone?",
  "Glad to pause and trade a quick word.",
  "Quiet craft keeps Echovale steady.",
];

function tickStandalone() {
  const w = state.world;
  if (w.status !== "running") return;
  w.sim_tick += 1;
  w.sim_time += 0.6 * w.speed;
  w.day = Math.floor(w.sim_time / 1440) + 1;
  w.minute_of_day = w.sim_time % 1440;
  w.time_label = `Day ${w.day} · ${String(Math.floor(w.minute_of_day / 60)).padStart(2, "0")}:${String(Math.floor(w.minute_of_day % 60)).padStart(2, "0")}`;
  if (w.weather !== "rain") {
    w.weather = (w.minute_of_day >= 360 && w.minute_of_day <= 540) || (w.minute_of_day >= 1020 && w.minute_of_day <= 1185) ? "golden" : "clear";
  }

  for (const r of w.residents) {
    let tgt = state.targets[r.id];
    if (!tgt || Math.hypot(tgt.x - r.position.x, tgt.z - r.position.z) < 0.35) {
      r.is_moving = false;
      if (Math.random() < 0.045) {
        const locKeys = Object.keys(SPOTS);
        const loc = locKeys[Math.floor(Math.random() * locKeys.length)];
        const sp = SPOTS[loc][Math.floor(Math.random() * SPOTS[loc].length)];
        tgt = { x: sp.x + (Math.random() - 0.5) * 0.7, z: sp.z + (Math.random() - 0.5) * 0.7, loc };
        state.targets[r.id] = tgt;
        r.current_location = loc;
        r.activity_label = `Walking toward ${loc.replace("_", " ")}`;
      }
      if (Math.random() < 0.015) {
        r.speech_bubble = LINES[Math.floor(Math.random() * LINES.length)];
      } else if (Math.random() < 0.025) {
        r.speech_bubble = null;
      }
    } else {
      const dx = tgt.x - r.position.x;
      const dz = tgt.z - r.position.z;
      const d = Math.hypot(dx, dz);
      const step = Math.min(d, 0.22 * w.speed);
      r.position = { x: r.position.x + (dx / d) * step, y: 0, z: r.position.z + (dz / d) * step };
      r.facing_angle = Math.atan2(dx, dz);
      r.is_moving = true;
    }
  }
}

export function startStandaloneLoop(onWorld: (w: WorldSnapshot) => void) {
  if (state.timer) clearInterval(state.timer);
  onWorld(JSON.parse(JSON.stringify(state.world)));
  state.timer = window.setInterval(() => {
    tickStandalone();
    onWorld(JSON.parse(JSON.stringify(state.world)));
  }, 260);
  return () => {
    if (state.timer) clearInterval(state.timer);
    state.timer = null;
  };
}

export function standaloneSnapshot(): WorldSnapshot {
  return JSON.parse(JSON.stringify(state.world));
}

export function standaloneHandle(path: string, method = "GET", body?: any): any {
  const w = state.world;
  if (path === "/api/world") return standaloneSnapshot();
  if (path === "/api/locations") return { locations: STANDALONE_LOCATIONS, building_catalogue: { granary: { name: "Village Granary", materials: { wood: 18, stone: 12 }, description: "Raises food storage stability." } } };
  if (path === "/api/metrics") return { ram_mb: 0, system_ram_pct: 0, db_size_kb: 0, tick_latency_ms: 0.4, ai_tokens_prompt: 0, ai_tokens_completion: 0, timeline_events: state.events.length };
  if (path === "/api/simulation/pause") { w.status = "paused"; return standaloneSnapshot(); }
  if (path === "/api/simulation/resume" || path === "/api/simulation/start") { w.status = "running"; return standaloneSnapshot(); }
  if (path === "/api/simulation/speed") { w.speed = body?.speed ?? 1; return standaloneSnapshot(); }
  if (path.startsWith("/api/simulation/step")) { for (let i = 0; i < 8; i++) tickStandalone(); return standaloneSnapshot(); }
  if (path.match(/^\/api\/residents\/[^/]+\/chat$/)) {
    const id = path.split("/")[3];
    const r = w.residents.find((x) => x.id === id) ?? w.residents[0];
    const reply = `I hear you from ${r.current_location.replace("_", " ")}! As Echovale's ${r.profession.toLowerCase()}, I'm focusing on: ${r.short_term_goal}.`;
    state.chats[r.id] = [...(state.chats[r.id] ?? []), { speaker: "Observer", content: body?.message ?? "", sim_time: w.sim_time }, { speaker: r.name, content: reply, sim_time: w.sim_time }];
    r.speech_bubble = reply.slice(0, 95);
    return { conversation_id: "local", character_id: r.id, reply, tone: "warm", source: "deterministic" };
  }
  if (path.match(/^\/api\/residents\/[^/]+/)) {
    const id = path.split("/")[3].split("?")[0];
    const r = w.residents.find((x) => x.id === id) ?? w.residents[0];
    return {
      ...r, values: ["stewardship", "craft"], motivations: [r.long_term_goal],
      goals: [{ horizon: "short", description: r.short_term_goal, progress: 40, status: "active" }],
      skills: [{ key: r.profession.toLowerCase(), level: 4, xp: 140 }],
      memories: [{ id: 1, event_type: "observation", summary: `Morning duties at ${r.current_location}.`, importance: 6, memory_strength: 0.96, confidence: 0.9, recall_count: 1 }],
      secrets: [{ id: 1, category: "ambition", title: "Private Note", content: `Quietly planning improvements around ${r.work_location}.`, disclosed: false, known_by: [r.id] }],
      recent_conversations: [{ conversation_id: "local", messages: state.chats[r.id] ?? [] }],
    };
  }
  if (path.startsWith("/api/memories")) return { memories: w.residents.map((r, i) => ({ id: i + 1, character_name: r.name, event_type: "observation", summary: `Started ${r.short_term_goal.toLowerCase()}.`, importance: 6, confidence: 0.92, memory_strength: 0.95, recall_count: 1 })) };
  if (path === "/api/social") {
    const edges = [];
    for (let i = 0; i < w.residents.length; i++) {
      for (let j = i + 1; j < w.residents.length; j++) {
        edges.push({ source: w.residents[i].id, target: w.residents[j].id, strength: 62 + ((i + j) % 24), trust: 64, affinity: 62, familiarity: 55, respect: 66, suspicion: 14, gratitude: 28, label: (i === 0 && j === 1) ? "rival" : (i + j) % 3 === 0 ? "ally" : "friend" });
      }
    }
    return {
      nodes: w.residents.map((r) => ({ id: r.id, name: r.name, profession: r.profession, color: r.appearance.primary_color })),
      edges,
      rumors: [{ id: "rm1", origin: "Silas Takahashi", original_claim: "Campfire smoke drifted across Sunstone Ridge.", truth_value: 0.85, spread_count: 3, versions: [{ version: 1, claim: "Campfire smoke drifted across Sunstone Ridge.", distortion: 0 }] }],
      language_terms: [{ term: "Sunturn", meaning: "Midday bell chime when villagers check the notice board", adoption_count: 4 }, { term: "Hearth-share", meaning: "Leaving an extra warm loaf for a neighbor", adoption_count: 3 }],
      traditions: [{ id: "t1", name: "First-Rain Lanterns", description: "Lighting brass lamps around the fountain whenever spring rain sweeps in.", adoption_rate: 0.78 }],
    };
  }
  if (path === "/api/economy") return { resources: w.resources, businesses: [{ id: "bz1", name: "Hearth & Awning Bakery", owner: "Nora Solis", produces: "food", treasury: 58 }, { id: "bz2", name: "Flint & Gearworks", owner: "Lyra Flint", produces: "tools", treasury: 64 }], properties: [], trades: [], projects: state.projects, buildings: w.buildings, catalogue: { granary: { name: "Village Granary" }, watchtower: { name: "Brook Watchtower" } } };
  if (path === "/api/construction/propose") { state.projects.push({ id: `p${Date.now()}`, name: body?.building_type === "watchtower" ? "Brook Watchtower" : "Village Granary", stage: "proposed", progress_pct: 12 }); return { ok: true }; }
  if (path === "/api/civilizations") return { civilizations: [{ id: "c1", name: "Echovale Compact", governance: "council", color: "#e8a849", treasury: 145, culture_summary: "Cooperative valley settlement." }, { id: "c2", name: "Sunstone Traders", governance: "guild", color: "#60a5fa", treasury: 185, culture_summary: "Highland stone-cutters and caravan brokers." }], diplomacy: [{ a: "Echovale Compact", b: "Sunstone Traders", stance: "trade_pact", trust: 64, summary: "Seasonal stone-for-tools trade." }], regions: [{ id: "rg1", name: "Echovale Basin", biome: "meadow", climate: "temperate" }], discoveries: [{ id: "d1", name: "Layered Heirloom Beds", category: "agriculture", effect: "+15% food yield", discoverer: "Rowan Bramwell" }], families: [{ id: "f1", surname: "Vance" }, { id: "f2", surname: "Osei" }], family_links: [], legacies: [] };
  if (path.startsWith("/api/history")) return { events: state.events, weather_history: [{ season: w.season, condition: w.weather, temp_c: w.temperature_c, crop_modifier: w.crop_modifier }] };
  if (path === "/api/causality") return { nodes: [], edges: [] };
  if (path === "/api/universes") return { active_world_id: "w_sandbox", active_timeline_id: "tl_prime", worlds: [{ id: "w_sandbox", name: "Echovale (Browser Sandbox)" }], timelines: state.timelines, snapshots: [] };
  if (path === "/api/timelines/branch") { const id = `tl_${Date.now()}`; state.timelines.push({ id, name: body?.name ?? "Branch", day: w.day, season: w.season, weather: w.weather, state_hash: "sandbox-br" }); return { id }; }
  if (path.startsWith("/api/timelines/compare")) return { timeline_a: { name: "Prime", day: w.day, weather: w.weather, avg_trust: 64, buildings_count: 2, discoveries_count: 1, events_count: state.events.length }, timeline_b: { name: "Branch", day: w.day, weather: "drought", avg_trust: 61, buildings_count: 2, discoveries_count: 1, events_count: state.events.length + 1 }, deltas: { avg_trust_delta: -3, buildings_delta: 0, discoveries_delta: 0, events_delta: 1 } };
  if (path === "/api/godmode/intervene") {
    if (body?.action_type === "set_weather") w.weather = body.parameters.weather;
    return { ok: true, summary: `Sandbox updated (${body?.action_type}).`, world: standaloneSnapshot() };
  }
  if (path === "/api/godmode/logs") return { logs: [], secrets: w.residents.map((r, i) => ({ id: i + 1, owner: r.name, title: "Private Note", content: `Focus on ${r.short_term_goal}`, disclosed: false })) };
  if (path === "/api/experiments") return { experiments: [] };
  if (path === "/api/research") return { reports: state.reports, hypotheses: [] };
  if (path.startsWith("/api/research/generate")) {
    const rep = { id: `rep_${Date.now()}`, title: `Echovale Overview Report — Day ${w.day}`, summary: `Browser sandbox snapshot of ${w.residents.length} residents.`, findings: [{ kind: "observation", text: `Weather is ${w.weather} (${w.season}), crop modifier x${w.crop_modifier}.` }], recommendations: ["Connect a deployed FastAPI backend via VITE_API_BASE for persistent SQLAlchemy storage and multi-model AI."] };
    state.reports.unshift(rep);
    return rep;
  }
  if (path === "/api/ai/profiles") return { profiles: [{ id: "prof_default", name: "Primary Decision Model", role: "decision", api_base_url: "", api_key_set: false, api_key_hint: "", model_name: "", enabled: false }], logs: [] };
  // Expansion routes (/api/ext/*)
  if (path === "/api/ext/perception") return { observations: w.residents.slice(0, 4).map((r, i) => ({ id: `o${i}`, observer: r.name, mode: "witnessed", interpretation: `Noticed ${w.weather} conditions in ${r.current_location}.`, reliability: 0.92 })), beliefs: w.residents.slice(0, 4).map((r, i) => ({ id: `b${i}`, character: r.name, status: "witnessed", confidence: 0.9, statement: `Echovale weather is currently ${w.weather}.` })) };
  if (path === "/api/ext/plans") return { plans: state.plans };
  if (path === "/api/ext/governance") return { profiles: [{ civ_id: "c1", civ: "Echovale Compact", system_type: "council", leader: "Aria Lindholm", approval: 72, stability: 76 }], proposals: state.proposals, laws: [{ id: "l1", title: "Commons Pantry Reserve", compliance: 0.88 }] };
  if (path === "/api/ext/diplomacy") return { agreements: [], negotiations: [], treaties: [{ id: "tr1", type: "trade_pact", status: "active" }] };
  if (path === "/api/ext/ecology") return { regions: [{ region: "Echovale Basin", forest_cover: 74, soil_fertility: 84, biomass: 76, water_quality: 88, balance: 80.5 }], wildlife: [{ region: "Echovale Basin", species: "Valley Deer", role: "herbivore", population: 40, capacity: 120 }] };
  if (path === "/api/ext/infrastructure") return { nodes: [{ id: "i1", name: "Brook Arched Bridge", condition: 82, status: "operational" }, { id: "i2", name: "Market Cobble Lane", condition: 86, status: "operational" }], routes: [{ id: "r1", name: "Farm-to-Market Route", quality: 0.85, travel_cost: 1.0, bottleneck: 0.15 }], shipments: [] };
  if (path === "/api/ext/migrations") return { migrations: [] };
  if (path === "/api/ext/workshop/templates") return { templates: [{ id: "tpl1", name: "Balanced Valley (Echovale Classic)", version: "1.0.0", description: "Temperate meadow valley with 8 founders." }, { id: "tpl2", name: "Harsh Frontier Highlands", version: "1.0.0", description: "Scarcity plateau with CHAOTIC rivalries." }] };
  if (path === "/api/ext/decisions") return { decisions: w.residents.slice(0, 6).map((r, i) => ({ id: `d${i}`, character: r.name, selected_action: r.current_activity, validation_passed: true, source: "deterministic", rationale_summary: r.intent_summary, available_actions: ["work", "eat", "socialize", "rest"] })) };
  if (path === "/api/ext/resilience") return { latest: { overall: 78.4, food_buffer: 82, infra: 84, social: 66, ecology: 80.5 }, crises: [] };
  if (path === "/api/ext/conflict/overview") return { preset: { preset: state.preset, personal_freq: 0.45, lethality: 0.15, war_likelihood: 0.25, peace_prob: 0.58 }, emotions: w.residents.map((r) => ({ id: r.id, name: r.name, emotions: { anger: 6, fear: 8, happiness: 70, sadness: 10, jealousy: 4, pride: 36, shame: 4, guilt: 4, gratitude: 32, affection: 36, hatred: 2, loyalty: 58, resentment: 5, grief: 0, excitement: 34, hope: 64, despair: 4, suspicion: 10, courage: 56, frustration: 8 } })), triggers: [], conflicts: state.conflicts, encounters: [], injuries: [], factions: [{ id: "f1", name: "Hearth Stewards", ideology: "stewardship", leader: "Elias Vance", influence: 54, members: 4, grievance: "Protect craft quality and pantry reserves." }, { id: "f2", name: "Valley Trade Guild", ideology: "expansion", leader: "Mira Osei", influence: 46, members: 4, grievance: "Expand caravans and production." }], military: [{ name: "Echovale Wardens", readiness: 58, morale: 74, supply: 78 }], wars: state.wars, battles: [], memorials: [] };
  if (path.startsWith("/api/ext/conflict/preset/")) { state.preset = path.split("/").pop() as any; return { preset: state.preset }; }
  if (path === "/api/ext/justice") return { crimes: [], cases: [], reputations: w.residents.map((r) => ({ character: r.name, trustworthiness: 68, popularity: 62 })), reconciliations: [] };
  if (path === "/api/ext/story-director") return { events: [{ id: "sd1", pattern: "faction_competition", title: "Competing Visions for Echovale", rationale: "Hearth Stewards (54%) and Valley Trade Guild (46%) vie for influence." }] };
  return { ok: true };
}
