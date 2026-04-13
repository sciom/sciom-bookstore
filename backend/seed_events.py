"""
Seed script to populate the database with sample events
Run this after starting the backend to create initial events
"""
import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timedelta

# Database configuration
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "sciom_bookstore")

# Helper function to create future dates
def days_from_now(days):
    return datetime.utcnow() + timedelta(days=days)

# Sample events data - linked to existing course categories
SAMPLE_EVENTS = [
    # Data Science Events
    {
        "title": "Introduction to Python for Data Analysis",
        "description": "Join us for a hands-on workshop where you'll learn Python basics and start your data science journey. Perfect for beginners! We'll cover Jupyter notebooks, basic data manipulation, and create your first data visualization.",
        "event_type": "workshop",
        "event_format": "online",
        "instructor": "Dr. Sarah Chen",
        "start_datetime": days_from_now(5),
        "end_datetime": days_from_now(5) + timedelta(hours=3),
        "duration_minutes": 180,
        "price": 29.99,
        "currency": "EUR",
        "max_attendees": 50,
        "meeting_link": "https://meet.sciom.hr/python-workshop",
        "category": "Data Science",
        "language": "English",
        "status": "upcoming",
        "attendees": [],
        "current_attendees": 0,
        "is_published": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    },
    {
        "title": "Advanced Data Visualization Masterclass",
        "description": "Master the art of telling stories with data. Learn advanced techniques using Matplotlib, Seaborn, and Plotly to create stunning, interactive visualizations that engage your audience.",
        "event_type": "masterclass",
        "event_format": "online",
        "instructor": "Dr. Sarah Chen",
        "start_datetime": days_from_now(12),
        "end_datetime": days_from_now(12) + timedelta(hours=4),
        "duration_minutes": 240,
        "price": 49.99,
        "currency": "EUR",
        "max_attendees": 30,
        "meeting_link": "https://meet.sciom.hr/dataviz-masterclass",
        "category": "Data Science",
        "language": "English",
        "status": "upcoming",
        "attendees": [],
        "current_attendees": 0,
        "is_published": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    },
    
    # Web Development Events
    {
        "title": "Build Your First Web App in 2 Hours",
        "description": "Fast-paced workshop where you'll build and deploy a complete web application. No prior experience needed! We'll use HTML, CSS, and JavaScript to create an interactive todo app.",
        "event_type": "workshop",
        "event_format": "online",
        "instructor": "Michael Rodriguez",
        "start_datetime": days_from_now(3),
        "end_datetime": days_from_now(3) + timedelta(hours=2),
        "duration_minutes": 120,
        "price": 19.99,
        "currency": "EUR",
        "max_attendees": 100,
        "meeting_link": "https://meet.sciom.hr/webapp-workshop",
        "category": "Web Development",
        "language": "English",
        "status": "upcoming",
        "attendees": [],
        "current_attendees": 0,
        "is_published": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    },
    {
        "title": "React Performance Optimization",
        "description": "Deep dive into React performance best practices. Learn about memoization, lazy loading, code splitting, and profiling tools to make your React apps blazingly fast.",
        "event_type": "webinar",
        "event_format": "online",
        "instructor": "Michael Rodriguez",
        "start_datetime": days_from_now(8),
        "end_datetime": days_from_now(8) + timedelta(hours=1.5),
        "duration_minutes": 90,
        "price": 0.00,  # Free webinar
        "currency": "EUR",
        "max_attendees": 200,
        "meeting_link": "https://meet.sciom.hr/react-webinar",
        "category": "Web Development",
        "language": "English",
        "status": "upcoming",
        "attendees": [],
        "current_attendees": 0,
        "is_published": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    },
    {
        "title": "Full-Stack Development Bootcamp Live Session",
        "description": "Join us in person for an intensive full-day bootcamp covering frontend and backend development. Build a complete e-commerce application with authentication, payments, and deployment.",
        "event_type": "workshop",
        "event_format": "live",
        "instructor": "Michael Rodriguez",
        "start_datetime": days_from_now(20),
        "end_datetime": days_from_now(20) + timedelta(hours=8),
        "duration_minutes": 480,
        "price": 149.99,
        "currency": "EUR",
        "max_attendees": 25,
        "location": "SCIOM Office, Zagreb, Croatia",
        "category": "Web Development",
        "language": "English",
        "status": "upcoming",
        "attendees": [],
        "current_attendees": 0,
        "is_published": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    },
    
    # Machine Learning Events
    {
        "title": "AI & Machine Learning Fundamentals",
        "description": "Get started with AI and machine learning in this beginner-friendly seminar. We'll cover core concepts, algorithms, and real-world applications without heavy math.",
        "event_type": "seminar",
        "event_format": "online",
        "instructor": "Prof. James Liu",
        "start_datetime": days_from_now(7),
        "end_datetime": days_from_now(7) + timedelta(hours=2),
        "duration_minutes": 120,
        "price": 0.00,  # Free seminar
        "currency": "EUR",
        "max_attendees": 150,
        "meeting_link": "https://meet.sciom.hr/ai-seminar",
        "category": "Machine Learning",
        "language": "English",
        "status": "upcoming",
        "attendees": [],
        "current_attendees": 0,
        "is_published": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    },
    {
        "title": "Deep Learning with TensorFlow Workshop",
        "description": "Hands-on workshop building neural networks with TensorFlow. We'll create image classifiers, train models, and deploy them. Bring your laptop and get ready to code!",
        "event_type": "workshop",
        "event_format": "hybrid",
        "instructor": "Prof. James Liu",
        "start_datetime": days_from_now(15),
        "end_datetime": days_from_now(15) + timedelta(hours=5),
        "duration_minutes": 300,
        "price": 89.99,
        "currency": "EUR",
        "max_attendees": 40,
        "location": "SCIOM Office, Zagreb, Croatia",
        "meeting_link": "https://meet.sciom.hr/tensorflow-workshop",
        "category": "Machine Learning",
        "language": "English",
        "status": "upcoming",
        "attendees": [],
        "current_attendees": 0,
        "is_published": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    },
    {
        "title": "Natural Language Processing Masterclass",
        "description": "Advanced NLP techniques covering transformers, BERT, GPT, and modern language models. Build chatbots and text analysis systems. Requires Python knowledge.",
        "event_type": "masterclass",
        "event_format": "online",
        "instructor": "Prof. James Liu",
        "start_datetime": days_from_now(25),
        "end_datetime": days_from_now(25) + timedelta(hours=6),
        "duration_minutes": 360,
        "price": 129.99,
        "currency": "EUR",
        "max_attendees": 30,
        "meeting_link": "https://meet.sciom.hr/nlp-masterclass",
        "category": "Machine Learning",
        "language": "English",
        "status": "upcoming",
        "attendees": [],
        "current_attendees": 0,
        "is_published": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    },
    
    # Cloud Computing Events
    {
        "title": "AWS Essentials for Developers",
        "description": "Learn to deploy and manage applications on Amazon Web Services. We'll cover EC2, S3, Lambda, and RDS with practical examples and live demos.",
        "event_type": "workshop",
        "event_format": "online",
        "instructor": "Emma Williams",
        "start_datetime": days_from_now(10),
        "end_datetime": days_from_now(10) + timedelta(hours=3),
        "duration_minutes": 180,
        "price": 39.99,
        "currency": "EUR",
        "max_attendees": 60,
        "meeting_link": "https://meet.sciom.hr/aws-workshop",
        "category": "Cloud Computing",
        "language": "English",
        "status": "upcoming",
        "attendees": [],
        "current_attendees": 0,
        "is_published": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    },
    {
        "title": "Serverless Architecture Conference 2026",
        "description": "Full-day conference featuring industry experts discussing serverless technologies, microservices, and cloud-native architecture patterns. Networking opportunities included.",
        "event_type": "conference",
        "event_format": "live",
        "instructor": "Multiple Speakers",
        "start_datetime": days_from_now(30),
        "end_datetime": days_from_now(30) + timedelta(hours=8),
        "duration_minutes": 480,
        "price": 199.99,
        "currency": "EUR",
        "max_attendees": 100,
        "location": "SCIOM Conference Center, Zagreb, Croatia",
        "category": "Cloud Computing",
        "language": "English",
        "status": "upcoming",
        "attendees": [],
        "current_attendees": 0,
        "is_published": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    },
    
    # Project Management Events
    {
        "title": "Agile Scrum Fundamentals",
        "description": "Introduction to Scrum framework for project management. Learn about sprints, daily standups, retrospectives, and how to lead agile teams effectively.",
        "event_type": "webinar",
        "event_format": "online",
        "instructor": "David Thompson",
        "start_datetime": days_from_now(4),
        "end_datetime": days_from_now(4) + timedelta(hours=2),
        "duration_minutes": 120,
        "price": 0.00,  # Free webinar
        "currency": "EUR",
        "max_attendees": 200,
        "meeting_link": "https://meet.sciom.hr/scrum-webinar",
        "category": "Project Management",
        "language": "English",
        "status": "upcoming",
        "attendees": [],
        "current_attendees": 0,
        "is_published": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    },
    {
        "title": "Product Management & Roadmap Planning",
        "description": "Learn how to define product vision, create roadmaps, prioritize features, and work with stakeholders. Real case studies from successful products.",
        "event_type": "seminar",
        "event_format": "hybrid",
        "instructor": "David Thompson",
        "start_datetime": days_from_now(18),
        "end_datetime": days_from_now(18) + timedelta(hours=3),
        "duration_minutes": 180,
        "price": 59.99,
        "currency": "EUR",
        "max_attendees": 50,
        "location": "SCIOM Office, Zagreb, Croatia",
        "meeting_link": "https://meet.sciom.hr/product-seminar",
        "category": "Project Management",
        "language": "English",
        "status": "upcoming",
        "attendees": [],
        "current_attendees": 0,
        "is_published": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    },
]


