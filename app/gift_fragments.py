"""Gift fragments, their reward sources, and the conversion from retired fragments."""
from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import models
from app.sweet_gifts import GIFTS

GIFT_FRAGMENT_COST = 10
GIFT_FRAGMENT_CODES = {f"sweet_fragment_{variant}": variant for variant in GIFTS}
RETIRED_FRAGMENT_ITEMS = ("box_fragment", "failure_fragment", "lootbox_consolation")
FRAGMENT_ART = "/static/releases/winter-2026-r70/media/sweet-gifts/"
FRAGMENT_NAMES = {
    "classic": "Фрагмент обычного подарка",
    "chocolate": "Фрагмент шоколадного подарка",
    "snacks": "Фрагмент снекового подарка",
    "large": "Фрагмент большого подарка",
}
FRAGMENT_VARIANTS_BY_POOL = {
    "rare": "snacks",
    "epic": "chocolate",
    "seasonal": "large",
    "legendary": "large",
    "winter-ice": "snacks",
    "winter-seasonal": "large",
}


def gift_fragment_code(pool_code: str) -> str:
    return f"sweet_fragment_{FRAGMENT_VARIANTS_BY_POOL.get(pool_code, 'classic')}"


def gift_fragment_for_pool(db: Session, pool_code: str) -> models.Item:
    fragment = db.query(models.Item).filter_by(code=gift_fragment_code(pool_code)).one_or_none()
    if fragment is None:
        raise HTTPException(503, "Фрагмент подарка временно недоступен")
    return fragment


def seed_gift_fragments(db: Session) -> dict[str, models.Item]:
    category = "Фрагменты"
    if db.query(models.ItemCategory).filter_by(name=category).first() is None:
        db.add(models.ItemCategory(name=category, sort_order=10))
    existing = {item.code: item for item in db.query(models.Item).filter(models.Item.code.in_(GIFT_FRAGMENT_CODES))}
    for code, variant in GIFT_FRAGMENT_CODES.items():
        art = f"{FRAGMENT_ART}fragment-{variant}.webp"
        if code not in existing:
            existing[code] = models.Item(
                code=code, name=FRAGMENT_NAMES[variant], category=category,
                image_url=art, icon=art, rarity={"large":"Эпический","chocolate":"Редкий",
                    "snacks":"Редкий"}.get(variant, "Обычный"),
                can_gift=True, can_activate=False,
            )
            db.add(existing[code])
        else:
            existing[code].icon = existing[code].image_url = art
    db.flush()
    return existing


