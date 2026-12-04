from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def approvals_root():
    return {"module": "approvals", "status": "not implemented yet"}
