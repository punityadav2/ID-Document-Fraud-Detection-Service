"""
Metadata Extraction Module
Extracts EXIF data, ICC profiles, and image metadata for fraud detection
"""
import logging
from PIL import Image
from PIL.ExifTags import TAGS
import numpy as np
from pathlib import Path

logger = logging.getLogger(__name__)


class MetadataExtractor:
    """Extracts metadata from ID document images"""
    
    @staticmethod
    def extract_exif_data(file_path: str) -> dict:
        """
        Extract EXIF metadata from image
        
        Args:
            file_path: Path to image file
            
        Returns:
            dict: EXIF data
        """
        try:
            img = Image.open(file_path)
            exif_data = {}
            
            # Try to get EXIF data
            if hasattr(img, '_getexif') and img._getexif():
                exif_dict = img._getexif()
                for tag_id, value in exif_dict.items():
                    tag = TAGS.get(tag_id, tag_id)
                    try:
                        # Convert bytes to string if needed
                        if isinstance(value, bytes):
                            value = value.decode('utf-8', errors='ignore')
                        exif_data[tag] = str(value)[:100]  # Limit length
                    except:
                        pass
            
            return exif_data
            
        except Exception as e:
            logger.warning(f"Could not extract EXIF data: {str(e)}")
            return {}
    
    @staticmethod
    def extract_image_metadata(file_path: str) -> dict:
        """
        Extract comprehensive image metadata
        
        Args:
            file_path: Path to image file
            
        Returns:
            dict: Image metadata
        """
        try:
            img = Image.open(file_path)
            
            # Get file info
            file_stat = Path(file_path).stat()
            
            metadata = {
                'filename': Path(file_path).name,
                'file_size_bytes': file_stat.st_size,
                'file_size_mb': round(file_stat.st_size / (1024 * 1024), 2),
                'format': img.format,
                'mode': img.mode,
                'width': img.width,
                'height': img.height,
                'aspect_ratio': round(img.width / img.height, 2) if img.height > 0 else 0,
                'dpi': img.info.get('dpi', (None, None)),
                'has_transparency': img.mode in ('RGBA', 'LA', 'P'),
            }
            
            # Check for ICC profile
            if 'icc_profile' in img.info:
                metadata['has_icc_profile'] = True
                metadata['icc_profile_size'] = len(img.info['icc_profile'])
            else:
                metadata['has_icc_profile'] = False
            
            # Check for other metadata
            for key in ['comment', 'description', 'copyright']:
                if key in img.info:
                    metadata[f'has_{key}'] = True
            
            return metadata
            
        except Exception as e:
            logger.error(f"Error extracting image metadata: {str(e)}")
            return {'error': str(e)}
    
    @staticmethod
    def extract_color_analysis(file_path: str) -> dict:
        """
        Analyze color distribution and characteristics
        
        Args:
            file_path: Path to image file
            
        Returns:
            dict: Color analysis results
        """
        try:
            img = Image.open(file_path)
            
            # Convert to RGB if needed
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            img_array = np.array(img, dtype=np.float32)
            
            # Calculate statistics for each channel
            analysis = {
                'red': {
                    'mean': round(float(np.mean(img_array[:,:,0])), 2),
                    'std': round(float(np.std(img_array[:,:,0])), 2),
                    'min': int(np.min(img_array[:,:,0])),
                    'max': int(np.max(img_array[:,:,0])),
                },
                'green': {
                    'mean': round(float(np.mean(img_array[:,:,1])), 2),
                    'std': round(float(np.std(img_array[:,:,1])), 2),
                    'min': int(np.min(img_array[:,:,1])),
                    'max': int(np.max(img_array[:,:,1])),
                },
                'blue': {
                    'mean': round(float(np.mean(img_array[:,:,2])), 2),
                    'std': round(float(np.std(img_array[:,:,2])), 2),
                    'min': int(np.min(img_array[:,:,2])),
                    'max': int(np.max(img_array[:,:,2])),
                }
            }
            
            # Overall statistics
            overall_mean = np.mean(img_array)
            overall_std = np.std(img_array)
            
            analysis['overall'] = {
                'mean_brightness': round(float(overall_mean), 2),
                'std_deviation': round(float(overall_std), 2),
                'contrast': round(float(overall_std), 2),
            }
            
            # Color saturation estimation
            h, w = img.shape[:2]
            hsv_img = Image.open(file_path).convert('HSV') if img.mode == 'RGB' else None
            analysis['color_space'] = 'RGB'
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing colors: {str(e)}")
            return {'error': str(e)}
    
    @staticmethod
    def extract_all_metadata(file_path: str) -> dict:
        """
        Extract all available metadata from image
        
        Args:
            file_path: Path to image file
            
        Returns:
            dict: Complete metadata
        """
        logger.info(f"Extracting metadata from: {file_path}")
        
        return {
            'image_metadata': MetadataExtractor.extract_image_metadata(file_path),
            'exif_data': MetadataExtractor.extract_exif_data(file_path),
            'color_analysis': MetadataExtractor.extract_color_analysis(file_path),
        }


