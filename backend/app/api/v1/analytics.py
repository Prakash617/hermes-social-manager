from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def analytics_root():
    return {"module": "analytics", "status": "not implemented yet"}
