from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.user import User
from app.schemas.shop import ShopCreate,ShopResponse,ShopUpdate
from app.services.shop_service import create_shop,get_shop_by_owner,update_shop,delete_shop
from app.api.dependencies import get_current_user
router=APIRouter(
    prefix="/shops",
    tags=["Shops"]
)

@router.post("/",response_model=ShopResponse,status_code=status.HTTP_201_CREATED)
def create_new_shop(
    shop_data:ShopCreate,
    db:Session=Depends(get_db),
    current_user:User=Depends(get_current_user)
):
    try:
        shop=create_shop(
            db=db,
            owner_id=current_user.id,
            shop_data=shop_data
        )
        return shop
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.get("/getshop", response_model=ShopResponse)
def get_my_shop(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return get_shop_by_owner(
            db=db,
            owner_id=current_user.id
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.patch("/updateshop",response_model=ShopResponse)
def update_my_shop(
        shop_data:ShopUpdate,
        db:Session=Depends(get_db),
        current_user:User=Depends(get_current_user)
):
    try:
        return update_shop(
            db=db,
            owner_id=current_user.id,
            shop_data=shop_data
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.delete("/deleteshop",status_code=status.HTTP_204_NO_CONTENT)
def delete_my_shop(
    db:Session=Depends(get_db),
    current_user:User=Depends(get_current_user)
):
    try:
        delete_shop(
            db=db,
            owner_id=current_user.id
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )