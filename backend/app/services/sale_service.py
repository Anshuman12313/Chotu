
from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.shop import Shop
from app.models.product import Product
from app.models.user import User
from app.schemas.sale import SaleCreate
from app.models.sale import Sale
from app.models.sale_item import SaleItem
from app.schemas.stock_movement import StockMovementCreate
from app.services.inventory_service import create_stock_movement
import uuid
from datetime import datetime, timezone


def generate_invoice_number():
    today = datetime.now(timezone.utc).strftime("%Y%m%d")
    unique_suffix = uuid.uuid4().hex[:8].upper()

    return f"INV-{today}-{unique_suffix}"

def get_shop_for_user(db: Session, current_user: User):
    shop = db.scalars(
        select(Shop).where(
            Shop.owner_id == current_user.id
        )
    ).first()

    if not shop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shop not found",
        )

    return shop


def get_locked_products(
    db: Session,
    shop: Shop,
    sale_data: SaleCreate,
):
    # Aggregate quantities in case the same product appears more than once
    requested_quantities = {}

    for item in sale_data.items:
        requested_quantities[item.product_id] = (
            requested_quantities.get(item.product_id, Decimal("0"))
            + item.quantity
        )

    product_ids = list(requested_quantities.keys())

    # Lock product rows in a consistent order
    statement = (
        select(Product)
        .where(
            Product.id.in_(product_ids),
            Product.shop_id == shop.id,
        )
        .order_by(Product.id)
        .with_for_update()
    )

    products = db.scalars(statement).all()

    products_by_id = {
        product.id: product
        for product in products
    }

    # Verify that every requested product belongs to this shop
    if len(products_by_id) != len(product_ids):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="One or more products not found",
        )

    # Validate product status and available stock
    for product_id, requested_quantity in requested_quantities.items():
        product = products_by_id[product_id]

        if not product.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Product '{product.name}' is inactive",
            )

        if product.stock_quantity < requested_quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient stock for '{product.name}'",
            )

    return products_by_id, requested_quantities




from decimal import Decimal, ROUND_HALF_UP

def calculate_sale_totals(products_by_id, requested_quantities):
    subtotal = Decimal("0.00")
    tax_amount = Decimal("0.00")
    sale_items = []

    for product_id, quantity in requested_quantities.items():
        product = products_by_id[product_id]

        unit_price = Decimal(str(product.selling_price))
        gst_rate = Decimal(str(product.gst_rate))

        # Calculate and round item subtotal
        item_subtotal = (unit_price * quantity).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )

        # Calculate and round GST
        item_tax = (
            item_subtotal * gst_rate / Decimal("100")
        ).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )

        # Final item amount
        item_total = item_subtotal + item_tax

        subtotal += item_subtotal
        tax_amount += item_tax

        sale_items.append({
            "product_id": product.id,
            "product_name": product.name,
            "quantity": quantity,
            "unit_price": unit_price,
            "gst_rate": gst_rate,
            "total_price": item_total,
        })

    total_amount = subtotal + tax_amount

    return {
        "subtotal": subtotal,
        "tax_amount": tax_amount,
        "total_amount": total_amount,
        "items": sale_items,
    }





def create_sale(
    db: Session,
    sale_data: SaleCreate,
    current_user: User,
):
    # 1. Find the owner's shop
    shop = get_shop_for_user(db, current_user)

    # 2. Validate products and lock their stock rows
    products_by_id, requested_quantities = get_locked_products(
        db,
        shop,
        sale_data,
    )

    # 3. Calculate invoice amounts
    bill = calculate_sale_totals(
        products_by_id,
        requested_quantities,
    )

    # 4. Generate invoice number
    invoice_number = generate_invoice_number()

    # 5. Create sale record
    sale = Sale(
        shop_id=shop.id,
        invoice_number=invoice_number,
        subtotal=bill["subtotal"],
        tax_amount=bill["tax_amount"],
        total_amount=bill["total_amount"],
        payment_method=sale_data.payment_method,
    )

    db.add(sale)

    # Execute INSERT so sale.id is available
    db.flush()

    # 6. Create sale item records
    for item_data in bill["items"]:
        sale_item = SaleItem(
            sale_id=sale.id,
            product_id=item_data["product_id"],
            product_name=item_data["product_name"],
            quantity=item_data["quantity"],
            unit_price=item_data["unit_price"],
            gst_rate=item_data["gst_rate"],
            total_price=item_data["total_price"],
        )

        db.add(sale_item)

    # 7. Deduct stock and record stock movements
    for product_id, quantity in requested_quantities.items():
        movement_data = StockMovementCreate(
            product_id=product_id,
            quantity=-quantity,
            movement_type="sale",
            note=f"Sale invoice {invoice_number}",
        )

        create_stock_movement(
            db=db,
            movement_data=movement_data,
            current_user=current_user,
        )

    # 8. Flush pending sale item records
    db.flush()

    return sale


def get_sales(
    db: Session,
    current_user: User,
    skip: int = 0,
    limit: int = 20
):
    shop = get_shop_for_user(db, current_user)

    statement = (
        select(Sale)
        .where(Sale.shop_id == shop.id)
        .order_by(Sale.created_at.desc())
        .offset(skip)
        .limit(limit)
    )

    sales = db.execute(statement).scalars().all()

    return sales