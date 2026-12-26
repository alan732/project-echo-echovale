"""Features 06, 07 & 09: Atomic Economy, Supply/Demand Pricing, Businesses, Properties & Skills."""
from __future__ import annotations

import uuid
from sqlalchemy.orm import Session

from app.database.models import (
    BusinessRow, CharacterRow, CharacterSkillRow, InventoryRow, ResourceTypeRow, TradeTransactionRow,
)


def recalc_market_prices(sess: Session, timeline_id: str) -> None:
    """Update market prices from supply ratio (scarcity pushes price up, abundance softens price)."""
    rtypes = {rt.key: rt for rt in sess.query(ResourceTypeRow).all()}
    invs = sess.query(InventoryRow).filter_by(timeline_id=timeline_id, owner_type="world").all()
    for inv in invs:
        if inv.resource_key == "currency":
            inv.market_price = 1.0
            continue
        rt = rtypes.get(inv.resource_key)
        base = rt.base_price if rt else 5.0
        ratio = max(0.05, inv.quantity / max(1.0, inv.max_capacity))
        # High stock -> ~0.7x base; scarce (<20%) -> up to 2.2x base
        mult = max(0.65, min(2.4, 1.45 - ratio * 1.15))
        inv.market_price = round(base * mult, 2)
    sess.flush()


def adjust_world_resource(sess: Session, timeline_id: str, resource_key: str, delta: float) -> InventoryRow | None:
    inv = sess.query(InventoryRow).filter_by(timeline_id=timeline_id, owner_type="world", resource_key=resource_key).first()
    if not inv:
        return None
    inv.quantity = round(max(0.0, min(inv.max_capacity, inv.quantity + delta)), 2)
    sess.flush()
    return inv


def execute_atomic_trade(
    sess: Session,
    *,
    timeline_id: str,
    world_id: str,
    buyer_char: CharacterRow,
    resource_key: str,
    quantity: float,
    sim_time_min: float,
    reason: str = "Market purchase",
) -> TradeTransactionRow | None:
    """Atomic validated transaction moving currency & goods; rejects insufficient funds or stock."""
    if quantity <= 0:
        return None
    inv = sess.query(InventoryRow).filter_by(timeline_id=timeline_id, owner_type="world", resource_key=resource_key).first()
    if not inv or inv.quantity < quantity:
        return None
    price = max(0.5, inv.market_price)
    total = round(price * quantity, 2)
    if buyer_char.currency < total:
        return None

    # Atomic mutation
    buyer_char.currency = round(buyer_char.currency - total, 2)
    inv.quantity = round(inv.quantity - quantity, 2)
    curr_inv = sess.query(InventoryRow).filter_by(timeline_id=timeline_id, owner_type="world", resource_key="currency").first()
    if curr_inv:
        curr_inv.quantity = round(min(curr_inv.max_capacity, curr_inv.quantity + total), 2)

    # Credit matching business if one produces this resource
    biz = sess.query(BusinessRow).filter_by(timeline_id=timeline_id, produces_resource=resource_key).first()
    if biz:
        biz.treasury = round(biz.treasury + total * 0.7, 2)
        biz.total_income = round(biz.total_income + total * 0.7, 2)

    tx = TradeTransactionRow(
        id=f"tx_{uuid.uuid4().hex[:10]}",
        timeline_id=timeline_id,
        buyer_type="character", buyer_id=buyer_char.id,
        seller_type="business" if biz else "world", seller_id=biz.id if biz else world_id,
        resource_key=resource_key, quantity=round(quantity, 2), unit_price=price,
        total_currency=total, reason=reason[:160], sim_time_min=sim_time_min,
    )
    sess.add(tx)
    recalc_market_prices(sess, timeline_id)
    sess.flush()
    return tx


def gain_skill_xp(sess: Session, character_id: str, skill_key: str, xp_gain: float, mentor_id: str | None = None) -> tuple[CharacterSkillRow, bool]:
    sk = sess.query(CharacterSkillRow).filter_by(character_id=character_id, skill_key=skill_key).first()
    if not sk:
        sk = CharacterSkillRow(character_id=character_id, skill_key=skill_key, level=1, xp=0.0, mentor_id=mentor_id)
        sess.add(sk)
        sess.flush()
    sk.xp = round(sk.xp + xp_gain, 1)
    if mentor_id:
        sk.mentor_id = mentor_id
    leveled_up = False
    while sk.xp >= sk.level * 100.0 and sk.level < 10:
        sk.level += 1
        leveled_up = True
    sess.flush()
    return sk, leveled_up
