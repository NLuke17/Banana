# Quick Setup Guide

## Step 1: Backend Setup

```bash
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

**Important:** Add a banana reference image:
- Download or create a PNG image of a banana
- Save it as `banana_reference.png` in the `backend/` directory

Start the backend:
```bash
uvicorn main:app --reload --port 8000
```

## Step 2: Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

## Step 3: Test the Application

1. Open `http://localhost:3000` in your browser
2. Upload an image
3. Click "Transform to Banana 🍌"
4. Wait for the transformation to complete

## Troubleshooting

- **Backend won't start**: Make sure `banana_reference.png` exists in the `backend/` directory
- **Frontend can't connect**: Ensure backend is running on port 8000
- **Port conflicts**: Change ports in the respective configuration files

