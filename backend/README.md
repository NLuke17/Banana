# Backend API - Banana Pixel Matcher

FastAPI backend for the Banana Pixel Matcher application.

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Add `banana_reference.png` to this directory

3. Run the server:
   ```bash
   uvicorn main:app --reload --port 8000
   ```

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Endpoints

- `GET /` - Welcome message
- `GET /health` - Health check
- `POST /transform-image` - Transform uploaded image

