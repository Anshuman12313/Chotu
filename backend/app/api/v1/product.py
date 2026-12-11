from uuid import UUID
from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.user import User
from app.schemas.product import ProductCreate,ProductResponse,ProductUpdate
from app.services.product_service import create_product,get_all_products,get_product_by_id,update_product,delete_product
from app.services.shop_service import get_shop_by_owner
from app.api.dependencies import get_current_user

router=APIRouter(
    prefix="/products",
    tags=["products"]
)

@router.post("/",response_model=ProductResponse,status_code=status.HTTP_201_CREATED)
def add_product(
    product_data:ProductCreate,
    db:Session=Depends(get_db),
    current_user:User=Depends(get_current_user)
):
    shop=get_shop_by_owner(db,current_user.id)
    if not shop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shop not found. Please create your shop first"
        )
    try:
        return create_product(
            db=db,
            shop_id=shop.id,
            product_data=product_data
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )


@router.get(
    "/",
    response_model=list[ProductResponse]
)
def list_products(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    shop = get_shop_by_owner(db, current_user.id)

    if not shop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shop not found"
        )

    return get_all_products(
        db=db,
        shop_id=shop.id
    )

@router.get(
    "/{product_id}",
    response_model=ProductResponse
)
def get_product(
    product_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    shop = get_shop_by_owner(db, current_user.id)

    if not shop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shop not found"
        )

    product = get_product_by_id(
        db=db,
        shop_id=shop.id,
        product_id=product_id
    )

    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    return product


@router.patch(
    "/{product_id}",
    response_model=ProductResponse
)
def edit_product(
    product_id: UUID,
    product_data: ProductUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    shop = get_shop_by_owner(db, current_user.id)

    if not shop:
        raise HTTPException(
            status_code=404,
            detail="Shop not found"
        )

    try:
        product = update_product(
            db=db,
            shop_id=shop.id,
            product_id=product_id,
            product_data=product_data
        )
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return product

@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def remove_product(
    product_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    shop = get_shop_by_owner(db, current_user.id)

    if not shop:
        raise HTTPException(
            status_code=404,
            detail="Shop not found"
        )

    deleted = delete_product(
        db=db,
        shop_id=shop.id,
        product_id=product_id
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )