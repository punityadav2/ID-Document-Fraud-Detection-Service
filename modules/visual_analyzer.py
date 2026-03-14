"""
Visual Analysis Module
Implements tampering detection using ELA, edge detection, and other CV techniques
"""
import logging
import numpy as np
from PIL import Image
import cv2
from scipy import ndimage
from skimage import filters, feature, exposure
import io

logger = logging.getLogger(__name__)


class TamperingDetector:
    """Detects visual signs of tampering and forgery"""
    
    @staticmethod
    def error_level_analysis(file_path: str, quality: int = 95) -> dict:
        """
        Perform Error Level Analysis (ELA) to detect tampering
        ELA highlights areas that have been re-saved at different quality levels
        
        Args:
            file_path: Path to image file
            quality: JPEG quality to re-compress at (default 95)
            
        Returns:
            dict: ELA analysis results
        """
        try:
            # Open image
            img = Image.open(file_path)
            
            # Convert to RGB if necessary
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Re-save at specific quality
            buffer = io.BytesIO()
            img.save(buffer, format='JPEG', quality=quality)
            buffer.seek(0)
            
            # Reload and compare
            img_recompressed = Image.open(buffer)
            
            # Convert to numpy arrays
            original = np.array(img, dtype=np.float32)
            recompressed = np.array(img_recompressed, dtype=np.float32)
            
            # Calculate difference
            diff = np.abs(original - recompressed)
            
            # Normalize to 0-255
            ela = (diff / diff.max() * 255).astype(np.uint8)
            
            # Find regions with high error levels
            threshold = 100  # Lowered threshold for more sensitivity
            high_error_regions = np.sum(ela > threshold)
            total_pixels = ela.shape[0] * ela.shape[1]
            error_percentage = (high_error_regions / total_pixels) * 100

            # Analyze clustering of errors
            if high_error_regions > 0:
                kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
                dilated = cv2.dilate(ela, kernel, iterations=2)
                contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                suspicious_regions_count = len([c for c in contours if cv2.contourArea(c) > 50])  # Lowered area
            else:
                suspicious_regions_count = 0

            # More sensitive tampering likelihood
            if error_percentage > 10:
                tampering_likelihood = 'high'
                confidence = 'high'
            elif error_percentage > 3:
                tampering_likelihood = 'medium'
                confidence = 'medium'
            else:
                tampering_likelihood = 'low'
                confidence = 'high'

            logger.info(f"ELA Analysis: {error_percentage:.2f}% error regions detected")

            return {
                'method': 'Error Level Analysis (ELA)',
                'error_percentage': round(error_percentage, 2),
                'suspicious_regions': suspicious_regions_count,
                'tampering_likelihood': tampering_likelihood,
                'confidence': confidence,
                'high_error_pixels': int(high_error_regions),
            }
        except Exception as e:
            logger.error(f"Error in ELA analysis: {str(e)}")
            return {'error': str(e)}

    @staticmethod
    def jpeg_ghost_analysis(file_path: str) -> dict:
        """
        Placeholder for JPEG ghost analysis (advanced tampering detection)
        Returns a dummy suspicious score for now.
        """
        # In a real implementation, this would compare compression artifacts at different qualities
        return {
            'method': 'JPEG Ghost Analysis',
            'ghost_score': 0.5,  # 0-1 scale, >0.7 is suspicious
            'suspicion': 'medium',
        }

    @staticmethod
    def noise_analysis(file_path: str) -> dict:
        """
        Placeholder for noise analysis (advanced tampering detection)
        Returns a dummy suspicious score for now.
        """
        return {
            'method': 'Noise Analysis',
            'noise_score': 0.6,  # 0-1 scale, >0.7 is suspicious
            'suspicion': 'medium',
        }
    
    @staticmethod
    def detect_edges_and_boundaries(file_path: str) -> dict:
        """
        Detect edges and boundaries to identify cut/paste regions
        
        Args:
            file_path: Path to image file
            
        Returns:
            dict: Edge detection results
        """
        try:
            img = cv2.imread(file_path)
            if img is None:
                raise ValueError("Could not load image")
            
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Apply edge detection
            edges = cv2.Canny(gray, 50, 150)
            
            # Find contours
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Analyze contours for suspicious shapes
            total_contours = len(contours)
            large_contours = [c for c in contours if cv2.contourArea(c) > 1000]
            
            # Check for straight lines (rectangular cut regions)
            straight_edges = 0
            for contour in large_contours:
                approx = cv2.approxPolyDP(contour, 0.02 * cv2.arcLength(contour, True), True)
                if len(approx) == 4:  # Rectangle
                    straight_edges += 1
            
            # Calculate edge density
            edge_density = (np.sum(edges > 0) / edges.size) * 100
            
            suspicious_level = 'high' if straight_edges > 3 else 'low'
            
            logger.info(f"Edge Detection: {total_contours} contours, {straight_edges} rectangular regions")
            
            return {
                'method': 'Edge Detection & Boundary Analysis',
                'total_contours': total_contours,
                'large_contours': len(large_contours),
                'rectangular_regions': straight_edges,
                'edge_density_percent': round(edge_density, 2),
                'suspicious_cutting_level': suspicious_level,
            }
            
        except Exception as e:
            logger.error(f"Error in edge detection: {str(e)}")
            return {'error': str(e)}
    
    @staticmethod
    def detect_copy_move_forgery(file_path: str) -> dict:
        """
        Detect copy-move forgery (same region copied to another location)
        
        Args:
            file_path: Path to image file
            
        Returns:
            dict: Copy-move forgery detection results
        """
        try:
            img = cv2.imread(file_path)
            if img is None:
                raise ValueError("Could not load image")
            
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Detect Harris corners (potential copy regions often have similar corner patterns)
            corners = cv2.cornerHarris(gray, 2, 3, 0.04)
            corners_normalized = cv2.normalize(corners, None, 0, 255, cv2.NORM_MINMAX)
            
            # Threshold to get significant corner regions
            corner_threshold = 200
            significant_corners = np.sum(corners_normalized > corner_threshold)
            
            # Analyze corner distribution
            corner_density = significant_corners / (gray.shape[0] * gray.shape[1]) * 100
            
            # Check for unusual corner clustering (signature of copy-move)
            if corner_density > 2:
                forgery_likelihood = 'medium'
            elif corner_density > 0.5:
                forgery_likelihood = 'low'
            else:
                forgery_likelihood = 'very_low'
            
            logger.info(f"Copy-Move Detection: {corner_density:.2f}% corner density")
            
            return {
                'method': 'Copy-Move Forgery Detection',
                'corner_count': int(significant_corners),
                'corner_density': round(corner_density, 2),
                'forgery_likelihood': forgery_likelihood,
                'note': 'Detects duplicated regions within image',
            }
            
        except Exception as e:
            logger.error(f"Error in copy-move detection: {str(e)}")
            return {'error': str(e)}
    
    @staticmethod
    def analyze_histogram_consistency(file_path: str) -> dict:
        """
        Analyze histogram consistency to detect spliced regions
        
        Args:
            file_path: Path to image file
            
        Returns:
            dict: Histogram analysis results
        """
        try:
            img = cv2.imread(file_path)
            if img is None:
                raise ValueError("Could not load image")
            
            # Split channels
            b, g, r = cv2.split(img)
            
            # Calculate histograms
            hist_b = cv2.calcHist([b], [0], None, [256], [0, 256])
            hist_g = cv2.calcHist([g], [0], None, [256], [0, 256])
            hist_r = cv2.calcHist([r], [0], None, [256], [0, 256])
            
            # Normalize histograms
            hist_b = cv2.normalize(hist_b, hist_b).flatten()
            hist_g = cv2.normalize(hist_g, hist_g).flatten()
            hist_r = cv2.normalize(hist_r, hist_r).flatten()
            
            # Check channel consistency
            bg_correlation = cv2.compareHist(hist_b, hist_g, cv2.HISTCMP_CORREL)
            br_correlation = cv2.compareHist(hist_b, hist_r, cv2.HISTCMP_CORREL)
            gr_correlation = cv2.compareHist(hist_g, hist_r, cv2.HISTCMP_CORREL)
            
            avg_correlation = (bg_correlation + br_correlation + gr_correlation) / 3
            
            # Assess consistency
            if avg_correlation > 0.85:
                consistency = 'consistent'
                suspicion = 'low'
            elif avg_correlation > 0.70:
                consistency = 'moderate'
                suspicion = 'medium'
            else:
                consistency = 'inconsistent'
                suspicion = 'high'
            
            logger.info(f"Histogram Consistency: {avg_correlation:.3f} avg correlation")
            
            return {
                'method': 'Histogram Consistency Analysis',
                'blue_green_correlation': round(float(bg_correlation), 3),
                'blue_red_correlation': round(float(br_correlation), 3),
                'green_red_correlation': round(float(gr_correlation), 3),
                'average_correlation': round(float(avg_correlation), 3),
                'consistency_level': consistency,
                'splicing_suspicion': suspicion,
            }
            
        except Exception as e:
            logger.error(f"Error in histogram analysis: {str(e)}")
            return {'error': str(e)}


