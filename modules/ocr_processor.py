"""
OCR Module
Integrates Tesseract OCR for document text extraction and analysis
"""
import logging
import pytesseract
from PIL import Image, ImageFilter, ImageEnhance
import numpy as np
from config import Config

logger = logging.getLogger(__name__)

# Configure Tesseract path if available
if Config.TESSERACT_PATH:
    pytesseract.pytesseract.pytesseract_cmd = Config.TESSERACT_PATH


class OCRProcessor:
    """Processes document images with OCR"""
    
    @staticmethod
    def extract_text(file_path: str, preprocess: bool = True) -> dict:
        """
        Extract text from document image using Tesseract
        
        Args:
            file_path: Path to image file
            preprocess: Whether to preprocess image for better OCR
            
        Returns:
            dict: Extracted text and metadata
        """
        try:
            img = Image.open(file_path)
            
            if preprocess:
                img = OCRProcessor._preprocess_image(img)
            
            # Extract text
            text = pytesseract.image_to_string(img)
            
            # Extract detailed data with bounding boxes
            data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
            
            # Calculate confidence
            confidences = [int(conf) for conf in data['conf'] if int(conf) > 0]
            avg_confidence = np.mean(confidences) if confidences else 0
            
            # Count words and characters
            words = [w for w in data['text'] if w.strip()]
            
            logger.info(f"OCR extracted {len(words)} words with {avg_confidence:.1f}% confidence")
            
            return {
                'status': 'success',
                'extracted_text': text.strip(),
                'word_count': len(words),
                'character_count': len(text),
                'average_confidence': round(avg_confidence, 2),
                'detected_words': words[:50],  # First 50 words
            }
            
        except Exception as e:
            logger.error(f"OCR Error: {str(e)}")
            return {
                'status': 'error',
                'message': str(e)
            }
    
    @staticmethod
    def _preprocess_image(img: Image.Image) -> Image.Image:
        """
        Preprocess image for better OCR accuracy
        
        Args:
            img: PIL Image object
            
        Returns:
            Image.Image: Preprocessed image
        """
        try:
            # Convert to RGB if needed
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Resize if too small (DPI correction)
            width, height = img.size
            if width < 1000:
                scale = 1000 / width
                new_size = (int(width * scale), int(height * scale))
                img = img.resize(new_size, Image.Resampling.LANCZOS)
            
            # Enhance contrast
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(1.5)
            
            # Enhance brightness
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(1.1)
            
            # Apply slight sharpening
            img = img.filter(ImageFilter.SHARPEN)
            
            return img
            
        except Exception as e:
            logger.warning(f"Preprocessing error: {str(e)}, returning original image")
            return img
    
    @staticmethod
    def extract_text_regions(file_path: str) -> dict:
        """
        Extract text regions with position and confidence
        
        Args:
            file_path: Path to image file
            
        Returns:
            dict: Text regions with metadata
        """
        try:
            img = Image.open(file_path)
            img = OCRProcessor._preprocess_image(img)
            
            # Get detailed data
            data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
            
            regions = []
            for i in range(len(data['text'])):
                if int(data['conf'][i]) > 0:  # Only include detected text
                    region = {
                        'text': data['text'][i],
                        'x': int(data['left'][i]),
                        'y': int(data['top'][i]),
                        'width': int(data['width'][i]),
                        'height': int(data['height'][i]),
                        'confidence': int(data['conf'][i]),
                    }
                    regions.append(region)
            
            logger.info(f"Detected {len(regions)} text regions")
            
            return {
                'status': 'success',
                'region_count': len(regions),
                'regions': regions[:100],  # Limit to first 100
            }
            
        except Exception as e:
            logger.error(f"Error extracting text regions: {str(e)}")
            return {'status': 'error', 'message': str(e)}
    
    @staticmethod
    def analyze_text_consistency(file_path: str) -> dict:
        """
        Analyze text for consistency issues
        
        Args:
            file_path: Path to image file
            
        Returns:
            dict: Consistency analysis results
        """
        try:
            img = Image.open(file_path)
            img = OCRProcessor._preprocess_image(img)
            
            data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
            
            # Collect text data
            texts = []
            confidences = []
            heights = []
            
            for i in range(len(data['text'])):
                if int(data['conf'][i]) > 0:
                    texts.append(data['text'][i])
                    confidences.append(int(data['conf'][i]))
                    heights.append(int(data['height'][i]))
            
            if not texts:
                return {
                    'status': 'error',
                    'message': 'No text detected'
                }
            
            # Calculate statistics
            avg_confidence = np.mean(confidences) if confidences else 0
            std_confidence = np.std(confidences) if confidences else 0
            
            avg_height = np.mean(heights) if heights else 0
            std_height = np.std(heights) if heights else 0
            
            # Assess consistency
            height_variance = std_height / avg_height if avg_height > 0 else 0
            
            if height_variance > 0.3:
                height_consistency = 'inconsistent'
                inconsistency_risk = 'high'
            elif height_variance > 0.15:
                height_consistency = 'moderate'
                inconsistency_risk = 'medium'
            else:
                height_consistency = 'consistent'
                inconsistency_risk = 'low'
            
            if std_confidence > 20:
                confidence_consistency = 'variable'
            else:
                confidence_consistency = 'consistent'
            
            logger.info(f"Text Consistency: height_var={height_variance:.2f}, conf_std={std_confidence:.1f}")
            
            return {
                'status': 'success',
                'text_count': len(texts),
                'average_confidence': round(avg_confidence, 2),
                'confidence_std_deviation': round(std_confidence, 2),
                'confidence_consistency': confidence_consistency,
                'average_text_height': round(avg_height, 2),
                'text_height_std_deviation': round(std_height, 2),
                'height_variance_ratio': round(height_variance, 3),
                'height_consistency': height_consistency,
                'text_alignment_suspicion': inconsistency_risk,
                'possible_issues': [
                    'Text replaced or altered',
                    'Multiple document versions spliced',
                    'Font inconsistencies'
                ] if inconsistency_risk in ['medium', 'high'] else [],
            }
            
        except Exception as e:
            logger.error(f"Error analyzing text consistency: {str(e)}")
            return {'status': 'error', 'message': str(e)}


def generate_ocr_report(file_path: str) -> dict:
    """
    Generate comprehensive OCR analysis report
    
    Args:
        file_path: Path to image file
        
    Returns:
        dict: Complete OCR analysis
    """
    logger.info(f"Generating OCR report for: {file_path}")
    
    report = {
        'status': 'success',
        'text_extraction': OCRProcessor.extract_text(file_path),
        'text_regions': OCRProcessor.extract_text_regions(file_path),
        'text_consistency': OCRProcessor.analyze_text_consistency(file_path),
    }
    
    return report
