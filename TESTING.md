# SCIOM Bookstore - Testing Guide

## Step-by-Step Testing Instructions

Follow these steps to test your SCIOM Bookstore application.

### Local Development Setup

#### 1. Start MongoDB

```bash
# Ensure mongod is running on localhost:27017
# Example (systemd):
sudo systemctl start mongod
```

#### 2. Start the Backend

```bash
cd backend

# Activate virtual environment
source venv/bin/activate  # Linux/Mac
# OR
venv\Scripts\activate  # Windows

# Copy environment file
cp .env.example .env

# Edit .env and set SECRET_KEY
# SECRET_KEY=your-secret-key-here

# Start the server
uvicorn app.main:app --reload --port 8000
```

#### 3. Seed the Database

```bash
# In another terminal, with venv activated
cd backend
python seed_data.py
```

#### 4. Start the Frontend

```bash
# In another terminal
cd frontend

# Install dependencies (first time only)
npm install

# Start development server
npm run dev
```

#### 5. Access the Application

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000/api
- **API Documentation**: http://localhost:8000/docs

---

## Testing Checklist

### 1. Backend API Tests

Visit http://localhost:8000/docs to test the API (endpoints are under `/api`):

- [ ] **GET /** - Check API is running
- [ ] **GET /health** - Health check endpoint
- [ ] **POST /auth/register** - Create new user
- [ ] **POST /auth/login** - Login with credentials
- [ ] **GET /users/me** - Get current user (requires auth)
- [ ] **GET /books/** - List all books
- [ ] **GET /books/categories** - Get book categories
- [ ] **GET /books/{id}** - Get specific book

### 2. Frontend Tests

#### Registration & Login
1. Go to http://localhost (or :5173 for local dev)
2. Click "Login" in navbar
3. Click "Register here"
4. Fill in the form:
   - First Name: Test
   - Last Name: User
   - Email: test@example.com
   - Password: test123
   - Confirm Password: test123
5. Submit and verify you're redirected to home page
6. Verify you're logged in (navbar shows your name)

#### Browse Books
1. Click "Books" in navbar
2. Verify you see the book catalog
3. Try the search box (search for "Python")
4. Try filtering by category
5. Try sorting (by price, title, rating)
6. Click on a book card

#### Shopping Cart
1. Click "Add to Cart" on any book
2. Click the cart icon (🛒) in navbar
3. Verify cart count shows correct number
4. Refresh page and verify cart persists

#### Admin Features (Login as admin)
1. Logout if logged in
2. Login with admin@sciombooks.ai / admin123
3. Verify "Admin" option appears in user dropdown
4. Click "Admin" to access dashboard

### 3. API Manual Tests with curl

#### Register a User
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "newuser@example.com",
    "password": "password123",
    "first_name": "New",
    "last_name": "User"
  }'
```

#### Login
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@sciombooks.ai",
    "password": "admin123"
  }'
```

Save the `access_token` from the response.

#### Get Current User
```bash
curl -X GET http://localhost:8000/api/users/me \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

#### List Books
```bash
curl -X GET "http://localhost:8000/api/books/?limit=10&sort_by=title"
```

#### Search Books
```bash
curl -X GET "http://localhost:8000/api/books/?search=Python&category=Programming"
```

#### Create a Book (Admin Only)
```bash
curl -X POST http://localhost:8000/api/books/ \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "isbn": "978-1-234-56789-0",
    "title": "My New Book",
    "author": "John Doe",
    "description": "A great book",
    "price": 29.99,
    "stock": 50,
    "category": "Fiction",
    "language": "English"
  }'
```

---

## Common Issues & Solutions

### Port Already in Use
```bash
# Check what's using the port
lsof -i :8000  # Backend
lsof -i :5173  # Frontend

# Kill the process or use different port
```

### MongoDB Connection Failed
```bash
# Check if MongoDB is running
pgrep -fl mongod

# Restart MongoDB
sudo systemctl restart mongod
```

### Cannot Import Modules (Backend)
```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### CORS Errors
Check `backend/.env`:
```env
CORS_ORIGINS=["http://localhost:5173","http://localhost:80","http://localhost"]
```

### Frontend Build Errors
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

---

## Test Accounts

After running `seed_data.py`, use these accounts:

| Email | Password | Role |
|-------|----------|------|
| admin@sciombooks.ai | admin123 | Admin |
| customer@example.com | customer123 | Customer |

---

## Next Steps After Testing

Once basic testing works:

1. Authentication flow working
2. Books displaying correctly
3. Cart functionality working
4. Implement Cart view page
5. Implement Checkout flow
6. Add payment integration (Stripe/PayPal)
7. Implement admin panel
8. Add reviews system
9. Add blog functionality

---

## Performance Testing

### Load Testing with Apache Bench
```bash
# Install Apache Bench
sudo apt-get install apache2-utils

# Test API endpoint
ab -n 1000 -c 10 http://localhost:8000/api/books/

# Results show requests per second, response times
```

### Frontend Performance
1. Open Chrome DevTools
2. Go to Lighthouse tab
3. Run audit
4. Check Performance, Accessibility, Best Practices scores

---

## Production Readiness Checklist

Before deploying to production:

- [ ] Change SECRET_KEY to strong random value
- [ ] Use production MongoDB with authentication
- [ ] Configure real SMTP for emails
- [ ] Use production Stripe/PayPal keys
- [ ] Set up SSL/TLS certificates
- [ ] Configure proper CORS origins
- [ ] Set up monitoring and logging
- [ ] Configure automated backups
- [ ] Review security settings
- [ ] Load test the application
- [ ] Set up CI/CD pipeline

---

Happy Testing!
