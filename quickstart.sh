#!/bin/bash

# RFI Tracking API - Quick Start Script

echo "==================================="
echo "RFI Tracking API - Quick Start"
echo "==================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "Creating .env file from .env.example..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your configuration before continuing!"
    echo "   Especially:"
    echo "   - SECRET_KEY (generate with: python -c \"import secrets; print(secrets.token_urlsafe(32))\")"
    echo "   - DATABASE_URL"
    echo "   - SMTP settings for email"
    echo ""
    read -p "Press enter after editing .env to continue..."
fi

# Check if running with Docker
read -p "Do you want to use Docker? (y/n): " use_docker

if [ "$use_docker" = "y" ] || [ "$use_docker" = "Y" ]; then
    echo ""
    echo "Starting with Docker Compose..."
    echo ""
    
    # Build and start containers
    docker-compose up -d
    
    # Wait for database to be ready
    echo "Waiting for database to be ready..."
    sleep 5
    
    # Run migrations
    echo "Running database migrations..."
    docker-compose exec api alembic upgrade head
    
    echo ""
    echo "✅ Setup complete!"
    echo ""
    echo "API is running at: http://localhost:8000"
    echo "API Documentation: http://localhost:8000/api/v1/docs"
    echo ""
    echo "To stop: docker-compose down"
    echo "To view logs: docker-compose logs -f api"
    
else
    echo ""
    echo "Setting up local development environment..."
    echo ""
    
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
    pip install -r requirements.txt
    
    # Check if database exists
    echo ""
    echo "⚠️  Make sure PostgreSQL is running and the database exists!"
    echo "   Create with: createdb rfi_tracking_db"
    echo ""
    read -p "Press enter when database is ready..."
    
    # Run migrations
    echo "Running database migrations..."
    alembic upgrade head
    
    echo ""
    echo "✅ Setup complete!"
    echo ""
    echo "To start the server, run:"
    echo "  source venv/bin/activate"
    echo "  uvicorn app.main:app --reload"
    echo ""
    echo "API will be available at: http://localhost:8000"
    echo "API Documentation: http://localhost:8000/api/v1/docs"
fi

echo ""
echo "==================================="
echo "Next Steps:"
echo "==================================="
echo "1. Register a user via API or docs UI"
echo "2. Login to get access token"
echo "3. Create a project"
echo "4. Create your first RFI"
echo ""
echo "Happy coding! 🚀"
