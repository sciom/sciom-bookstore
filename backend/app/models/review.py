from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from bson import ObjectId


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


class ReviewBase(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    title: str
    comment: str


class ReviewCreate(ReviewBase):
    book_id: str


class Review(ReviewBase):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    book_id: str
    user_id: str
    verified_purchase: bool = False
    helpful_count: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class ReviewResponse(ReviewBase):
    id: str
    book_id: str
    user_id: str
    user_name: Optional[str] = None
    verified_purchase: bool
    helpful_count: int
    created_at: datetime

    class Config:
        from_attributes = True
