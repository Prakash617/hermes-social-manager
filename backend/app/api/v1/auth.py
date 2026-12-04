import logging
from typing import Optional

from fastapi import APIRouter, Body, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import crud
from app.api.v1.deps import get_current_active_user, get_db, oauth2_scheme
from app.core.security import (
    TOKEN_TYPE_REFRESH,
    create_access_token,
    create_refresh_token,
    decode_token,
    get_password_hash,
    is_token_revoked,
    revoke_token,
    verify_password,
)
from app.models import User
from app.schemas import (
    ChangePasswordRequest,
    LogoutRequest,
    MessageResponse,
    RegisterResponse,
    Token,
    TokenRefreshRequest,
    UserCreate,
    UserLogin,
    UserResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter()


def _build_token_claims(user: User) -> dict[str, Optional[str]]:
    return {
        "sub": user.username,
        "user_id": user.id,
        "role": user.role.name if user.role else None,
    }


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    user_in: UserCreate,
    db: Session = Depends(get_db),
) -> RegisterResponse:
    if crud.get_user_by_email(db, user_in.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )
    if crud.get_user_by_username(db, user_in.username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken",
        )

    hashed_password = get_password_hash(user_in.password)
    viewer_role = crud.get_or_create_role(
        db,
        name="Viewer",
        description="Read-only viewer role",
    )
    user = crud.create_user(
        db,
        user_in=user_in,
        hashed_password=hashed_password,
        role_id=viewer_role.id,
    )

    claims = _build_token_claims(user)
    access_token = create_access_token(data=claims)
    refresh_token = create_refresh_token(data={"sub": user.username, "user_id": user.id})

    logger.info("Registered new user id=%s username=%s", user.id, user.username)
    return RegisterResponse(
        user=UserResponse.model_validate(user),
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
    )


@router.post("/login", response_model=Token)
def login(
    user_in: UserLogin,
    db: Session = Depends(get_db),
) -> Token:
    user = crud.authenticate_user(db, user_in.username, user_in.password)
    if not user:
        logger.warning("Failed login attempt for username=%s", user_in.username)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user",
        )

    claims = _build_token_claims(user)
    access_token = create_access_token(data=claims)
    refresh_token = create_refresh_token(data={"sub": user.username, "user_id": user.id})

    logger.info("User logged in id=%s username=%s", user.id, user.username)
    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
    )


@router.post("/refresh", response_model=Token)
def refresh_token(
    body: TokenRefreshRequest,
    db: Session = Depends(get_db),
) -> Token:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired refresh token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    payload = decode_token(body.refresh_token)
    if payload is None or payload.get("type") != TOKEN_TYPE_REFRESH:
        raise credentials_exception

    if is_token_revoked(payload.get("jti")):
        raise credentials_exception

    username = payload.get("sub")
    if not username:
        raise credentials_exception

    user = crud.get_user_by_username(db, username)
    if user is None or not user.is_active:
        raise credentials_exception

    # Rotate refresh token: revoke the old refresh token and issue a fresh pair
    revoke_token(payload)

    claims = _build_token_claims(user)
    new_access_token = create_access_token(data=claims)
    new_refresh_token = create_refresh_token(data={"sub": user.username, "user_id": user.id})

    logger.info("Refreshed tokens for user id=%s", user.id)
    return Token(
        access_token=new_access_token,
        refresh_token=new_refresh_token,
        token_type="bearer",
    )


@router.post("/logout", response_model=MessageResponse)
def logout(
    body: Optional[LogoutRequest] = Body(default=None),
    token: str = Depends(oauth2_scheme),
    current_user: User = Depends(get_current_active_user),
) -> MessageResponse:
    access_payload = decode_token(token)
    if access_payload is not None:
        revoke_token(access_payload)

    if body and body.refresh_token:
        refresh_payload = decode_token(body.refresh_token)
        if (
            refresh_payload is not None
            and refresh_payload.get("type") == TOKEN_TYPE_REFRESH
            and refresh_payload.get("sub") == current_user.username
        ):
            revoke_token(refresh_payload)

    logger.info("User logged out id=%s", current_user.id)
    return MessageResponse(message="Successfully logged out")


@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: User = Depends(get_current_active_user),
) -> User:
    return current_user


@router.post("/change-password", response_model=MessageResponse)
def change_password(
    body: ChangePasswordRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> MessageResponse:
    if not verify_password(body.old_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect",
        )
    if body.old_password == body.new_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be different from current password",
        )

    new_hashed_password = get_password_hash(body.new_password)
    crud.update_user_password(db, current_user, new_hashed_password)

    logger.info("Password changed for user id=%s", current_user.id)
    return MessageResponse(message="Password changed successfully")
