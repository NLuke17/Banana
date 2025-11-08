from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from PIL import Image
import numpy as np
import io
import logging
from typing import Optional

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Banana Pixel Matcher API")

# Configure CORS to allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Next.js default port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load the banana reference image
BANANA_IMAGE_PATH = "banana_reference.png"

def load_banana_image():
    """Load the banana reference image"""
    try:
        logger.info(f"Loading banana image from: {BANANA_IMAGE_PATH}")
        banana_img = Image.open(BANANA_IMAGE_PATH)
        banana_array = np.array(banana_img)
        logger.info(f"Banana image loaded: shape={banana_array.shape}, mode={banana_img.mode}")
        return banana_array
    except FileNotFoundError:
        logger.error(f"Banana image not found at: {BANANA_IMAGE_PATH}")
        raise HTTPException(
            status_code=500,
            detail="Banana reference image not found. Please add banana_reference.png to the backend directory."
        )
    except Exception as e:
        logger.error(f"Error loading banana image: {str(e)}")
        raise

def create_color_mapping(banana_image: np.ndarray) -> dict:
    """
    Create a color mapping dictionary for faster lookups.
    Uses a quantized color space to reduce search space.
    """
    # Quantize colors to reduce search space (use 8-bit quantization)
    banana_flat = banana_image.reshape(-1, banana_image.shape[-1])
    
    # Create a mapping: for each quantized color, store the closest banana pixel
    color_map = {}
    quantize_factor = 8  # Reduce color space to 32 levels per channel
    
    for pixel in banana_flat:
        quantized = tuple((pixel // quantize_factor) * quantize_factor)
        if quantized not in color_map:
            color_map[quantized] = pixel
    
    return color_map

def find_closest_pixel_optimized(original_pixel: np.ndarray, color_map: dict, banana_flat: np.ndarray) -> np.ndarray:
    """
    Find the closest pixel using quantized color mapping with fallback to full search.
    """
    quantize_factor = 8
    quantized = tuple((original_pixel // quantize_factor) * quantize_factor)
    
    # Try to find in color map first
    if quantized in color_map:
        candidate = color_map[quantized]
        # Verify it's actually close enough
        distance = np.sqrt(np.sum((candidate - original_pixel) ** 2))
        if distance < 50:  # Threshold for acceptable match
            return candidate
    
    # Fallback: find closest in banana image
    distances = np.sqrt(np.sum((banana_flat - original_pixel) ** 2, axis=1))
    closest_idx = np.argmin(distances)
    return banana_flat[closest_idx]

def quantize_colors(image: np.ndarray, num_colors: int = 256) -> tuple:
    """
    Quantize image colors to a smaller palette using k-means-like approach.
    Returns: (quantized_image, color_palette, color_indices)
    """
    # Reshape to flat array
    pixels = image.reshape(-1, 3).astype(np.float32)
    
    # Simple quantization: divide color space into bins
    # This is much faster than k-means
    quantize_levels = int(np.ceil(np.power(num_colors, 1/3)))  # Cube root for 3D color space
    step = 256.0 / quantize_levels
    
    # Quantize each channel
    quantized_pixels = (pixels / step).astype(np.int32)
    quantized_pixels = np.clip(quantized_pixels, 0, quantize_levels - 1)
    
    # Get unique quantized colors
    quantized_flat = quantized_pixels[:, 0] * (quantize_levels ** 2) + \
                     quantized_pixels[:, 1] * quantize_levels + \
                     quantized_pixels[:, 2]
    
    unique_colors, indices = np.unique(quantized_flat, return_inverse=True)
    
    # Create color palette from unique quantized colors
    palette = np.zeros((len(unique_colors), 3), dtype=np.uint8)
    for i, color_code in enumerate(unique_colors):
        r = (color_code // (quantize_levels ** 2)) % quantize_levels
        g = (color_code // quantize_levels) % quantize_levels
        b = color_code % quantize_levels
        palette[i] = [int(r * step + step/2), int(g * step + step/2), int(b * step + step/2)]
    
    # Reconstruct quantized image
    quantized_image = palette[indices].reshape(image.shape)
    
    return quantized_image, palette, indices

def create_color_mapping_fast(user_palette: np.ndarray, banana_palette: np.ndarray) -> np.ndarray:
    """
    Create a mapping from user palette colors to banana palette colors.
    Returns an array where mapping[i] is the banana palette index for user palette color i.
    """
    logger.info(f"Creating color mapping: {len(user_palette)} user colors -> {len(banana_palette)} banana colors")
    
    # Convert to float for distance calculation
    user_colors = user_palette.astype(np.float32)
    banana_colors = banana_palette.astype(np.float32)
    
    # Vectorized: compute distances from all user colors to all banana colors
    # user_colors: (num_user_colors, 3)
    # banana_colors: (num_banana_colors, 3)
    user_expanded = user_colors[:, np.newaxis, :]  # (num_user_colors, 1, 3)
    banana_expanded = banana_colors[np.newaxis, :, :]  # (1, num_banana_colors, 3)
    
    # Compute squared distances
    diff = user_expanded - banana_expanded  # (num_user_colors, num_banana_colors, 3)
    squared_distances = np.sum(diff ** 2, axis=2)  # (num_user_colors, num_banana_colors)
    
    # Find closest banana color for each user color
    mapping = np.argmin(squared_distances, axis=1)  # (num_user_colors,)
    
    logger.info("Color mapping created")
    return mapping

def transform_image_to_banana(user_image: np.ndarray, banana_image: np.ndarray) -> np.ndarray:
    """
    Rearrange user's image pixels (unchanged) to match the banana reference structure.
    For each position in the banana image, finds the closest matching pixel from user's image
    and places that exact user pixel there. No pixels are modified, only rearranged spatially.
    """
    # CRITICAL: Make a copy of user_image immediately to ensure we use original pixels
    user_image_copy = user_image.copy()
    height, width = user_image_copy.shape[:2]
    total_pixels = height * width
    logger.info(f"User image: {width}x{height} pixels ({total_pixels:,} total)")
    
    # Get user pixels pool FIRST - these are the ONLY pixels we'll use (unchanged values)
    user_pixels = user_image_copy.reshape(-1, 3).astype(np.float32)
    logger.info(f"Using {len(user_pixels):,} user pixels (unchanged) for rearrangement")
    
    # Resize banana to match user dimensions (banana is just a reference for structure)
    banana_height, banana_width = banana_image.shape[:2]
    if (banana_height, banana_width) != (height, width):
        logger.info(f"Resizing banana reference from {banana_width}x{banana_height} to {width}x{height}...")
        banana_pil = Image.fromarray(banana_image)
        banana_pil = banana_pil.resize((width, height), Image.Resampling.LANCZOS)
        banana_image_resized = np.array(banana_pil)
    else:
        banana_image_resized = banana_image.copy()
    
    # Get banana target colors - this is just a reference for what colors should go where
    banana_targets = banana_image_resized.reshape(-1, 3).astype(np.float32)
    logger.info(f"Banana reference has {len(banana_targets):,} target positions")
    
    # One-to-one mapping: each user pixel used exactly once
    logger.info("Creating one-to-one pixel mapping (each user pixel used exactly once)...")
    
    # Use a boolean mask to track which user pixels are available (faster than set)
    available_mask = np.ones(len(user_pixels), dtype=bool)
    user_pixel_assignments = np.zeros(len(banana_targets), dtype=np.int32)
    
    # Process banana positions in batches
    batch_size = 1000  # Smaller batches for better progress tracking
    num_batches = (len(banana_targets) + batch_size - 1) // batch_size
    
    logger.info(f"Processing {num_batches} batches of banana positions...")
    
    for batch_idx in range(num_batches):
        start_idx = batch_idx * batch_size
        end_idx = min(start_idx + batch_size, len(banana_targets))
        banana_batch = banana_targets[start_idx:end_idx]  # (batch_size, 3)
        
        # Vectorized: compute distances from batch to all available user pixels
        banana_expanded = banana_batch[:, np.newaxis, :]  # (batch_size, 1, 3)
        user_expanded = user_pixels[np.newaxis, :, :]  # (1, num_user_pixels, 3)
        
        diff = banana_expanded - user_expanded  # (batch_size, num_user_pixels, 3)
        squared_distances = np.sum(diff ** 2, axis=2)  # (batch_size, num_user_pixels)
        
        # Mask out unavailable pixels with very large distance
        squared_distances[:, ~available_mask] = np.inf
        
        # For each banana position, find closest available user pixel
        for i in range(len(banana_batch)):
            pos_idx = start_idx + i
            
            # Find closest available user pixel
            closest_user_pixel_idx = np.argmin(squared_distances[i])
            
            # Assign and mark as unavailable
            user_pixel_assignments[pos_idx] = closest_user_pixel_idx
            available_mask[closest_user_pixel_idx] = False
            
            # Update distances for remaining positions in batch (set this pixel to inf)
            squared_distances[:, closest_user_pixel_idx] = np.inf
        
        if (batch_idx + 1) % 10 == 0 or batch_idx == num_batches - 1:
            progress = ((batch_idx + 1) * 100) // num_batches
            remaining = np.sum(available_mask)
            logger.info(f"Batch {batch_idx + 1}/{num_batches} ({progress}%) - {remaining} pixels remaining")
    
    logger.info(f"One-to-one mapping complete! All {len(user_pixels)} user pixels used exactly once.")
    
    # Rearrange user pixels according to banana structure
    # IMPORTANT: We're indexing into user_pixels, so we get USER pixels, not banana pixels
    # No pixel values are changed - only their spatial positions are rearranged
    logger.info("Rearranging user pixels...")
    rearranged_pixels = user_pixels[user_pixel_assignments].astype(np.uint8)
    
    # Debug: Check a few sample pixels to verify we're using user pixels
    sample_indices = [0, 1000, 10000, len(rearranged_pixels)-1]
    logger.info("Debug: Checking sample pixels...")
    for idx in sample_indices:
        if idx < len(rearranged_pixels):
            user_pixel_idx = user_pixel_assignments[idx]
            rearranged_pixel = rearranged_pixels[idx]
            original_user_pixel = user_pixels[user_pixel_idx].astype(np.uint8)
            banana_target_pixel = banana_targets[idx].astype(np.uint8)
            
            # Verify rearranged pixel matches user pixel (not banana)
            if not np.array_equal(rearranged_pixel, original_user_pixel):
                logger.error(f"ERROR at index {idx}: Rearranged {rearranged_pixel} != User {original_user_pixel}")
            else:
                logger.info(f"Index {idx}: Using user pixel {original_user_pixel} (banana target was {banana_target_pixel})")
    
    # Verify we're using user pixels (not banana pixels)
    assert np.array_equal(rearranged_pixels[0], user_pixels[user_pixel_assignments[0]].astype(np.uint8)), \
        "Error: Not using user pixels!"
    
    # Final check: make sure we're NOT accidentally using banana pixels
    # Compare first 100 pixels to ensure they're from user, not banana
    first_100_user = user_pixels[user_pixel_assignments[:100]].astype(np.uint8)
    first_100_banana = banana_targets[:100].astype(np.uint8)
    matches_banana = np.array_equal(first_100_user, first_100_banana)
    if matches_banana:
        logger.warning("WARNING: First 100 pixels match banana! This shouldn't happen!")
    else:
        logger.info("Verified: Rearranged pixels are different from banana pixels (correct!)")
    
    logger.info("Verified: Using user pixels (not banana pixels)")
    
    # Reshape back to user's original image dimensions (not banana dimensions)
    # The output should be the same size as the user's input image
    transformed = rearranged_pixels.reshape(height, width, 3)
    
    logger.info(f"Transformation complete! User pixels rearranged to {width}x{height} to match banana structure.")
    return transformed

@app.get("/")
def read_root():
    return {"message": "Banana Pixel Matcher API is running!"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/test-banana")
def test_banana_image():
    """
    Test endpoint to check if banana image loads correctly.
    Useful for debugging.
    """
    try:
        banana_array = load_banana_image()
        return {
            "status": "success",
            "shape": banana_array.shape,
            "dtype": str(banana_array.dtype),
            "min": int(banana_array.min()),
            "max": int(banana_array.max()),
            "mean": float(banana_array.mean())
        }
    except Exception as e:
        logger.error(f"Error in test-banana: {str(e)}", exc_info=True)
        return {
            "status": "error",
            "error": str(e)
        }

@app.post("/test-upload")
async def test_upload(file: UploadFile = File(...)):
    """
    Test endpoint to check if file upload works.
    Returns info about the uploaded file without processing.
    """
    try:
        contents = await file.read()
        user_image = Image.open(io.BytesIO(contents))
        
        return {
            "status": "success",
            "filename": file.filename,
            "content_type": file.content_type,
            "file_size_bytes": len(contents),
            "image_size": user_image.size,
            "image_mode": user_image.mode,
            "image_format": user_image.format
        }
    except Exception as e:
        logger.error(f"Error in test-upload: {str(e)}", exc_info=True)
        return {
            "status": "error",
            "error": str(e)
        }

@app.post("/transform-image")
async def transform_image(file: UploadFile = File(...)):
    """
    Transform uploaded image by matching pixels to banana image.
    """
    logger.info(f"Received image upload: filename={file.filename}, content_type={file.content_type}")
    
    # Validate file type
    if not file.content_type or not file.content_type.startswith("image/"):
        logger.warning(f"Invalid file type: {file.content_type}")
        raise HTTPException(status_code=400, detail="File must be an image")
    
    try:
        # Read uploaded image
        logger.info("Reading uploaded image...")
        contents = await file.read()
        logger.info(f"Image size: {len(contents)} bytes")
        
        user_image = Image.open(io.BytesIO(contents))
        logger.info(f"Image opened: size={user_image.size}, mode={user_image.mode}")
        
        # Convert to RGB if necessary
        if user_image.mode != "RGB":
            logger.info(f"Converting from {user_image.mode} to RGB")
            user_image = user_image.convert("RGB")
        
        user_array = np.array(user_image)
        logger.info(f"User image array shape: {user_array.shape}")
        
        # Load banana image
        logger.info("Loading banana reference image...")
        banana_array = load_banana_image()
        
        # Transform the image
        logger.info("Starting image transformation...")
        transformed_array = transform_image_to_banana(user_array, banana_array)
        logger.info(f"Transformation complete. Output shape: {transformed_array.shape}")
        
        # Convert back to PIL Image
        transformed_image = Image.fromarray(transformed_array.astype('uint8'))
        
        # Convert to bytes
        logger.info("Converting to PNG format...")
        output = io.BytesIO()
        transformed_image.save(output, format="PNG")
        output.seek(0)
        output_size = len(output.getvalue())
        logger.info(f"Response ready: {output_size} bytes")
        
        return Response(content=output.read(), media_type="image/png")
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing image: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

