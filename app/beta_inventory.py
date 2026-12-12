"""Public beta state, separate from the live profile and lootbox receipts."""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app import beta, models
from app.db import begin_game_write
from app.gift_fragments import GIFT_FRAGMENT_CODES, GIFT_FRAGMENT_COST
from app.sweet_gifts import GIFTS
from app.wardrobe_catalog import PREVIEW_WARDROBE


DEMO_ITEMS = {
    **dict.fromkeys((*beta.PREVIEW_BOXES, *beta.PREVIEW_PACKS), 1),
    **{f"sweet_gift_{variant}": 1 for variant in GIFTS},
    **dict.fromkeys(GIFT_FRAGMENT_CODES, GIFT_FRAGMENT_COST),
}


def seed_beta_token(db: Session) -> None:
    if not beta.deployed():
        return
    token = db.query(models.Item).filter_by(code=beta.TOKEN_CODE).one_or_none()
    if token is None:
        token = models.Item(
            code=beta.TOKEN_CODE, name="Жетон беты", rarity="Редкий", category="Коллекция",
            can_activate=False, can_gift=False,
        )
        db.add(token)
    token.icon = token.image_url = beta.TOKEN_ICON


def lock_progress(db: Session, user_id: int) -> models.BetaProgress:
    begin_game_write(db)
    if db.get_bind().dialect.name != "sqlite":
        db.query(models.User.id).filter_by(id=user_id).with_for_update().one()
    state = db.get(models.BetaProgress, user_id)
    if state is None:
        state = models.BetaProgress(
            user_id=user_id, quantities=dict.fromkeys(PREVIEW_WARDROBE, 1), skin={}, tree=[],
        )
        db.add(state)
        db.flush()
    return state


def read_progress(db: Session, user_id: int) -> models.BetaProgress:
    state = db.get(models.BetaProgress, user_id)
    if state is None:
        state = lock_progress(db, user_id)
        db.commit()
    return state


def token_balance(state: models.BetaProgress) -> int:
    return min(beta.TOKEN_LIMIT, max(0, state.quantities.get(beta.TOKEN_CODE, 0)))


def gift_quantity(state: models.BetaProgress, code: str) -> int:
    return max(DEMO_ITEMS[code], state.quantities.get(code, 0))


def visible_quantities(state: models.BetaProgress) -> dict[str, int]:
    # Earlier beta releases consumed these samples. Always project their
    # current infinite supply, preserving the player's earned token balance.
    quantities = {code: state.quantities.get(code, 1) for code in PREVIEW_WARDROBE}
    for variant in GIFTS:
        code = f"sweet_gift_{variant}"
        quantities[code] = gift_quantity(state, code)
    token_count = token_balance(state)
    if token_count > 0:
        quantities[beta.TOKEN_CODE] = token_count
    return {**DEMO_ITEMS, **quantities}


def receipt(db: Session, user_id: int, action: str, request_id: str, item_id: int):
    result = db.query(models.BetaReceipt).filter_by(
        user_id=user_id, action=action, request_id=request_id,
    ).one_or_none()
    if result is not None and result.item_id != item_id:
        raise HTTPException(409, "Этот запрос уже использован для другого предмета")
    return result
