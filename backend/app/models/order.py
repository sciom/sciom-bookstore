from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from bson import ObjectId
from .user import Address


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


class OrderItem(BaseModel):
    book_id: str
    title: str
    price: float
    quantity: int


class OrderBase(BaseModel):
    items: List[OrderItem]
    shipping_address: Address


class OrderCreate(OrderBase):
    payment_method: str  # "stripe" or "paypal"


class Order(OrderBase):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    user_id: str
    order_number: str
    subtotal: float
    tax: float
    shipping: float
    total: float
    currency: str = "EUR"
    status: str = "pending"  # pending, paid, processing, shipped, delivered, cancelled
    payment_method: str
    payment_id: Optional[str] = None
    tracking_number: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class OrderResponse(BaseModel):
    id: str
    user_id: str
    order_number: str
    items: List[OrderItem]
    subtotal: float
    tax: float
    shipping: float
    total: float
    currency: str
    status: str
    payment_method: str
    shipping_address: Address
    tracking_number: Optional[str] = None
    created_at: datetime
    payment_client_secret: Optional[str] = None  # For Stripe
    payment_approval_url: Optional[str] = None  # For PayPal
    bank_details: Optional[Dict[str, Any]] = None  # For Bank Transfer

    class Config:
        from_attributes = True
