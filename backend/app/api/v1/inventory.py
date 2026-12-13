
from uuid import UUID

from fastapi import APIRouter, Depends, status,Query,HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.api.dependencies import get_current_user

from app.models.user import User
from app.schemas.stock_movement import (
    StockMovementCreate,
    StockMovementResponse,
    InventoryItemResponse
)
from app.services.inventory_service import create_stock_movement,get_inventory,get_low_stock_products,get_stock_history,get_all_stock_history


router = APIRouter(
    prefix="/inventory",
    tags=["Inventory"],
)


@router.post(
    "/adjustments",
    response_model=StockMovementResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_stock_movement(
    movement_data: StockMovementCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        movement = create_stock_movement(
            db=db,
            movement_data=movement_data,
            current_user=current_user,
        )

        db.commit()
        db.refresh(movement)

        return movement

    except Exception:
        db.rollback()
        raise


@router.get(
    "/",
    response_model=list[InventoryItemResponse],
)
def list_inventory(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_inventory(
        db=db,
        current_user=current_user,
    )


@router.get(
    "/low-stock",
    response_model=list[InventoryItemResponse]
)
def get_low_stock(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_low_stock_products(db, current_user)


@router.get(
    "/history/{product_id}",
    response_model=list[StockMovementResponse]
)
def get_product_stock_history(
    product_id: UUID,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_stock_history(
        db=db,
        current_user=current_user,
        product_id=product_id,
        skip=skip,
        limit=limit
    )


@router.get(
    "/history",
    response_model=list[StockMovementResponse]
)
def get_all_inventory_history(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_all_stock_history(
        db=db,
        current_user=current_user,
        skip=skip,
        limit=limit
    )