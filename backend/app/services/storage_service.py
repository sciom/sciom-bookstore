import os
import uuid
from pathlib import Path
from typing import Optional
from fastapi import UploadFile
from PIL import Image
from ..config import settings


class StorageService:
    
    def __init__(self):
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self.books_dir = self.upload_dir / "books"
        self.blog_dir = self.upload_dir / "blog"
        
        # Create directories if they don't exist
        self.books_dir.mkdir(parents=True, exist_ok=True)
        self.blog_dir.mkdir(parents=True, exist_ok=True)
    
    async def save_book_image(self, file: UploadFile) -> str:
        """Save a book cover image."""
        return await self._save_image(file, self.books_dir)
    
    async def save_blog_image(self, file: UploadFile) -> str:
        """Save a blog post image."""
        return await self._save_image(file, self.blog_dir)
    
    async def _save_image(self, file: UploadFile, directory: Path) -> str:
        """Save an image file."""
        # Generate unique filename
        file_ext = file.filename.split(".")[-1]
        filename = f"{uuid.uuid4()}.{file_ext}"
        file_path = directory / filename
        
        # Save file
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Optimize image
        self._optimize_image(file_path)
        
        # Return relative path
        return f"{directory.name}/{filename}"
    
    def _optimize_image(self, file_path: Path, max_width: int = 800):
        """Optimize image file size and dimensions."""
        try:
            with Image.open(file_path) as img:
                # Convert to RGB if necessary
                if img.mode in ("RGBA", "P"):
                    img = img.convert("RGB")
                
                # Resize if too large
                if img.width > max_width:
                    ratio = max_width / img.width
                    new_height = int(img.height * ratio)
                    img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)
                
                # Save optimized image
                img.save(file_path, optimize=True, quality=85)
        except Exception as e:
            print(f"Error optimizing image: {e}")
    
    def delete_file(self, file_path: str) -> bool:
        """Delete a file."""
        try:
            full_path = self.upload_dir / file_path
            if full_path.exists():
                full_path.unlink()
                return True
            return False
        except Exception as e:
            print(f"Error deleting file: {e}")
            return False
    
    def get_file_path(self, relative_path: str) -> Path:
        """Get full file path from relative path."""
        return self.upload_dir / relative_path
