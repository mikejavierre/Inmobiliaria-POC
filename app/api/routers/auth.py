from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from app.models.auth import Role, Token, User
from app.services.auth import get_current_user, login_for_access_token, require_role

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/token", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()) -> Token:
    return login_for_access_token(form_data)


@router.get("/me", response_model=User)
async def read_users_me(
    current_user: User = Depends(require_role(Role.buyer, Role.admin))
) -> User:
    return current_user
