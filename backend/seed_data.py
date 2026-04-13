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

# Sample courses data
SAMPLE_COURSES = [
    {
        "title": "Python for Data Science",
        "description": "Master Python programming for data analysis, visualization, and machine learning. This comprehensive course covers NumPy, Pandas, Matplotlib, and scikit-learn.",
        "price": 149.99,
        "currency": "EUR",
        "category": "Data Science",
        "instructor": "Dr. Sarah Chen",
        "duration_hours": 40,
        "level": "intermediate",
        "language": "English",
        "thumbnail": None,
        "curriculum": [
            {"title": "Introduction to Python", "description": "Basic syntax, variables, and data types", "duration_minutes": 120, "order": 0},
            {"title": "NumPy Fundamentals", "description": "Arrays, operations, and broadcasting", "duration_minutes": 180, "order": 1},
            {"title": "Data Manipulation with Pandas", "description": "DataFrames, filtering, and aggregation", "duration_minutes": 240, "order": 2},
            {"title": "Data Visualization", "description": "Matplotlib and Seaborn for plotting", "duration_minutes": 180, "order": 3},
            {"title": "Machine Learning Basics", "description": "Introduction to scikit-learn", "duration_minutes": 300, "order": 4},
        ],
        "rating_avg": 4.8,
        "rating_count": 245,
        "is_published": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    },
    {
        "title": "Web Development Bootcamp",
        "description": "Learn full-stack web development from scratch. Build real projects using HTML, CSS, JavaScript, React, Node.js, and MongoDB.",
        "price": 199.99,
        "currency": "EUR",
        "category": "Web Development",
        "instructor": "Michael Rodriguez",
        "duration_hours": 60,
        "level": "beginner",
        "language": "English",
        "thumbnail": None,
        "curriculum": [
            {"title": "HTML & CSS Basics", "description": "Structure and styling web pages", "duration_minutes": 300, "order": 0},
            {"title": "JavaScript Fundamentals", "description": "Variables, functions, DOM manipulation", "duration_minutes": 360, "order": 1},
            {"title": "React Frontend", "description": "Components, state, and hooks", "duration_minutes": 480, "order": 2},
            {"title": "Node.js Backend", "description": "Express, REST APIs, authentication", "duration_minutes": 420, "order": 3},
            {"title": "MongoDB & Deployment", "description": "Database design and cloud deployment", "duration_minutes": 300, "order": 4},
        ],
        "rating_avg": 4.6,
        "rating_count": 189,
        "is_published": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    },
    {
        "title": "Advanced Machine Learning",
        "description": "Deep dive into neural networks, deep learning, and advanced ML techniques using TensorFlow and PyTorch.",
        "price": 249.99,
        "currency": "EUR",
        "category": "Machine Learning",
        "instructor": "Prof. James Liu",
        "duration_hours": 50,
        "level": "advanced",
        "language": "English",
        "thumbnail": None,
        "curriculum": [
            {"title": "Neural Network Architecture", "description": "Perceptrons, activation functions, backpropagation", "duration_minutes": 360, "order": 0},
            {"title": "Convolutional Neural Networks", "description": "Image classification and computer vision", "duration_minutes": 420, "order": 1},
            {"title": "Recurrent Neural Networks", "description": "Sequence modeling and NLP", "duration_minutes": 360, "order": 2},
            {"title": "Transformers & Attention", "description": "Modern NLP architectures", "duration_minutes": 300, "order": 3},
            {"title": "Model Deployment", "description": "Production ML systems and MLOps", "duration_minutes": 240, "order": 4},
        ],
        "rating_avg": 4.9,
        "rating_count": 98,
        "is_published": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    },
    {
        "title": "Cloud Architecture with AWS",
        "description": "Design and implement scalable cloud solutions using Amazon Web Services. Prepare for AWS Solutions Architect certification.",
        "price": 179.99,
        "currency": "EUR",
        "category": "Cloud Computing",
        "instructor": "Emma Williams",
        "duration_hours": 35,
        "level": "intermediate",
        "language": "English",
        "thumbnail": None,
        "curriculum": [
            {"title": "AWS Fundamentals", "description": "Core services: EC2, S3, VPC", "duration_minutes": 240, "order": 0},
            {"title": "Databases on AWS", "description": "RDS, DynamoDB, ElastiCache", "duration_minutes": 180, "order": 1},
            {"title": "Serverless Architecture", "description": "Lambda, API Gateway, Step Functions", "duration_minutes": 240, "order": 2},
            {"title": "Security & IAM", "description": "Identity management and best practices", "duration_minutes": 180, "order": 3},
            {"title": "Architecture Patterns", "description": "High availability and disaster recovery", "duration_minutes": 200, "order": 4},
        ],
        "rating_avg": 4.7,
        "rating_count": 156,
        "is_published": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    },
    {
        "title": "Agile Project Management",
        "description": "Master Scrum, Kanban, and agile methodologies. Learn to lead high-performing software development teams.",
        "price": 129.99,
        "currency": "EUR",
        "category": "Project Management",
        "instructor": "David Thompson",
        "duration_hours": 25,
        "level": "beginner",
        "language": "English",
        "thumbnail": None,
        "curriculum": [
            {"title": "Agile Principles", "description": "Manifesto, values, and mindset", "duration_minutes": 120, "order": 0},
            {"title": "Scrum Framework", "description": "Roles, events, and artifacts", "duration_minutes": 240, "order": 1},
            {"title": "Kanban Method", "description": "Visual management and flow", "duration_minutes": 180, "order": 2},
            {"title": "Sprint Planning & Execution", "description": "Estimation, velocity, and burndown", "duration_minutes": 200, "order": 3},
            {"title": "Team Leadership", "description": "Facilitation and continuous improvement", "duration_minutes": 180, "order": 4},
        ],
        "rating_avg": 4.5,
        "rating_count": 210,
        "is_published": True,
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
        
        # Create order manager user
        order_manager_email = "orders@sciombooks.ai"
        existing_order_manager = await users_collection.find_one({"email": order_manager_email})
        
        if not existing_order_manager:
            order_manager_user = {
                "email": order_manager_email,
                "first_name": "Order",
                "last_name": "Manager",
                "password_hash": pwd_context.hash("orders123"),
                "role": "order_manager",
                "address": None,
                "oauth_provider": None,
                "oauth_id": None,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            }
            await users_collection.insert_one(order_manager_user)
            print(f"✓ Order manager created: {order_manager_email} / orders123")
        else:
            print(f"✓ Order manager already exists: {order_manager_email}")
        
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

        # Seed courses
        print("\nSeeding courses...")
        courses_collection = db.courses

        courses_added = 0
        for course in SAMPLE_COURSES:
            existing_course = await courses_collection.find_one({"title": course["title"]})
            if not existing_course:
                await courses_collection.insert_one(course)
                courses_added += 1
                print(f"✓ Added: {course['title']}")

        if courses_added == 0:
            print("✓ All courses already exist in database")
        else:
            print(f"\n✓ Successfully added {courses_added} courses")

        # Show statistics
        total_courses = await courses_collection.count_documents({})
        total_books = await books_collection.count_documents({})
        total_users = await users_collection.count_documents({})
        
        print(f"\n=== Database Statistics ===")
        print(f"Total books: {total_books}")
        print(f"Total courses: {total_courses}")
        print(f"Total users: {total_users}")
        print(f"\n=== Test Accounts ===")
        print(f"Admin: admin@sciombooks.ai / admin123")
        print(f"Customer: customer@example.com / customer123")
        print(f"Order Manager: orders@sciombooks.ai / orders123")
        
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
