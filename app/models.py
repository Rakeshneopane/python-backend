from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship

from .db import Base


class Feedback(Base):
    __tablename__ = "feedback"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    comment = Column(String)


class Category(Base):
    __tablename__ = "category"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)


class Tag(Base):
    __tablename__ = "tag"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)


class User(Base):
    __tablename__ = "user"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)


class Product(Base):
    __tablename__ = "product"

    product_name = Column(String)
    product_id = Column(Integer, primary_key=True, index=True)
    quantity = Column(Integer)
    in_stock = Column(Boolean)
    is_archived = Column(Boolean, default=False)
    items = relationship("ProductFeedback", back_populates="product")


class ProductFeedback(Base):
    __tablename__ = "product_feedback"

    id = Column(Integer, primary_key=True)
    comment = Column(String)
    rating = Column(Integer)
    product_id = Column(Integer, ForeignKey("product.product_id", ondelete="CASCADE"))
    product = relationship("Product", back_populates="items")