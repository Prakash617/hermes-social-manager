from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import SessionLocal, get_db
from app import crud
from app.schemas import ProjectCreate, ProjectResponse
from app.models import User, Project, ProjectMember, Role
from app.api.v1.deps import get_current_active_user, require_role

router = APIRouter()


def get_db_local():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(
    project_in: ProjectCreate,
    db: Session = Depends(get_db_local),
    current_user: User = Depends(get_current_active_user),
):
    if crud.get_project_by_slug(db, project_in.slug):
        raise HTTPException(status_code=400, detail="Project slug already taken")
    project = crud.create_project(db, project_in, owner_id=current_user.id)
    # Add owner as member with Owner role
    owner_role = crud.get_role_by_name(db, "Owner")
    if owner_role:
        db.add(ProjectMember(project_id=project.id, user_id=current_user.id, role_id=owner_role.id))
        db.commit()
    return project


@router.get("/", response_model=list[ProjectResponse])
def list_projects(
    db: Session = Depends(get_db_local),
    current_user: User = Depends(get_current_active_user),
):
    if current_user.is_superuser:
        return crud.get_projects(db)
    # Return only projects the user is a member of
    members = (
        db.query(ProjectMember)
        .filter(ProjectMember.user_id == current_user.id)
        .all()
    )
    project_ids = [m.project_id for m in members]
    if not project_ids:
        return []
    return db.query(Project).filter(Project.id.in_(project_ids)).all()


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(
    project_id: str,
    db: Session = Depends(get_db_local),
    current_user: User = Depends(get_current_active_user),
):
    project = crud.get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    # Check access
    if not current_user.is_superuser:
        member = (
            db.query(ProjectMember)
            .filter(ProjectMember.project_id == project_id, ProjectMember.user_id == current_user.id)
            .first()
        )
        if not member:
            raise HTTPException(status_code=403, detail="No access to this project")
    return project
