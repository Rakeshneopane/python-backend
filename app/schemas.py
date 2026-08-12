from pydantic import BaseModel, Field


# Feedback

class FeedbackCreate(BaseModel):
    name: str
    comment: str


class FeedbackResponse(BaseModel):
    id: int
    name: str
    comment: str

    class Config:
        from_attributes = True


# Category

class CategoryCreate(BaseModel):
    name: str


class CategoryResponse(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


# Tag

class TagCreate(BaseModel):
    name: str


class TagResponse(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


# User

class UserCreate(BaseModel):
    name: str
    email: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: str

    class Config:
        from_attributes = True


# Product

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


# Product Feedback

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