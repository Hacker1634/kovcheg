"""The seasonal gift assortment and its in-game collectible prizes."""
from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import models
from app.api._helpers import sync_lootbox_shop_product
from app.players import is_bound_admin

GIFT_MODE = "sweet_gift"
ASSETS = "/static/releases/winter-2026-r70/media/sweet-gifts/"
PACK_ART = "/static/releases/winter-2026-r70/media/products/"
SNACK_ART = "/static/img/items/catalog/"
PRIZES = {
    "Сладости": {
        "zerfer_marshmallow_duo": ("Маршмэллоу Zerfer Duo", PACK_ART + "zerfer-duo-front.jpeg"),
        "babyfox_hippos": ("Мармелад Babyfox «Бегемотики»", PACK_ART + "babyfox_hippos.jpeg"),
        "skittles": ("Skittles Sour", PACK_ART + "skittles-sour.png"),
        "orbit_white_mint": ("Orbit White «Нежная мята»", PACK_ART + "orbit_white_mint.jpeg"),
    },
    "Шоколад": {
        "milky_way": ("Шоколадный батончик Milky Way", PACK_ART + "milky_way.jpeg"),
        "mms_peanut": ("M&M’s с арахисом и шоколадом", PACK_ART + "mms_peanut.jpeg"),
        "orion_fresh_pie_passionfruit": ("Orion Fresh Pie «Маракуйя»", PACK_ART + "orion_fresh_pie_passionfruit.jpeg"),
    },
    "Снеки": {
        "peanut_cheese": ("Арахис со вкусом сыра", SNACK_ART + "peanut_cheese.jpeg"),
        "peanut_crayfish_dill": ("Арахис со вкусом раков и укропа", SNACK_ART + "peanut_crayfish_dill.jpeg"),
        "peanut_sourcream_onion": ("Арахис со вкусом сметаны и лука", SNACK_ART + "peanut_sourcream_onion.jpeg"),
        "peanut_flavour_mix": ("Арахис, ассорти вкусов", SNACK_ART + "peanut_flavour_mix.jpeg"),
    },
}
GIFTS = {
    "classic": ("Обычный подарок", 2000, 3, ("Сладости",)),
    "chocolate": ("Шоколадный подарок", 2500, 3, ("Шоколад",)),
    "snacks": ("Снековый подарок", 2250, 3, ("Снеки",)),
    "large": ("Большой подарок", 3500, 5, tuple(PRIZES)),
}
GIFT_CODES = tuple(f"sweet-gift-{variant}" for variant in GIFTS)
PRIZE_REPLACEMENTS = {
    "caramel": "skittles", "berry": "skittles", "marshal": "zerfer_marshmallow_duo",
    "gummy": "babyfox_hippos", "drops": "skittles", "cocoa": "milky_way",
    "wafer": "orion_fresh_pie_passionfruit", "praline": "mms_peanut", "buttons": "mms_peanut",
    "nougat": "milky_way", "pretzel": "peanut_flavour_mix", "cracker": "peanut_sourcream_onion",
    "chips": "peanut_cheese", "popcorn": "peanut_flavour_mix", "sticks": "peanut_crayfish_dill",
    "north": "skittles", "solstice": "mms_peanut",
}
RETIRED_GIFT_PRIZES = tuple(f"sweet_prize_{variant}" for variant in PRIZE_REPLACEMENTS)


def prize_codes(variant: str) -> set[str]:
    return {f"sweet_prize_{code}" for category in GIFTS[variant][3] for code in PRIZES[category]}


def gift_entries(pool: models.LootboxPool) -> list[models.LootboxPoolEntry]:
    variant = pool.code.removeprefix("sweet-gift-")
    if variant not in GIFTS or pool.opening_mode != GIFT_MODE:
        raise HTTPException(409, "Подарок не настроен")
    expected = prize_codes(variant)
    entries = sorted((entry for entry in pool.entries if entry.is_active), key=lambda entry: entry.sort_order)
    if (
        pool.guaranteed_slots != GIFTS[variant][2]
        or len(entries) < pool.guaranteed_slots
        or len(entries) != len({entry.item_id for entry in entries})
        or any(entry.reward_kind != "item" or not entry.item or entry.item.code not in expected
               or entry.item.lootbox_pool_code or entry.weight < 1
               or entry.amount_min != 1 or entry.amount_max != 1 for entry in entries)
    ):
        raise HTTPException(409, "Состав подарка временно недоступен")
    return entries


