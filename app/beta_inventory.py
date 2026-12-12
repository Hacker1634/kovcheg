"""Public beta state, separate from the live profile and lootbox receipts."""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app import beta, models
from app.db import begin_game_write
from app.gift_fragments import GIFT_FRAGMENT_CODES, GIFT_FRAGMENT_COST
from app.sweet_gifts import GIFTS
from app.wardrobe_catalog import PREVIEW_WARDROBE


def seed_beta_token(db: Session) -> None:
    if beta.deployed() and db.query(models.Item).filter_by(code=beta.TOKEN_CODE).first() is None:
        db.add(models.Item(
            code=beta.TOKEN_CODE, name="Жетон беты", rarity="Редкий", category="Коллекция",
            icon=beta.TOKEN_ICON, image_url=beta.TOKEN_ICON, can_activate=False, can_gift=False,
        ))


def lock_progress(db: Session, user_id: int) -> models.BetaProgress:
    begin_game_write(db)
    if db.get_bind().dialect.name != "sqlite":
        db.query(models.User.id).filter_by(id=user_id).with_for_update().one()
    state = db.get(models.BetaProgress, user_id)
    if state is None:
        quantities = dict.fromkeys((*beta.PREVIEW_BOXES, *PREVIEW_WARDROBE), 1)
        quantities.update({f"sweet_gift_{variant}": 1 for variant in GIFTS})
        quantities.update(dict.fromkeys(GIFT_FRAGMENT_CODES, GIFT_FRAGMENT_COST))
        state = models.BetaProgress(user_id=user_id, quantities=quantities, skin={}, tree=[])
        db.add(state)
        db.flush()
    elif "lootbox_legendary" in state.quantities:
        quantities = dict(state.quantities)
        quantity = quantities.pop("lootbox_legendary")
        quantities.setdefault("lootbox_seasonal", quantity)
        state.quantities = quantities
    return state


def read_progress(db: Session, user_id: int) -> models.BetaProgress:
    state = db.get(models.BetaProgress, user_id)
    if state is None or "lootbox_legendary" in state.quantities:
        state = lock_progress(db, user_id)
        db.commit()
    return state


def receipt(db: Session, user_id: int, action: str, request_id: str, item_id: int):
    result = db.query(models.BetaReceipt).filter_by(
        user_id=user_id, action=action, request_id=request_id,
    ).one_or_none()
    if result is not None and result.item_id != item_id:
        raise HTTPException(409, "Этот запрос уже использован для другого предмета")
    return result
