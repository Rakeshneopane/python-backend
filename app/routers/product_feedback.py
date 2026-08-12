from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app import schemas
from app import models
from ..db import get_db

router = APIRouter(prefix="/product-feedback", tags=["product-feedback"])


@router.post("", response_model=schemas.ProductFeedbackResponse)
def product_feedback_check_archive(
    product_feedback: schemas.ProductFeedbackCreate, db: Session = Depends(get_db)
):

    product = db.query(models.Product).filter(
        models.Product.product_id == product_feedback.product_id
    ).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    if product.is_archived:
        raise HTTPException(status_code=400, detail="Cannot review archived product")

    new_product_feedback = models.ProductFeedback(**product_feedback.model_dump())
    db.add(new_product_feedback)
    db.commit()
    db.refresh(new_product_feedback)
    return new_product_feedback