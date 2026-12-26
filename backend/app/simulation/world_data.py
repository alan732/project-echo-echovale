"""Echovale geography, navigation graph, building catalogue, and procedural region templates."""
from __future__ import annotations

import math

CORE_LOCATIONS = [
    {
        "key": "town_square",
        "name": "Town Square",
        "category": "plaza",
        "description": "Cobblestone heart of Echovale around the singing fountain, benches, and notice board.",
        "x": 0.0, "y": 0.0, "z": 0.0,
        "indoor": False, "shelter_quality": 0.2,
        "cam_pos": {"x": 16.5, "y": 13.5, "z": 18.5},
        "cam_target": {"x": 0.0, "y": 1.8, "z": -1.5},
        "stand_spots": [
            {"x": 4.8, "y": 0.0, "z": 1.4},
            {"x": -4.8, "y": 0.0, "z": 1.2},
            {"x": 2.2, "y": 0.0, "z": 4.9},
            {"x": -2.2, "y": 0.0, "z": 4.9},
            {"x": 3.8, "y": 0.0, "z": -3.6},
            {"x": -3.8, "y": 0.0, "z": -3.6},
            {"x": 0.0, "y": 0.0, "z": 5.8},
            {"x": 0.0, "y": 0.0, "z": -5.5},
        ],
    },
    {
        "key": "guild_hall",
        "name": "Clock Hall",
        "category": "civic",
        "description": "Timbered council hall and clock tower where Echovale archives, hypotheses, and treaties are kept.",
        "x": 0.0, "y": 0.0, "z": -14.2,
        "indoor": True, "shelter_quality": 1.0,
        "cam_pos": {"x": 11.5, "y": 11.0, "z": -1.0},
        "cam_target": {"x": 0.0, "y": 3.0, "z": -13.5},
        "stand_spots": [
            {"x": -1.4, "y": 0.0, "z": -8.6},
            {"x": 1.4, "y": 0.0, "z": -8.6},
            {"x": 0.0, "y": 0.0, "z": -7.5},
            {"x": 3.0, "y": 0.0, "z": -9.2},
        ],
    },
    {
        "key": "workshop",
        "name": "Workshop",
        "category": "craft",
        "description": "Inventor bench, stone forge hearth, anvil, and carpentry yard shared by Elias, Lyra, and Theo.",
        "x": 13.0, "y": 0.0, "z": -7.0,
        "indoor": True, "shelter_quality": 0.95,
        "cam_pos": {"x": 21.0, "y": 9.5, "z": 5.5},
        "cam_target": {"x": 12.5, "y": 1.5, "z": -6.5},
        "stand_spots": [
            {"x": 8.4, "y": 0.0, "z": -4.8},
            {"x": 9.8, "y": 0.0, "z": -3.2},
            {"x": 7.8, "y": 0.0, "z": -7.2},
            {"x": 11.2, "y": 0.0, "z": -2.2},
        ],
    },
    {
        "key": "marketplace",
        "name": "Marketplace",
        "category": "commerce",
        "description": "Terracotta bakery and trading awning run by Mira and Nora with hearth loaves, spices, and ledgers.",
        "x": -10.2, "y": 0.0, "z": -8.8,
        "indoor": True, "shelter_quality": 0.9,
        "cam_pos": {"x": 0.0, "y": 9.5, "z": 2.5},
        "cam_target": {"x": -9.6, "y": 1.5, "z": -8.2},
        "stand_spots": [
            {"x": -6.8, "y": 0.0, "z": -5.5},
            {"x": -8.8, "y": 0.0, "z": -4.0},
            {"x": -5.2, "y": 0.0, "z": -7.0},
            {"x": -10.2, "y": 0.0, "z": -5.2},
        ],
    },
    {
        "key": "gardens",
        "name": "Gardens",
        "category": "agriculture",
        "description": "Raised timber beds of heirloom vegetables, herbs, pumpkins, and the mossy botanist cottage.",
        "x": 11.5, "y": 0.0, "z": 9.2,
        "indoor": False, "shelter_quality": 0.45,
        "cam_pos": {"x": 3.5, "y": 11.5, "z": 19.5},
        "cam_target": {"x": 11.8, "y": 0.9, "z": 9.8},
        "stand_spots": [
            {"x": 8.2, "y": 0.0, "z": 6.2},
            {"x": 11.6, "y": 0.0, "z": 5.8},
            {"x": 11.2, "y": 0.0, "z": 9.6},
            {"x": 7.8, "y": 0.0, "z": 10.2},
            {"x": 14.0, "y": 0.0, "z": 8.2},
        ],
    },
    {
        "key": "residential",
        "name": "Residential Area",
        "category": "residential",
        "description": "Quiet timber-framed cottages with flower boxes, slate-blue roofs, and cozy hearths.",
        "x": -3.2, "y": 0.0, "z": 12.6,
        "indoor": True, "shelter_quality": 1.0,
        "cam_pos": {"x": 8.5, "y": 10.0, "z": 23.5},
        "cam_target": {"x": -3.0, "y": 1.5, "z": 12.2},
        "stand_spots": [
            {"x": -5.8, "y": 0.0, "z": 8.8},
            {"x": 1.8, "y": 0.0, "z": 9.8},
            {"x": -2.2, "y": 0.0, "z": 9.4},
            {"x": 4.2, "y": 0.0, "z": 10.6},
        ],
    },
    {
        "key": "bridge_dock",
        "name": "Brook Bridge & Dock",
        "category": "nature",
        "description": "Arched stone bridge crossing the brook beside a wooden lantern dock and outer trailhead.",
        "x": -15.8, "y": 0.0, "z": 3.2,
        "indoor": False, "shelter_quality": 0.1,
        "cam_pos": {"x": -4.5, "y": 9.0, "z": 14.5},
        "cam_target": {"x": -16.0, "y": 0.6, "z": 3.0},
        "stand_spots": [
            {"x": -12.0, "y": 0.0, "z": 3.2},
            {"x": -15.6, "y": 0.75, "z": 3.2},
            {"x": -13.2, "y": 0.0, "z": -1.0},
            {"x": -19.6, "y": 0.0, "z": 3.2},
        ],
    },
]

