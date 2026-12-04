from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def social_accounts_root():
    return {"module": "social-accounts", "status": "not implemented yet"}
