from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def notifications_root():
    return {"module": "notifications", "status": "not implemented yet"}
