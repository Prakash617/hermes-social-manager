from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def content_root():
    return {"module": "content", "status": "not implemented yet"}
