from typing import Any
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.api import deps
from app.db import models

router = APIRouter()

class SOSRequest(BaseModel):
    location_lat: float
    location_long: float

@router.post("/")
def trigger_sos(
    sos_in: SOSRequest,
    current_user: models.User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Trigger an emergency SOS.
    """
    # Logic to notify authorities/nearby users
    print(f"SOS ALERT from User {current_user.id} at {sos_in.location_lat}, {sos_in.location_long}")
    return {"status": "SOS sent", "alert_id": "mock-alert-123"}
