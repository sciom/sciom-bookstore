"""
Seed script to populate the database with sample data
Run this after starting the backend to create initial books and admin user
"""
import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
from datetime import datetime

# Database configuration
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "sciom_bookstore")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Sample books data
SAMPLE_BOOKS = [
    {
        "isbn": "978-0-13-468599-1",
        "title": "Clean Code: A Handbook of Agile Software Craftsmanship",
        "author": "Robert C. Martin",
        "description": "Even bad code can function. But if code isn't clean, it can bring a development organization to its knees.",
        "price": 39.99,
        "currency": "EUR",
        "stock": 25,
        "category": "Programming",
        "publisher": "Prentice Hall",
        "pages": 464,
        "language": "English",
        "cover_image": None,
        "images": [],
        "rating_avg": 4.5,
        "rating_count": 120,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    },
    {
        "isbn": "978-0-13-235088-4",
        "title": "The Clean Coder: A Code of Conduct for Professional Programmers",
        "author": "Robert C. Martin",
        "description": "In The Clean Coder, legendary software expert Robert C. Martin introduces the disciplines, techniques, tools, and practices of true software craftsmanship.",
        "price": 34.99,
        "currency": "EUR",
        "stock": 30,
        "category": "Programming",
        "publisher": "Prentice Hall",
        "pages": 256,
        "language": "English",
        "cover_image": None,
        "images": [],
        "rating_avg": 4.3,
        "rating_count": 85,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    },
    {
        "isbn": "978-0-134-68993-7",
        "title": "Refactoring: Improving the Design of Existing Code",
        "author": "Martin Fowler",
        "description": "Refactoring is about improving the design of existing code. It is the process of changing a software system in such a way that it does not alter the external behavior of the code.",
        "price": 44.99,
        "currency": "EUR",
        "stock": 20,
        "category": "Programming",
        "publisher": "Addison-Wesley",
        "pages": 448,
        "language": "English",
        "cover_image": None,
        "images": [],
        "rating_avg": 4.7,
        "rating_count": 200,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    },
    {
        "isbn": "978-0-596-52068-7",
        "title": "JavaScript: The Good Parts",
        "author": "Douglas Crockford",
        "description": "Most programming languages contain good and bad parts, but JavaScript has more than its share of the bad.",
        "price": 29.99,
        "currency": "EUR",
        "stock": 40,
        "category": "Web Development",
        "publisher": "O'Reilly Media",
        "pages": 176,
        "language": "English",
        "cover_image": None,
        "images": [],
        "rating_avg": 4.1,
        "rating_count": 150,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    },
    {
        "isbn": "978-1-449-33558-8",
        "title": "Learning Python",
        "author": "Mark Lutz",
        "description": "Get a comprehensive, in-depth introduction to the core Python language with this hands-on book.",
        "price": 54.99,
        "currency": "EUR",
        "stock": 15,
        "category": "Programming",
        "publisher": "O'Reilly Media",
        "pages": 1648,
        "language": "English",
        "cover_image": None,
        "images": [],
        "rating_avg": 4.4,
        "rating_count": 95,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    },
    {
        "isbn": "978-0-7356-6745-7",
        "title": "Code Complete",
        "author": "Steve McConnell",
        "description": "Widely considered one of the best practical guides to programming, Steve McConnell's original CODE COMPLETE has been helping developers write better software for more than a decade.",
        "price": 49.99,
        "currency": "EUR",
        "stock": 18,
        "category": "Programming",
        "publisher": "Microsoft Press",
        "pages": 960,
        "language": "English",
        "cover_image": None,
        "images": [],
        "rating_avg": 4.6,
        "rating_count": 180,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    },
    {
        "isbn": "978-0-201-63361-0",
        "title": "Design Patterns: Elements of Reusable Object-Oriented Software",
        "author": "Gang of Four",
        "description": "Capturing a wealth of experience about the design of object-oriented software, four top-notch designers present a catalog of simple and succinct solutions to commonly occurring design problems.",
        "price": 54.99,
        "currency": "EUR",
        "stock": 12,
        "category": "Software Architecture",
        "publisher": "Addison-Wesley",
        "pages": 416,
        "language": "English",
        "cover_image": None,
        "images": [],
        "rating_avg": 4.8,
        "rating_count": 220,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    },
    {
        "isbn": "978-0-321-12742-6",
        "title": "Domain-Driven Design: Tackling Complexity in the Heart of Software",
        "author": "Eric Evans",
        "description": "This is not a book about specific technologies. It offers readers a systematic approach to domain-driven design.",
        "price": 59.99,
        "currency": "EUR",
        "stock": 10,
        "category": "Software Architecture",
        "publisher": "Addison-Wesley",
        "pages": 560,
        "language": "English",
        "cover_image": None,
        "images": [],
        "rating_avg": 4.5,
        "rating_count": 110,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    },
]


async def seed_database():
    """Seed the database with initial data"""
    print("Connecting to MongoDB...")
    client = AsyncIOMotorClient(MONGODB_URL)
    db = client[DATABASE_NAME]
    
    try:
        # Create admin user
        print("\nCreating admin user...")
        users_collection = db.users
        
        admin_email = "admin@sciombooks.ai"
        existing_admin = await users_collection.find_one({"email": admin_email})
        
        if not existing_admin:
            admin_user = {
                "email": admin_email,
                "first_name": "Admin",
                "last_name": "User",
                "password_hash": pwd_context.hash("admin123"),
                "role": "admin",
                "address": None,
                "oauth_provider": None,
                "oauth_id": None,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            }
            result = await users_collection.insert_one(admin_user)
            print(f"✓ Admin user created: {admin_email} / admin123")
        else:
            print(f"✓ Admin user already exists: {admin_email}")
        
        # Create test customer
        customer_email = "customer@example.com"
        existing_customer = await users_collection.find_one({"email": customer_email})
        
        if not existing_customer:
            customer_user = {
                "email": customer_email,
                "first_name": "Test",
                "last_name": "Customer",
                "password_hash": pwd_context.hash("customer123"),
                "role": "customer",
                "address": None,
                "oauth_provider": None,
                "oauth_id": None,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            }
            await users_collection.insert_one(customer_user)
            print(f"✓ Test customer created: {customer_email} / customer123")
        else:
            print(f"✓ Test customer already exists: {customer_email}")
        
        # Seed books
        print("\nSeeding books...")
        books_collection = db.books
        
        # Clear existing books (optional)
        # await books_collection.delete_many({})
        
        books_added = 0
        for book in SAMPLE_BOOKS:
            existing_book = await books_collection.find_one({"isbn": book["isbn"]})
            if not existing_book:
                await books_collection.insert_one(book)
                books_added += 1
                print(f"✓ Added: {book['title']}")
        
        if books_added == 0:
            print("✓ All books already exist in database")
        else:
            print(f"\n✓ Successfully added {books_added} books")
        
        # Show statistics
        total_books = await books_collection.count_documents({})
        total_users = await users_collection.count_documents({})
        
        print(f"\n=== Database Statistics ===")
        print(f"Total books: {total_books}")
        print(f"Total users: {total_users}")
        print(f"\n=== Test Accounts ===")
        print(f"Admin: admin@sciombooks.ai / admin123")
        print(f"Customer: customer@example.com / customer123")
        
    except Exception as e:
        print(f"Error seeding database: {e}")
    finally:
        client.close()
        print("\n✓ Database connection closed")


if __name__ == "__main__":
    print("=" * 50)
    print("SCIOM Bookstore - Database Seeder")
    print("=" * 50)
    asyncio.run(seed_database())
