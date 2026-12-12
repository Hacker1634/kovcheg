"""Transactional daily rewards for the public winter games."""
from datetime import datetime, timedelta, timezone

from app import beta, models
from app.api._helpers import ensure_wallet
from app.winter_economy import SNOWFLAKE_CODE

MOSCOW = timezone(timedelta(hours=3))
COINS = dict(snow_courier=325, polar_express=350, snow_arena=400, thin_ice=425)
NAMES = dict(snow_courier="Чудесник", polar_express="Подарочный экспресс",
             snow_arena="Фрост Пост", thin_ice="Хрустопад")
SNOW_LIMIT = 25
ACTIVE_TARGET = 6000


def today():
    return datetime.now(MOSCOW).date().isoformat()


def counter(db, uid, game, day):
    row = db.get(models.ArcadeWinterDaily, (uid, game, day))
    if row is None:
        row = models.ArcadeWinterDaily(user_id=uid, game=game, day=day,
                                      snowflakes=0, active_ticks=0)
        db.add(row)
        db.flush()
    return row


def add_snow(db, row, amount, *, full_game=False):
    if not full_game and beta.enabled():
        return 0
    amount = min(max(amount, 0), SNOW_LIMIT - row.snowflakes)
    if amount == 0:
        return 0
    item_id = db.query(models.Item.id).filter_by(code=SNOWFLAKE_CODE).scalar()
    if item_id is None:
        raise RuntimeError("Snowflake catalog item missing")
    item = db.query(models.InventoryItem).filter_by(user_id=row.user_id, item_id=item_id).one_or_none()
    if item is None:
        db.add(models.InventoryItem(user_id=row.user_id, item_id=item_id, quantity=amount))
    else:
        item.quantity += amount
    row.snowflakes += amount
    return amount


def claimed(db, uid, game, day):
    return db.query(models.ArcadeFirstWin.id).filter_by(
        user_id=uid, game=game, win_date=day).first() is not None


def award(db, uid, game, day, *, full_game=False):
    if (not full_game and beta.enabled()) or claimed(db, uid, game, day):
        return 0
    amount = COINS[game]
    ensure_wallet(db, db.get(models.User, uid)).balance += amount
    db.add(models.ArcadeFirstWin(user_id=uid, game=game, win_date=day))
    db.add(models.Transaction(recipient_id=uid, amount=amount, note=f"Дневная награда · {NAMES[game]}"))
    return amount


def status(db, uid, day):
    result = {}
    for game, amount in COINS.items():
        row = db.get(models.ArcadeWinterDaily, (uid, game, day))
        result[game] = dict(coins=0 if beta.enabled() else amount, claimed=claimed(db, uid, game, day),
                            snowflakes=row.snowflakes if row else 0,
                            active_seconds=row.active_ticks // 20 if row else 0)
    return dict(day=day, snow_limit=0 if beta.enabled() else SNOW_LIMIT, games=result)
