"""Catalogue, entitlements and retirement for character cosmetics."""
from sqlalchemy import text

from app import models
from app.wardrobe_catalog import CHARACTER_SLOTS, COLLECTION, STARTER_CODES, WARDROBE_CODES

STARTER_MIGRATION = "wardrobe-r51-existing-starters"


def retired_character_item(item: models.Item | None) -> bool:
    return bool(item and item.skin_slot in CHARACTER_SLOTS and item.code not in WARDROBE_CODES)


def grant_starter_wardrobe(db, user_id: int) -> None:
    items = db.query(models.Item.id).filter(models.Item.code.in_(STARTER_CODES)).all()
    owned = {
        item_id for (item_id,) in db.query(models.InventoryItem.item_id)
        .filter(models.InventoryItem.user_id == user_id)
    }
    for (item_id,) in items:
        if item_id not in owned:
            db.add(models.InventoryItem(user_id=user_id, item_id=item_id, quantity=1))


def seed_character_wardrobe(db) -> None:
    existing = {
        item.code: item for item in db.query(models.Item).filter(models.Item.code.in_(WARDROBE_CODES))
    }
    for garment in COLLECTION:
        item = existing.get(garment.code)
        if item is None:
            item = models.Item(code=garment.code, category="Кастом", can_gift=True, can_activate=False)
            db.add(item)
        item.name = garment.name
        item.icon = item.image_url = garment.thumbnail
        item.rarity = garment.rarity
        item.skin_slot = garment.slot
        item.lootbox_reward_tier = garment.tier
    db.flush()

    db.execute(text("CREATE TABLE IF NOT EXISTS maintenance_migrations (key VARCHAR(128) PRIMARY KEY)"))
    if db.execute(text("SELECT 1 FROM maintenance_migrations WHERE key=:key"),
                  {"key": STARTER_MIGRATION}).first():
        return
    for (user_id,) in db.query(models.User.id):
        grant_starter_wardrobe(db, user_id)
    db.execute(text("INSERT INTO maintenance_migrations(key) VALUES(:key)"), {"key": STARTER_MIGRATION})
