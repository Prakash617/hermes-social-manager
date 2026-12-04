import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Boolean, DateTime, Integer, Text, ForeignKey,
    Enum, Numeric, Index, UniqueConstraint, CheckConstraint
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from app.core.database import Base


def generate_uuid():
    return str(uuid.uuid4())


class TimestampMixin:
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    is_active = Column(Boolean, default=True, nullable=False)
    is_superuser = Column(Boolean, default=False, nullable=False)

    role_id = Column(UUID(as_uuid=False), ForeignKey("roles.id", ondelete="SET NULL"), nullable=True)
    role = relationship("Role", back_populates="users")

    project_members = relationship("ProjectMember", back_populates="user", cascade="all, delete-orphan")
    owned_projects = relationship("Project", back_populates="owner", cascade="all, delete-orphan")
    approvals = relationship("Approval", back_populates="user")
    publishing_jobs = relationship("PublishingJob", back_populates="user")
    audit_logs = relationship("AuditLog", back_populates="user")


class Role(Base, TimestampMixin):
    __tablename__ = "roles"

    id = Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    name = Column(String(50), unique=True, nullable=False)  # Owner, Administrator, Editor, Approver, Viewer
    description = Column(Text)
    permissions = Column(JSONB, default=dict)

    users = relationship("User", back_populates="role")


