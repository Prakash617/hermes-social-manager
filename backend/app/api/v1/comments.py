from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def comments_root():
    return {"module": "comments", "status": "not implemented yet"}
