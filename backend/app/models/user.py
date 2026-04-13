from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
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


class Address(BaseModel):
    street: str
    city: str
    postal_code: str
    country: str


class UserBase(BaseModel):
    email: EmailStr
    first_name: str
    last_name: str


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    address: Optional[Address] = None


class User(UserBase):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    role: str = "customer"  # customer, order_manager, or admin
    oauth_provider: Optional[str] = None
    oauth_id: Optional[str] = None
    address: Optional[Address] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "first_name": "John",
                "last_name": "Doe",
                "role": "customer"
            }
        }


class UserInDB(User):
    password_hash: str


class UserResponse(UserBase):
    id: str
    role: str
    address: Optional[Address] = None
    created_at: datetime

    class Config:
        from_attributes = True
