from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import SessionLocal, get_db
from app import crud
from app.schemas import SocialAccountCreate, SocialAccountResponse
from app.models import ProjectMember
from app.api.deps import get_current_active_user, require_project_access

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
    current_user=Depends(get_current_active_user),
):
    # Verify project access via body? We need project_id — add it to the request.
    # For now, require project_id query param
    raise HTTPException(status_code=501, detail="Use /social-accounts/?project_id= to create")


@router.get("/", response_model=list[SocialAccountResponse])
def list_social_accounts(
    project_id: str,
    db: Session = Depends(get_db_local),
    current_user=Depends(require_project_access(project_id)),
):
    return crud.get_social_accounts_by_project(db, project_id)
