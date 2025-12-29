from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.v1.api import api_router
from app.db.base import Base, engine

# Create the database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Connecting the Dots", version="0.1.0")

# Set all CORS enabled origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "Welcome to Connecting the Dots API"}

app.include_router(api_router, prefix=settings.API_V1_STR)
