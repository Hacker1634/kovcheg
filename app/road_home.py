"""Install the second season once, preserving the previous season's claims."""
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import models

THEME = "road-home"
MIGRATION = "royal_pass_road_home_v1"
REWARDS = (
    ("coins", 75), ("snowflake", 5), ("coins", 100), ("lootbox_common", 1), ("snowflake", 8),
    ("coins", 125), ("lootbox_winter-ice", 1), ("snowflake", 10), ("coins", 150), ("lootbox_rare", 1),
    ("snowflake", 12), ("coins", 175), ("lootbox_winter-ice", 1), ("coins", 200), ("snowflake", 15),
    ("lootbox_rare", 1), ("snowflake", 16), ("coins", 225), ("lootbox_winter-ice", 2), ("lootbox_epic", 1),
    ("snowflake", 20), ("coins", 250), ("lootbox_winter-seasonal", 1), ("snowflake", 22), ("coins", 300),
    ("lootbox_epic", 1), ("snowflake", 25), ("coins", 350), ("lootbox_winter-ice", 3), ("lootbox_winter-seasonal", 3),
)


def install_road_home(db: Session) -> None:
    params = {"key": MIGRATION}
    if db.execute(text("SELECT 1 FROM maintenance_migrations WHERE key=:key"), params).first():
        return

    items = {item.code: item for item in db.query(models.Item).filter(
        models.Item.code.in_({code for code, _ in REWARDS if code != "coins"})).all()}
    pools = {p.code: p for p in db.query(models.LootboxPool).all()}
    for code, _ in REWARDS:
        if code == "coins":
            continue
        item = items.get(code)
        if item is None:
            raise RuntimeError(f"Missing Road Home prize: {code}")
        if item.lootbox_pool_code:
            pool = pools.get(item.lootbox_pool_code)
            if pool is None or not pool.is_active or not pool.is_droppable or pool.is_archived:
                raise RuntimeError(f"Road Home prize is unavailable: {code}")

    db.query(models.BattlePassSeason).filter_by(is_active=True).update({"is_active": False})
    season = models.BattlePassSeason(name="Сезон 2 · Дорога домой", theme=THEME,
                                     xp_per_level=100, total_levels=len(REWARDS), is_active=True)
    db.add(season)
    db.flush()
    for level, (code, value) in enumerate(REWARDS, 1):
        item = items.get(code)
        label = "Снежинки" if code == "snowflake" else item.name if item else "Ковбаксы"
        db.add(models.BattlePassReward(
            season_id=season.id, track="free", level=level,
            kind="coins" if not item else "lootbox" if item.lootbox_pool_code else "item",
            value=value, item_code=item.code if item else None, label=label,
            icon=(item.image_url or item.icon or "") if item else "/static/img/ui/kovbaks.png",
        ))
    db.execute(text("INSERT INTO maintenance_migrations(key) VALUES (:key)"), params)