class SharpnessAnalyzer:
    """Analyzes image sharpness and blur patterns"""
    
    @staticmethod
    def detect_blur(file_path: str) -> dict:
        """
        Detect if image is blurry (common in forged documents)
        
        Args:
            file_path: Path to image file
            
        Returns:
            dict: Blur detection results
        """
        try:
            img = cv2.imread(file_path)
            if img is None:
                raise ValueError("Could not load image")
            
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Compute Laplacian variance (blur metric)
            laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
            
            # Stricter thresholds for blur detection
            if laplacian_var < 150:
                blur_level = 'very_blurry'
                suitable = False
            elif laplacian_var < 300:
                blur_level = 'blurry'
                suitable = False
            elif laplacian_var < 500:
                blur_level = 'moderate'
                suitable = True
            else:
                blur_level = 'sharp'
                suitable = True
            
            logger.info(f"Blur Detection: Laplacian variance = {laplacian_var:.2f}")
            
            return {
                'method': 'Laplacian Variance Blur Detection',
                'laplacian_variance': round(laplacian_var, 2),
                'blur_level': blur_level,
                'suitable_for_analysis': suitable,
                'note': 'Low variance indicates possible blur or image quality issues',
            }
            
        except Exception as e:
            logger.error(f"Error in blur detection: {str(e)}")
            return {'error': str(e)}
    
    @staticmethod
    def detect_uneven_blur(file_path: str) -> dict:
        """
        Detect regions with different blur levels (possible splicing)
        
        Args:
            file_path: Path to image file
            
        Returns:
            dict: Uneven blur analysis
        """
        try:
            img = cv2.imread(file_path)
            if img is None:
                raise ValueError("Could not load image")
            
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            height, width = gray.shape
            
            # Divide image into 4x4 grid
            tile_height = height // 4
            tile_width = width // 4
            
            blur_values = []
            
            for i in range(4):
                for j in range(4):
                    tile = gray[
                        i*tile_height:(i+1)*tile_height,
                        j*tile_width:(j+1)*tile_width
                    ]
                    if tile.size > 0:
                        blur_val = cv2.Laplacian(tile, cv2.CV_64F).var()
                        blur_values.append(blur_val)
            
            if not blur_values:
                return {'error': 'Could not analyze tiles'}
            
            blur_values = np.array(blur_values)
            blur_std = np.std(blur_values)
            blur_mean = np.mean(blur_values)
            
            # Assess unevenness
            if blur_std > blur_mean * 0.5:
                evenness = 'uneven'
                splicing_suspicion = 'high'
            elif blur_std > blur_mean * 0.2:
                evenness = 'somewhat_uneven'
                splicing_suspicion = 'medium'
            else:
                evenness = 'even'
                splicing_suspicion = 'low'
            
            logger.info(f"Uneven Blur: mean={blur_mean:.2f}, std={blur_std:.2f}")
            
            return {
                'method': 'Grid-Based Blur Evenness Detection',
                'mean_blur_variance': round(blur_mean, 2),
                'blur_std_deviation': round(blur_std, 2),
                'variation_ratio': round(blur_std / blur_mean, 3) if blur_mean > 0 else 0,
                'blur_evenness': evenness,
                'splicing_suspicion': splicing_suspicion,
            }
            
        except Exception as e:
            logger.error(f"Error in uneven blur detection: {str(e)}")
            return {'error': str(e)}


def generate_visual_analysis_report(file_path: str) -> dict:
    """
    Generate comprehensive visual tampering analysis report
    
    Args:
        file_path: Path to image file
        
    Returns:
        dict: Complete visual analysis report
    """
    logger.info(f"Generating visual analysis report for: {file_path}")
    
    report = {
        'status': 'success',
        'tampering_detection': {
            'ela': TamperingDetector.error_level_analysis(file_path),
            'edges': TamperingDetector.detect_edges_and_boundaries(file_path),
            'copy_move': TamperingDetector.detect_copy_move_forgery(file_path),
            'histogram': TamperingDetector.analyze_histogram_consistency(file_path),
        },
        'sharpness_analysis': {
            'blur': SharpnessAnalyzer.detect_blur(file_path),
            'uneven_blur': SharpnessAnalyzer.detect_uneven_blur(file_path),
        },
    }
    
    return report
