from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy.orm import Session
from app.schemas.user import UserRegister,UserResponse,UserLogin,TokenResponse
from app.database.session import get_db
from app.services.auth_service import register_user,login_user
router=APIRouter(
    prefix="/auth",
    tags=["Authentication"]     
)

@router.post("/register",response_model=UserResponse,status_code=status.HTTP_201_CREATED)
def register(
    user_data:UserRegister,
    db:Session=Depends(get_db)
):
    try:
        user=register_user(db,user_data)
        return user
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )


@router.post("/login", response_model=TokenResponse)
def login(
    user_data: UserLogin,
    db: Session = Depends(get_db)
):
    try:
        return login_user(
            db,
            user_data.email,
            user_data.password
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )