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


class EventType(str, Enum):
    WORKSHOP = "workshop"
    WEBINAR = "webinar"
    MASTERCLASS = "masterclass"
    SEMINAR = "seminar"
    CONFERENCE = "conference"


class EventFormat(str, Enum):
    ONLINE = "online"
    LIVE = "live"
    HYBRID = "hybrid"


class EventStatus(str, Enum):
    UPCOMING = "upcoming"
    ONGOING = "ongoing"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class EventAttendee(BaseModel):
    user_id: str
    email: str
    first_name: str
    last_name: str
    registered_at: datetime = Field(default_factory=datetime.utcnow)
    attended: bool = False


class EventBase(BaseModel):
    title: str
    description: str
    event_type: EventType
    event_format: EventFormat
    instructor: str
    start_datetime: datetime
    end_datetime: datetime
    duration_minutes: int
    price: float
    currency: str = "EUR"
    max_attendees: Optional[int] = None
    location: Optional[str] = None  # For live/hybrid events
    meeting_link: Optional[str] = None  # For online/hybrid events
    category: str
    language: str = "English"


class EventCreate(EventBase):
    pass


class EventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    event_type: Optional[EventType] = None
    event_format: Optional[EventFormat] = None
    instructor: Optional[str] = None
    start_datetime: Optional[datetime] = None
    end_datetime: Optional[datetime] = None
    duration_minutes: Optional[int] = None
    price: Optional[float] = None
    currency: Optional[str] = None
    max_attendees: Optional[int] = None
    location: Optional[str] = None
    meeting_link: Optional[str] = None
    category: Optional[str] = None
    language: Optional[str] = None
    status: Optional[EventStatus] = None
    is_published: Optional[bool] = None


class Event(EventBase):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    thumbnail: Optional[str] = None
    status: EventStatus = EventStatus.UPCOMING
    attendees: List[EventAttendee] = Field(default_factory=list)
    current_attendees: int = 0
    is_published: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
        json_schema_extra = {
            "example": {
                "title": "Python Advanced Workshop",
                "description": "Deep dive into Python advanced concepts",
                "event_type": "workshop",
                "event_format": "online",
                "instructor": "John Doe",
                "start_datetime": "2024-03-15T10:00:00",
                "end_datetime": "2024-03-15T12:00:00",
                "duration_minutes": 120,
                "price": 49.99,
                "currency": "EUR",
                "max_attendees": 50,
                "meeting_link": "https://meet.example.com/workshop",
                "category": "Programming",
                "language": "English"
            }
        }


class EventResponse(EventBase):
    id: str
    thumbnail: Optional[str] = None
    status: EventStatus
    current_attendees: int
    is_published: bool
    created_at: datetime

    class Config:
        from_attributes = True


class EventDetailResponse(EventResponse):
    attendees: List[EventAttendee] = Field(default_factory=list)