def replace_legacy_fragments(db: Session) -> None:
    key = "2026-12-gift-fragments-v1"
    if db.execute(text("SELECT 1 FROM maintenance_migrations WHERE key=:key"), {"key": key}).first():
        return

    fragments = seed_gift_fragments(db)
    classic_gift = db.query(models.Item).filter_by(code="sweet_gift_classic").one()
    old_to_new = {
        "box_fragment": fragments["sweet_fragment_classic"],
        "failure_fragment": fragments["sweet_fragment_snacks"],
        "lootbox_consolation": classic_gift,
    }
    legacy = {row.code: row for row in db.query(models.Item).filter(models.Item.code.in_(RETIRED_FRAGMENT_ITEMS))}
    for old_code, old in legacy.items():
        replacement = old_to_new[old_code]
        for stack in db.query(models.InventoryItem).filter_by(item_id=old.id):
            existing = db.query(models.InventoryItem).filter_by(user_id=stack.user_id, item_id=replacement.id).one_or_none()
            if existing is None:
                stack.item_id = replacement.id
            else:
                if existing.quantity > 2_000_000_000 - stack.quantity:
                    raise RuntimeError("The converted fragment stack exceeds the inventory limit")
                existing.quantity += stack.quantity
                db.delete(stack)
        db.flush()
        for claim in db.query(models.ItemClaimRequest).filter_by(item_id=old.id):
            stack = db.query(models.InventoryItem).filter_by(user_id=claim.user_id, item_id=replacement.id).one_or_none()
            if stack is None:
                db.add(models.InventoryItem(user_id=claim.user_id, item_id=replacement.id, quantity=claim.quantity))
            else:
                if stack.quantity > 2_000_000_000 - claim.quantity:
                    raise RuntimeError("The converted claim exceeds the inventory limit")
                stack.quantity += claim.quantity
            db.delete(claim)
        for listing in db.query(models.MarketListing).filter_by(item_id=old.id, is_active=True):
            listing.item_id = replacement.id
        for task in db.query(models.Task).filter_by(reward_item_id=old.id):
            task.reward_item_id = replacement.id
        for gift in db.query(models.PendingLoginGift).filter_by(item_id=old.id, delivered_at=None):
            gift.item_id = replacement.id
        for prize in db.query(models.Quiz).filter_by(prize_item_code=old_code):
            target = fragments["sweet_fragment_classic"] if old_code == "lootbox_consolation" else replacement
            prize.prize_item_code = target.code
            prize.prize_label = target.name
        for prize in db.query(models.WheelPrize).filter_by(item_code=old_code):
            target = fragments["sweet_fragment_chocolate"] if old_code == "box_fragment" else replacement
            prize.item_code = target.code
            prize.label = target.name
            prize.icon = target.image_url
        for reward in db.query(models.BattlePassReward).filter_by(item_code=old_code).order_by(
            models.BattlePassReward.season_id, models.BattlePassReward.level, models.BattlePassReward.track
        ):
            variants = tuple(GIFT_FRAGMENT_CODES.values())
            code = f"sweet_fragment_{variants[(reward.level - 1) % len(variants)]}"
            target = fragments[code] if old_code == "box_fragment" else (
                fragments["sweet_fragment_classic"] if old_code == "lootbox_consolation" else replacement
            )
            if old_code == "lootbox_consolation":
                reward.kind = "item"
                reward.value = max(1, reward.value or 1)
            reward.item_code, reward.label, reward.icon = target.code, target.name, target.image_url
        for product in db.query(models.ShopProduct).filter_by(item_id=old.id):
            product.is_active = False
        for entry in db.query(models.LootboxPoolEntry).filter_by(item_id=old.id):
            if old_code == "box_fragment":
                target = fragments[gift_fragment_code(entry.pool.code)]
            elif old_code == "lootbox_consolation":
                target = fragments["sweet_fragment_classic"]
            else:
                target = replacement
            entry.item_id = target.id
        old.can_activate = old.can_gift = False
        db.flush()

    consolation = db.query(models.LootboxPool).filter_by(code="consolation").one_or_none()
    if consolation:
        consolation.is_active = consolation.is_droppable = False
        consolation.is_archived = True
        consolation.sale_price = None
        consolation.assembly_weight = 0
        consolation.version += 1

    # Keep both winter reward totals intact by transferring a small part of XP
    # rolls to a guaranteed stack of fragments of the matching gift color.
    for pool in db.query(models.LootboxPool).filter(models.LootboxPool.code.in_(("winter-ice","winter-seasonal"))):
        item = fragments[gift_fragment_code(pool.code)]
        if any(entry.item_id == item.id for entry in pool.entries):
            continue
        donor = next((entry for entry in pool.entries if entry.is_active and not entry.is_guaranteed
                      and entry.reward_kind == "xp" and entry.weight > 10), None)
        if donor is None:
            continue
        donor.weight -= 10
        pool.entries.append(models.LootboxPoolEntry(
            reward_kind="item", item_id=item.id, amount_min=2, amount_max=2, weight=10,
            sort_order=max((entry.sort_order for entry in pool.entries),default=0)+1,
        ))
        pool.version += 1
    db.execute(text("INSERT INTO maintenance_migrations(key) VALUES (:key)"), {"key": key})
