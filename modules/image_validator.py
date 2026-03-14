"""
Image Validation Module
Handles image format validation, size checks, and quality assessment
"""
import os
import mimetypes
from pathlib import Path
from PIL import Image
import logging
from config import Config

logger = logging.getLogger(__name__)


class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass


class ImageValidator:
    """Validates uploaded images for processing"""
    
    ALLOWED_FORMATS = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'}
    MIME_TYPES = {
        'image/jpeg': ['.jpg', '.jpeg'],
        'image/png': ['.png'],
        'image/gif': ['.gif'],
        'image/bmp': ['.bmp'],
        'image/webp': ['.webp'],
    }
    
    @staticmethod
    def validate_file(file):
        """
        Validate uploaded file
        
        Args:
            file: FileStorage object from Flask
            
        Returns:
            dict: Validation result with status and message
            
        Raises:
            ValidationError: If validation fails
        """
        try:
            # Check if file is provided
            if not file or file.filename == '':
                raise ValidationError("No file provided")
            
            # Check file size
            file.seek(0, os.SEEK_END)
            file_size = file.tell()
            file.seek(0)
            
            if file_size > Config.MAX_FILE_SIZE:
                max_mb = Config.MAX_FILE_SIZE / (1024 * 1024)
                raise ValidationError(f"File too large. Maximum: {max_mb}MB")
            
            if file_size == 0:
                raise ValidationError("File is empty")
            
            # Check file extension
            filename = file.filename.lower()
            file_ext = Path(filename).suffix.lower()
            
            if file_ext not in ImageValidator.ALLOWED_FORMATS:
                allowed = ', '.join(ImageValidator.ALLOWED_FORMATS)
                raise ValidationError(f"Invalid file format. Allowed: {allowed}")
            
            # Verify it's actually an image
            try:
                img = Image.open(file)
                img.verify()
                file.seek(0)  # Reset file pointer after verify
                
                # Open again to get full info without verify
                img = Image.open(file)
                
            except Exception as e:
                raise ValidationError(f"Invalid or corrupted image file: {str(e)}")
            
            # Check image dimensions
            width, height = img.size
            if width < 100 or height < 100:
                raise ValidationError("Image too small. Minimum: 100x100 pixels")
            
            if width > Config.IMAGE_MAX_WIDTH or height > Config.IMAGE_MAX_HEIGHT:
                raise ValidationError(
                    f"Image too large. Maximum: {Config.IMAGE_MAX_WIDTH}x{Config.IMAGE_MAX_HEIGHT}"
                )
            
            return {
                'status': 'valid',
                'message': 'File validation successful',
                'filename': filename,
                'file_size_mb': round(file_size / (1024 * 1024), 2),
                'dimensions': f"{width}x{height}",
                'format': img.format
            }
            
        except ValidationError as e:
            logger.warning(f"File validation failed: {str(e)}")
            return {
                'status': 'error',
                'message': str(e)
            }
        except Exception as e:
            logger.error(f"Unexpected error during validation: {str(e)}")
            return {
                'status': 'error',
                'message': 'Unexpected error during validation'
            }
    
    @staticmethod
    def validate_image_quality(file) -> dict:
        """
        Assess image quality for analysis
        
        Args:
            file: FileStorage or file path
            
        Returns:
            dict: Quality metrics
        """
        try:
            if hasattr(file, 'seek'):
                file.seek(0)
                img = Image.open(file)
            else:
                img = Image.open(file)
            
            width, height = img.size
            area = width * height
            
            # Convert to RGB if needed
            if img.mode not in ('RGB', 'L'):
                img = img.convert('RGB')
            
            import numpy as np
            img_array = np.array(img)
            
            # Calculate quality metrics
            # Brightness (0-255)
            brightness = np.mean(img_array)
            
            # Contrast (std deviation)
            contrast = np.std(img_array)
            
            # Sharpness (edge detection)
            from scipy import ndimage
            if len(img_array.shape) == 3:
                gray = np.dot(img_array[...,:3], [0.2989, 0.5870, 0.1140])
            else:
                gray = img_array
            
            # Simple sharpness metric using edge detection
            edges = ndimage.sobel(gray)
            sharpness = np.mean(edges)
            
            # Determine quality level
            quality_score = (brightness > 50) and (contrast > 20) and (sharpness > 5)
            quality_level = 'good' if quality_score else 'poor'
            
            return {
                'status': 'success',
                'quality_level': quality_level,
                'brightness': round(float(brightness), 2),
                'contrast': round(float(contrast), 2),
                'sharpness': round(float(sharpness), 2),
                'dimensions': f"{width}x{height}",
                'area_pixels': area,
                'mode': img.mode
            }
            
        except Exception as e:
            logger.error(f"Error assessing image quality: {str(e)}")
            return {
                'status': 'error',
                'message': str(e)
            }


def save_uploaded_file(file) -> str:
    """
    Save uploaded file to upload folder
    
    Args:
        file: FileStorage object
        
    Returns:
        str: Path to saved file
        
    Raises:
        ValidationError: If file cannot be saved
    """
    try:
        # Validate first
        result = ImageValidator.validate_file(file)
        if result['status'] != 'valid':
            raise ValidationError(result['message'])
        
        # Generate unique filename
        import uuid
        import time
        unique_id = f"{int(time.time())}_{uuid.uuid4().hex[:8]}"
        file_ext = Path(file.filename).suffix.lower()
        saved_filename = f"{unique_id}{file_ext}"
        
        # Save file
        file_path = Path(Config.UPLOAD_FOLDER) / saved_filename
        file.save(str(file_path))
        
        logger.info(f"File saved: {file_path}")
        return str(file_path)
        
    except Exception as e:
        logger.error(f"Error saving file: {str(e)}")
        raise ValidationError(f"Failed to save file: {str(e)}")
