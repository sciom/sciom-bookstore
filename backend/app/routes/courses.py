from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from typing import List, Optional
from bson import ObjectId
from datetime import datetime
from ..models.course import CourseCreate, CourseUpdate, CourseResponse, CourseModule
from ..middleware.auth_middleware import get_current_admin_user
from ..utils.database import get_database
from ..services.storage_service import StorageService

router = APIRouter(prefix="/courses", tags=["courses"])


@router.get("/", response_model=List[CourseResponse])
async def get_courses(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    level: Optional[str] = None,
    search: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    sort_by: str = Query("created_at", regex="^(price|rating_avg|created_at|title|duration_hours)$"),
    sort_order: str = Query("desc", regex="^(asc|desc)$")
):
    """Get list of courses with filtering and pagination."""
    db = get_database()
    courses_collection = db.courses

    # Build query
    query = {"is_published": True}

    if category:
        query["category"] = category

    if level:
        query["level"] = level

    if search:
        query["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"description": {"$regex": search, "$options": "i"}},
            {"instructor": {"$regex": search, "$options": "i"}}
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
    cursor = courses_collection.find(query).sort(sort).skip(skip).limit(limit)
    courses = await cursor.to_list(length=limit)

    return [
        CourseResponse(
            id=str(course["_id"]),
            curriculum=[CourseModule(**m) for m in course.get("curriculum", [])],
            **{k: v for k, v in course.items() if k not in ["_id", "curriculum"]}
        )
        for course in courses
    ]


@router.get("/categories")
async def get_categories():
    """Get list of course categories."""
    db = get_database()
    courses_collection = db.courses

    categories = await courses_collection.distinct("category", {"is_published": True})
    return {"categories": categories}


@router.get("/levels")
async def get_levels():
    """Get list of course levels."""
    return {"levels": ["beginner", "intermediate", "advanced"]}


@router.get("/{course_id}", response_model=CourseResponse)
async def get_course(course_id: str):
    """Get a specific course by ID."""
    db = get_database()
    courses_collection = db.courses

    if not ObjectId.is_valid(course_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid course ID"
        )

    course = await courses_collection.find_one({"_id": ObjectId(course_id)})

    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )

    return CourseResponse(
        id=str(course["_id"]),
        curriculum=[CourseModule(**m) for m in course.get("curriculum", [])],
        **{k: v for k, v in course.items() if k not in ["_id", "curriculum"]}
    )


@router.post("/", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
async def create_course(
    course_data: CourseCreate,
    current_user: dict = Depends(get_current_admin_user)
):
    """Create a new course (admin only)."""
    db = get_database()
    courses_collection = db.courses

    course_dict = course_data.model_dump()
    # Convert CourseModule objects to dicts for MongoDB storage
    course_dict["curriculum"] = [m.model_dump() if hasattr(m, 'model_dump') else m for m in course_dict.get("curriculum", [])]

    now = datetime.utcnow()
    course_dict.update(
        {
            "thumbnail": None,
            "rating_avg": 0.0,
            "rating_count": 0,
            "is_published": True,
            "created_at": now,
            "updated_at": now,
        }
    )
    result = await courses_collection.insert_one(course_dict)

    course = await courses_collection.find_one({"_id": result.inserted_id})

    return CourseResponse(
        id=str(course["_id"]),
        curriculum=[CourseModule(**m) for m in course.get("curriculum", [])],
        **{k: v for k, v in course.items() if k not in ["_id", "curriculum"]}
    )


@router.put("/{course_id}", response_model=CourseResponse)
async def update_course(
    course_id: str,
    course_data: CourseUpdate,
    current_user: dict = Depends(get_current_admin_user)
):
    """Update a course (admin only)."""
    db = get_database()
    courses_collection = db.courses

    if not ObjectId.is_valid(course_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid course ID"
        )

    # Remove None values
    update_data = {k: v for k, v in course_data.model_dump().items() if v is not None}

    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No data to update"
        )

    # Convert curriculum if present
    if "curriculum" in update_data:
        update_data["curriculum"] = [m.model_dump() if hasattr(m, 'model_dump') else m for m in update_data["curriculum"]]

    update_data["updated_at"] = datetime.utcnow()

    result = await courses_collection.update_one(
        {"_id": ObjectId(course_id)},
        {"$set": update_data}
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )

    course = await courses_collection.find_one({"_id": ObjectId(course_id)})

    return CourseResponse(
        id=str(course["_id"]),
        curriculum=[CourseModule(**m) for m in course.get("curriculum", [])],
        **{k: v for k, v in course.items() if k not in ["_id", "curriculum"]}
    )


@router.delete("/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_course(
    course_id: str,
    current_user: dict = Depends(get_current_admin_user)
):
    """Delete a course (admin only)."""
    db = get_database()
    courses_collection = db.courses

    if not ObjectId.is_valid(course_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid course ID"
        )

    result = await courses_collection.delete_one({"_id": ObjectId(course_id)})

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )

    return None


@router.post("/{course_id}/thumbnail")
async def upload_course_thumbnail(
    course_id: str,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_admin_user)
):
    """Upload course thumbnail image (admin only)."""
    db = get_database()
    courses_collection = db.courses
    storage_service = StorageService()

    if not ObjectId.is_valid(course_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid course ID"
        )

    # Validate file type
    if not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be an image"
        )

    # Save image (reusing book image storage method)
    image_path = await storage_service.save_book_image(file)

    # Update course
    result = await courses_collection.update_one(
        {"_id": ObjectId(course_id)},
        {"$set": {"thumbnail": image_path}}
    )

    if result.matched_count == 0:
        storage_service.delete_file(image_path)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )

    return {"thumbnail": image_path}
