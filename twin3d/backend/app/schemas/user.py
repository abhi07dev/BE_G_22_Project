from pydantic import BaseModel, Field
from typing import Optional

class UserCreate(BaseModel):
    email: str = Field(..., description='Email address')
    password: str = Field(..., min_length=8, description='Password')
    role: str = Field(default='user', description='User role')

class UserLogin(BaseModel):
    email: str = Field(..., description='Email address')
    password: str = Field(..., description='Password')

class UserInDB(BaseModel):
    id: int
    email: str
    password_hash: str
    role: str

class UserResponse(BaseModel):
    id: int
    email: str
    role: str

class Token(BaseModel):
    access_token: str
    token_type: str = 'bearer'

