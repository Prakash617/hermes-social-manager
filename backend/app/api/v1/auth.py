from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def auth_root():
    return {"module": "auth", "status": "not implemented yet"}
