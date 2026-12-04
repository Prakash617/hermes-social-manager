from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def projects_root():
    return {"module": "projects", "status": "not implemented yet"}
