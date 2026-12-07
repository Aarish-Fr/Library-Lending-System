from fastapi import APIRouter, Depends, status

from library_lending.users.models import User
from library_lending.users.service import UserService
from library_lending.users.schemas import UserCreate, UserLogin, UserResponse, TokenResponse
from library_lending.dependencies import get_user_service, get_current_user

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_user(
    data       : UserCreate,
    service    : UserService = Depends(get_user_service)
) -> UserResponse:
    
    user = service.register(email=data.email, password=data.password)
    return UserResponse.model_validate(user)

@router.post("/login")
def login_user(
    data        : UserLogin,
    service     : UserService = Depends(get_user_service)
) -> TokenResponse:

    token = service.login(email=data.email, password=data.password)
    return TokenResponse(access_token=token)

@router.get("/me")
def get_authenticated_user(
    current_user    : User = Depends(get_current_user)
) -> UserResponse:
    return UserResponse.model_validate(current_user)