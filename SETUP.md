# SCIOM Bookstore - Setup and Development Guide

## Quick Start Guide

### 1. Initial Setup

```bash
# Clone or navigate to the project
cd sciom-bookstore

# Copy environment example
cp backend/.env.example backend/.env
```

### 2. Configure Environment

Edit `backend/.env` and set at minimum:
```env
SECRET_KEY=your-very-secret-key-change-this
MONGODB_URL=mongodb://localhost:27017
STRIPE_SECRET_KEY=sk_test_...  # Get from Stripe dashboard
PAYPAL_CLIENT_ID=...  # Get from PayPal developer dashboard
PAYPAL_CLIENT_SECRET=...  # Get from PayPal developer dashboard
```

### 3. Local Development

#### Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start MongoDB (separate terminal)
# Ensure mongod is running on localhost:27017

# Run backend
uvicorn app.main:app --reload --port 8000
```

#### Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## Development Workflow

### Adding a New Book (via API)

1. **Create an admin user** (you'll need to manually set role to "admin" in MongoDB)

2. **Login to get token**
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@example.com", "password": "yourpassword"}'
```

3. **Add a book**
```bash
curl -X POST http://localhost:8000/api/books/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "isbn": "978-3-16-148410-0",
    "title": "Sample Book",
    "author": "John Doe",
    "description": "A great book about...",
    "price": 29.99,
    "stock": 100,
    "category": "Fiction",
    "language": "English"
  }'
```

4. **Upload book cover**
```bash
curl -X POST http://localhost:8000/api/books/{book_id}/cover \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@/path/to/cover.jpg"
```

### Database Management

#### Access MongoDB Shell
```bash
mongosh
use sciom_bookstore

# View collections
show collections

# Query books
db.books.find()

# Create an admin user
db.users.updateOne(
  { email: "your@email.com" },
  { $set: { role: "admin" } }
)
```

#### Backup Database
```bash
mongodump --out=/backup --db=sciom_bookstore

mongorestore /backup/sciom_bookstore
```

## Payment Integration Setup

### Stripe Setup

1. Create account at https://stripe.com
2. Get API keys from Dashboard > Developers > API keys
3. Add to `.env`:
```env
STRIPE_SECRET_KEY=sk_test_...
STRIPE_PUBLISHABLE_KEY=pk_test_...
```
4. For testing, use test card: 4242 4242 4242 4242

### PayPal Setup

1. Create account at https://developer.paypal.com
2. Create an app in Dashboard > My Apps & Credentials
3. Add to `.env`:
```env
PAYPAL_CLIENT_ID=...
PAYPAL_CLIENT_SECRET=...
PAYPAL_MODE=sandbox  # Change to 'live' for production
```

## Common Tasks

### Reset Database
```bash
mongosh "mongodb://localhost:27017/sciom_bookstore" --eval "db.dropDatabase()"
```

### Run Backend Tests
```bash
cd backend
pytest  # Tests to be implemented
```

## Production Deployment Checklist

- [ ] Change `SECRET_KEY` to a strong random value
- [ ] Set `PAYPAL_MODE=live` and use live credentials
- [ ] Use production Stripe keys
- [ ] Configure proper CORS_ORIGINS
- [ ] Set up SSL/TLS certificates
- [ ] Configure MongoDB authentication
- [ ] Set up automated backups
- [ ] Configure email SMTP for real sending
- [ ] Set up monitoring and logging
- [ ] Configure firewall rules
- [ ] Set up reverse proxy (Nginx/Apache)
- [ ] Enable rate limiting
- [ ] Review and test all security settings

## Troubleshooting

### MongoDB Connection Failed
```bash
# Check if MongoDB is running
pgrep -fl mongod

# Restart MongoDB
sudo systemctl restart mongod
```

### Backend Not Starting
```bash
# Check logs
# Check terminal output

# Common issues:
# - Missing .env file
# - Wrong MongoDB URL
# - Port 8000 already in use
```

### Frontend Build Errors
```bash
# Clear cache and reinstall
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Upload Directory Permission Issues
```bash
# Fix permissions
sudo chown -R $USER:$USER uploads/
chmod -R 755 uploads/
```

## API Endpoints Overview

### Authentication
- POST `/auth/register` - Register new user
- POST `/auth/login` - Login and get tokens
- POST `/auth/refresh` - Refresh access token

### Books
- GET `/books/` - List books (with filters)
- GET `/books/{id}` - Get book details
- POST `/books/` - Create book (admin)
- PUT `/books/{id}` - Update book (admin)
- DELETE `/books/{id}` - Delete book (admin)
- POST `/books/{id}/cover` - Upload cover (admin)

### Orders
- GET `/orders/` - List user orders
- POST `/orders/` - Create order
- GET `/orders/{id}` - Get order details

### Payments
- POST `/payments/stripe/intent` - Create Stripe payment
- POST `/payments/paypal/create` - Create PayPal payment
- POST `/payments/paypal/execute` - Execute PayPal payment

## Support

For issues or questions:
- Check the main README.md
- Review API documentation at http://localhost:8000/docs (endpoints are under `/api`)
- Contact: info@sciombooks.ai

---

Happy coding!
