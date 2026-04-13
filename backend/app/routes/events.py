from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from typing import List, Optional
from bson import ObjectId
from datetime import datetime
from ..models.event import (
    EventCreate, EventUpdate, EventResponse, EventDetailResponse, 
    EventAttendee, EventStatus
)
from ..middleware.auth_middleware import get_current_user, get_current_admin_user
from ..utils.database import get_database
from ..services.storage_service import StorageService

router = APIRouter(prefix="/events", tags=["events"])


@router.get("/", response_model=List[EventResponse])
async def get_events(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    event_type: Optional[str] = None,
    event_format: Optional[str] = None,
    status: Optional[str] = None,
    category: Optional[str] = None,
    search: Optional[str] = None,
    upcoming_only: bool = False,
    sort_by: str = Query("start_datetime", regex="^(start_datetime|price|created_at|title)$"),
    sort_order: str = Query("asc", regex="^(asc|desc)$")
):
    """Get list of events with filtering and pagination."""
    db = get_database()
    events_collection = db.events

    # Build query
    query = {"is_published": True}

    if event_type:
        query["event_type"] = event_type

    if event_format:
        query["event_format"] = event_format

    if status:
        query["status"] = status

    if category:
        query["category"] = category

    if upcoming_only:
        query["start_datetime"] = {"$gte": datetime.utcnow()}
        query["status"] = {"$ne": "cancelled"}

    if search:
        query["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"description": {"$regex": search, "$options": "i"}},
            {"instructor": {"$regex": search, "$options": "i"}}
        ]

    # Build sort
    sort_direction = 1 if sort_order == "asc" else -1
    sort = [(sort_by, sort_direction)]

    # Execute query
    cursor = events_collection.find(query).sort(sort).skip(skip).limit(limit)
    events = await cursor.to_list(length=limit)

    return [
        EventResponse(
            id=str(event["_id"]),
            **{k: v for k, v in event.items() if k not in ["_id", "attendees"]}
        )
        for event in events
    ]


@router.get("/categories")
async def get_categories():
    """Get list of event categories."""
    db = get_database()
    events_collection = db.events

    categories = await events_collection.distinct("category", {"is_published": True})
    return {"categories": categories}


@router.get("/{event_id}", response_model=EventDetailResponse)
async def get_event(event_id: str):
    """Get a specific event by ID."""
    db = get_database()
    events_collection = db.events

    if not ObjectId.is_valid(event_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid event ID"
        )

    event = await events_collection.find_one({"_id": ObjectId(event_id)})

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    return EventDetailResponse(
        id=str(event["_id"]),
        attendees=[EventAttendee(**a) for a in event.get("attendees", [])],
        **{k: v for k, v in event.items() if k not in ["_id", "attendees"]}
    )


