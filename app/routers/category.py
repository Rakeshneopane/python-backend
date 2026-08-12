from typing import List

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app import schemas
from app import models
from ..db import get_db

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("", response_model=List[schemas.CategoryResponse])
def get_categories(db: Session = Depends(get_db)):
    return db.query(models.Category).all()


@router.post("", response_model=schemas.CategoryResponse)
def post_categories(category: schemas.CategoryCreate, db: Session = Depends(get_db)):

    if db.query(models.Category).filter(models.Category.name == category.name).first():
        raise HTTPException(status_code=409, detail="Category already exists")

    new_category = models.Category(**category.model_dump())
    db.add(new_category)
    db.commit()
    db.refresh(new_category)
    return new_category