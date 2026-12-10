from sqlalchemy.orm import Session
from app.models.shop import Shop
from app.schemas.shop import ShopCreate,ShopUpdate
from sqlalchemy import select

def create_shop(db:Session,owner_id,shop_data:ShopCreate):
    existing_shop=db.scalar(
        select(Shop).where(Shop.owner_id==owner_id)
    )

    if existing_shop:
        raise ValueError("you already have a shop registered")

    new_shop=Shop(
        owner_id=owner_id,
        **shop_data.model_dump()
    )
    db.add(new_shop)
    db.commit()
    db.refresh(new_shop)

    return new_shop


def get_shop_by_owner(db:Session,owner_id):
    shop=db.scalar(
        select(Shop).where(Shop.owner_id==owner_id)
    )

    if not shop:
        raise ValueError("shop not found")
    return shop


def update_shop(db:Session,owner_id,shop_data:ShopUpdate):
    shop=get_shop_by_owner(db,owner_id)
    update_data=shop_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(shop,key,value)

    db.commit()
    db.refresh(shop)
    return shop


def delete_shop(db:Session,owner_id):
    shop=get_shop_by_owner(db,owner_id)

    db.delete(shop)
    db.commit()
    return True