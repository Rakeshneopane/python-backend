from typing import List

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app import schemas
from app import models
from ..db import get_db

router = APIRouter(prefix="/products", tags=["products"])


@router.post("", response_model=schemas.ProductResponse)
def create_products(product: schemas.ProductCreate, db: Session = Depends(get_db)):

    if db.query(models.Product).filter(models.Product.product_name == product.product_name).first():
        raise HTTPException(status_code=409, detail="Product already exists")

    new_product = models.Product(**product.model_dump())
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product


@router.get("", response_model=List[schemas.ProductResponse])
def get_product(db: Session = Depends(get_db)):
    return db.query(models.Product).all()


@router.get("/search", response_model=List[schemas.ProductResponse])
def search_products(name: str, db: Session = Depends(get_db)):
    products = db.query(models.Product).filter(models.Product.product_name.ilike(f"%{name}%")).all()
    if not products:
        raise HTTPException(status_code=404, detail="Product not found")
    return products


@router.post("/{product_id}/archive", response_model=schemas.ProductResponse)
def archive_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(models.Product).filter(models.Product.product_id == product_id).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    product.is_archived = True
    db.commit()
    db.refresh(product)
    return product