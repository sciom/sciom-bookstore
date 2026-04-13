# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

SCIOM Bookstore is a full-stack e-commerce platform for selling SCIOM-published books and SCIOM services (specialized courses). It uses FastAPI + MongoDB (async with Motor) for the backend and Vue 3 + Pinia for the frontend.

## Common Commands

### Backend (from `backend/` directory)
```bash
# Start development server
uvicorn app.main:app --reload --port 8000

# Seed database with sample data
python seed_data.py

# Setup virtual environment
python -m venv venv && source venv/bin/activate && pip install -r requirements.txt
```

### Frontend (from `frontend/` directory)
```bash
npm run dev      # Development server (port 5173)
npm run build    # Production build
npm run preview  # Preview production build
```

### Database
```bash
# Reset database
mongosh "mongodb://localhost:27017/sciom_bookstore" --eval "db.dropDatabase()"
```

## Architecture

### Backend (`backend/app/`)
- **main.py** - FastAPI app entry point, registers all routers with `/api` prefix
- **models/** - Pydantic models for validation (User, Book, Order, Review, Blog)
- **routes/** - API endpoint handlers (auth.py, books.py, users.py)
- **services/** - Business logic (auth_service, payment_service, storage_service)
- **middleware/auth_middleware.py** - `get_current_user` and `get_current_admin_user` dependencies
- **utils/database.py** - MongoDB connection via Motor (async)
- **utils/security.py** - JWT token creation/verification, password hashing with bcrypt

### Frontend (`frontend/src/`)
- **api/client.js** - Axios instance with auth interceptors (auto-attaches Bearer token)
- **stores/** - Pinia stores: auth (user/tokens), books (catalog), cart (localStorage persistence)
- **router/index.js** - Vue Router with `requiresAuth` and `requiresAdmin` meta guards
- **views/** - Page components organized by feature (Auth/, Admin/, Blog/)
- **components/** - Reusable components (Navbar, BookCard, Footer)

### Key Patterns
- Service Layer Pattern: Routes call services for business logic
- FastAPI Depends() for dependency injection (auth, db)
- Composition API in Vue 3 components
- JWT auth: 30min access tokens, 7-day refresh tokens stored in localStorage
- All API endpoints return Pydantic models for consistent serialization

## API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Test Accounts

After seeding (`python seed_data.py`):
- Admin: admin@bookstore.com / admin123
- User: user@bookstore.com / user123

## Development Status

**Complete:** Authentication, Book catalog (search/filter/pagination), Shopping cart (client-side)
**Scaffolded:** Admin panel, Payment processing (Stripe/PayPal SDKs integrated), OAuth
**Models only:** Reviews, Blog posts
