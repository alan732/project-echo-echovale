"""Weighted Dijkstra waypoint navigation for Echovale residents."""
from __future__ import annotations

import heapq
import math
from app.simulation.world_data import WAYPOINTS, WAYPOINT_EDGES, dist_xz

ADJ: dict[str, list[str]] = {k: [] for k in WAYPOINTS}
for _a, _b in WAYPOINT_EDGES:
    ADJ[_a].append(_b)
    ADJ[_b].append(_a)


def nearest_node(x: float, z: float) -> str:
    return min(WAYPOINTS.keys(), key=lambda k: dist_xz(x, z, WAYPOINTS[k][0], WAYPOINTS[k][2]))


def find_path(sx: float, sz: float, ex: float, ey: float, ez: float) -> list[dict[str, float]]:
    start = nearest_node(sx, sz)
    end = nearest_node(ex, ez)
    if start == end:
        return [{"x": round(ex, 3), "y": round(ey, 3), "z": round(ez, 3)}]

    pq: list[tuple[float, str]] = [(0.0, start)]
    dist = {start: 0.0}
    prev: dict[str, str] = {}
    while pq:
        c, u = heapq.heappop(pq)
        if u == end:
            break
        if c > dist.get(u, math.inf):
            continue
        ux, _, uz = WAYPOINTS[u]
        for v in ADJ[u]:
            vx, _, vz = WAYPOINTS[v]
            nc = c + dist_xz(ux, uz, vx, vz)
            if nc < dist.get(v, math.inf):
                dist[v] = nc
                prev[v] = u
                heapq.heappush(pq, (nc, v))

    if end not in prev:
        return [{"x": round(ex, 3), "y": round(ey, 3), "z": round(ez, 3)}]

    chain: list[str] = []
    cur = end
    while cur != start:
        chain.append(cur)
        cur = prev[cur]
    chain.reverse()

    out: list[dict[str, float]] = []
    if dist_xz(sx, sz, WAYPOINTS[start][0], WAYPOINTS[start][2]) > 1.8:
        out.append({"x": WAYPOINTS[start][0], "y": WAYPOINTS[start][1], "z": WAYPOINTS[start][2]})
    for nid in chain:
        wx, wy, wz = WAYPOINTS[nid]
        out.append({"x": wx, "y": wy, "z": wz})
    if not out or dist_xz(out[-1]["x"], out[-1]["z"], ex, ez) > 0.35:
        out.append({"x": round(ex, 3), "y": round(ey, 3), "z": round(ez, 3)})
    else:
        out[-1] = {"x": round(ex, 3), "y": round(ey, 3), "z": round(ez, 3)}
    return out


def step_path(
    x: float, y: float, z: float, path: list[dict[str, float]], max_step: float
) -> tuple[float, float, float, list[dict[str, float]], float, bool]:
    if not path:
        return x, y, z, [], 0.0, True
    rem = max_step
    cx, cy, cz = x, y, z
    facing = 0.0
    idx = 0
    while idx < len(path) and rem > 1e-6:
        t = path[idx]
        dx = t["x"] - cx
        dz = t["z"] - cz
        dy = t.get("y", 0.0) - cy
        seg = math.hypot(dx, dz)
        if seg < 0.02:
            cx, cy, cz = t["x"], t.get("y", 0.0), t["z"]
            idx += 1
            continue
        facing = math.atan2(dx, dz)
        if rem >= seg:
            cx, cy, cz = t["x"], t.get("y", 0.0), t["z"]
            rem -= seg
            idx += 1
        else:
            frac = rem / seg
            cx += dx * frac
            cy += dy * frac
            cz += dz * frac
            rem = 0.0
    new_path = path[idx:]
    return round(cx, 3), round(cy, 3), round(cz, 3), new_path, round(facing, 3), len(new_path) == 0
