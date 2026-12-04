from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def calendar_root():
    return {"module": "calendar", "status": "not implemented yet"}