class ImageQualityAnalyzer:
    """Analyzes image quality and detects compression artifacts"""
    
    @staticmethod
    def detect_compression(file_path: str) -> dict:
        """
        Detect compression level and artifacts
        
        Args:
            file_path: Path to image file
            
        Returns:
            dict: Compression analysis
        """
        try:
            img = Image.open(file_path)
            
            # Get image info
            file_format = img.format
            
            if file_format == 'JPEG':
                quality = img.info.get('quality', 'unknown')
                subsampling = img.info.get('subsampling', 'unknown')
                
                return {
                    'format': file_format,
                    'is_compressed': True,
                    'quality_level': quality,
                    'subsampling': subsampling,
                    'potential_quality_loss': True if quality and quality < 85 else False,
                }
            
            elif file_format in ['PNG', 'BMP']:
                return {
                    'format': file_format,
                    'is_compressed': file_format == 'PNG',
                    'quality_level': 'lossless',
                    'compression_method': 'deflate' if file_format == 'PNG' else 'none',
                    'potential_quality_loss': False,
                }
            
            else:
                return {
                    'format': file_format,
                    'compression_unknown': True,
                }
                
        except Exception as e:
            logger.error(f"Error detecting compression: {str(e)}")
            return {'error': str(e)}
    
    @staticmethod
    def calculate_resolution_quality(file_path: str) -> dict:
        """
        Calculate resolution quality score
        
        Args:
            file_path: Path to image file
            
        Returns:
            dict: Resolution quality metrics
        """
        try:
            img = Image.open(file_path)
            width, height = img.size
            megapixels = (width * height) / 1_000_000
            
            # Get DPI if available
            dpi = img.info.get('dpi', (72, 72))
            if dpi:
                dpi_x, dpi_y = dpi
            else:
                dpi_x = dpi_y = 72
            
            # Determine quality based on megapixels
            if megapixels >= 5:
                quality = 'excellent'
            elif megapixels >= 3:
                quality = 'good'
            elif megapixels >= 1:
                quality = 'acceptable'
            else:
                quality = 'low'
            
            return {
                'resolution': f"{width}x{height}",
                'megapixels': round(megapixels, 2),
                'dpi': f"{dpi_x}x{dpi_y}",
                'quality_rating': quality,
                'suitable_for_ocr': megapixels >= 2,
                'suitable_for_analysis': megapixels >= 1,
            }
            
        except Exception as e:
            logger.error(f"Error calculating resolution quality: {str(e)}")
            return {'error': str(e)}


def generate_metadata_report(file_path: str) -> dict:
    """
    Generate comprehensive metadata report
    
    Args:
        file_path: Path to image file
        
    Returns:
        dict: Complete metadata report
    """
    logger.info(f"Generating metadata report for: {file_path}")
    
    report = {
        'status': 'success',
        'file': MetadataExtractor.extract_all_metadata(file_path),
        'compression': ImageQualityAnalyzer.detect_compression(file_path),
        'resolution': ImageQualityAnalyzer.calculate_resolution_quality(file_path),
    }
    
    return report
