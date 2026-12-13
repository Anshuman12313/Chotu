
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.api.dependencies import get_current_user

from app.models.user import User
from app.schemas.sale import SaleCreate, SaleResponse
from app.services.sale_service import create_sale


router = APIRouter(
    prefix="/sales",
    tags=["Sales"],
)


@router.post(
    "/",
    response_model=SaleResponse,
    status_code=status.HTTP_201_CREATED,
)
def make_sale(
    sale_data: SaleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        sale = create_sale(
            db=db,
            sale_data=sale_data,
            current_user=current_user,
        )

        db.commit()
        db.refresh(sale)

        return sale

    except Exception:
        db.rollback()
        raise
