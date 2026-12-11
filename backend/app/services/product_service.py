from uuid import UUID
from sqlalchemy.orm import Session

from app.models.product import Product
from app.schemas.product import ProductCreate
from sqlalchemy import select
def create_product(
        db:Session,
        shop_id:UUID,
        product_data:ProductCreate
):
    stmt=select(Product).where(
        Product.shop_id==shop_id,
        Product.sku==product_data.sku
    )
    existing_product=db.scalar(stmt)
    if existing_product:
        raise ValueError("A product with this SKU already exists in your shop")
    product_dict=product_data.model_dump()

    new_product=Product(
        **product_dict,
        shop_id=shop_id
    )
    try:
        db.add(new_product)
        db.commit()
        db.refresh(new_product)
        return new_product
    except Exception:
        db.roolback()
        raise

from sqlalchemy import select


def get_all_products(db: Session, shop_id: UUID):
    stmt = (
        select(Product)
        .where(
            Product.shop_id == shop_id,
            Product.is_active == True
        )
        .order_by(Product.created_at.desc())
    )

    return db.scalars(stmt).all()


def get_product_by_id(
    db: Session,
    shop_id: UUID,
    product_id: UUID
):
    stmt = select(Product).where(
        Product.id == product_id,
        Product.shop_id == shop_id
    )

    return db.scalars(stmt).first()

from app.schemas.product import ProductUpdate


def update_product(
    db: Session,
    shop_id: UUID,
    product_id: UUID,
    product_data: ProductUpdate
):
    stmt = select(Product).where(
        Product.id == product_id,
        Product.shop_id == shop_id
    )

    product = db.scalars(stmt).first()

    if not product:
        return None

    update_data = product_data.model_dump(exclude_unset=True)

    if not update_data:
        raise ValueError("At least one field is required to update")

    for field, value in update_data.items():
        setattr(product, field, value)

    try:
        db.commit()
        db.refresh(product)
        return product

    except Exception:
        db.rollback()
        raise


def delete_product(
    db: Session,
    shop_id: UUID,
    product_id: UUID
):
    stmt = select(Product).where(
        Product.id == product_id,
        Product.shop_id == shop_id,
        Product.is_active == True
    )

    product = db.scalars(stmt).first()

    if not product:
        return False

    try:
        product.is_active = False

        db.commit()

        return True

    except Exception:
        db.rollback()
        raise