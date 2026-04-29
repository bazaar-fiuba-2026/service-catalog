from fastapi import APIRouter

router = APIRouter(prefix="/catalog", tags=["catalog"])


@router.get("/health-check", status_code=200)
def healthcheck():
    return {"status": "ok"}
