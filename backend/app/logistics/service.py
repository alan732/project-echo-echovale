"""Feature 31: Infrastructure, Roads, Warehouses, Supply Routes, Bottlenecks & Logistics."""
from __future__ import annotations

import uuid
from sqlalchemy.orm import Session

from app.database.expansion_models import InfrastructureNodeRow, LogisticsShipmentRow, SupplyRouteRow


def ensure_infrastructure(sess: Session, timeline_id: str) -> None:
    if sess.query(InfrastructureNodeRow).filter_by(timeline_id=timeline_id).first():
        return
    nodes = [
        ("road", "Square-to-Workshop Stone Road", "workshop", 90.0, 120.0),
        ("road", "Market Cobble Lane", "marketplace", 86.0, 120.0),
        ("bridge", "Brook Arched Bridge", "bridge_dock", 82.0, 80.0),
        ("warehouse", "Commons Timber Depot", "marketplace", 88.0, 220.0),
        ("granary_depot", "Garden Harvest Shed", "gardens", 84.0, 160.0),
    ]
    for ntype, name, loc, cond, cap in nodes:
        sess.add(InfrastructureNodeRow(
            id=f"inf_{uuid.uuid4().hex[:8]}", timeline_id=timeline_id,
            node_type=ntype, name=name, location_id=loc, condition_pct=cond,
            capacity=cap, maintenance_cost=2.0, status="operational",
        ))
    routes = [
        ("Farm-to-Market Produce Route", "gardens", "marketplace", 0.85, 1.0),
        ("Brook Timber Haul Route", "bridge_dock", "workshop", 0.72, 1.3),
        ("Sunstone Caravan Pass", "bridge_dock", "town_square", 0.68, 1.6),
    ]
    for rname, frm, to, qual, cost in routes:
        sess.add(SupplyRouteRow(
            id=f"rte_{uuid.uuid4().hex[:8]}", timeline_id=timeline_id,
            name=rname, from_location=frm, to_location=to,
            road_quality=qual, travel_cost=cost, bottleneck_score=round(1.0 - qual, 2), active=True,
        ))
    sess.flush()


def step_logistics(sess: Session, timeline_id: str, weather: str, sim_time_min: float) -> float:
    """Wear infrastructure gently, update route travel costs, return overall logistics efficiency."""
    ensure_infrastructure(sess, timeline_id)
    wear = 0.6 if weather in ("storm", "rain") else 0.18
    nodes = sess.query(InfrastructureNodeRow).filter_by(timeline_id=timeline_id).all()
    for n in nodes:
        n.condition_pct = round(max(12.0, n.condition_pct - wear), 1)
        n.status = "operational" if n.condition_pct >= 60 else ("degraded" if n.condition_pct >= 30 else "failed")

    routes = sess.query(SupplyRouteRow).filter_by(timeline_id=timeline_id).all()
    avg_q = 0.0
    for r in routes:
        if weather == "storm":
            r.road_quality = round(max(0.2, r.road_quality - 0.02), 2)
        r.travel_cost = round(max(0.6, 2.2 - r.road_quality * 1.4), 2)
        r.bottleneck_score = round(max(0.05, 1.0 - r.road_quality + (0.2 if weather == "storm" else 0)), 2)
        avg_q += r.road_quality

    # Complete pending shipments
    for s in sess.query(LogisticsShipmentRow).filter_by(timeline_id=timeline_id, status="in_transit").all():
        s.status = "delivered" if weather != "storm" else "delayed"

    sess.flush()
    return round(avg_q / max(1, len(routes)), 2)


def repair_infrastructure(sess: Session, node_id: str) -> InfrastructureNodeRow:
    n = sess.get(InfrastructureNodeRow, node_id)
    if not n:
        raise ValueError("Infrastructure node not found")
    n.condition_pct = min(100.0, round(n.condition_pct + 28.0, 1))
    n.status = "operational" if n.condition_pct >= 60 else "degraded"
    sess.flush()
    return n


def dispatch_shipment(sess: Session, timeline_id: str, route_id: str, resource_key: str, quantity: float, sim_time_min: float) -> LogisticsShipmentRow:
    sh = LogisticsShipmentRow(
        id=f"shp_{uuid.uuid4().hex[:8]}", timeline_id=timeline_id, route_id=route_id,
        resource_key=resource_key, quantity=quantity, status="in_transit", sim_time_min=sim_time_min,
    )
    sess.add(sh)
    sess.flush()
    return sh
