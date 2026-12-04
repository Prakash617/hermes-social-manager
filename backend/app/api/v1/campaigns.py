from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def campaigns_root():
    return {"module": "campaigns", "status": "not implemented yet"}
