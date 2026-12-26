"""Initial seed builder populating all 59 normalized tables for a fresh Echovale universe."""
from __future__ import annotations

import uuid
from sqlalchemy.orm import Session

from app.database.models import (
    AIProviderProfileRow,
    BuildingRow,
    BusinessRow,
    CharacterEmotionRow,
    CharacterGoalRow,
    CharacterKnowledgeRow,
    CharacterLifeEventRow,
    CharacterMemoryRow,
    CharacterNeedRow,
    CharacterRelationshipRow,
    CharacterRow,
    CharacterSecretRow,
    CharacterSkillRow,
    CharacterTraitRow,
    CivilizationMemberRow,
    CivilizationRow,
    DiplomacyRow,
    DiscoveryRow,
    FamilyRelationshipRow,
    FamilyRow,
    InventoryRow,
    LanguageTermRow,
    LocationRow,
    MemorySummaryRow,
    ProfessionRow,
    PropertyOwnershipRow,
    PropertyRow,
    ResourceTypeRow,
    RumorRow,
    RumorVersionRow,
    SkillDefinitionRow,
    TerritoryRow,
    TimelineRow,
    TraditionRow,
    WeatherHistoryRow,
    WorldRegionRow,
    WorldRow,
    WorldRuleRow,
)
from app.simulation.world_data import CORE_LOCATIONS

RESOURCE_DEFS = [
    ("food", "Food", "crates", 4.0, "essential"),
    ("wood", "Wood", "logs", 3.5, "material"),
    ("stone", "Stone", "blocks", 5.0, "material"),
    ("currency", "Currency", "crowns", 1.0, "currency"),
    ("tools", "Tools", "sets", 14.0, "crafted"),
    ("clothing", "Clothing", "bolts", 9.0, "crafted"),
    ("building_materials", "Building Materials", "kits", 11.0, "material"),
]

SKILL_DEFS = [
    ("invention", "Invention", "science", "Designing clockwork, mechanisms, and applied solutions."),
    ("commerce", "Commerce", "economy", "Trading, pricing, negotiation, and ledger management."),
    ("farming", "Farming", "agriculture", "Cultivating crops, soil care, and irrigation."),
    ("research", "Research", "science", "Documenting patterns, testing hypotheses, and cataloging lore."),
    ("building", "Building", "craft", "Carpentry, masonry, and structural planning."),
    ("cooking", "Cooking", "domestic", "Baking loaves, preserving harvests, and feeding neighbors."),
    ("gathering", "Gathering", "nature", "Foraging timber, stone, wild herbs, and scouting trails."),
    ("crafting", "Crafting", "craft", "Forging tools, weaving garments, and shaping hardware."),
]

PROFESSION_DEFS = [
    ("Inventor", "Inventor", "invention", "workshop", "Improves Echovale tools, lighting, and mechanisms."),
    ("Merchant", "Merchant", "commerce", "marketplace", "Coordinates trade, market prices, and caravans."),
    ("Farmer", "Farmer", "farming", "gardens", "Tends raised beds, seasonal harvests, and soil health."),
    ("Researcher", "Researcher", "research", "guild_hall", "Tracks village records, discoveries, and weather lore."),
    ("Builder", "Builder", "building", "workshop", "Constructs and maintains cottages, docks, and towers."),
    ("Cook", "Cook", "cooking", "marketplace", "Prepares hearth meals and brings neighbors together."),
    ("Gatherer", "Gatherer", "gathering", "bridge_dock", "Collects wood, stone, and scouts outer valley ridges."),
    ("Craftsman", "Craftsman", "crafting", "workshop", "Forges iron tools, sturdy clothing, and hardware."),
]