def seed_sweet_gifts(db: Session) -> None:
    key = "2026-12-sweet-gifts-model-prizes-v2"
    if db.execute(text("SELECT 1 FROM maintenance_migrations WHERE key=:key"), {"key": key}).first():
        return

    for order, category in enumerate(("Сладкие подарки", *PRIZES), start=44):
        if db.query(models.ItemCategory).filter_by(name=category).first() is None:
            db.add(models.ItemCategory(name=category, sort_order=order))

    prizes = {}
    for category, group in PRIZES.items():
        for variant, (name, art) in group.items():
            code = f"sweet_prize_{variant}"
            item = db.query(models.Item).filter_by(code=code).one_or_none()
            if item is None:
                item = models.Item(
                    code=code, name=name, category=category, icon="✦", image_url=art,
                    can_gift=True, can_activate=False, rarity="Обычный",
                )
                db.add(item)
            prizes[variant] = item
    db.flush()

    for order, (variant, (name, price, slots, groups)) in enumerate(GIFTS.items(), start=80):
        code = f"sweet-gift-{variant}"
        art = f"{ASSETS}{variant}.webp"
        pool = db.query(models.LootboxPool).filter_by(code=code).one_or_none()
        if pool is None:
            item = models.Item(
                code=f"sweet_gift_{variant}", name=name, category="Сладкие подарки",
                icon="🎁", image_url=art, lootbox_pool_code=code, can_gift=True, can_activate=False,
            )
            pool = models.LootboxPool(
                code=code, name=name, item=item,
                opening_mode=GIFT_MODE, guaranteed_slots=slots, allow_duplicates=False,
                is_active=True, is_droppable=False, assembly_weight=0,
                sale_price=price, sale_currency="kovbucks", sort_order=order,
            )
            db.add(pool)
        else:
            pool.version += 1
            pool.item.image_url = art
        pool.image_url = pool.open_image_url = art
        pool.entries = [
            models.LootboxPoolEntry(item=prizes[prize], weight=1, sort_order=index)
            for index, prize in enumerate(prize for category in groups for prize in PRIZES[category])
        ]
        db.flush()
        sync_lootbox_shop_product(db, pool)

    for variant, replacement in PRIZE_REPLACEMENTS.items():
        old = db.query(models.Item).filter_by(code=f"sweet_prize_{variant}").one_or_none()
        if old is None:
            continue
        target = prizes[replacement]
        for stack in db.query(models.InventoryItem).filter_by(item_id=old.id):
            existing = db.query(models.InventoryItem).filter_by(user_id=stack.user_id, item_id=target.id).one_or_none()
            if existing is None:
                stack.item_id = target.id
            else:
                if existing.quantity > 2_000_000_000 - stack.quantity:
                    raise RuntimeError("The replacement prize exceeds the inventory limit")
                existing.quantity += stack.quantity
                db.delete(stack)
        for listing in db.query(models.MarketListing).filter_by(item_id=old.id, is_active=True):
            listing.item_id = target.id
        for gift in db.query(models.PendingLoginGift).filter_by(item_id=old.id, delivered_at=None):
            gift.item_id = target.id
        for task in db.query(models.Task).filter_by(reward_item_id=old.id):
            task.reward_item_id = target.id
        for quiz in db.query(models.Quiz).filter_by(prize_item_code=old.code):
            quiz.prize_item_code, quiz.prize_label = target.code, target.name
        for model in (models.WheelPrize, models.BattlePassReward):
            for reward in db.query(model).filter_by(item_code=old.code):
                reward.item_code, reward.label, reward.icon = target.code, target.name, target.image_url
        for entry in db.query(models.LootboxPoolEntry).filter_by(item_id=old.id):
            entry.item_id = target.id
        for product in db.query(models.ShopProduct).filter_by(item_id=old.id):
            product.is_active = False
        old.can_activate = old.can_gift = False
        db.flush()

    db.execute(text("INSERT INTO maintenance_migrations(key) VALUES (:key)"), {"key": key})


def grant_owner_gifts(db: Session) -> tuple[bool, list[tuple[str, int]]]:
    """Apply the requested one-time grant to the bound owner, even if retried."""
    from app.db import begin_game_write

    begin_game_write(db)
    owner = [user for user in db.query(models.User).all() if is_bound_admin(user.telegram_id)]
    if len(owner) != 1:
        raise RuntimeError("The bound owner must resolve to exactly one user")
    user, = owner
    if db.get_bind().dialect.name != "sqlite":
        db.query(models.User).filter_by(id=user.id).with_for_update().one()
    key = "2026-12-sweet-gifts-owner-999"
    applied = not db.execute(text("SELECT 1 FROM maintenance_migrations WHERE key=:key"), {"key": key}).first()
    counts = []
    for variant in GIFTS:
        item = db.query(models.Item).filter_by(code=f"sweet_gift_{variant}").one()
        row = db.query(models.InventoryItem).filter_by(user_id=user.id, item_id=item.id).one_or_none()
        if applied:
            if row is None:
                row = models.InventoryItem(user_id=user.id, item_id=item.id, quantity=0)
                db.add(row)
            if not 0 <= row.quantity <= 2_000_000_000 - 999:
                raise RuntimeError("Gift quantity would exceed the inventory limit")
            row.quantity += 999
        counts.append((variant, row.quantity if row else 0))
    if applied:
        db.execute(text("INSERT INTO maintenance_migrations(key) VALUES (:key)"), {"key": key})
    db.commit()
    return applied, counts
