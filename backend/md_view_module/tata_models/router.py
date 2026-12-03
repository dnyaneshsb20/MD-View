from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from .service import (
    get_competitors_for_model,
    get_price_buckets_for_model,
    get_tata_models,
)

router = APIRouter(tags=["TATA Models"])


class TataModelsRequest(BaseModel):
    vehicle_type: str = "ICE"


class TataModelDetailRequest(BaseModel):
    model_name: str
    vehicle_type: str = "ICE"


@router.post("/tata-models")
def list_tata_models(data: TataModelsRequest) -> list[dict]:
    """List live TATA car models as an array for the selected vehicle type."""
    normalized = data.vehicle_type.strip().upper()
    if normalized not in ("ICE", "EV"):
        raise HTTPException(status_code=400, detail="vehicle_type must be ICE or EV")
    return get_tata_models(normalized)


@router.post("/tata-competitors")
def list_tata_competitors(data: TataModelDetailRequest) -> list[dict]:
    """List mapped competitor models as an array for the selected TATA model."""
    normalized = data.vehicle_type.strip().upper()
    if normalized not in ("ICE", "EV"):
        raise HTTPException(status_code=400, detail="vehicle_type must be ICE or EV")
    if not data.model_name.strip():
        raise HTTPException(status_code=400, detail="model_name is required")
    return get_competitors_for_model(data.model_name, normalized)


@router.post("/tata-price-buckets")
def list_tata_price_buckets(data: TataModelDetailRequest) -> list[dict]:
    """Divide the selected TATA model's price range into 4 equal boxes."""
    normalized = data.vehicle_type.strip().upper()
    if normalized not in ("ICE", "EV"):
        raise HTTPException(status_code=400, detail="vehicle_type must be ICE or EV")
    if not data.model_name.strip():
        raise HTTPException(status_code=400, detail="model_name is required")
    return get_price_buckets_for_model(data.model_name, normalized)
