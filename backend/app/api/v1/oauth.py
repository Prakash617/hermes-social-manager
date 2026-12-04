from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def oauth_root():
    return {"module": "oauth", "status": "not implemented yet"}
