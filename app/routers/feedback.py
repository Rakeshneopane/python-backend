from typing import List, Optional

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app import schemas
from app import models
from ..db import get_db

router = APIRouter(prefix="/feedback", tags=["feedback"])


@router.post("", response_model=schemas.FeedbackResponse)
def user_feedback(feedback: schemas.FeedbackCreate, db: Session = Depends(get_db)):

    if db.query(models.Feedback).filter(models.Feedback.name == feedback.name).first():
        raise HTTPException(status_code=400, detail=f"Feedback from {feedback.name} already exists")

    new_feedback = models.Feedback(**feedback.model_dump())
    db.add(new_feedback)
    db.commit()
    db.refresh(new_feedback)
    return new_feedback


@router.get("", response_model=List[schemas.FeedbackResponse])
def get_feedback(name: Optional[str] = None, db: Session = Depends(get_db)):
    if name:
        return db.query(models.Feedback).filter(models.Feedback.name == name).all()
    return db.query(models.Feedback).all()