
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.product import Product
from app.models.user import User
from app.models.shop import Shop
from app.models.stock_movement import StockMovement
from app.schemas.stock_movement import StockMovementCreate
#with_for_update lock the row while transaction going on
# as if row will not be lock transcation can be 

ALLOWED_MOVEMENT_TYPES = {
    "purchase",
    "sale",
    "damage",
    "adjustment",
}


def create_stock_movement(
    db: Session,
    movement_data: StockMovementCreate,
    current_user,
):
    movement_type = movement_data.movement_type.strip().lower()
    quantity = movement_data.quantity

    # Validate movement type
    if movement_type not in ALLOWED_MOVEMENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid stock movement type",
        )

    # Validate quantity direction
    if movement_type == "purchase" and quantity < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Purchase quantity must be positive",
        )

    if movement_type in {"sale", "damage"} and quantity > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{movement_type.capitalize()} quantity must be negative",
        )

    # Find owner's shop
    shop = db.execute(
        select(Shop).where(Shop.owner_id == current_user.id)
    ).scalar_one_or_none()

    if not shop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shop not found",
        )

    try:
        # Find and lock the product row
        product = db.execute(
            select(Product)
            .where(
                Product.id == movement_data.product_id,
                Product.shop_id == shop.id,
            )
            .with_for_update()
        ).scalar_one_or_none()

        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found",
            )

        # Calculate new stock
        new_stock = product.stock_quantity + quantity

        if new_stock < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Insufficient stock",
            )

        # Update product stock
        product.stock_quantity = new_stock

        # Create stock movement record
        movement = StockMovement(
            product_id=product.id,
            quantity=quantity,
            movement_type=movement_type,
            note=movement_data.note,
        )

        db.add(movement)
        db.commit()
        db.refresh(movement)

        return movement

    except Exception:
        db.rollback()
        raise

def get_inventory(db:Session,current_user):
    shop=db.execute(
        select(Shop).where(Shop.owner_id==current_user.id)
    ).scalar_one_or_none()
    if not shop:
        raise HTTPException(
            status_code=404,
            detail="Shop not found"
        )

    products=db.execute(
        select(Product).where(Product.shop_id==shop.id)
    ).scalars().all()
    return [
        {
            "product_id": product.id,
            "product_name": product.name,
            "stock_quantity": product.stock_quantity,

        } for product in products
    ]


def get_low_stock_products(db:Session,current_user:User):
    shop_statement=select(Shop).where(
        Shop.owner_id==current_user.id
    )
    shop=db.scalars(shop_statement).first()
    if not shop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shop not found"
        )
    product_statement=select(Product).where(
        Product.shop_id==shop.id,
        Product.stock_quantity<=Product.low_stock_threshold
    
    )
    products=db.scalars(product_statement).all()
    return products

def get_stock_history(
        db:Session,
        current_user:User,
        product_id:UUID,
        skip:int=0,
        limit:int=10
):
    shop_statement=select(Shop).where(
        Shop.owner_id==current_user.id
    )
    shop=db.scalars(shop_statement).first()

    if not shop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shop not found"
        )
    product_statement=select(Product).where(
        Product.id==product_id,
        Product.shop_id==shop.id
    )
    product=db.scalars(product_statement).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="product not found"
        )

    history_statement=(
        select(StockMovement).where(StockMovement.product_id==product_id).order_by(
            StockMovement.created_at.desc(),
            StockMovement.id.desc()
        ).offset(skip).limit(limit)
    )

    return db.scalars(history_statement).all()


def get_all_stock_history(
    db: Session,
    current_user: User,
    skip: int = 0,
    limit: int = 10,
):
    shop_statement = select(Shop).where(
        Shop.owner_id == current_user.id
    )
    shop = db.scalars(shop_statement).first()

    if not shop:
        raise HTTPException(
            status_code=404,
            detail="Shop not found"
        )

    history_statement = (
        select(StockMovement)
        .join(Product, StockMovement.product_id == Product.id)
        .where(Product.shop_id == shop.id)
        .order_by(
            StockMovement.created_at.desc(),
            StockMovement.id.desc()
        )
        .offset(skip)
        .limit(limit)
    )

    return db.scalars(history_statement).all()