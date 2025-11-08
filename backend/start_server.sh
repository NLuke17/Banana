#!/bin/bash

echo "Starting Banana Pixel Matcher Backend..."
echo ""

# Activate virtual environment
source venv/bin/activate

# Check if uvicorn is installed
python -c "import uvicorn" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
fi

# Start the server
echo ""
echo "Starting FastAPI server on http://localhost:8000"
echo "Press CTRL+C to stop the server"
echo ""
uvicorn main:app --reload --port 8000

