from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from bson import ObjectId
from enum import Enum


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


class CourseLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class CourseModule(BaseModel):
    title: str
    description: str
    duration_minutes: int
    order: int


class CourseBase(BaseModel):
    title: str
    description: str
    price: float
    currency: str = "EUR"
    category: str
    instructor: str
    duration_hours: float
    level: CourseLevel = CourseLevel.BEGINNER
    language: str = "English"


class CourseCreate(CourseBase):
    curriculum: List[CourseModule] = Field(default_factory=list)


class CourseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    currency: Optional[str] = None
    category: Optional[str] = None
    instructor: Optional[str] = None
    duration_hours: Optional[float] = None
    level: Optional[CourseLevel] = None
    language: Optional[str] = None
    curriculum: Optional[List[CourseModule]] = None
    is_published: Optional[bool] = None


class Course(CourseBase):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    thumbnail: Optional[str] = None
    curriculum: List[CourseModule] = Field(default_factory=list)
    rating_avg: float = 0.0
    rating_count: int = 0
    is_published: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
        json_schema_extra = {
            "example": {
                "title": "Python Fundamentals",
                "description": "Learn Python from scratch",
                "price": 99.99,
                "currency": "EUR",
                "category": "Programming",
                "instructor": "John Doe",
                "duration_hours": 20,
                "level": "beginner",
                "language": "English"
            }
        }


class CourseResponse(CourseBase):
    id: str
    thumbnail: Optional[str] = None
    curriculum: List[CourseModule] = Field(default_factory=list)
    rating_avg: float
    rating_count: int
    is_published: bool
    created_at: datetime

    class Config:
        from_attributes = True
