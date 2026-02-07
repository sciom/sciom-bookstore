from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, date
from bson import ObjectId
from decimal import Decimal


class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_json_schema__(cls, field_schema):
        field_schema.update(type="string")


class BookBase(BaseModel):
    isbn: str
    title: str
    author: str
    description: str
    price: float
    currency: str = "EUR"
    stock: int
    category: str
    publisher: Optional[str] = None
    publication_date: Optional[date] = None
    pages: Optional[int] = None
    language: str = "English"


class BookCreate(BookBase):
    pass


class BookUpdate(BaseModel):
    isbn: Optional[str] = None
    title: Optional[str] = None
    author: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    currency: Optional[str] = None
    stock: Optional[int] = None
    category: Optional[str] = None
    publisher: Optional[str] = None
    publication_date: Optional[date] = None
    pages: Optional[int] = None
    language: Optional[str] = None


class Book(BookBase):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    cover_image: Optional[str] = None
    images: List[str] = Field(default_factory=list)
    rating_avg: float = 0.0
    rating_count: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
        json_schema_extra = {
            "example": {
                "isbn": "978-3-16-148410-0",
                "title": "Example Book Title",
                "author": "John Author",
                "description": "A great book about...",
                "price": 29.99,
                "currency": "EUR",
                "stock": 100,
                "category": "Fiction",
                "language": "English"
            }
        }


class BookResponse(BookBase):
    id: str
    cover_image: Optional[str] = None
    images: List[str] = Field(default_factory=list)
    rating_avg: float
    rating_count: int
    created_at: datetime

    class Config:
        from_attributes = True
