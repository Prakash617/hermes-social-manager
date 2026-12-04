from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def audit_root():
    return {"module": "audit", "status": "not implemented yet"}