LOCATIONS_BY_KEY = {loc["key"]: loc for loc in CORE_LOCATIONS}

WAYPOINTS: dict[str, tuple[float, float, float]] = {
    "sq_n": (0.0, 0.0, -5.5), "sq_ne": (3.9, 0.0, -3.9), "sq_e": (5.4, 0.0, 0.0), "sq_se": (4.0, 0.0, 4.0),
    "sq_s": (0.0, 0.0, 5.6), "sq_sw": (-4.0, 0.0, 3.9), "sq_w": (-5.4, 0.0, 0.0), "sq_nw": (-3.9, 0.0, -3.9),
    "gh_front": (0.0, 0.0, -8.6), "gh_l": (-2.2, 0.0, -8.4), "gh_r": (2.4, 0.0, -8.6),
    "ws_path": (7.0, 0.0, -3.6), "ws_yard": (8.8, 0.0, -4.8), "ws_anvil": (9.8, 0.0, -3.0), "ws_back": (7.8, 0.0, -7.2),
    "mk_path": (-5.8, 0.0, -4.8), "mk_front": (-7.4, 0.0, -5.2), "mk_west": (-9.4, 0.0, -4.2), "mk_east": (-5.0, 0.0, -7.2),
    "gd_entry": (6.8, 0.0, 5.2), "gd_nw": (8.2, 0.0, 6.2), "gd_ne": (11.6, 0.0, 5.8), "gd_center": (11.2, 0.0, 9.2),
    "gd_sw": (7.8, 0.0, 10.2), "gd_house": (14.0, 0.0, 8.2),
    "rs_north": (-1.6, 0.0, 8.6), "rs_west": (-5.6, 0.0, 8.8), "rs_east": (2.0, 0.0, 9.6), "rs_far_e": (4.6, 0.0, 10.0),
    "br_path": (-8.2, 0.0, 3.4), "br_east": (-12.0, 0.0, 3.2), "br_mid": (-15.6, 0.85, 3.2), "br_west": (-19.8, 0.0, 3.2),
    "dk_path": (-10.2, 0.0, -0.8), "dk_end": (-13.2, 0.0, -1.0),
}

