from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship

from pydantic import BaseModel, Field
from typing import Optional, List

app = FastAPI(title="Feedback")


# Database setup
engine = create_engine("sqlite:///./users.db")
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database Model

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
    product_id = Column(Integer, ForeignKey("product.product_id",ondelete="CASCADE"))
    product = relationship("Product", back_populates="items")


Base.metadata.create_all(engine) 

#Pydantic Models

class ProductCreate(BaseModel):
    product_name: str
    quantity: int = Field(ge=0)
    in_stock: bool
    is_archived: bool

class ProductResponse(BaseModel):
    product_name: str
    product_id: int  
    quantity: int
    in_stock: bool
    is_archived: bool
    class Config:
        from_attributes = True

class ProductFeedbackCreate(BaseModel):
    comment: str
    rating: int = Field(ge=1, le=5)
    product_id: int

class ProductFeedbackResponse(BaseModel):
    id: int
    comment: str
    rating: int
    product_id: int
    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    name: str 
    email: str

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    class Config:
        from_attributes = True

class FeedbackCreate(BaseModel):
    name: str
    comment: str

class FeedbackResponse(BaseModel):
    id: int
    name: str
    comment: str
    class Config:
        from_attributes = True


class CategoryCreate(BaseModel):
    name: str

class CategoryResponse(BaseModel):
    id: int
    name: str
    class Config:
        from_attributes = True


class TagCreate(BaseModel):
    name: str

class TagResponse(BaseModel):
    id: int
    name: str
    class Config:
        from_attributes = True

#database connection

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally: 
        db.close()

get_db()

@app.get("/")
def get_home():
    return {"message": "Home page"}

#feedback

@app.post("/feedback", response_model=FeedbackResponse)
def user_feedback(feedback: FeedbackCreate, db:Session = Depends(get_db)):

    if db.query(Feedback).filter(Feedback.name == feedback.name).first():
        raise HTTPException(status_code=400, detail=f"Feedback from {feedback.name} already exists")

    new_feedback = Feedback(**feedback.model_dump())
    db.add(new_feedback)
    db.commit()
    db.refresh(new_feedback)
    return new_feedback

@app.get("/feedback", response_model=List[FeedbackResponse])
def get_feedback(name: Optional[str] = None, db: Session = Depends(get_db)):
    if name:
        return db.query(Feedback).filter(Feedback.name == name).all()
    return db.query(Feedback).all()

#category

@app.get("/categories", response_model= List[CategoryResponse])
def get_categories(db: Session= Depends(get_db)):
    return db.query(Category).all()

@app.post("/categories", response_model=CategoryResponse)
def post_categories(category: CategoryCreate, db: Session = Depends(get_db)):

    if db.query(Category).filter(Category.name == category.name).first():
        raise HTTPException(status_code=409, detail="Category already exists")

    new_category = Category(**category.model_dump())
    db.add(new_category)
    db.commit()
    db.refresh(new_category)
    return new_category

#tags

@app.post("/tags", response_model=TagResponse)
def post_tag(tag: TagCreate, db: Session = Depends(get_db)):

    if db.query(Tag).filter(Tag.name == tag.name).first():
        raise HTTPException(status_code=409, detail="Tag already exists")

    new_tag = Tag(**tag.model_dump())
    db.add(new_tag)
    db.commit()
    db.refresh(new_tag)
    return new_tag

#products

@app.post("/products", response_model=ProductResponse)
def create_products(product: ProductCreate, db: Session = Depends(get_db)):

    if db.query(Product).filter(Product.product_name == product.product_name).first():
        raise HTTPException(status_code=409, detail="Product already exists")

    new_product = Product(**product.model_dump())
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product

@app.get("/products", response_model=List[ProductResponse])
def get_product(db: Session = Depends(get_db)):
    return db.query(Product).all()


@app.get("/products/search", response_model=List[ProductResponse])
def search_products(name: str, db: Session = Depends(get_db)):
    products = db.query(Product).filter(Product.product_name.ilike(f"%{name}%")).all()
    if not products: 
        raise HTTPException(status_code=404, detail="Product not found")
    return products

@app.post("/products/{product_id}/archive", response_model=ProductResponse)
def archive_product(product_id: int, db:Session = Depends(get_db)):
    product = db.query(Product).filter(Product.product_id == product_id).first()

    if not product: 
        raise HTTPException(status_code=404, detail="Product not found")

    product.is_archived = True
    db.commit()
    db.refresh(product)  
    return product


@app.post("/product-feedback", response_model=ProductFeedbackResponse)
def product_feedback_check_archive(product_feedback: ProductFeedbackCreate, db:Session = Depends(get_db)):

    product = db.query(Product).filter(Product.product_id == product_feedback.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    if product.is_archived:
        raise HTTPException(status_code=400, detail="Cannot review archived product")

    new_product_feedback = ProductFeedback(**product_feedback.model_dump())
    db.add(new_product_feedback)
    db.commit()
    db.refresh(new_product_feedback)  
    return new_product_feedback

# @app.get("/users/{user_id}", response_model=UserResponse)
# def get_user(user_id: int, db:Session = Depends(get_db)):
#     user = db.query(User).filter(User.id == user_id).first()

#     if not user: 
#         raise HTTPException(status_code=404, detail="User not found")
#     return user

#users

@app.post("/users/", response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == user.email).first():
        raise HTTPException(status_code=400, detail="User already exists")

    new_user = User(**user.model_dump())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user



# #update user
# @app.put("/user/{user_id}", response_model=UserResponse)
# def update_user(user_id:int, user:UserCreate, db: Session = Depends(get_db)):
#     db_user = db.query(User).filter(User.id == user_id).first()
#     if not db_user: 
#         raise HTTPException(status_code=404, detail="User not found")

#     for filed, value in user.dict().items():
#         setattr(db_user, filed, value)

#     db.commit()
#     db.refresh(db_user)
#     return db_user

# #delete user
# @app.delete("/users/{user_id}")
# def delete_user(user_id:int, db: Session = Depends(get_db)):
#     db_user = db.query(User).filter(User.id == user_id).first()
#     if not db_user: 
#         raise HTTPException(status_code=404, detail="User not found")

#     db.delete(db_user)
#     db.commit()
#     return {"message": "user deleted"}


#get all
@app.get("/users/", response_model = List[UserResponse])
def get_all_users(db: Session= Depends(get_db)):
    return db.query(User).all()