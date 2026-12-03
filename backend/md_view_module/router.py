from fastapi import APIRouter

from .tata_models import router as tata_models_router

router = APIRouter()
router.include_router(tata_models_router)


@router.get("/")
def home() -> dict:
    return {"message": "MD View API Running"}