async def seed_events():
    """Seed the database with sample events"""
    print("Connecting to MongoDB...")
    client = AsyncIOMotorClient(MONGODB_URL)
    db = client[DATABASE_NAME]
    
    try:
        print("\nSeeding events...")
        events_collection = db.events
        
        events_added = 0
        for event in SAMPLE_EVENTS:
            # Check if event already exists by title
            existing_event = await events_collection.find_one({"title": event["title"]})
            if not existing_event:
                await events_collection.insert_one(event)
                events_added += 1
                event_type = event['event_type'].upper()
                event_format = event['event_format'].upper()
                price_str = f"€{event['price']:.2f}" if event['price'] > 0 else "FREE"
                print(f"✓ Added: {event['title']} ({event_type} | {event_format} | {price_str})")
        
        if events_added == 0:
            print("✓ All events already exist in database")
        else:
            print(f"\n✓ Successfully added {events_added} events")
        
        # Show statistics
        total_events = await events_collection.count_documents({})
        upcoming_events = await events_collection.count_documents({"status": "upcoming"})
        
        # Count by category
        categories = {}
        async for event in events_collection.find({}):
            category = event.get('category', 'Unknown')
            categories[category] = categories.get(category, 0) + 1
        
        # Count by type
        types = {}
        async for event in events_collection.find({}):
            event_type = event.get('event_type', 'Unknown')
            types[event_type] = types.get(event_type, 0) + 1
        
        # Count by format
        formats = {}
        async for event in events_collection.find({}):
            event_format = event.get('event_format', 'Unknown')
            formats[event_format] = formats.get(event_format, 0) + 1
        
        print(f"\n=== Events Statistics ===")
        print(f"Total events: {total_events}")
        print(f"Upcoming events: {upcoming_events}")
        
        print(f"\nBy Category:")
        for category, count in sorted(categories.items()):
            print(f"  {category}: {count}")
        
        print(f"\nBy Type:")
        for event_type, count in sorted(types.items()):
            print(f"  {event_type.capitalize()}: {count}")
        
        print(f"\nBy Format:")
        for event_format, count in sorted(formats.items()):
            print(f"  {event_format.capitalize()}: {count}")
        
        print(f"\n💡 Tip: Visit http://localhost:5174 to see upcoming events on the home page!")
        
    except Exception as e:
        print(f"Error seeding events: {e}")
        import traceback
        traceback.print_exc()
    finally:
        client.close()
        print("\n✓ Database connection closed")


if __name__ == "__main__":
    print("=" * 60)
    print("SCIOM Learning Center - Events Seeder")
    print("=" * 60)
    asyncio.run(seed_events())
