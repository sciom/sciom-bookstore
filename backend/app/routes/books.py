from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from typing import List, Optional
from bson import ObjectId
from datetime import datetime
from ..models.book import BookCreate, BookUpdate, BookResponse
from ..middleware.auth_middleware import get_current_admin_user, get_current_order_manager_user
from ..utils.database import get_database
from ..services.storage_service import StorageService

router = APIRouter(prefix="/books", tags=["books"])


@router.get("/", response_model=List[BookResponse])
async def get_books(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    search: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    sort_by: str = Query("created_at", regex="^(price|rating_avg|created_at|title)$"),
    sort_order: str = Query("desc", regex="^(asc|desc)$")
):
    """Get list of books with filtering and pagination."""
    db = get_database()
    books_collection = db.books
    
    # Build query
    query = {}
    
    if category:
        query["category"] = category
    
    if search:
        query["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"author": {"$regex": search, "$options": "i"}},
            {"isbn": {"$regex": search, "$options": "i"}}
        ]
    
    if min_price is not None or max_price is not None:
        query["price"] = {}
        if min_price is not None:
            query["price"]["$gte"] = min_price
        if max_price is not None:
            query["price"]["$lte"] = max_price
    
    # Build sort
    sort_direction = 1 if sort_order == "asc" else -1
    sort = [(sort_by, sort_direction)]
    
    # Execute query
    cursor = books_collection.find(query).sort(sort).skip(skip).limit(limit)
    books = await cursor.to_list(length=limit)
    
    return [
        BookResponse(
            id=str(book["_id"]),
            **{k: v for k, v in book.items() if k != "_id"}
        )
        for book in books
    ]


@router.get("/categories")
async def get_categories():
    """Get list of book categories."""
    db = get_database()
    books_collection = db.books
    
    categories = await books_collection.distinct("category")
    return {"categories": categories}


@router.get("/{book_id}", response_model=BookResponse)
async def get_book(book_id: str):
    """Get a specific book by ID."""
    db = get_database()
    books_collection = db.books
    
    if not ObjectId.is_valid(book_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid book ID"
        )
    
    book = await books_collection.find_one({"_id": ObjectId(book_id)})
    
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )
    
    return BookResponse(
        id=str(book["_id"]),
        **{k: v for k, v in book.items() if k != "_id"}
    )


@router.post("/", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
async def create_book(
    book_data: BookCreate,
    current_user: dict = Depends(get_current_admin_user)
):
    """Create a new book (admin only)."""
    db = get_database()
    books_collection = db.books
    
    # Check if ISBN already exists
    existing_book = await books_collection.find_one({"isbn": book_data.isbn})
    if existing_book:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Book with this ISBN already exists"
        )
    
    book_dict = book_data.model_dump()
    now = datetime.utcnow()
    book_dict.update(
        {
            "cover_image": None,
            "images": [],
            "rating_avg": 0.0,
            "rating_count": 0,
            "created_at": now,
            "updated_at": now,
        }
    )
    result = await books_collection.insert_one(book_dict)
    
    book = await books_collection.find_one({"_id": result.inserted_id})
    
    return BookResponse(
        id=str(book["_id"]),
        **{k: v for k, v in book.items() if k != "_id"}
    )


@router.put("/{book_id}", response_model=BookResponse)
async def update_book(
    book_id: str,
    book_data: BookUpdate,
    current_user: dict = Depends(get_current_admin_user)
):
    """Update a book (admin only)."""
    db = get_database()
    books_collection = db.books
    
    if not ObjectId.is_valid(book_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid book ID"
        )
    
    # Remove None values
    update_data = {k: v for k, v in book_data.model_dump().items() if v is not None}
    
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No data to update"
        )

    update_data["updated_at"] = datetime.utcnow()
    
    result = await books_collection.update_one(
        {"_id": ObjectId(book_id)},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )
    
    book = await books_collection.find_one({"_id": ObjectId(book_id)})
    
    return BookResponse(
        id=str(book["_id"]),
        **{k: v for k, v in book.items() if k != "_id"}
    )


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(
    book_id: str,
    current_user: dict = Depends(get_current_admin_user)
):
    """Delete a book (admin only)."""
    db = get_database()
    books_collection = db.books
    
    if not ObjectId.is_valid(book_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid book ID"
        )
    
    result = await books_collection.delete_one({"_id": ObjectId(book_id)})
    
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )
    
    return None


@router.post("/{book_id}/cover")
async def upload_book_cover(
    book_id: str,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_admin_user)
):
    """Upload book cover image (admin only)."""
    db = get_database()
    books_collection = db.books
    storage_service = StorageService()
    
    if not ObjectId.is_valid(book_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid book ID"
        )
    
    # Validate file type
    if not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be an image"
        )
    
    # Save image
    image_path = await storage_service.save_book_image(file)
    
    # Update book
    result = await books_collection.update_one(
        {"_id": ObjectId(book_id)},
        {"$set": {"cover_image": image_path}}
    )
    
    if result.matched_count == 0:
        storage_service.delete_file(image_path)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )
    
    return {"cover_image": image_path}


@router.patch("/{book_id}/stock")
async def update_book_stock(
    book_id: str,
    stock: int,
    current_user: dict = Depends(get_current_order_manager_user)
):
    """Update book stock (admin and order_manager only)."""
    db = get_database()
    books_collection = db.books
    
    if not ObjectId.is_valid(book_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid book ID"
        )
    
    if stock < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Stock cannot be negative"
        )
    
    result = await books_collection.update_one(
        {"_id": ObjectId(book_id)},
        {"$set": {"stock": stock, "updated_at": datetime.utcnow()}}
    )
    
    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )
    
    book = await books_collection.find_one({"_id": ObjectId(book_id)})
    
    return BookResponse(
        id=str(book["_id"]),
        **{k: v for k, v in book.items() if k != "_id"}
    )
