from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import models, schemas
from app.api._helpers import ensure_wallet, require_open_section
from app.api.profile import _item_to_out
from app.auth import current_user
from app.db import begin_game_write, get_db
from app.winter_economy import spend_snowflakes

router = APIRouter(prefix="/api/shop", tags=["shop"], dependencies=[Depends(require_open_section("koverna"))])
MAX_PRODUCT_PRICE = 1_000_000_000


@router.get("/categories", response_model=list[schemas.ItemCategoryOut])
def list_categories(db: Session = Depends(get_db)) -> list[schemas.ItemCategoryOut]:
    rows = db.query(models.ItemCategory).order_by(models.ItemCategory.sort_order, models.ItemCategory.name).all()
    return [schemas.ItemCategoryOut(id=row.id, name=row.name, sort_order=row.sort_order) for row in rows]


def available_kovboxes(db: Session):
    return (
        db.query(models.ShopProduct, models.LootboxPool.sale_currency)
        .join(models.LootboxPool, models.LootboxPool.item_id == models.ShopProduct.item_id)
        .filter(
            models.ShopProduct.is_active.is_(True),
            models.LootboxPool.is_active.is_(True),
            models.LootboxPool.is_archived.is_(False),
        )
    )


@router.get("/products", response_model=list[schemas.ShopProductOut])
def list_products(db: Session = Depends(get_db)) -> list[schemas.ShopProductOut]:
    rows = available_kovboxes(db).order_by(models.ShopProduct.id).all()
    return [
        schemas.ShopProductOut(id=product.id, item=_item_to_out(product.item),
                               price=product.price, stock=product.stock, currency=currency)
        for product, currency in rows
    ]


@router.post("/buy", response_model=schemas.UserOut)
def buy(
    payload: schemas.BuyRequest,
    user: models.User = Depends(current_user),
    db: Session = Depends(get_db),
) -> schemas.UserOut:
    begin_game_write(db)
    row = available_kovboxes(db).filter(models.ShopProduct.id == payload.product_id).one_or_none()
    if row is None:
        raise HTTPException(status_code=404, detail="Ковбокс не найден")
    product, currency = row
    if product.price <= 0 or product.price > MAX_PRODUCT_PRICE or product.stock < -1:
        raise HTTPException(status_code=503, detail="Товар настроен некорректно")
    if product.stock == 0:
        raise HTTPException(status_code=400, detail="Товар закончился")
    if currency == "snowflakes":
        spend_snowflakes(db, user, product)
    elif currency == "kovbucks":
        wallet = ensure_wallet(db, user)
        if wallet.balance < product.price:
            raise HTTPException(status_code=400, detail="Недостаточно Ковбаксов")
        wallet.balance -= product.price
        db.add(models.Transaction(sender_id=user.id, recipient_id=None, amount=product.price, note=f"shop:{product.item.code}"))
    else:
        raise HTTPException(503, "Валюта товара настроена некорректно")
    inv = (
        db.query(models.InventoryItem)
        .filter(models.InventoryItem.user_id == user.id, models.InventoryItem.item_id == product.item_id)
        .one_or_none()
    )
    if inv is None:
        db.add(models.InventoryItem(user_id=user.id, item_id=product.item_id, quantity=1))
    else:
        if inv.quantity < 0 or inv.quantity >= 2_000_000_000:
            raise HTTPException(status_code=409, detail="Достигнут максимальный размер стака предмета")
        inv.quantity += 1
    if product.stock > 0:
        product.stock -= 1
    # Сохраняем строки ДО commit (expire_on_commit аннулирует product).
    buyer_name = user.first_name
    item_name = product.item.name
    product_price = product.price
    product_stock = product.stock
    db.commit()
    db.refresh(user)
    from app.api.profile import _user_to_out  # avoid cycle at module load
    from app.notify import log_player_action

    log_player_action(
        "Покупка ковбокса", buyer_name,
        f"{item_name} · {product_price} " + ("снежинок" if currency == "snowflakes" else "ковбаксов")
        + (f" · остаток {product_stock}" if product_stock >= 0 else ""),
    )
    return _user_to_out(user)
