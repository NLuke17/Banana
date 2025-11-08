@echo off
echo Starting Banana Pixel Matcher Backend...
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if uvicorn is installed
python -c "import uvicorn" 2>nul
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
)

REM Start the server
echo.
echo Starting FastAPI server on http://localhost:8000
echo Press CTRL+C to stop the server
echo.
uvicorn main:app --reload --port 8000

