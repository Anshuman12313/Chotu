from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from app.models.user import User
from app.schemas.user import UserRegister
from app.core.security import hash_password
from app.core.security import verify_password,create_access_token
def register_user(db:Session,user_data:UserRegister):
    email=str(user_data.email).strip().lower()
    #db.scalar is used when you know you are going to get only single value
    existing_user=db.scalar(
        select(User).where(User.email==email)
    )
    if existing_user:
        raise ValueError("the email already exist")

    user=User(
        full_name=user_data.full_name.strip(),
        email=email,
        phone=user_data.phone,
        password_hash=hash_password(user_data.password)
    )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise ValueError("Email already registered")

    return user


def login_user(db: Session, email: str, password: str):
    email = email.strip().lower()

    user = db.scalar(
        select(User).where(User.email == email)
    )

    if not user:
        raise ValueError("Invalid email or password")

    if not verify_password(password, user.password_hash):
        raise ValueError("Invalid email or password")

    if not user.is_active:
        raise ValueError("Your account is inactive")

    access_token = create_access_token(
        data={"sub": str(user.id)}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }