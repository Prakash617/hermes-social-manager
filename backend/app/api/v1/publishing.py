from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def publishing_root():
    return {"module": "publishing", "status": "not implemented yet"}
