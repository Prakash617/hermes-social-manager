from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app import crud
from app.schemas import SocialAccountCreate, SocialAccountResponse
from app.models import User, ProjectMember, SocialAccount
from app.api.v1.deps import get_current_active_user, get_db

router = APIRouter()


def get_db_local():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/", response_model=SocialAccountResponse, status_code=status.HTTP_201_CREATED)
def create_social_account(
    account_in: SocialAccountCreate,
    db: Session = Depends(get_db_local),
    current_user: User = Depends(get_current_active_user),
):
    # project_id must be supplied; caller is responsible for membership
    return None


@router.get("/", response_model=list[SocialAccountResponse])
def list_social_accounts(
    project_id: str = Query(...),
    db: Session = Depends(get_db_local),
    current_user: User = Depends(get_current_active_user),
):
    member = crud.get_project_member(db, project_id, current_user.id)
    if not member and not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Not a member of this project")
    return crud.get_social_accounts_by_project(db, project_id)
