from fastapi import APIRouter, Depends
from datetime import datetime, timedelta
from ..middleware.auth_middleware import get_current_admin_user
from ..utils.database import get_database

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats")
async def get_admin_stats(current_user: dict = Depends(get_current_admin_user)):
    """Get admin dashboard statistics."""
    db = get_database()
    
    # Get total counts
    total_users = await db.users.count_documents({})
    total_books = await db.books.count_documents({})
    total_courses = await db.courses.count_documents({})
    total_orders = await db.orders.count_documents({})
    
    # Get orders from last 30 days
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    recent_orders = await db.orders.count_documents({
        "created_at": {"$gte": thirty_days_ago}
    })
    
    # Calculate total revenue (sum of all completed orders)
    pipeline = [
        {"$match": {"status": "completed"}},
        {"$group": {"_id": None, "total": {"$sum": "$total_amount"}}}
    ]
    revenue_result = await db.orders.aggregate(pipeline).to_list(1)
    total_revenue = revenue_result[0]["total"] if revenue_result else 0.0
    
    # Get revenue from last 30 days
    pipeline_recent = [
        {"$match": {
            "status": "completed",
            "created_at": {"$gte": thirty_days_ago}
        }},
        {"$group": {"_id": None, "total": {"$sum": "$total_amount"}}}
    ]
    recent_revenue_result = await db.orders.aggregate(pipeline_recent).to_list(1)
    recent_revenue = recent_revenue_result[0]["total"] if recent_revenue_result else 0.0
    
    # Get low stock books (stock <= 10)
    low_stock_books = await db.books.count_documents({"stock": {"$lte": 10, "$gt": 0}})
    out_of_stock = await db.books.count_documents({"stock": 0})
    
    # Get recent users (last 7 days)
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    new_users = await db.users.count_documents({
        "created_at": {"$gte": seven_days_ago}
    })
    
    # Get pending orders
    pending_orders = await db.orders.count_documents({"status": "pending"})
    
    # Get top selling books (by order count)
    top_books_pipeline = [
        {"$unwind": "$items"},
        {"$group": {
            "_id": "$items.book_id",
            "total_sold": {"$sum": "$items.quantity"}
        }},
        {"$sort": {"total_sold": -1}},
        {"$limit": 5}
    ]
    top_books_result = await db.orders.aggregate(top_books_pipeline).to_list(5)
    
    # Get book details for top selling
    top_books = []
    for item in top_books_result:
        book = await db.books.find_one({"_id": item["_id"]})
        if book:
            top_books.append({
                "id": str(book["_id"]),
                "title": book.get("title", "Unknown"),
                "author": book.get("author", "Unknown"),
                "total_sold": item["total_sold"]
            })
    
    return {
        "total_users": total_users,
        "total_books": total_books,
        "total_courses": total_courses,
        "total_orders": total_orders,
        "recent_orders": recent_orders,
        "total_revenue": round(total_revenue, 2),
        "recent_revenue": round(recent_revenue, 2),
        "low_stock_books": low_stock_books,
        "out_of_stock": out_of_stock,
        "new_users": new_users,
        "pending_orders": pending_orders,
        "top_books": top_books
    }


@router.get("/recent-activity")
async def get_recent_activity(
    limit: int = 10,
    current_user: dict = Depends(get_current_admin_user)
):
    """Get recent activity (orders, users, etc.)."""
    db = get_database()
    
    # Get recent orders
    orders_cursor = db.orders.find().sort("created_at", -1).limit(limit)
    recent_orders = await orders_cursor.to_list(limit)
    
    # Get recent users
    users_cursor = db.users.find().sort("created_at", -1).limit(limit)
    recent_users = await users_cursor.to_list(limit)
    
    return {
        "recent_orders": [
            {
                "id": str(order["_id"]),
                "user_id": str(order["user_id"]),
                "total_amount": order["total_amount"],
                "status": order["status"],
                "created_at": order["created_at"].isoformat()
            }
            for order in recent_orders
        ],
        "recent_users": [
            {
                "id": str(user["_id"]),
                "email": user["email"],
                "first_name": user.get("first_name", ""),
                "last_name": user.get("last_name", ""),
                "created_at": user["created_at"].isoformat()
            }
            for user in recent_users
        ]
    }
