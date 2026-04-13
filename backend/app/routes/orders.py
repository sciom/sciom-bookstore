from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from bson import ObjectId
from datetime import datetime
import random
import string
from ..models.order import OrderCreate, OrderResponse, OrderItem
from ..middleware.auth_middleware import get_current_user, get_current_admin_user, get_current_order_manager_user
from ..utils.database import get_database
from ..services.payment_service import PaymentService

router = APIRouter(prefix="/orders", tags=["orders"])


def generate_order_number() -> str:
    """Generate a unique order number."""
    timestamp = datetime.utcnow().strftime("%Y%m%d")
    random_part = ''.join(random.choices(string.digits, k=6))
    return f"ORD-{timestamp}-{random_part}"


@router.post("/checkout", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def checkout(
    order_data: OrderCreate,
    current_user: dict = Depends(get_current_user)
):
    """Create an order and process payment."""
    db = get_database()
    orders_collection = db.orders
    books_collection = db.books
    
    # Validate items and calculate totals
    validated_items = []
    subtotal = 0.0
    
    for item in order_data.items:
        # Fetch book from database
        if not ObjectId.is_valid(item.book_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid book ID: {item.book_id}"
            )
        
        book = await books_collection.find_one({"_id": ObjectId(item.book_id)})
        
        if not book:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Book not found: {item.book_id}"
            )
        
        # Check stock
        if book["stock"] < item.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient stock for {book['title']}. Available: {book['stock']}"
            )
        
        # Calculate item total
        item_total = book["price"] * item.quantity
        subtotal += item_total
        
        validated_items.append({
            "book_id": item.book_id,
            "title": book["title"],
            "price": book["price"],
            "quantity": item.quantity
        })
    
    # Calculate tax and shipping
    tax = subtotal * 0.05  # 5% VAT (Croatia reduced rate for books)
    shipping = 0.0 if subtotal > 50 else 5.0  # Free shipping over €50
    total = subtotal + tax + shipping
    
    # Process payment based on method
    payment_service = PaymentService()
    payment_result = None
    order_status = "pending"  # Default status
    
    if order_data.payment_method == "stripe":
        payment_result = await payment_service.create_stripe_payment_intent(
            amount=total,
            currency="eur"
        )
        
        if not payment_result.get("success"):
            raise HTTPException(
                status_code=status.HTTP_402_PAYMENT_REQUIRED,
                detail=f"Payment failed: {payment_result.get('error', 'Unknown error')}"
            )
        order_status = "paid"  # Stripe payments are immediate
    
    elif order_data.payment_method == "paypal":
        # For PayPal, we'll create the payment and return the approval URL
        # The frontend will redirect the user to PayPal
        payment_result = await payment_service.create_paypal_payment(
            amount=total,
            currency="EUR",
            return_url="http://localhost:5174/checkout/success",
            cancel_url="http://localhost:5174/checkout/cancel"
        )
        
        if not payment_result.get("success"):
            raise HTTPException(
                status_code=status.HTTP_402_PAYMENT_REQUIRED,
                detail=f"Payment failed: {payment_result.get('error', 'Unknown error')}"
            )
    
    elif order_data.payment_method == "bank_transfer":
        # Generate order number first to include in payment reference
        order_number = generate_order_number()
        
        # Create bank transfer payment instructions
        payment_result = await payment_service.create_bank_transfer_payment(
            order_number=order_number,
            amount=total,
            currency="EUR"
        )
        order_status = "awaiting_payment"  # Bank transfer requires manual verification
    
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid payment method. Must be 'stripe', 'paypal', or 'bank_transfer'"
        )
    
    # Create order
    # For bank transfer, order_number is already generated; for others, generate it now
    if order_data.payment_method != "bank_transfer":
        order_number = generate_order_number()
    
    order_doc = {
        "user_id": str(current_user["_id"]),
        "order_number": order_number,
        "items": validated_items,
        "subtotal": round(subtotal, 2),
        "tax": round(tax, 2),
        "shipping": round(shipping, 2),
        "total": round(total, 2),
        "currency": "EUR",
        "status": order_status,
        "payment_method": order_data.payment_method,
        "payment_id": payment_result.get("payment_id") or payment_result.get("client_secret") or payment_result.get("payment_reference"),
        "shipping_address": order_data.shipping_address.dict(),
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    # Add bank details if bank transfer
    if order_data.payment_method == "bank_transfer":
        order_doc["bank_details"] = payment_result.get("bank_details")
    
    result = await orders_collection.insert_one(order_doc)
    order_doc["_id"] = result.inserted_id
    
    # Update book stock
    for item in validated_items:
        await books_collection.update_one(
            {"_id": ObjectId(item["book_id"])},
            {"$inc": {"stock": -item["quantity"]}}
        )
    
    # For Stripe, mark order as paid immediately (in production, use webhooks)
    if order_data.payment_method == "stripe":
        await orders_collection.update_one(
            {"_id": result.inserted_id},
            {"$set": {"status": "paid"}}
        )
        order_doc["status"] = "paid"
    
    response = OrderResponse(
        id=str(order_doc["_id"]),
        user_id=order_doc["user_id"],
        order_number=order_doc["order_number"],
        items=[OrderItem(**item) for item in order_doc["items"]],
        subtotal=order_doc["subtotal"],
        tax=order_doc["tax"],
        shipping=order_doc["shipping"],
        total=order_doc["total"],
        currency=order_doc["currency"],
        status=order_doc["status"],
        payment_method=order_doc["payment_method"],
        shipping_address=order_data.shipping_address,
        tracking_number=order_doc.get("tracking_number"),
        created_at=order_doc["created_at"],
        bank_details=order_doc.get("bank_details")
    )
    
    # Include payment info for frontend
    if order_data.payment_method == "stripe":
        response.payment_client_secret = payment_result.get("client_secret")
    elif order_data.payment_method == "paypal":
        response.payment_approval_url = payment_result.get("approval_url")
    
    return response


@router.get("/", response_model=List[OrderResponse])
async def get_orders(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status_filter: Optional[str] = None,
    current_user: dict = Depends(get_current_order_manager_user)
):
    """Get all orders (admin and order_manager only)."""
    db = get_database()
    orders_collection = db.orders
    
    query = {}
    if status_filter:
        query["status"] = status_filter
    
    cursor = orders_collection.find(query).sort("created_at", -1).skip(skip).limit(limit)
    orders = await cursor.to_list(length=limit)
    
    return [
        OrderResponse(
            id=str(order["_id"]),
            **{k: v for k, v in order.items() if k != "_id"}
        )
        for order in orders
    ]


@router.get("/my-orders", response_model=List[OrderResponse])
async def get_my_orders(
    current_user: dict = Depends(get_current_user)
):
    """Get current user's orders."""
    db = get_database()
    orders_collection = db.orders
    
    cursor = orders_collection.find({"user_id": str(current_user["_id"])}).sort("created_at", -1)
    orders = await cursor.to_list(length=None)
    
    return [
        OrderResponse(
            id=str(order["_id"]),
            **{k: v for k, v in order.items() if k != "_id"}
        )
        for order in orders
    ]


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get a specific order."""
    db = get_database()
    orders_collection = db.orders
    
    if not ObjectId.is_valid(order_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid order ID"
        )
    
    order = await orders_collection.find_one({"_id": ObjectId(order_id)})
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # Check if user owns this order or is admin
    if order["user_id"] != str(current_user["_id"]) and not current_user.get("is_admin", False):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this order"
        )
    
    return OrderResponse(
        id=str(order["_id"]),
        **{k: v for k, v in order.items() if k != "_id"}
    )


@router.patch("/{order_id}/status")
async def update_order_status(
    order_id: str,
    status: str,
    tracking_number: Optional[str] = None,
    current_user: dict = Depends(get_current_order_manager_user)
):
    """Update order status (admin and order_manager only)."""
    db = get_database()
    orders_collection = db.orders
    
    if not ObjectId.is_valid(order_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid order ID"
        )
    
    # Validate status
    valid_statuses = ["pending", "paid", "awaiting_payment", "processing", "shipped", "delivered", "cancelled"]
    if status not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
        )
    
    update_data = {
        "status": status,
        "updated_at": datetime.utcnow()
    }
    
    if tracking_number:
        update_data["tracking_number"] = tracking_number
    
    result = await orders_collection.update_one(
        {"_id": ObjectId(order_id)},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    order = await orders_collection.find_one({"_id": ObjectId(order_id)})
    
    return OrderResponse(
        id=str(order["_id"]),
        **{k: v for k, v in order.items() if k != "_id"}
    )


@router.delete("/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_order(
    order_id: str,
    current_user: dict = Depends(get_current_admin_user)
):
    """Delete an order (admin only)."""
    db = get_database()
    orders_collection = db.orders
    
    if not ObjectId.is_valid(order_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid order ID"
        )
    
    result = await orders_collection.delete_one({"_id": ObjectId(order_id)})
    
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    return None
