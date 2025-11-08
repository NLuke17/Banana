# 🍌 Banana Pixel Matcher

A web application that transforms uploaded images by matching each pixel to the closest corresponding pixel in a banana reference image. Built with Next.js (frontend) and FastAPI (backend), ready for deployment on Google Firebase.

## Features

- 🖼️ Upload and transform images
- 🎨 Pixel-by-pixel color matching algorithm
- 🚀 Optimized image processing
- 📱 Responsive, modern UI
- ☁️ Firebase deployment ready

## Project Structure

```
Banana/
├── frontend/          # Next.js frontend application
├── backend/           # FastAPI backend application
├── firebase.json      # Firebase configuration
├── .firebaserc        # Firebase project settings
└── README.md          # This file
```

## Prerequisites

- Node.js 18+ and npm
- Python 3.11+
- Google Firebase account (for deployment)
- A banana reference image (`banana_reference.png`)

## Setup Instructions

### 1. Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   ```

3. Activate the virtual environment:
   - **Windows:**
     ```bash
     venv\Scripts\activate
     ```
   - **macOS/Linux:**
     ```bash
     source venv/bin/activate
     ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

5. Add a banana reference image:
   - Place a PNG image named `banana_reference.png` in the `backend/` directory
   - This image will be used as the reference for pixel matching

6. Start the FastAPI server:
   
   **Option 1: Use the startup script (Windows)**
   ```bash
   start_server.bat
   ```
   
   **Option 2: Use the startup script (macOS/Linux)**
   ```bash
   chmod +x start_server.sh
   ./start_server.sh
   ```
   
   **Option 3: Manual start**
   ```bash
   uvicorn main:app --reload --port 8000
   ```

   The API will be available at `http://localhost:8000`
   
   **Note:** Docker is NOT needed for local development. The Dockerfile is only for deployment to Google Cloud Run.

### 2. Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm run dev
   ```

   The frontend will be available at `http://localhost:3000`

## Usage

1. Start both the backend and frontend servers (see Setup Instructions above)
2. Open your browser and navigate to `http://localhost:3000`
3. Click "Click to select an image" and choose an image file
4. Click "Transform to Banana 🍌" to process the image
5. Wait for the transformation to complete
6. Download the transformed image if desired

## API Endpoints

### `GET /`
Returns a welcome message.

### `GET /health`
Health check endpoint.

### `POST /transform-image`
Transforms an uploaded image by matching pixels to the banana reference image.

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Body: Form data with `file` field containing the image

**Response:**
- Content-Type: image/png
- Body: Transformed image as PNG

## Deployment to Firebase

### Prerequisites for Deployment

1. Install Firebase CLI:
   ```bash
   npm install -g firebase-tools
   ```

2. Login to Firebase:
   ```bash
   firebase login
   ```

3. Initialize Firebase project (if not already done):
   ```bash
   firebase init
   ```

### Deploy Frontend (Firebase Hosting)

1. Build the Next.js application:
   ```bash
   cd frontend
   npm run build
   ```

2. Update `firebase.json` if needed to point to the correct build directory

3. Deploy:
   ```bash
   firebase deploy --only hosting
   ```

### Deploy Backend (Google Cloud Run)

The FastAPI backend should be deployed to Google Cloud Run for best compatibility:

1. Install Google Cloud SDK and Docker

2. Build and push the Docker image:
   ```bash
   cd backend
   gcloud builds submit --tag gcr.io/YOUR-PROJECT-ID/banana-api
   ```

3. Deploy to Cloud Run:
   ```bash
   gcloud run deploy banana-api \
     --image gcr.io/YOUR-PROJECT-ID/banana-api \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated
   ```

4. Update the frontend API URL in `frontend/app/page.tsx` to point to your Cloud Run URL

### Alternative: Firebase Functions (Python)

You can also deploy the backend as a Firebase Function, though Cloud Run is recommended for FastAPI applications.

## Configuration

### Backend Configuration

- **Port**: Default is 8000 (can be changed in `main.py`)
- **CORS**: Configured to allow requests from `http://localhost:3000`
- **Banana Image**: Must be named `banana_reference.png` and placed in the `backend/` directory

### Frontend Configuration

- **API URL**: Currently set to `http://localhost:8000` in `app/page.tsx`
- Update this to your deployed backend URL for production

## Performance Notes

The image transformation algorithm:
- Uses quantized color mapping for faster lookups
- Processes pixels in batches to optimize memory usage
- May take several seconds for large images

For production, consider:
- Adding image size limits
- Implementing caching
- Using a more optimized algorithm (e.g., k-d tree)
- Adding progress indicators for large images

## Troubleshooting

### Backend Issues

- **"Banana reference image not found"**: Make sure `banana_reference.png` exists in the `backend/` directory
- **Import errors**: Ensure all dependencies are installed: `pip install -r requirements.txt`
- **Port already in use**: Change the port in `main.py` or stop the process using port 8000

### Frontend Issues

- **Cannot connect to API**: Ensure the backend is running on `http://localhost:8000`
- **CORS errors**: Check that the backend CORS configuration includes your frontend URL
- **Image not displaying**: Check browser console for errors and verify Next.js image configuration

## Development

### Running in Development Mode

- Backend: `uvicorn main:app --reload --port 8000`
- Frontend: `npm run dev`

### Building for Production

- Frontend: `npm run build` (in the `frontend/` directory)
- Backend: Use the provided Dockerfile for containerized deployment

## License

This project is open source and available for personal and educational use.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

