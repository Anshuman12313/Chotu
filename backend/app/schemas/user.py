#schemas tell how data will enter and leave your api
from uuid import UUID
from datetime import datetime

from pydantic import BaseModel,EmailStr,Field,ConfigDict

class UserRegister(BaseModel):
    full_name:str=Field(min_length=2,max_length=100)
    email:EmailStr
    phone:str|None=Field(default=None,max_length=15)
    password:str=Field(min_length=8,max_lenght=128)


class UserResponse(BaseModel):
    id:UUID
    full_name:str
    email:EmailStr
    phone:str|None
    is_active:bool
    created_at:datetime
    model_config=ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token:str
    token_type:str="bearer"

class UserLogin(BaseModel):
    email: EmailStr
    password: str