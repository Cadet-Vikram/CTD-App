import json
from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.orm import Session
from app.db import models
from app.schemas import Report, ReportCreate
from app.api import deps
from app.services import ai_matching

router = APIRouter()

@router.post("/", response_model=Report)
async def create_report(
    db: Session = Depends(deps.get_db),
    child_name: str = Form(None),
    description: str = Form(None),
    location_lat: float = Form(...),
    location_long: float = Form(...),
    image: UploadFile = File(...),
    current_user: models.User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Create a new report. Upload image, process for AI embedding, save.
    """
    contents = await image.read()
    
    # 1. Generate Embedding
    embedding = ai_matching.get_embedding(contents)
    embedding_json = json.dumps(embedding) if embedding else None
    
    # 2. Save Report
    db_report = models.Report(
        reporter_id=current_user.id,
        child_name=child_name,
        description=description,
        location_lat=location_lat,
        location_long=location_long,
        image_url=f"mock_storage/{image.filename}", # MVP: Mock storage path
        embedding=embedding_json,
        status="open"
    )
    db.add(db_report)
    db.commit()
    db.refresh(db_report)
    
    # 3. Check for matches (Async in Prod, Sync here for MVP demo)
    if embedding:
        matches = ai_matching.find_matches(embedding, db)
        if matches:
            # Create Alert or Notification (Logic placeholder)
            print(f"FOUND {len(matches)} MATCHES for Report {db_report.id}!")
    
    return db_report

@router.get("/", response_model=List[Report])
def read_reports(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(deps.get_db),
    current_user: models.User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Retrieve reports.
    """
    reports = db.query(models.Report).offset(skip).limit(limit).all()
    return reports
