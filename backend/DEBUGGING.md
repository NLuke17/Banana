# Debugging Guide

## Quick Debugging Steps

### 1. Check Server Logs
When you make a request, watch the terminal where the backend is running. You'll see detailed logs showing:
- When requests are received
- Image processing steps
- Any errors that occur

### 2. Test Endpoints in Browser/Postman

#### Test Banana Image Loading
Visit: **http://localhost:8000/test-banana**

This will tell you:
- ✅ If the banana image loads successfully
- Image dimensions and properties
- ❌ Any errors loading the banana image

**Expected Response:**
```json
{
  "status": "success",
  "shape": [height, width, 3],
  "dtype": "uint8",
  "min": 0,
  "max": 255,
  "mean": 123.45
}
```

#### Test File Upload
Use the Swagger UI at **http://localhost:8000/docs**:
1. Find the `/test-upload` endpoint
2. Click "Try it out"
3. Upload an image file
4. Click "Execute"

This will tell you:
- ✅ If file upload works
- File properties (size, format, dimensions)
- ❌ Any errors reading the uploaded file

**Expected Response:**
```json
{
  "status": "success",
  "filename": "test.jpg",
  "content_type": "image/jpeg",
  "file_size_bytes": 12345,
  "image_size": [800, 600],
  "image_mode": "RGB",
  "image_format": "JPEG"
}
```

### 3. Test Full Transformation
Use the Swagger UI at **http://localhost:8000/docs**:
1. Find the `/transform-image` endpoint
2. Click "Try it out"
3. Upload an image file
4. Click "Execute"
5. Check the response and server logs

### 4. Common Issues & Solutions

#### Issue: "Banana reference image not found"
**Solution:** 
- Make sure `banana_reference.png` exists in the `backend/` directory
- Check the file name is exactly `banana_reference.png` (case-sensitive)

#### Issue: "File must be an image"
**Solution:**
- Make sure you're uploading a valid image file (jpg, png, etc.)
- Check the file isn't corrupted

#### Issue: Transformation is very slow
**Solution:**
- This is normal for large images
- The algorithm processes pixels one by one
- Try with a smaller image first (e.g., 200x200 pixels)
- Watch the logs to see progress

#### Issue: Server crashes or times out
**Solution:**
- Check server logs for the exact error
- Try with a smaller image
- Make sure you have enough memory

#### Issue: CORS errors in browser
**Solution:**
- Make sure the backend CORS settings include your frontend URL
- Check `allow_origins` in `main.py` includes `http://localhost:3000`

### 5. Using Browser Developer Tools

1. Open browser DevTools (F12)
2. Go to the **Network** tab
3. Make a request from the frontend
4. Click on the request to see:
   - Request details
   - Response status
   - Response body/error messages

### 6. Check Server Terminal Output

The server logs will show:
```
INFO: Received image upload: filename=test.jpg, content_type=image/jpeg
INFO: Reading uploaded image...
INFO: Image size: 12345 bytes
INFO: Image opened: size=(800, 600), mode=RGB
INFO: User image array shape: (600, 800, 3)
INFO: Loading banana reference image...
INFO: Banana image loaded: shape=(200, 200, 3), mode=RGB
INFO: Starting image transformation...
INFO: Transforming image: 600x800 pixels
...
```

If you see errors, they'll be logged with full stack traces.

## Quick Test Checklist

- [ ] Backend server is running (check http://localhost:8000)
- [ ] `/test-banana` endpoint works
- [ ] `/test-upload` endpoint works with a test image
- [ ] `/transform-image` endpoint receives the request (check logs)
- [ ] No errors in server terminal
- [ ] No CORS errors in browser console