class Project(Base, TimestampMixin):
    __tablename__ = "projects"

    id = Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    name = Column(String(200), nullable=False)
    slug = Column(String(200), unique=True, nullable=False, index=True)
    description = Column(Text)
    logo_url = Column(String(500))
    brand_colors = Column(JSONB, default=dict)  # {primary, secondary, accent}
    brand_voice = Column(String(100))  # Professional, Educational, Friendly, Promotional, Technical, Inspirational, Casual
    target_audience = Column(Text)
    language = Column(String(10), default="en")
    website = Column(String(500))
    settings = Column(JSONB, default=dict)
    is_active = Column(Boolean, default=True, nullable=False)

    owner_id = Column(UUID(as_uuid=False), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    owner = relationship("User", back_populates="owned_projects")

    members = relationship("ProjectMember", back_populates="project", cascade="all, delete-orphan")
    social_accounts = relationship("SocialAccount", back_populates="project", cascade="all, delete-orphan")
    campaigns = relationship("Campaign", back_populates="project", cascade="all, delete-orphan")
    content_posts = relationship("ContentPost", back_populates="project", cascade="all, delete-orphan")
    media_files = relationship("MediaFile", back_populates="project", cascade="all, delete-orphan")
    approvals = relationship("Approval", back_populates="project")
    publishing_jobs = relationship("PublishingJob", back_populates="project")
    analytics_snapshots = relationship("AnalyticsSnapshot", back_populates="project")


class ProjectMember(Base, TimestampMixin):
    __tablename__ = "project_members"

    id = Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    project_id = Column(UUID(as_uuid=False), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(UUID(as_uuid=False), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role_id = Column(UUID(as_uuid=False), ForeignKey("roles.id", ondelete="SET NULL"), nullable=True)

    project = relationship("Project", back_populates="members")
    user = relationship("User", back_populates="project_members")
    role = relationship("Role")

    __table_args__ = (
        UniqueConstraint("project_id", "user_id", name="uq_project_member"),
    )


class SocialAccount(Base, TimestampMixin):
    __tablename__ = "social_accounts"

    id = Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    project_id = Column(UUID(as_uuid=False), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    platform = Column(String(50), nullable=False, index=True)  # facebook, instagram, linkedin, youtube
    account_name = Column(String(200), nullable=False)
    account_id_on_platform = Column(String(200), nullable=True)  # Platform-native ID
    page_id = Column(String(200), nullable=True)  # Facebook Page ID / Instagram account ID
    is_active = Column(Boolean, default=True, nullable=False)
    is_connected = Column(Boolean, default=False, nullable=False)
    scopes = Column(JSONB, default=list)
    token_expires_at = Column(DateTime, nullable=True)

    project = relationship("Project", back_populates="social_accounts")
    oauth_credential = relationship("OAuthCredential", back_populates="social_account", uselist=False, cascade="all, delete-orphan")
    post_targets = relationship("PostTarget", back_populates="social_account", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_social_accounts_project_platform", "project_id", "platform"),
    )


class OAuthCredential(Base, TimestampMixin):
    __tablename__ = "oauth_credentials"

    id = Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    social_account_id = Column(UUID(as_uuid=False), ForeignKey("social_accounts.id", ondelete="CASCADE"), nullable=False)
    access_token_encrypted = Column(Text, nullable=False)  # Encrypted
    refresh_token_encrypted = Column(Text, nullable=True)  # Encrypted
    token_type = Column(String(50), default="Bearer")
    expires_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    social_account = relationship("SocialAccount", back_populates="oauth_credential")


class Campaign(Base, TimestampMixin):
    __tablename__ = "campaigns"

    id = Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    project_id = Column(UUID(as_uuid=False), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    status = Column(String(50), default="draft")  # draft, active, paused, completed, cancelled
    start_date = Column(DateTime, nullable=True)
    end_date = Column(DateTime, nullable=True)
    goals = Column(JSONB, default=list)
    budget = Column(Numeric(12, 2), nullable=True)
    settings = Column(JSONB, default=dict)

    project = relationship("Project", back_populates="campaigns")
    content_posts = relationship("ContentPost", back_populates="campaign")


class ContentPost(Base, TimestampMixin):
    __tablename__ = "content_posts"

    id = Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    project_id = Column(UUID(as_uuid=False), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    campaign_id = Column(UUID(as_uuid=False), ForeignKey("campaigns.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(500), nullable=True)
    body = Column(Text, nullable=False)  # Base content
    ai_generated = Column(Boolean, default=False, nullable=False)
    ai_prompt = Column(Text, nullable=True)
    brand_voice = Column(String(100), nullable=True)
    language = Column(String(10), default="en")
    status = Column(String(50), default="draft")  # draft, pending_approval, approved, rejected, scheduled, publishing, published, failed, cancelled, expired

    project = relationship("Project", back_populates="content_posts")
    campaign = relationship("Campaign", back_populates="content_posts")
    versions = relationship("PostVersion", back_populates="content_post", cascade="all, delete-orphan")
    targets = relationship("PostTarget", back_populates="content_post", cascade="all, delete-orphan")
    media = relationship("PostMedia", back_populates="content_post", cascade="all, delete-orphan")
    approvals = relationship("Approval", back_populates="content_post")
    publishing_jobs = relationship("PublishingJob", back_populates="content_post")

    __table_args__ = (
        Index("ix_content_posts_project_status", "project_id", "status"),
    )


class PostVersion(Base, TimestampMixin):
    __tablename__ = "post_versions"

    id = Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    content_post_id = Column(UUID(as_uuid=False), ForeignKey("content_posts.id", ondelete="CASCADE"), nullable=False)
    version_number = Column(Integer, default=1, nullable=False)
    body = Column(Text, nullable=False)
    platform_variants = Column(JSONB, default=dict)  # {facebook: {...}, instagram: {...}, ...}
    change_summary = Column(Text, nullable=True)
    is_current = Column(Boolean, default=True, nullable=False)

    content_post = relationship("ContentPost", back_populates="versions")


class PostTarget(Base, TimestampMixin):
    __tablename__ = "post_targets"

    id = Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    content_post_id = Column(UUID(as_uuid=False), ForeignKey("content_posts.id", ondelete="CASCADE"), nullable=False)
    social_account_id = Column(UUID(as_uuid=False), ForeignKey("social_accounts.id", ondelete="CASCADE"), nullable=False)
    platform = Column(String(50), nullable=False)
    platform_specific_content = Column(JSONB, default=dict)  # Caption, hashtags, etc. per platform
    scheduled_at = Column(DateTime, nullable=True)  # UTC
    published_at = Column(DateTime, nullable=True)
    platform_post_id = Column(String(200), nullable=True)  # ID returned by platform API
    platform_post_url = Column(String(500), nullable=True)
    status = Column(String(50), default="draft")  # draft, pending_approval, approved, scheduled, publishing, published, failed, cancelled

    content_post = relationship("ContentPost", back_populates="targets")
    social_account = relationship("SocialAccount", back_populates="post_targets")
    publishing_jobs = relationship("PublishingJob", back_populates="post_target")

    __table_args__ = (
        Index("ix_post_targets_scheduled", "scheduled_at"),
        Index("ix_post_targets_account_status", "social_account_id", "status"),
    )


class PostMedia(Base, TimestampMixin):
    __tablename__ = "post_media"

    id = Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    content_post_id = Column(UUID(as_uuid=False), ForeignKey("content_posts.id", ondelete="CASCADE"), nullable=False)
    media_file_id = Column(UUID(as_uuid=False), ForeignKey("media_files.id", ondelete="SET NULL"), nullable=True)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(50), nullable=False)  # image, video, thumbnail
    file_size = Column(Integer, nullable=True)
    mime_type = Column(String(100), nullable=True)
    width = Column(Integer, nullable=True)
    height = Column(Integer, nullable=True)
    duration = Column(Integer, nullable=True)  # seconds for video
    checksum = Column(String(64), nullable=True)  # SHA-256
    platform_variants = Column(JSONB, default=dict)  # Platform-specific processing info

    content_post = relationship("ContentPost", back_populates="media")


class MediaFile(Base, TimestampMixin):
    __tablename__ = "media_files"

    id = Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    project_id = Column(UUID(as_uuid=False), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(50), nullable=False)  # image, video, thumbnail, logo
    mime_type = Column(String(100), nullable=True)
    file_size = Column(Integer, nullable=True)
    width = Column(Integer, nullable=True)
    height = Column(Integer, nullable=True)
    duration = Column(Integer, nullable=True)
    checksum = Column(String(64), nullable=True)
    storage_quota_bytes = Column(Integer, default=0)
    alt_text = Column(String(500), nullable=True)
    tags = Column(JSONB, default=list)

    project = relationship("Project", back_populates="media_files")


class Approval(Base, TimestampMixin):
    __tablename__ = "approvals"

    id = Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    project_id = Column(UUID(as_uuid=False), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    content_post_id = Column(UUID(as_uuid=False), ForeignKey("content_posts.id", ondelete="CASCADE"), nullable=False)
    post_target_id = Column(UUID(as_uuid=False), ForeignKey("post_targets.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(UUID(as_uuid=False), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    status = Column(String(50), default="pending")  # pending, approved, rejected, expired
    approval_token = Column(String(255), unique=True, nullable=False, index=True)  # Single-use signed token
    approved_at = Column(DateTime, nullable=True)
    expires_at = Column(DateTime, nullable=False)
    rejection_reason = Column(Text, nullable=True)
    change_request = Column(Text, nullable=True)

    project = relationship("Project", back_populates="approvals")
    content_post = relationship("ContentPost", back_populates="approvals")
    user = relationship("User", back_populates="approvals")


class PublishingJob(Base, TimestampMixin):
    __tablename__ = "publishing_jobs"

    id = Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    project_id = Column(UUID(as_uuid=False), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    content_post_id = Column(UUID(as_uuid=False), ForeignKey("content_posts.id", ondelete="CASCADE"), nullable=False)
    post_target_id = Column(UUID(as_uuid=False), ForeignKey("post_targets.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(UUID(as_uuid=False), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    idempotency_key = Column(String(255), unique=True, nullable=False, index=True)
    status = Column(String(50), default="pending")  # pending, publishing, published, failed, cancelled
    attempt_count = Column(Integer, default=0, nullable=False)
    max_attempts = Column(Integer, default=3, nullable=False)
    next_retry_at = Column(DateTime, nullable=True)
    last_error = Column(Text, nullable=True)
    platform_response = Column(JSONB, default=dict)
    scheduled_at = Column(DateTime, nullable=True)
    published_at = Column(DateTime, nullable=True)

    project = relationship("Project", back_populates="publishing_jobs")
    content_post = relationship("ContentPost", back_populates="publishing_jobs")
    post_target = relationship("PostTarget", back_populates="publishing_jobs")
    user = relationship("User", back_populates="publishing_jobs")

    publishing_logs = relationship("PublishingLog", back_populates="publishing_job", cascade="all, delete-orphan")


class PublishingLog(Base, TimestampMixin):
    __tablename__ = "publishing_logs"

    id = Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    publishing_job_id = Column(UUID(as_uuid=False), ForeignKey("publishing_jobs.id", ondelete="CASCADE"), nullable=False)
    attempt_number = Column(Integer, nullable=False)
    status = Column(String(50), nullable=False)  # success, failed, rate_limited, timeout
    error_message = Column(Text, nullable=True)
    platform_response = Column(JSONB, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    publishing_job = relationship("PublishingJob", back_populates="publishing_logs")


class Comment(Base, TimestampMixin):
    __tablename__ = "comments"

    id = Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    project_id = Column(UUID(as_uuid=False), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    social_account_id = Column(UUID(as_uuid=False), ForeignKey("social_accounts.id", ondelete="CASCADE"), nullable=False)
    platform_comment_id = Column(String(200), nullable=False)
    platform_post_id = Column(String(200), nullable=False)
    author_name = Column(String(200), nullable=True)
    author_id = Column(String(200), nullable=True)
    content = Column(Text, nullable=False)
    category = Column(String(50), nullable=True)  # question, complaint, positive, spam, neutral
    sentiment = Column(String(20), nullable=True)  # positive, negative, neutral
    is_spam = Column(Boolean, default=False, nullable=False)
    is_replied = Column(Boolean, default=False, nullable=False)
    replied_at = Column(DateTime, nullable=True)


class SuggestedReply(Base, TimestampMixin):
    __tablename__ = "suggested_replies"

    id = Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    comment_id = Column(UUID(as_uuid=False), ForeignKey("comments.id", ondelete="CASCADE"), nullable=False)
    content = Column(Text, nullable=False)
    ai_generated = Column(Boolean, default=False, nullable=False)
    is_approved = Column(Boolean, default=False, nullable=False)
    is_sent = Column(Boolean, default=False, nullable=False)


class AnalyticsSnapshot(Base, TimestampMixin):
    __tablename__ = "analytics_snapshots"

    id = Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    project_id = Column(UUID(as_uuid=False), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    social_account_id = Column(UUID(as_uuid=False), ForeignKey("social_accounts.id", ondelete="CASCADE"), nullable=False)
    metric_date = Column(DateTime, nullable=False)
    reach = Column(Integer, default=0)
    impressions = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    shares = Column(Integer, default=0)
    engagement = Column(Numeric(10, 4), default=0)
    video_views = Column(Integer, default=0)
    watch_time = Column(Integer, default=0)
    follower_change = Column(Integer, default=0)
    raw_data = Column(JSONB, default=dict)

    project = relationship("Project", back_populates="analytics_snapshots")

    __table_args__ = (
        UniqueConstraint("social_account_id", "metric_date", name="uq_analytics_account_date"),
    )


class Notification(Base, TimestampMixin):
    __tablename__ = "notifications"

    id = Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    user_id = Column(UUID(as_uuid=False), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    project_id = Column(UUID(as_uuid=False), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    type = Column(String(50), nullable=False)  # approval_required, publish_success, publish_failed, comment
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=True)
    is_read = Column(Boolean, default=False, nullable=False)
    data = Column(JSONB, default=dict)


class AuditLog(Base, TimestampMixin):
    __tablename__ = "audit_logs"

    id = Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    user_id = Column(UUID(as_uuid=False), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    project_id = Column(UUID(as_uuid=False), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    action = Column(String(100), nullable=False)
    resource_type = Column(String(100), nullable=True)
    resource_id = Column(UUID(as_uuid=False), nullable=True)
    details = Column(JSONB, default=dict)
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(500), nullable=True)

    user = relationship("User", back_populates="audit_logs")


class WebhookEvent(Base, TimestampMixin):
    __tablename__ = "webhook_events"

    id = Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    platform = Column(String(50), nullable=False)
    event_type = Column(String(100), nullable=False)
    event_id = Column(String(200), unique=True, nullable=False)
    received_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    payload = Column(JSONB, default=dict)
    signature_valid = Column(Boolean, default=False, nullable=False)
    processed = Column(Boolean, default=False, nullable=False)