@router.post("/", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
async def create_event(
    event_data: EventCreate,
    current_user: dict = Depends(get_current_admin_user)
):
    """Create a new event (admin only)."""
    db = get_database()
    events_collection = db.events

    event_dict = event_data.model_dump()
    now = datetime.utcnow()
    
    # Determine initial status based on start date
    if event_dict["start_datetime"] > now:
        event_status = EventStatus.UPCOMING
    elif event_dict["start_datetime"] <= now <= event_dict["end_datetime"]:
        event_status = EventStatus.ONGOING
    else:
        event_status = EventStatus.COMPLETED

    event_dict.update(
        {
            "thumbnail": None,
            "status": event_status,
            "attendees": [],
            "current_attendees": 0,
            "is_published": True,
            "created_at": now,
            "updated_at": now,
        }
    )
    result = await events_collection.insert_one(event_dict)

    event = await events_collection.find_one({"_id": result.inserted_id})

    return EventResponse(
        id=str(event["_id"]),
        **{k: v for k, v in event.items() if k not in ["_id", "attendees"]}
    )


@router.put("/{event_id}", response_model=EventResponse)
async def update_event(
    event_id: str,
    event_data: EventUpdate,
    current_user: dict = Depends(get_current_admin_user)
):
    """Update an event (admin only)."""
    db = get_database()
    events_collection = db.events

    if not ObjectId.is_valid(event_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid event ID"
        )

    # Remove None values
    update_data = {k: v for k, v in event_data.model_dump().items() if v is not None}

    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No data to update"
        )

    update_data["updated_at"] = datetime.utcnow()

    result = await events_collection.update_one(
        {"_id": ObjectId(event_id)},
        {"$set": update_data}
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    event = await events_collection.find_one({"_id": ObjectId(event_id)})

    return EventResponse(
        id=str(event["_id"]),
        **{k: v for k, v in event.items() if k not in ["_id", "attendees"]}
    )


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_event(
    event_id: str,
    current_user: dict = Depends(get_current_admin_user)
):
    """Delete an event (admin only)."""
    db = get_database()
    events_collection = db.events

    if not ObjectId.is_valid(event_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid event ID"
        )

    result = await events_collection.delete_one({"_id": ObjectId(event_id)})

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    return None


@router.post("/{event_id}/thumbnail")
async def upload_event_thumbnail(
    event_id: str,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_admin_user)
):
    """Upload event thumbnail image (admin only)."""
    db = get_database()
    events_collection = db.events
    storage_service = StorageService()

    if not ObjectId.is_valid(event_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid event ID"
        )

    # Validate file type
    if not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be an image"
        )

    # Save image
    image_path = await storage_service.save_book_image(file)

    # Update event
    result = await events_collection.update_one(
        {"_id": ObjectId(event_id)},
        {"$set": {"thumbnail": image_path}}
    )

    if result.matched_count == 0:
        storage_service.delete_file(image_path)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    return {"thumbnail": image_path}


@router.post("/{event_id}/register")
async def register_for_event(
    event_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Register current user for an event."""
    db = get_database()
    events_collection = db.events

    if not ObjectId.is_valid(event_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid event ID"
        )

    event = await events_collection.find_one({"_id": ObjectId(event_id)})

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    # Check if already registered
    user_id = str(current_user["_id"])
    if any(a["user_id"] == user_id for a in event.get("attendees", [])):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already registered for this event"
        )

    # Check capacity
    max_attendees = event.get("max_attendees")
    current_count = event.get("current_attendees", 0)
    if max_attendees and current_count >= max_attendees:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Event is full"
        )

    # Check if event is in the future
    if event["start_datetime"] < datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot register for past events"
        )

    # Add attendee
    attendee = EventAttendee(
        user_id=user_id,
        email=current_user["email"],
        first_name=current_user["first_name"],
        last_name=current_user["last_name"]
    )

    await events_collection.update_one(
        {"_id": ObjectId(event_id)},
        {
            "$push": {"attendees": attendee.model_dump()},
            "$inc": {"current_attendees": 1}
        }
    )

    return {"message": "Successfully registered for event"}


@router.delete("/{event_id}/register")
async def unregister_from_event(
    event_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Unregister current user from an event."""
    db = get_database()
    events_collection = db.events

    if not ObjectId.is_valid(event_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid event ID"
        )

    user_id = str(current_user["_id"])

    result = await events_collection.update_one(
        {"_id": ObjectId(event_id)},
        {
            "$pull": {"attendees": {"user_id": user_id}},
            "$inc": {"current_attendees": -1}
        }
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    return {"message": "Successfully unregistered from event"}


@router.patch("/{event_id}/attendees/{user_id}/attendance")
async def mark_attendance(
    event_id: str,
    user_id: str,
    attended: bool,
    current_user: dict = Depends(get_current_admin_user)
):
    """Mark attendee attendance (admin only)."""
    db = get_database()
    events_collection = db.events

    if not ObjectId.is_valid(event_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid event ID"
        )

    result = await events_collection.update_one(
        {"_id": ObjectId(event_id), "attendees.user_id": user_id},
        {"$set": {"attendees.$.attended": attended}}
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event or attendee not found"
        )

    return {"message": "Attendance updated"}