WAYPOINT_EDGES: list[tuple[str, str]] = [
    ("sq_n", "sq_ne"), ("sq_ne", "sq_e"), ("sq_e", "sq_se"), ("sq_se", "sq_s"),
    ("sq_s", "sq_sw"), ("sq_sw", "sq_w"), ("sq_w", "sq_nw"), ("sq_nw", "sq_n"),
    ("sq_n", "gh_front"), ("gh_front", "gh_l"), ("gh_front", "gh_r"), ("gh_l", "mk_east"), ("gh_r", "ws_back"),
    ("sq_ne", "ws_path"), ("sq_e", "ws_path"), ("ws_path", "ws_yard"), ("ws_yard", "ws_anvil"),
    ("ws_yard", "ws_back"), ("ws_anvil", "gd_ne"),
    ("sq_nw", "mk_path"), ("mk_path", "mk_front"), ("mk_front", "mk_west"), ("mk_path", "mk_east"), ("mk_west", "dk_path"),
    ("sq_se", "gd_entry"), ("gd_entry", "gd_nw"), ("gd_nw", "gd_ne"), ("gd_nw", "gd_center"),
    ("gd_nw", "gd_sw"), ("gd_center", "gd_house"), ("gd_ne", "gd_center"), ("gd_sw", "rs_far_e"),
    ("sq_s", "rs_north"), ("rs_north", "rs_west"), ("rs_north", "rs_east"), ("rs_east", "rs_far_e"),
    ("sq_sw", "rs_west"), ("rs_west", "br_path"),
    ("sq_sw", "br_path"), ("sq_w", "br_path"), ("br_path", "br_east"), ("br_east", "br_mid"),
    ("br_mid", "br_west"), ("sq_w", "dk_path"), ("dk_path", "dk_end"), ("br_east", "dk_end"),
]

BUILDING_CATALOGUE: dict[str, dict] = {
    "granary": {
        "name": "Village Granary",
        "location_id": "gardens",
        "pos_x": 16.5, "pos_z": 2.5,
        "materials": {"wood": 18, "stone": 12, "building_materials": 8},
        "work_hours": 14.0,
        "description": "Raises food storage stability and preserves crops across droughts.",
    },
    "watchtower": {
        "name": "Brook Watchtower",
        "location_id": "bridge_dock",
        "pos_x": -21.5, "pos_z": 7.5,
        "materials": {"wood": 16, "stone": 18, "tools": 4},
        "work_hours": 16.0,
        "description": "Provides early warning for valley storms and expands scout visibility.",
    },
    "market_stall": {
        "name": "Timber Trading Annex",
        "location_id": "marketplace",
        "pos_x": -12.6, "pos_z": -13.2,
        "materials": {"wood": 14, "stone": 8, "building_materials": 6},
        "work_hours": 12.0,
        "description": "Supports higher trade throughput and inter-civilization caravans.",
    },
    "study_pavilion": {
        "name": "Starlight Study Pavilion",
        "location_id": "guild_hall",
        "pos_x": 8.4, "pos_z": -13.4,
        "materials": {"wood": 15, "stone": 14, "building_materials": 8, "tools": 3},
        "work_hours": 18.0,
        "description": "Boosts Aria and Elias's discovery and research progression.",
    },
    "cottage": {
        "name": "Newcomer Cottage",
        "location_id": "residential",
        "pos_x": -1.5, "pos_z": 18.5,
        "materials": {"wood": 20, "stone": 12, "building_materials": 10},
        "work_hours": 16.0,
        "description": "Adds housing capacity for growing families and migrants.",
    },
}

EXPANSION_REGION_TEMPLATES = [
    ("whispering_pines", "Whispering Pines Ridge", "forest", "cool", -34.0, -18.0, {"wood": 90, "stone": 25, "food": 18}),
    ("sunstone_quarry", "Sunstone Quarry Terrace", "highland", "dry", 34.0, -16.0, {"stone": 110, "building_materials": 35, "wood": 15}),
    ("amber_meadow", "Amber Meadow Flats", "meadow", "temperate", 32.0, 22.0, {"food": 85, "wood": 25, "stone": 12}),
    ("silver_reed_basin", "Silver Reed Basin", "wetland", "humid", -32.0, 20.0, {"food": 55, "wood": 45, "stone": 18}),
    ("cinder_hollow", "Cinder Hollow Pass", "hills", "windy", 0.0, -36.0, {"stone": 95, "tools": 14, "wood": 30}),
]


def dist_xz(x1: float, z1: float, x2: float, z2: float) -> float:
    return math.hypot(x1 - x2, z1 - z2)
