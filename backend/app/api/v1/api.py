from fastapi import APIRouter
from app.api.v1.endpoints import auth
from app.api.v1.endpoints import reports 
from app.api.v1.endpoints import sos

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])
api_router.include_router(sos.router, prefix="/sos", tags=["sos"])
