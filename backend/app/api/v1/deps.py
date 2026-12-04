from typing import Sequence

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app import crud
from app.core.database import SessionLocal
from app.core.security import TOKEN_TYPE_ACCESS, decode_token, is_token_revoked
from app.models import ProjectMember, User
from app.schemas import TokenData

VALID_ROLES = ("Owner", "Administrator", "Editor", "Approver", "Viewer")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    payload = decode_token(token)
    if payload is None:
        raise credentials_exception

    if payload.get("type") != TOKEN_TYPE_ACCESS:
        raise credentials_exception

    jti = payload.get("jti")
    if is_token_revoked(jti):
        raise credentials_exception

    username = payload.get("sub")
    if not username:
        raise credentials_exception

    token_data = TokenData(
        username=username,
        user_id=payload.get("user_id"),
        role=payload.get("role"),
        token_type=payload.get("type"),
        jti=jti,
    )
    user = crud.get_user_by_username(db, username=token_data.username)
    if user is None:
        raise credentials_exception
    return user


def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user",
        )
    return current_user


def require_role(allowed_roles: Sequence[str]):
    """Dependency enforcing that the current user holds one of the allowed roles."""
    invalid_roles = [r for r in allowed_roles if r not in VALID_ROLES]
    if invalid_roles:
        raise ValueError(f"Invalid role(s) specified: {invalid_roles}. Valid roles: {VALID_ROLES}")

    allowed_set = set(allowed_roles)

    def role_checker(
        current_user: User = Depends(get_current_active_user),
    ) -> User:
        if current_user.is_superuser:
            return current_user
        if current_user.role and current_user.role.name in allowed_set:
            return current_user
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions",
        )

    return role_checker


def require_project_access(project_id: str):
    """Dependency enforcing that the current user is a member of the target project."""

    def project_access_checker(
        current_user: User = Depends(get_current_active_user),
        db: Session = Depends(get_db),
    ) -> User:
        if current_user.is_superuser:
            return current_user
        member = (
            db.query(ProjectMember)
            .filter(
                ProjectMember.project_id == project_id,
                ProjectMember.user_id == current_user.id,
            )
            .first()
        )
        if not member:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No access to this project",
            )
        return current_user

    return project_access_checker
