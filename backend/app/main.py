from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.v1 import auth, projects, social_accounts, oauth, content, campaigns, media, approvals, publishing, calendar, analytics, comments, telegram, notifications, audit

app = FastAPI(
    title="Hermes AI Social Media Manager",
    description="Multi-project AI-powered social media management platform",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(projects.router, prefix="/api/v1/projects", tags=["projects"])
app.include_router(social_accounts.router, prefix="/api/v1/social-accounts", tags=["social-accounts"])
app.include_router(oauth.router, prefix="/api/v1/oauth", tags=["oauth"])
app.include_router(content.router, prefix="/api/v1/content", tags=["content"])
app.include_router(campaigns.router, prefix="/api/v1/campaigns", tags=["campaigns"])
app.include_router(media.router, prefix="/api/v1/media", tags=["media"])
app.include_router(approvals.router, prefix="/api/v1/approvals", tags=["approvals"])
app.include_router(publishing.router, prefix="/api/v1/publishing", tags=["publishing"])
app.include_router(calendar.router, prefix="/api/v1/calendar", tags=["calendar"])
app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["analytics"])
app.include_router(comments.router, prefix="/api/v1/comments", tags=["comments"])
app.include_router(telegram.router, prefix="/api/v1/telegram", tags=["telegram"])
app.include_router(notifications.router, prefix="/api/v1/notifications", tags=["notifications"])
app.include_router(audit.router, prefix="/api/v1/audit", tags=["audit"])


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "social-api"}


@app.get("/")
async def root():
    return {"service": "Hermes AI Social Media Manager", "version": "1.0.0"}
