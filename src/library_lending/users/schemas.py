from typing import Annotated
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, field_validator, EmailStr, StringConstraints

class UserCreate(BaseModel):
    email           : Annotated[EmailStr, StringConstraints(to_lower=True)]     # Annotated allow to attach extra validation rule or transformation directly to a stnrd python data type
    password        : str = Field(..., min_length=8, max_length=128)

    @field_validator("password")
    @classmethod
    def secure_password_requirements(cls, val: str) -> str:
        if not any(char.isupper() for char in val):
            raise ValueError("Password must contain at least one upper-case letter")
        
        if not any(not char.isalnum() for char in val):     # isalnum means is alpha-numeric, not makes it check for anything except alphabet or numbers
            raise ValueError("Password must contain at least one special character")
        
        return val

class UserLogin(BaseModel):
    email           : Annotated[EmailStr, StringConstraints(to_lower=True)]
    password        : str

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id              : int
    email           : EmailStr
    created_at      : datetime

class TokenResponse(BaseModel):
    access_token    : str
    token_type      : str = "bearer"