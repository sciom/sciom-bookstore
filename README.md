# SCIOM Bookstore

A modern, full-stack e-commerce bookstore application inspired by the sciom.hr website design, built for sciombooks.ai.

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **MongoDB** - NoSQL database
- **Motor** - Async MongoDB driver
- **JWT** - Authentication
- **Stripe & PayPal** - Payment processing
- **Pillow** - Image processing

### Frontend
- **Vue 3** - Progressive JavaScript framework
- **Vite** - Fast build tool
- **Pinia** - State management
- **Vue Router** - Client-side routing
- **Axios** - HTTP client
- **SCSS** - Styling

### Infrastructure
- **Systemd** - Service management (production)
- **Nginx** - Reverse proxy (production)

## Features

- ✅ User authentication (JWT + OAuth planned)
- ✅ Book catalog with search and filtering
- ✅ Shopping cart functionality
- ✅ Order management
- ✅ Payment processing (Stripe & PayPal)
- ✅ Admin panel for book/order management
- ✅ Reviews and ratings system
- ✅ Blog/content management
- ✅ Responsive design inspired by sciom.hr
- ✅ Local image storage
- ✅ On-premise deployment ready

## Project Structure

```
sciom-bookstore/
├── backend/              # FastAPI backend
│   ├── app/
│   │   ├── models/      # Database models
│   │   ├── routes/      # API endpoints
│   │   ├── services/    # Business logic
│   │   ├── middleware/  # Auth & error handling
│   │   ├── utils/       # Helper functions
│   │   └── main.py      # Application entry point
│   ├── requirements.txt
├── frontend/            # Vue 3 frontend
│   ├── src/
│   │   ├── components/  # Reusable components
│   │   ├── views/       # Page components
│   │   ├── stores/      # Pinia stores
│   │   ├── router/      # Vue Router config
│   │   ├── api/         # API client
│   │   └── assets/      # Styles and images
│   └── package.json
├── uploads/             # Local file storage
│   ├── books/          # Book cover images
│   └── blog/           # Blog images
```

## Getting Started

### Prerequisites

- Node.js 18+
- Python 3.11+
- MongoDB 6+

### Local Development Setup

#### Backend

1. **Navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Start MongoDB**
   ```bash
   # Ensure mongod is running on localhost:27017
   ```

6. **Run the backend**
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

#### Frontend

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start development server**
   ```bash
   npm run dev
   ```

4. **Access the application**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000/api

## Configuration

### Backend Environment Variables

Edit `backend/.env`:

```env
# Database
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=sciom_bookstore

# JWT
SECRET_KEY=your-secret-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# OAuth (Optional)
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
FACEBOOK_CLIENT_ID=your-facebook-client-id
FACEBOOK_CLIENT_SECRET=your-facebook-client-secret

# Payment
STRIPE_SECRET_KEY=your-stripe-secret-key
STRIPE_PUBLISHABLE_KEY=your-stripe-publishable-key
PAYPAL_CLIENT_ID=your-paypal-client-id
PAYPAL_CLIENT_SECRET=your-paypal-client-secret
PAYPAL_MODE=sandbox  # or 'live' for production

# Email (Optional)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM=noreply@sciombooks.ai

# Application
CORS_ORIGINS=["http://localhost:5173","http://localhost:3000"]
UPLOAD_DIR=../uploads
```

## API Documentation

Once the backend is running, visit:
- Swagger UI: http://localhost:8000/docs (endpoints are under `/api`)
- ReDoc: http://localhost:8000/redoc

## Design

The application design is inspired by [sciom.hr](https://sciom.hr), featuring:
- Clean, professional color scheme
- Responsive navigation
- Card-based layouts
- Smooth transitions and hover effects
- Mobile-friendly design

## Deployment

### On-Premise Deployment

1. **Prepare your server**
   - Install MongoDB, Python, and Node.js
   - Configure firewall rules
   - Set up SSL certificates (recommended)

2. **Clone and configure**
   ```bash
   git clone <repository-url>
   cd sciom-bookstore
   cp backend/.env.example backend/.env
   # Edit backend/.env with production settings
   ```

3. **Set up reverse proxy** (optional but recommended)
   - Configure Nginx or Apache as a reverse proxy
   - Set up SSL/TLS certificates with Let's Encrypt

4. **Set up backups**
   - Configure MongoDB backups
   - Back up the uploads directory regularly

## Development Roadmap

- [x] Core backend structure with FastAPI
- [x] Database models and schemas
- [x] Authentication system (JWT)
- [x] Book catalog API
- [x] Frontend setup with Vue 3
- [x] Responsive design system
- [x] Shopping cart functionality
- [ ] Complete OAuth integration (Google, Facebook)
- [ ] Full checkout flow
- [ ] Payment processing (Stripe & PayPal)
- [ ] User profile management
- [ ] Admin dashboard
- [ ] Reviews and ratings
- [ ] Blog functionality
- [ ] Email notifications
- [ ] Search optimization
- [ ] Performance optimization
- [ ] Testing suite

## Contributing

This is a private project for sciombooks.ai. For any questions or suggestions, please contact the development team.

## License

Proprietary - All rights reserved by SCIOM d.o.o.

## Contact

SCIOM d.o.o.  
Fruškogorska 5  
HR-31000 Osijek, Croatia  
Email: info@sciombooks.ai

---

**Note**: This application is under active development. Some features may be incomplete or subject to change.
