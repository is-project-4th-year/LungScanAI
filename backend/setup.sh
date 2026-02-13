#!/bin/bash

# Setup script for LungScan AI Backend

echo "Setting up LungScan AI Backend..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file from env.example..."
    cp env.example .env
    echo "Please edit .env file with your configuration"
fi

# Create uploads directory
echo "Creating uploads directory..."
mkdir -p uploads
touch uploads/.gitkeep

# Create database (requires PostgreSQL)
echo "Note: Make sure PostgreSQL is running and create the database:"
echo "  createdb lungscan_db"
echo "  Or: psql -U postgres -c 'CREATE DATABASE lungscan_db;'"

# Run migrations
echo "Running database migrations..."
alembic upgrade head

echo "Setup complete!"
echo "To start the server, run:"
echo "  source venv/bin/activate"
echo "  python run.py"
echo "Or:"
echo "  uvicorn main:app --reload"

