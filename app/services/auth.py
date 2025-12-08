from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import Depends, HTTPException, Security, status
from fastapi.security import (
    OAuth2PasswordBearer,
    OAuth2PasswordRequestForm,
    SecurityScopes,
)
from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import get_settings
from app.models.auth import Role, Token, TokenPayload, User, UserInDB

settings = get_settings()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/token",
    scopes={
        Role.buyer.value: "Permisos de comprador para interactuar con el chat y las propiedades",
        Role.admin.value: "Permisos de administrador para gestionar leads y propiedades",
    },
)

FAKE_USERS_DB: dict[str, UserInDB] = {
    "buyer1": UserInDB(
        username="buyer1",
        full_name="Comprador Demo",
        role=Role.buyer,
        hashed_password=pwd_context.hash("buyer123"),
        disabled=False,
        created_at=datetime.now(timezone.utc),
    ),
    "admin1": UserInDB(
        username="admin1",
        full_name="Administrador Demo",
        role=Role.admin,
        hashed_password=pwd_context.hash("admin123"),
        disabled=False,
        created_at=datetime.now(timezone.utc),
    ),
}


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_user(username: str) -> Optional[UserInDB]:
    return FAKE_USERS_DB.get(username)


def authenticate_user(username: str, password: str) -> Optional[UserInDB]:
    user = get_user(username)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    if user.disabled:
        return None
    return user


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.access_token_expire_minutes)
    )
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode,
        settings.secret_key,
        algorithm=settings.algorithm,
    )
    return encoded_jwt


def get_current_user(
    security_scopes: SecurityScopes, token: str = Depends(oauth2_scheme)
) -> User:
    authenticate_header = f'Bearer scope="{security_scopes.scope_str}"' if security_scopes.scopes else "Bearer"
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token inválido o ausente",
        headers={"WWW-Authenticate": authenticate_header},
    )
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm],
        )
        token_data = TokenPayload(**payload)
    except JWTError as exc:  # type: ignore[assignment]
        raise credentials_exception from exc

    user = get_user(token_data.sub)
    if user is None or user.disabled:
        raise credentials_exception

    token_scopes = payload.get("scopes", [])
    if security_scopes.scopes:
        has_scope = any(scope in token_scopes for scope in security_scopes.scopes)
        if not has_scope:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tienes permisos para acceder a este recurso",
                headers={"WWW-Authenticate": authenticate_header},
            )
    return user


def require_role(*allowed_roles: Role):
    scopes = [role.value for role in allowed_roles]

    def dependency(current_user: User = Security(get_current_user, scopes=scopes)) -> User:
        return current_user

    return dependency


def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
) -> Token:
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(
        data={"sub": user.username, "role": user.role, "scopes": [user.role.value]}
    )
    return Token(access_token=access_token)
