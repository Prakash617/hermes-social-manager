from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def telegram_root():
    return {"module": "telegram", "status": "not implemented yet"}
