from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def media_root():
    return {"module": "media", "status": "not implemented yet"}
