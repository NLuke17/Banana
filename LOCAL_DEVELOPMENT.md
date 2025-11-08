# Local Development Guide

## Important: Docker vs Local Development

**Docker is NOT needed for local development!** 

The `Dockerfile` in the backend directory is **only for deployment** to Google Cloud Run. For local development, you run the FastAPI server directly with Python.

## Running the Backend Locally

### Step 1: Navigate to Backend Directory
```bash
cd backend
```

### Step 2: Activate Virtual Environment
**Windows:**
```bash
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

### Step 3: Install Dependencies (if not already done)
```bash
pip install -r requirements.txt
```

### Step 4: Start the FastAPI Server
```bash
uvicorn main:app --reload --port 8000
```

You should see output like:
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### Step 5: Test the Backend
Open your browser and visit:
- **API Root:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health

## Running the Frontend

In a **separate terminal window**:

```bash
cd frontend
npm run dev
```

The frontend will be available at: http://localhost:3000

## Troubleshooting

### Backend won't start on port 8000
- **Port already in use:** Another application is using port 8000
  - Solution: Change the port in the command: `uvicorn main:app --reload --port 8001`
  - Then update the frontend API URL in `frontend/app/page.tsx` to use port 8001

### "Module not found" errors
- Make sure the virtual environment is activated
- Run: `pip install -r requirements.txt`

### "Banana reference image not found"
- Make sure `banana_reference.png` exists in the `backend/` directory
- The file should be a PNG image

### Backend starts but frontend can't connect
- Check that the backend is actually running (visit http://localhost:8000)
- Check CORS settings in `backend/main.py` - it should allow `http://localhost:3000`
- Make sure both servers are running simultaneously

## When to Use Docker

Docker is **only used for deployment**:
- When deploying to Google Cloud Run
- When you want to containerize the application for production

For local development, **always use the direct Python/uvicorn method** as it's faster and easier to debug.

