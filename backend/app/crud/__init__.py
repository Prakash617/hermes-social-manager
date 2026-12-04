from typing import Optional

from sqlalchemy.orm import Session

from app.core.security import verify_password
from app.models import Role, User, Project, ProjectMember
from app.schemas import UserCreate, ProjectCreate


def get_user_by_id(db: Session, user_id: str) -> Optional[User]:
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.query(User).filter(User.email == email).first()


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    return db.query(User).filter(User.username == username).first()


def create_user(
    db: Session,
    user_in: UserCreate,
    hashed_password: str,
    role_id: Optional[str] = None,
) -> User:
    user = User(
        email=user_in.email,
        username=user_in.username,
        hashed_password=hashed_password,
        full_name=user_in.full_name,
        role_id=role_id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    """Authenticate a user by username or email and verify password."""
    user = get_user_by_username(db, username)
    if user is None:
        user = get_user_by_email(db, username)
    if user is None:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


def update_user_password(db: Session, user: User, new_hashed_password: str) -> User:
    """Update a user's hashed password."""
    user.hashed_password = new_hashed_password
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_role_by_name(db: Session, name: str) -> Optional[Role]:
    return db.query(Role).filter(Role.name == name).first()


def get_or_create_role(
    db: Session,
    name: str,
    description: Optional[str] = None,
    permissions: Optional[dict] = None,
) -> Role:
    """Retrieve a role by name, creating it if it does not yet exist."""
    role = get_role_by_name(db, name)
    if role is not None:
        return role
    role = Role(
        name=name,
        description=description or f"{name} role",
        permissions=permissions or {},
    )
    db.add(role)
    db.commit()
    db.refresh(role)
    return role


def get_project_by_slug(db: Session, slug: str) -> Optional[Project]:
    return db.query(Project).filter(Project.slug == slug).first()


def create_project(db: Session, project_in: ProjectCreate, owner_id: str) -> Project:
    project = Project(
        name=project_in.name,
        slug=project_in.slug,
        description=project_in.description,
        brand_voice=project_in.brand_voice,
        language=project_in.language,
        website=project_in.website,
        owner_id=owner_id,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def get_projects(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Project).offset(skip).limit(limit).all()


def get_social_accounts_by_project(db: Session, project_id: str):
    from app.models import SocialAccount
    return db.query(SocialAccount).filter(SocialAccount.project_id == project_id).all()


def get_project_member(db: Session, project_id: str, user_id: str) -> Optional[ProjectMember]:
    return (
        db.query(ProjectMember)
        .filter(ProjectMember.project_id == project_id, ProjectMember.user_id == user_id)
        .first()
    )
