from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from bson import ObjectId
from datetime import datetime
from ..models.enrollment import (
    EnrollmentCreate,
    EnrollmentResponse,
    EnrollmentProgressUpdate,
    EnrollmentStatus
)
from ..middleware.auth_middleware import get_current_user
from ..utils.database import get_database

router = APIRouter(prefix="/enrollments", tags=["enrollments"])


async def get_enrollment_with_course(enrollment: dict, db) -> EnrollmentResponse:
    """Helper to enrich enrollment with course details."""
    course = await db.courses.find_one({"_id": ObjectId(enrollment["course_id"])})

    total_modules = len(course.get("curriculum", [])) if course else 0
    completed_modules = sum(1 for v in enrollment.get("progress", {}).values() if v)

    return EnrollmentResponse(
        id=str(enrollment["_id"]),
        user_id=enrollment["user_id"],
        course_id=enrollment["course_id"],
        status=enrollment["status"],
        progress=enrollment.get("progress", {}),
        enrolled_at=enrollment["enrolled_at"],
        completed_at=enrollment.get("completed_at"),
        course_title=course.get("title") if course else None,
        course_thumbnail=course.get("thumbnail") if course else None,
        course_instructor=course.get("instructor") if course else None,
        total_modules=total_modules,
        completed_modules=completed_modules
    )


@router.post("/", response_model=EnrollmentResponse, status_code=status.HTTP_201_CREATED)
async def enroll_in_course(
    enrollment_data: EnrollmentCreate,
    current_user: dict = Depends(get_current_user)
):
    """Enroll the current user in a course."""
    db = get_database()
    enrollments_collection = db.enrollments
    courses_collection = db.courses

    # Validate course exists
    if not ObjectId.is_valid(enrollment_data.course_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid course ID"
        )

    course = await courses_collection.find_one({"_id": ObjectId(enrollment_data.course_id)})
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )

    # Check if already enrolled
    user_id = str(current_user["_id"])
    existing_enrollment = await enrollments_collection.find_one({
        "user_id": user_id,
        "course_id": enrollment_data.course_id,
        "status": {"$ne": EnrollmentStatus.CANCELLED}
    })

    if existing_enrollment:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already enrolled in this course"
        )

    # Create enrollment
    enrollment = {
        "user_id": user_id,
        "course_id": enrollment_data.course_id,
        "status": EnrollmentStatus.ACTIVE,
        "progress": {},
        "enrolled_at": datetime.utcnow(),
        "completed_at": None
    }

    result = await enrollments_collection.insert_one(enrollment)
    enrollment["_id"] = result.inserted_id

    return await get_enrollment_with_course(enrollment, db)


@router.get("/", response_model=List[EnrollmentResponse])
async def get_my_enrollments(
    current_user: dict = Depends(get_current_user)
):
    """Get all enrollments for the current user."""
    db = get_database()
    enrollments_collection = db.enrollments

    user_id = str(current_user["_id"])
    cursor = enrollments_collection.find({
        "user_id": user_id,
        "status": {"$ne": EnrollmentStatus.CANCELLED}
    }).sort("enrolled_at", -1)

    enrollments = await cursor.to_list(length=100)

    return [await get_enrollment_with_course(e, db) for e in enrollments]


@router.get("/{enrollment_id}", response_model=EnrollmentResponse)
async def get_enrollment(
    enrollment_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get a specific enrollment by ID."""
    db = get_database()
    enrollments_collection = db.enrollments

    if not ObjectId.is_valid(enrollment_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid enrollment ID"
        )

    user_id = str(current_user["_id"])
    enrollment = await enrollments_collection.find_one({
        "_id": ObjectId(enrollment_id),
        "user_id": user_id
    })

    if not enrollment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Enrollment not found"
        )

    return await get_enrollment_with_course(enrollment, db)


@router.put("/{enrollment_id}/progress", response_model=EnrollmentResponse)
async def update_progress(
    enrollment_id: str,
    progress_data: EnrollmentProgressUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Update module completion status for an enrollment."""
    db = get_database()
    enrollments_collection = db.enrollments
    courses_collection = db.courses

    if not ObjectId.is_valid(enrollment_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid enrollment ID"
        )

    user_id = str(current_user["_id"])
    enrollment = await enrollments_collection.find_one({
        "_id": ObjectId(enrollment_id),
        "user_id": user_id
    })

    if not enrollment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Enrollment not found"
        )

    if enrollment["status"] == EnrollmentStatus.CANCELLED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot update progress on cancelled enrollment"
        )

    # Get course to validate module index
    course = await courses_collection.find_one({"_id": ObjectId(enrollment["course_id"])})
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )

    curriculum = course.get("curriculum", [])
    if progress_data.module_index < 0 or progress_data.module_index >= len(curriculum):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid module index"
        )

    # Update progress
    progress = enrollment.get("progress", {})
    progress[str(progress_data.module_index)] = progress_data.completed

    # Check if all modules completed
    update_data = {"progress": progress}
    completed_count = sum(1 for i in range(len(curriculum)) if progress.get(str(i), False))

    if completed_count == len(curriculum) and enrollment["status"] != EnrollmentStatus.COMPLETED:
        update_data["status"] = EnrollmentStatus.COMPLETED
        update_data["completed_at"] = datetime.utcnow()
    elif completed_count < len(curriculum) and enrollment["status"] == EnrollmentStatus.COMPLETED:
        # If uncompleting a module, revert to active
        update_data["status"] = EnrollmentStatus.ACTIVE
        update_data["completed_at"] = None

    await enrollments_collection.update_one(
        {"_id": ObjectId(enrollment_id)},
        {"$set": update_data}
    )

    updated_enrollment = await enrollments_collection.find_one({"_id": ObjectId(enrollment_id)})
    return await get_enrollment_with_course(updated_enrollment, db)


@router.delete("/{enrollment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_enrollment(
    enrollment_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Cancel an enrollment."""
    db = get_database()
    enrollments_collection = db.enrollments

    if not ObjectId.is_valid(enrollment_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid enrollment ID"
        )

    user_id = str(current_user["_id"])
    result = await enrollments_collection.update_one(
        {"_id": ObjectId(enrollment_id), "user_id": user_id},
        {"$set": {"status": EnrollmentStatus.CANCELLED}}
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Enrollment not found"
        )

    return None
