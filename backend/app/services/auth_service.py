from typing import Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from ..models.user import UserCreate, UserInDB
from ..utils.security import get_password_hash, verify_password
from bson import ObjectId
from datetime import datetime


class AuthService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.users_collection = db.users
    
    async def get_user_by_email(self, email: str) -> Optional[dict]:
        """Get user by email."""
        user = await self.users_collection.find_one({"email": email})
        return user
    
    async def get_user_by_id(self, user_id: str) -> Optional[dict]:
        """Get user by ID."""
        user = await self.users_collection.find_one({"_id": ObjectId(user_id)})
        return user
    
    async def create_user(self, user_data: UserCreate) -> dict:
        """Create a new user."""
        # Check if user exists
        existing_user = await self.get_user_by_email(user_data.email)
        if existing_user:
            raise ValueError("User with this email already exists")
        
        # Hash password
        password_hash = get_password_hash(user_data.password)
        
        # Create user document
        user_dict = {
            "email": user_data.email,
            "first_name": user_data.first_name,
            "last_name": user_data.last_name,
            "password_hash": password_hash,
            "role": "customer",
            "address": None,
            "oauth_provider": None,
            "oauth_id": None,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        }
        
        result = await self.users_collection.insert_one(user_dict)
        user_dict["_id"] = result.inserted_id
        
        return user_dict
    
    async def authenticate_user(self, email: str, password: str) -> Optional[dict]:
        """Authenticate user with email and password."""
        user = await self.get_user_by_email(email)
        if not user:
            return None
        
        if not verify_password(password, user["password_hash"]):
            return None
        
        return user
    
    async def create_oauth_user(self, email: str, first_name: str, last_name: str, 
                                provider: str, oauth_id: str) -> dict:
        """Create user from OAuth provider."""
        # Check if user exists
        existing_user = await self.get_user_by_email(email)
        if existing_user:
            return existing_user
        
        user_dict = {
            "email": email,
            "first_name": first_name,
            "last_name": last_name,
            "password_hash": "",  # No password for OAuth users
            "role": "customer",
            "address": None,
            "oauth_provider": provider,
            "oauth_id": oauth_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        }
        
        result = await self.users_collection.insert_one(user_dict)
        user_dict["_id"] = result.inserted_id
        
        return user_dict
