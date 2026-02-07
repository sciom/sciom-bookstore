#!/bin/bash

# SCIOM Bookstore Local Quick Start Script
# This script sets up local config and prints the run steps.

set -e

echo "================================"
echo "SCIOM Bookstore - Local Quick Start"
echo "================================"
echo ""

command_exists() {
    command -v "$1" >/dev/null 2>&1
}

echo "Checking prerequisites..."

if ! command_exists python; then
    echo "Python is not installed. Please install Python 3.11+."
    exit 1
fi

if ! command_exists node; then
    echo "Node.js is not installed. Please install Node.js 18+."
    exit 1
fi

if ! command_exists npm; then
    echo "npm is not installed. Please install npm."
    exit 1
fi

echo "OK: python"
echo "OK: node"
echo "OK: npm"
echo ""

if [ ! -f "backend/.env" ]; then
    echo "Creating backend/.env from example..."
    cp backend/.env.example backend/.env
    echo "Setting a temporary SECRET_KEY..."
    sed -i 's/your-secret-key-here-change-in-production/temp-secret-key-'$(date +%s)'/' backend/.env
fi

echo ""
echo "Next steps (run in separate terminals):"
echo ""
echo "1) Start MongoDB"
echo "   - Ensure mongod is running on localhost:27017"
echo ""
echo "2) Backend"
echo "   cd backend"
echo "   python -m venv venv"
echo "   source venv/bin/activate"
echo "   pip install -r requirements.txt"
echo "   uvicorn app.main:app --reload --port 8000"
echo ""
echo "3) Seed data (once backend is up)"
echo "   cd backend"
echo "   source venv/bin/activate"
echo "   python seed_data.py"
echo ""
echo "4) Frontend"
echo "   cd frontend"
echo "   npm install"
echo "   npm run dev"
echo ""
echo "Frontend:    http://localhost:5173"
echo "Backend API: http://localhost:8000/api"
echo "API Docs:    http://localhost:8000/docs"
echo ""