# The 8 Official Echovale Characters (Section 15)
INITIAL_CHARACTERS = [
    {
        "key": "elias", "name": "Elias Vance", "profession": "Inventor", "home": "residential", "work": "workshop",
        "pos": (8.4, 0.0, -4.8), "age_days": 9490, "currency": 34.0, "surname": "Vance",
        "bio": "A tireless horologist wearing brass goggles who builds wind-driven chimes, rain gauges, and practical village contraptions.",
        "traits": {"curiosity": 0.94, "sociability": 0.56, "empathy": 0.62, "conscientiousness": 0.76, "independence": 0.78, "risk_tolerance": 0.70, "honesty": 0.74, "ambition": 0.86},
        "values": ["ingenuity", "precision", "progress"],
        "motivations": ["Solve practical problems", "Restore the Clock Hall chime", "Earn civic legacy"],
        "short_goal": "Calibrate the brass rain-vane prototype for the workshop roof",
        "long_goal": "Build an automated storm-warning and lantern network for Echovale",
        "skill": ("invention", 4),
        "appearance": {"skin": "#eabfa0", "hair": "#4b3222", "primary_color": "#5c3d2e", "secondary_color": "#3b261b", "accent_color": "#d9a441", "hat_style": "tophat_goggles", "prop_style": "wrench", "height_scale": 1.02, "has_beard": False},
        "secret": ("discovery", "Unfinished Blueprint", "Discovered a way to harness brook pressure for a flour mill gear, but fears announcing it before testing the axle."),
    },
    {
        "key": "mira", "name": "Mira Osei", "profession": "Merchant", "home": "marketplace", "work": "marketplace",
        "pos": (-6.8, 0.0, -5.5), "age_days": 8760, "currency": 62.0, "surname": "Osei",
        "bio": "A shrewd yet warm trader managing Echovale's supply pricing, market awning, and links with distant valley settlements.",
        "traits": {"curiosity": 0.66, "sociability": 0.92, "empathy": 0.68, "conscientiousness": 0.82, "independence": 0.58, "risk_tolerance": 0.68, "honesty": 0.62, "ambition": 0.88},
        "values": ["prosperity", "fair_trade", "hospitality"],
        "motivations": ["Grow thriving market trade", "Anticipate shortages early", "Build lasting alliances"],
        "short_goal": "Balance morning prices across food, wood, and crafted tools",
        "long_goal": "Establish a permanent valley trade charter with Sunstone Ridge",
        "skill": ("commerce", 4),
        "appearance": {"skin": "#6f452d", "hair": "#1c1614", "primary_color": "#295ea3", "secondary_color": "#1d3c66", "accent_color": "#eab308", "hat_style": "headband", "prop_style": "satchel", "height_scale": 0.99, "has_beard": False},
        "secret": ("business", "Hidden Caravan Offer", "Received an unverified note offering high coin for extra tools if Echovale opens trade past the brook."),
    },
    {
        "key": "rowan", "name": "Rowan Bramwell", "profession": "Farmer", "home": "gardens", "work": "gardens",
        "pos": (11.2, 0.0, 9.2), "age_days": 14600, "currency": 28.0, "surname": "Bramwell",
        "bio": "Patient silver-bearded steward of Echovale's raised beds, heirloom seeds, and seasonal planting lore.",
        "traits": {"curiosity": 0.72, "sociability": 0.54, "empathy": 0.90, "conscientiousness": 0.88, "independence": 0.64, "risk_tolerance": 0.28, "honesty": 0.92, "ambition": 0.42},
        "values": ["stewardship", "patience", "community"],
        "motivations": ["Keep everyone fed through droughts", "Protect heirloom crops", "Mentor younger hands"],
        "short_goal": "Check raised bed soil moisture and rotate herb rows",
        "long_goal": "Preserve three hardy seed strains resilient to any season",
        "skill": ("farming", 5),
        "appearance": {"skin": "#d8b093", "hair": "#d9dde2", "primary_color": "#4b6344", "secondary_color": "#6e5339", "accent_color": "#c69c59", "hat_style": "wide_brim", "prop_style": "staff", "height_scale": 0.98, "has_beard": True},
        "secret": ("promise", "Emergency Seed Cache", "Maintains a sealed clay jar of winter wheat seeds under the garden cottage hearth for severe droughts."),
    },
    {
        "key": "aria", "name": "Aria Lindholm", "profession": "Researcher", "home": "residential", "work": "guild_hall",
        "pos": (0.0, 0.0, -8.6), "age_days": 8395, "currency": 24.0, "surname": "Lindholm",
        "bio": "Thoughtful chronicler and natural scientist cataloging weather cycles, herbal remedies, and village history at Clock Hall.",
        "traits": {"curiosity": 0.96, "sociability": 0.60, "empathy": 0.80, "conscientiousness": 0.86, "independence": 0.72, "risk_tolerance": 0.38, "honesty": 0.90, "ambition": 0.74},
        "values": ["truth", "knowledge", "continuity"],
        "motivations": ["Document Echovale accurately", "Verify rumors before repeating", "Unlock discoveries"],
        "short_goal": "Compare brook level readings against seasonal rainfall records",
        "long_goal": "Compile the definitive Echovale Almanac for future generations",
        "skill": ("research", 4),
        "appearance": {"skin": "#efd2c2", "hair": "#c8a96e", "primary_color": "#475573", "secondary_color": "#e5e0d5", "accent_color": "#a78bfa", "hat_style": "scholar_beret", "prop_style": "scroll", "height_scale": 0.98, "has_beard": False},
        "secret": ("ambition", "Unsent Archive Letter", "Suspects an older boundary cairn north of Clock Hall predates Echovale's founding."),
    },
    {
        "key": "theo", "name": "Theo Mercer", "profession": "Builder", "home": "residential", "work": "town_square",
        "pos": (2.2, 0.0, 4.9), "age_days": 7665, "currency": 22.0, "surname": "Mercer",
        "bio": "Energetic carpenter and mason proud of every beam he raises, eager to turn blueprints into lasting landmarks.",
        "traits": {"curiosity": 0.68, "sociability": 0.78, "empathy": 0.76, "conscientiousness": 0.68, "independence": 0.44, "risk_tolerance": 0.72, "honesty": 0.78, "ambition": 0.76},
        "values": ["craftsmanship", "loyalty", "belonging"],
        "motivations": ["Build enduring village structures", "Earn Lyra's respect", "Support growing families"],
        "short_goal": "Inspect plaza benches and check timber joinery for a granary",
        "long_goal": "Lead construction of Echovale's first expanded neighborhood across the brook",
        "skill": ("building", 3),
        "appearance": {"skin": "#e6bc9c", "hair": "#9b6734", "primary_color": "#b67a31", "secondary_color": "#49535e", "accent_color": "#e2e8f0", "hat_style": "flat_cap", "prop_style": "mallet", "height_scale": 0.96, "has_beard": False},
        "secret": ("disagreement", "Silent Doubt", "Worries the old brook dock pilings are softening faster than anyone admits."),
    },
    {
        "key": "nora", "name": "Nora Solis", "profession": "Cook", "home": "marketplace", "work": "marketplace",
        "pos": (-8.8, 0.0, -4.0), "age_days": 9125, "currency": 30.0, "surname": "Solis",
        "bio": "Warmhearted baker and keeper of the hearth oven whose soups and loaves anchor Echovale's daily rhythm.",
        "traits": {"curiosity": 0.50, "sociability": 0.90, "empathy": 0.94, "conscientiousness": 0.84, "independence": 0.36, "risk_tolerance": 0.30, "honesty": 0.84, "ambition": 0.46},
        "values": ["care", "warmth", "tradition"],
        "motivations": ["Keep neighbors fed and comforted", "Host lantern feasts", "Preserve recipes"],
        "short_goal": "Bake a morning batch of herb loaves and spiced broth",
        "long_goal": "Turn the Marketplace hearth into a welcoming hall remembered for generations",
        "skill": ("cooking", 4),
        "appearance": {"skin": "#e6b79a", "hair": "#3b261d", "primary_color": "#b85a3a", "secondary_color": "#f3ece1", "accent_color": "#e8b86d", "hat_style": "chef_cap", "prop_style": "basket", "height_scale": 0.97, "has_beard": False},
        "secret": ("plan", "Surprise Festival Dish", "Quietly saving honey and dried berries to debut a founder's cake at the next gathering."),
    },
    {
        "key": "silas", "name": "Silas Takahashi", "profession": "Gatherer", "home": "residential", "work": "bridge_dock",
        "pos": (-12.0, 0.0, 3.2), "age_days": 8030, "currency": 19.0, "surname": "Takahashi",
        "bio": "Fearless scout and resource gatherer who tracks game trails, timber groves, and unexplored ridges beyond the brook.",
        "traits": {"curiosity": 0.92, "sociability": 0.46, "empathy": 0.56, "conscientiousness": 0.62, "independence": 0.92, "risk_tolerance": 0.88, "honesty": 0.72, "ambition": 0.68},
        "values": ["freedom", "readiness", "discovery"],
        "motivations": ["Chart outer biomes", "Supply timber and stone", "Spot distant travelers first"],
        "short_goal": "Survey the western brook bank for fallen seasoned timber",
        "long_goal": "Map every ridge and pass surrounding the Echovale basin",
        "skill": ("gathering", 4),
        "appearance": {"skin": "#ebd0b5", "hair": "#1c222e", "primary_color": "#1f6466", "secondary_color": "#2a343b", "accent_color": "#e0c078", "hat_style": "hood", "prop_style": "compass", "height_scale": 0.99, "has_beard": False},
        "secret": ("discovery", "Ridge Smoke Sighting", "Spotted faint campfire smoke across the northeastern highland ridge two dusks ago."),
    },
    {
        "key": "lyra", "name": "Lyra Flint", "profession": "Craftsman", "home": "workshop", "work": "workshop",
        "pos": (9.8, 0.0, -3.2), "age_days": 10220, "currency": 36.0, "surname": "Flint",
        "bio": "Steadfast smith and artisan crafting durable iron tools, storm lanterns, and weatherproof clothing.",
        "traits": {"curiosity": 0.48, "sociability": 0.44, "empathy": 0.54, "conscientiousness": 0.90, "independence": 0.82, "risk_tolerance": 0.54, "honesty": 0.88, "ambition": 0.66},
        "values": ["durability", "integrity", "mastery"],
        "motivations": ["Forge dependable tools", "Keep workshop reserves strong", "Mentor Theo carefully"],
        "short_goal": "Hammer iron hinges and sharpen felling axes for Silas",
        "long_goal": "Equip every household and expedition with masterwork tools",
        "skill": ("crafting", 5),
        "appearance": {"skin": "#dfa987", "hair": "#7a321d", "primary_color": "#35383e", "secondary_color": "#5c3824", "accent_color": "#d97706", "hat_style": "bandana", "prop_style": "hammer", "height_scale": 1.04, "has_beard": False},
        "secret": ("plan", "Masterwork Lantern", "Privately forging an engraved iron beacon to gift Elias once the Clock Hall chime rings cleanly."),
    },
]


