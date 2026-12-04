from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def api_root():
    return {"api": "v1", "status": "ok"}
