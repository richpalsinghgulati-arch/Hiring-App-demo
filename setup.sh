#!/bin/bash
# Quick start script for Hiring Drive Management App

echo "🎯 Hiring Drive Management App - Setup"
echo "======================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✅ Python found: $(python3 --version)"

# Install dependencies
echo ""
echo "📦 Installing dependencies..."
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

# Create database directory if needed
echo ""
echo "🗄️  Initializing database..."
python3 -c "from database.models import init_db; init_db()" 2>/dev/null
echo "✅ Database initialized"

echo ""
echo "======================================="
echo "🚀 Ready to run!"
echo ""
echo "Terminal 1 - Start Backend (FastAPI):"
echo "  python3 backend/main.py"
echo ""
echo "Terminal 2 - Start Frontend (Streamlit):"
echo "  streamlit run frontend/app.py"
echo ""
echo "Then open:"
echo "  - API Docs: http://localhost:8000/docs"
echo "  - Web App: http://localhost:8501"
echo "======================================="
