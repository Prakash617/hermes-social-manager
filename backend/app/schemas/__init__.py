from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Any, Optional
from datetime import datetime


class UserCreate(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=100)
    password: str = Field(..., min_length=8)
    full_name: Optional[str] = None


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    id: str
    email: str
    username: str
    full_name: Optional[str] = None
    is_active: bool
    role: Optional[str] = None
    created_at: datetime

    @field_validator("role", mode="before")
    @classmethod
    def extract_role_name(cls, v: Any) -> Optional[str]:
        if v is None or isinstance(v, str):
            return v
        return getattr(v, "name", str(v))

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RegisterResponse(BaseModel):
    user: UserResponse
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenRefreshRequest(BaseModel):
    refresh_token: str


class LogoutRequest(BaseModel):
    refresh_token: Optional[str] = None


class ChangePasswordRequest(BaseModel):
    old_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=8)


class MessageResponse(BaseModel):
    message: str


class TokenData(BaseModel):
    username: Optional[str] = None
    user_id: Optional[str] = None
    role: Optional[str] = None
    token_type: Optional[str] = None
    jti: Optional[str] = None


class ProjectBase(BaseModel):
    name: str
    slug: str
    description: Optional[str] = None
    brand_voice: Optional[str] = "Professional"
    language: str = "en"
    website: Optional[str] = None


class ProjectCreate(ProjectBase):
    pass


class ProjectResponse(ProjectBase):
    id: str
    owner_id: Optional[str] = None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class SocialAccountBase(BaseModel):
    platform: str
    account_name: str
    account_id_on_platform: Optional[str] = None
    page_id: Optional[str] = None


class SocialAccountCreate(SocialAccountBase):
    pass


class SocialAccountResponse(SocialAccountBase):
    id: str
    project_id: str
    is_active: bool
    is_connected: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ContentPostBase(BaseModel):
    title: Optional[str] = None
    body: str
    brand_voice: Optional[str] = None
    language: str = "en"


class ContentPostCreate(ContentPostBase):
    pass


class ContentPostResponse(ContentPostBase):
    id: str
    project_id: str
    status: str
    ai_generated: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ApprovalCreate(BaseModel):
    content_post_id: str
    post_target_id: str
    expires_at: datetime


class ApprovalResponse(BaseModel):
    id: str
    status: str
    approval_token: str
    created_at: datetime

    class Config:
        from_attributes = True
