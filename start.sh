#!/bin/bash

echo "=========================================="
echo "  Option Scanner System - Quick Start"
echo "=========================================="
echo ""

# 检查 Docker
if command -v docker-compose &> /dev/null; then
    echo "✓ Docker Compose found"
    echo ""
    echo "Starting services with Docker Compose..."
    docker-compose up -d
    echo ""
    echo "Services started!"
    echo "- Frontend: http://localhost:3000"
    echo "- Backend API: http://localhost:8000"
    echo "- API Docs: http://localhost:8000/docs"
    echo ""
    echo "View logs: docker-compose logs -f"
    echo "Stop services: docker-compose down"
else
    echo "Docker Compose not found. Starting manually..."
    echo ""
    
    # 启动后端
    echo "Starting backend..."
    cd backend
    if [ ! -d "venv" ]; then
        echo "Creating virtual environment..."
        python3 -m venv venv
    fi
    source venv/bin/activate
    pip install -q -r requirements.txt
    
    if [ ! -f ".env" ]; then
        echo "Creating .env file..."
        cp .env.example .env
        echo "⚠️  Please edit backend/.env and add your Longbridge API credentials"
    fi
    
    uvicorn app.main:app --host 0.0.0.0 --port 8000 &
    BACKEND_PID=$!
    cd ..
    
    # 启动前端
    echo "Starting frontend..."
    cd frontend
    if [ ! -d "node_modules" ]; then
        echo "Installing dependencies..."
        npm install
    fi
    npm run dev &
    FRONTEND_PID=$!
    cd ..
    
    echo ""
    echo "Services started!"
    echo "- Frontend: http://localhost:3000"
    echo "- Backend API: http://localhost:8000"
    echo ""
    echo "Press Ctrl+C to stop all services"
    
    # 等待中断信号
    trap "kill $BACKEND_PID $FRONTEND_PID; exit" INT
    wait
fi
