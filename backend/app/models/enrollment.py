from pydantic import BaseModel, Field
from typing import Optional, Dict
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


class EnrollmentStatus(str, Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class EnrollmentCreate(BaseModel):
    course_id: str


class EnrollmentProgressUpdate(BaseModel):
    module_index: int
    completed: bool


class Enrollment(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    user_id: str
    course_id: str
    status: EnrollmentStatus = EnrollmentStatus.ACTIVE
    progress: Dict[str, bool] = Field(default_factory=dict)  # Maps module index to completion status
    enrolled_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class EnrollmentResponse(BaseModel):
    id: str
    user_id: str
    course_id: str
    status: EnrollmentStatus
    progress: Dict[str, bool]
    enrolled_at: datetime
    completed_at: Optional[datetime] = None
    # Course details (populated when fetching)
    course_title: Optional[str] = None
    course_thumbnail: Optional[str] = None
    course_instructor: Optional[str] = None
    total_modules: Optional[int] = None
    completed_modules: Optional[int] = None

    class Config:
        from_attributes = True