def seed_reference_tables(sess: Session) -> None:
    """Seed global catalogue tables idempotently."""
    for key, label, unit, price, cat in RESOURCE_DEFS:
        if not sess.get(ResourceTypeRow, key):
            sess.add(ResourceTypeRow(key=key, label=label, unit=unit, base_price=price, category=cat))
    for key, name, cat, desc in SKILL_DEFS:
        if not sess.get(SkillDefinitionRow, key):
            sess.add(SkillDefinitionRow(key=key, name=name, category=cat, description=desc))
    for key, name, pskill, wloc, desc in PROFESSION_DEFS:
        if not sess.get(ProfessionRow, key):
            sess.add(ProfessionRow(key=key, name=name, primary_skill_key=pskill, work_location=wloc, description=desc))
    sess.flush()


def seed_fresh_universe(
    sess: Session,
    *,
    world_name: str = "Echovale",
    timeline_name: str = "Prime Timeline",
    seed: int = 42,
) -> tuple[WorldRow, TimelineRow]:
    seed_reference_tables(sess)

    wid = f"w_{uuid.uuid4().hex[:8]}"
    tid = f"tl_{uuid.uuid4().hex[:8]}"
    world = WorldRow(id=wid, name=world_name, description="Living artificial-life valley settlement.", seed=seed, active_timeline_id=tid)
    sess.add(world)
    sess.flush()
    tl = TimelineRow(
        id=tid, world_id=wid, name=timeline_name, status="running", speed=1, sim_tick=0,
        sim_time_min=480.0, next_event_seq=1, season="spring", weather="golden",
        temperature_c=18.5, wind_kph=7.0, rng_seed=seed,
    )
    sess.add(tl)
    sess.flush()

    # Rules
    for rk, rv, rd in [
        ("crop_growth_base", {"multiplier": 1.0}, "Base seasonal crop growth factor."),
        ("aging_days_per_year", {"days": 365}, "Simulation days per resident year."),
        ("ai_autonomy_enabled", {"enabled": True}, "Whether characters may schedule LLM reasoning when configured."),
        ("allow_rumor_distortion", {"enabled": True}, "Whether rumors mutate slightly during retellings."),
    ]:
        sess.add(WorldRuleRow(timeline_id=tid, rule_key=rk, value_json=rv, description=rd))

    # Home Region & Neighboring Valley Civilization Region
    reg_home = WorldRegionRow(
        id=f"reg_{tid}_home", timeline_id=tid, region_key="echovale_basin", name="Echovale Basin",
        biome="meadow", climate="temperate", center_x=0.0, center_z=0.0, radius=28.0,
        natural_resources_json={"food": 70, "wood": 60, "stone": 45}, explored=True,
        discovered_by_id="founding", discovered_sim_time=0.0, settlement_score=0.92,
    )
    reg_sun = WorldRegionRow(
        id=f"reg_{tid}_sun", timeline_id=tid, region_key="sunstone_outpost", name="Sunstone Terrace",
        biome="highland", climate="dry", center_x=36.0, center_z=-18.0, radius=18.0,
        natural_resources_json={"stone": 95, "building_materials": 30}, explored=True,
        discovered_by_id="silas", discovered_sim_time=0.0, settlement_score=0.68,
    )
    sess.add_all([reg_home, reg_sun])
    sess.flush()

    # Locations
    for loc in CORE_LOCATIONS:
        sess.add(LocationRow(
            id=f"loc_{tid}_{loc['key']}", timeline_id=tid, region_id=reg_home.id,
            loc_key=loc["key"], name=loc["name"], category=loc["category"], description=loc["description"],
            x=loc["x"], y=loc["y"], z=loc["z"], indoor=loc["indoor"], shelter_quality=loc["shelter_quality"],
            stand_spots_json=loc["stand_spots"],
        ))

    # Two Civilizations (Echovale Compact + neighboring Sunstone Guild for real diplomacy & trade!)
    civ_echo = CivilizationRow(
        id=f"civ_{tid}_echo", timeline_id=tid, civ_key="echovale", name="Echovale Compact",
        governance="artisan council", color="#e8a849", motto="Craft, Record, Endure",
        treasury=140.0, culture_summary="Cooperative valley settlement valuing shared meals, sturdy craft, and careful record-keeping.",
        founded_sim_time=0.0,
    )
    civ_sun = CivilizationRow(
        id=f"civ_{tid}_sun", timeline_id=tid, civ_key="sunstone", name="Sunstone Traders",
        governance="merchant guild", color="#60a5fa", motto="Stone Travels Far",
        treasury=185.0, culture_summary="Highland stone-cutters and caravan brokers seeking timber and tools.",
        founded_sim_time=0.0,
    )
    sess.add_all([civ_echo, civ_sun])
    sess.flush()

    sess.add_all([
        TerritoryRow(id=f"ter_{tid}_echo", civilization_id=civ_echo.id, region_id=reg_home.id, control_strength=1.0),
        TerritoryRow(id=f"ter_{tid}_sun", civilization_id=civ_sun.id, region_id=reg_sun.id, control_strength=0.8),
        DiplomacyRow(
            timeline_id=tid, civ_a_id=civ_echo.id, civ_b_id=civ_sun.id,
            stance="trade_pact", trust=64.0, trade_agreement=True, knowledge_exchange=False,
            last_event_summary="Seasonal agreement trading highland stone blocks for Echovale tools.",
        ),
    ])

    # Shared World Inventory (7 resources)
    initial_stock = [
        ("food", 78.0, 220.0, 4.0),
        ("wood", 64.0, 200.0, 3.5),
        ("stone", 48.0, 180.0, 5.0),
        ("currency", 140.0, 1000.0, 1.0),
        ("tools", 18.0, 80.0, 14.0),
        ("clothing", 16.0, 80.0, 9.0),
        ("building_materials", 24.0, 120.0, 11.0),
    ]
    for rkey, qty, cap, price in initial_stock:
        sess.add(InventoryRow(
            timeline_id=tid, owner_type="world", owner_id=wid, resource_key=rkey,
            quantity=qty, max_capacity=cap, market_price=price,
        ))

    # Families & Characters
    fam_map: dict[str, FamilyRow] = {}
    char_map: dict[str, CharacterRow] = {}
    for c in INITIAL_CHARACTERS:
        sn = c["surname"]
        if sn not in fam_map:
            fam = FamilyRow(id=f"fam_{tid}_{sn.lower()}", timeline_id=tid, surname=sn, founded_sim_time=0.0, motto="Roots run deep in the basin.")
            fam_map[sn] = fam
            sess.add(fam)
    sess.flush()

    for c in INITIAL_CHARACTERS:
        cid = f"ch_{tid}_{c['key']}"
        ch = CharacterRow(
            id=cid, timeline_id=tid, char_key=c["key"], name=c["name"], profession=c["profession"],
            bio=c["bio"], civilization_id=civ_echo.id, home_location=c["home"], work_location=c["work"],
            current_location=c["work"], pos_x=c["pos"][0], pos_y=c["pos"][1], pos_z=c["pos"][2],
            current_activity="work", activity_label=c["short_goal"][:90], action_remaining_min=16.0,
            intent_summary=f"Beginning morning duties as {c['profession']}.",
            age_days=c["age_days"], life_stage="adult", is_alive=True, currency=c["currency"],
            appearance_json=c["appearance"], personal_values_json=c["values"],
            motivations_json=c["motivations"], expectations_json={"community_trust": 0.7},
            family_id=fam_map[c["surname"]].id, created_sim_time=0.0,
        )
        char_map[c["key"]] = ch
        sess.add(ch)
        sess.flush()

        t = c["traits"]
        sess.add(CharacterTraitRow(character_id=cid, **t))
        sess.add(CharacterNeedRow(character_id=cid, hunger=18.0 + (hash(c["key"]) % 14), energy=82.0, social=60.0 + (hash(c["key"]) % 16), shelter=92.0, purpose=74.0))
        sess.add(CharacterEmotionRow(
            character_id=cid, happiness=66.0, sadness=10.0, frustration=8.0, fear=8.0,
            excitement=42.0 if t["curiosity"] > 0.7 else 28.0,
            curiosity_state=round(t["curiosity"] * 90, 1), belonging=65.0, achievement=48.0,
            security=74.0, autonomy=round(t["independence"] * 85, 1), dominant_mood="inspired" if t["curiosity"] > 0.8 else "content",
        ))
        sess.add(CharacterGoalRow(timeline_id=tid, character_id=cid, horizon="short", description=c["short_goal"], priority=7))
        sess.add(CharacterGoalRow(timeline_id=tid, character_id=cid, horizon="long", description=c["long_goal"], priority=9))
        sk_key, sk_lvl = c["skill"]
        sess.add(CharacterSkillRow(character_id=cid, skill_key=sk_key, level=sk_lvl, xp=sk_lvl * 30.0))
        sess.add(CivilizationMemberRow(civilization_id=civ_echo.id, character_id=cid, role="council" if c["key"] in ("elias", "mira", "rowan", "aria") else "citizen"))

        scat, stitle, scontent = c["secret"]
        sess.add(CharacterSecretRow(
            timeline_id=tid, owner_character_id=cid, category=scat, title=stitle, content=scontent,
            sensitivity=7, known_by_json=[cid], disclosed=False, created_sim_time=0.0,
        ))

        mem_text = f"Started the spring season focusing on: {c['short_goal']}"
        sess.add(CharacterMemoryRow(
            timeline_id=tid, character_id=cid, event_type="observation", summary=mem_text,
            participants_json=[cid], related_location_id=c["work"], importance=6,
            emotional_significance=0.45, confidence=0.95, memory_strength=1.0,
            created_sim_time=440.0, last_recall_sim_time=440.0,
        ))
        sess.add(MemorySummaryRow(character_id=cid, summary_text=mem_text, key_promises_json=[], updated_sim_time=440.0, memory_count_at_update=1))
        sess.add(CharacterLifeEventRow(timeline_id=tid, character_id=cid, sim_time_min=0.0, event_type="settled", summary=f"Established role as Echovale {c['profession']}."))

    # Add a foundational sibling bond (family separate from friendships!)
    sess.add(FamilyRelationshipRow(
        timeline_id=tid, family_id=fam_map["Mercer"].id,
        from_character_id=char_map["theo"].id, to_character_id=char_map["aria"].id, relation_type="partner",
    ))

    # Directional relationships (friendships, alliances, mild rivalry)
    pair_presets: dict[tuple[str, str], tuple[float, float, float, float, float, float, str, str]] = {
        ("elias", "lyra"): (82, 74, 86, 88, 6, 48, "ally", "Shared workshop through two winters fixing the forge bellows."),
        ("lyra", "elias"): (78, 68, 86, 84, 8, 42, "ally", "Respects Elias's designs even when brass sparks scatter."),
        ("mira", "nora"): (86, 90, 88, 82, 4, 52, "close_friend", "Co-host the Marketplace awning every spring."),
        ("nora", "mira"): (88, 92, 88, 80, 4, 56, "close_friend", "Relies on Mira for spices and bright morning talk."),
        ("rowan", "aria"): (84, 80, 76, 88, 3, 45, "ally", "Documented heirloom chamomile and alpine herbs together."),
        ("aria", "rowan"): (88, 84, 76, 92, 2, 54, "ally", "Studies crop cycles under Rowan's guidance."),
        ("theo", "lyra"): (72, 68, 66, 90, 8, 44, "friend", "Hopes to earn Lyra's full nod as a master builder."),
        ("lyra", "theo"): (60, 62, 66, 56, 14, 24, "acquaintance", "Wishes Theo double-checked measurements before hammering."),
        ("mira", "elias"): (56, 52, 58, 66, 26, 14, "rival", "Mira presses for quicker commissions while Elias guards perfection."),
        ("elias", "mira"): (52, 48, 58, 62, 30, 12, "rival", "Dislikes rushing delicate clockwork for caravan deadlines."),
        ("silas", "aria"): (76, 72, 64, 82, 5, 36, "friend", "Brings valley ridge sketches straight to Clock Hall."),
        ("aria", "silas"): (78, 74, 64, 84, 6, 38, "friend", "Relies on Silas's firsthand field notes."),
    }
    keys = [c["key"] for c in INITIAL_CHARACTERS]
    for ka in keys:
        for kb in keys:
            if ka == kb:
                continue
            if (ka, kb) in pair_presets:
                tr, af, fa, re_, su, gr, lbl, note = pair_presets[(ka, kb)]
                exps = [{"sim_time": 360.0, "day": 0, "summary": note, "impact": 0.5}]
                cnt = 2
            else:
                tr, af, fa, re_, su, gr, lbl, exps, cnt = 52.0, 52.0, 36.0, 52.0, 10.0, 15.0, "acquaintance", [], 0
            sess.add(CharacterRelationshipRow(
                timeline_id=tid, from_character_id=char_map[ka].id, to_character_id=char_map[kb].id,
                trust=tr, affinity=af, familiarity=fa, respect=re_, suspicion=su, gratitude=gr,
                label=lbl, shared_experiences_count=cnt, recent_experiences_json=exps,
                last_interaction_sim_time=360.0 if exps else 0.0,
            ))

    # Businesses & Property Ownership
    biz_bake = BusinessRow(
        id=f"biz_{tid}_bakery", timeline_id=tid, name="Hearth & Awning Bakery", business_type="bakery",
        owner_character_id=char_map["nora"].id, location_id="marketplace", treasury=55.0,
        produces_resource="food", employees_json=[char_map["nora"].id, char_map["mira"].id], suppliers_json=[char_map["rowan"].id],
    )
    biz_forge = BusinessRow(
        id=f"biz_{tid}_forge", timeline_id=tid, name="Flint & Gearworks", business_type="workshop",
        owner_character_id=char_map["lyra"].id, location_id="workshop", treasury=64.0,
        produces_resource="tools", employees_json=[char_map["lyra"].id, char_map["elias"].id], suppliers_json=[char_map["silas"].id],
    )
    biz_farm = BusinessRow(
        id=f"biz_{tid}_farm", timeline_id=tid, name="Bramwell Heirloom Beds", business_type="farmland",
        owner_character_id=char_map["rowan"].id, location_id="gardens", treasury=42.0,
        produces_resource="food", employees_json=[char_map["rowan"].id], suppliers_json=[],
    )
    sess.add_all([biz_bake, biz_forge, biz_farm])

    for pkey, pname, ptype, loc, val, owner in [
        ("prop_bakery", "Bakery Cottage", "shop", "marketplace", 120.0, "nora"),
        ("prop_workshop", "Forge & Tinker Yard", "workshop", "workshop", 135.0, "lyra"),
        ("prop_gardens", "Heirloom Garden Plots", "farmland", "gardens", 110.0, "rowan"),
        ("prop_guild", "Clock Hall Commons", "commercial", "guild_hall", 200.0, "aria"),
    ]:
        pid = f"{pkey}_{tid}"
        sess.add(PropertyRow(id=pid, timeline_id=tid, name=pname, property_type=ptype, location_id=loc, estimated_value=val))
        sess.flush()
        sess.add(PropertyOwnershipRow(property_id=pid, owner_character_id=char_map[owner].id, share_pct=100.0))

    # Founding Buildings
    for bkey, btype, bname, loc, owner, bx, bz, note in [
        ("bld_hall", "civic", "Clock Hall", "guild_hall", "aria", 0.0, -14.2, "Heart of Echovale records and council decisions."),
        ("bld_work", "workshop", "Tinker & Forge Workshop", "workshop", "lyra", 13.2, -7.2, "Built to house anvil, forge, and clockwork bench."),
        ("bld_market", "shop", "Bakery & Market", "marketplace", "mira", -10.4, -9.0, "Terracotta hearth bakery opening onto the square."),
        ("bld_bot", "cottage", "Botanist House", "gardens", "rowan", 15.8, 11.4, "Moss-roofed home overlooking raised garden beds."),
    ]:
        sess.add(BuildingRow(
            id=f"{bkey}_{tid}", timeline_id=tid, building_type=btype, name=bname, location_id=loc,
            owner_id=char_map[owner].id, pos_x=bx, pos_z=bz, built_sim_time=0.0, historical_note=note,
        ))

    # Initial Rumor, Tradition, Emergent Language & Discovery
    rumor = RumorRow(
        id=f"rum_{tid}_smoke", timeline_id=tid, origin_character_id=char_map["silas"].id,
        subject_character_id=None, original_claim="Campfire smoke drifted across the highland ridge two dusks ago.",
        truth_value=0.85, topic="valley", spread_count=1, created_sim_time=430.0,
    )
    sess.add(rumor)
    sess.flush()
    sess.add(RumorVersionRow(rumor_id=rumor.id, version_num=1, claim_text=rumor.original_claim, distortion_level=0.0, created_by_id=char_map["silas"].id))

    for term, meaning, cat, orig in [
        ("Sunturn", "Midday bell chime when everyone checks the square board", "greeting", "elias"),
        ("Hearth-share", "Leaving one extra warm loaf for a tired neighbor", "cultural", "nora"),
        ("Dry-stone", "Weather-tested ridge granite hauled from Sunstone", "profession", "silas"),
    ]:
        sess.add(LanguageTermRow(timeline_id=tid, term=term, meaning=meaning, category=cat, origin_character_id=char_map[orig].id, adoption_count=3))

    sess.add(TraditionRow(
        id=f"trd_{tid}_lantern", timeline_id=tid, civilization_id=civ_echo.id,
        name="First-Rain Lanterns", category="festival",
        description="Whenever spring rain sweeps the valley, villagers light brass lamps around the singing fountain.",
        origin_summary="Started after Rowan and Elias finished the first storm-proof lamp.",
        adoption_rate=0.78, times_observed=2,
    ))

    disc = DiscoveryRow(
        id=f"dsc_{tid}_compost", timeline_id=tid, civilization_id=civ_echo.id,
        key="raised_bed_compost", name="Layered Heirloom Beds", category="agriculture",
        description="Raised timber frames lined with leaf mulch stabilize spring yields.",
        discoverer_id=char_map["rowan"].id, effect_summary="+15% garden food output", discovered_sim_time=0.0,
    )
    sess.add(disc)
    sess.flush()
    sess.add(CharacterKnowledgeRow(
        timeline_id=tid, character_id=char_map["rowan"].id, knowledge_key="raised_bed_compost",
        category="discovery", confidence=1.0, learned_from_id=char_map["rowan"].id,
    ))

    sess.add(WeatherHistoryRow(
        timeline_id=tid, sim_time_min=480.0, season="spring", condition="golden",
        temperature_c=18.5, wind_kph=7.0, crop_modifier=1.05,
    ))

    # Default unconfigured AI provider profile (multi-model ready!)
    if not sess.query(AIProviderProfileRow).first():
        for pid, pname, role, is_def in [
            ("prof_default", "Primary Decision Model", "decision", True),
            ("prof_chat", "Conversation Model", "conversation", False),
            ("prof_research", "Research Analyst Model", "research", False),
        ]:
            sess.add(AIProviderProfileRow(
                id=pid, name=pname, role=role, api_base_url="", api_key="", model_name="",
                temperature=0.7 if role != "research" else 0.4, max_tokens=360 if role != "research" else 560,
                enabled=False, is_default=is_def,
            ))

    sess.flush()
    return world, tl
