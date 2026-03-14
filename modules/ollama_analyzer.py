"""
Groq LLM Integration Module
Integrates Groq API for AI-powered fraud detection analysis
"""
import logging
import json
import requests
from config import Config
from typing import Optional

logger = logging.getLogger(__name__)

# Groq API endpoint
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"


class GroqAnalyzer:
    """Interfaces with Groq LLM API for document analysis"""
    
    def __init__(self):
        self.api_key = Config.GROQ_API_KEY
        self.model = Config.GROQ_MODEL
        self.timeout = Config.GROQ_API_TIMEOUT
        self.api_url = GROQ_API_URL
    
    def check_connection(self) -> bool:
        """
        Check if Groq API is accessible and API key is valid
        
        Returns:
            bool: True if Groq API is accessible
        """
        try:
            if not self.api_key or self.api_key == 'your_groq_api_key_here':
                logger.error("✗ Groq API key not configured. Set GROQ_API_KEY in .env")
                return False
            
            # Test connection with a simple request
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            test_payload = {
                "model": self.model,
                "messages": [{"role": "user", "content": "Hello"}],
                "max_tokens": 10,
                "temperature": 0.1
            }
            
            response = requests.post(
                self.api_url,
                json=test_payload,
                headers=headers,
                timeout=10
            )
            
            is_available = response.status_code == 200
            
            if is_available:
                logger.info(f"✓ Groq API is accessible (Model: {self.model})")
            else:
                logger.warning(f"✗ Groq API error: {response.status_code}")
                if response.status_code == 401:
                    logger.error("  Invalid API key")
                elif response.status_code == 429:
                    logger.error("  Rate limit exceeded")
            
            return is_available
            
        except Exception as e:
            logger.error(f"Cannot connect to Groq API: {str(e)}")
            return False
    
    def get_available_models(self) -> list:
        """
        Get list of available Groq models
        
        Returns:
            list: Available model names
        """
        # Common Groq models (Update as Groq adds new models)
        models = [
            "mixtral-8x7b-32768",
            "llama2-70b-4096",
        ]
        logger.info(f"Available Groq models: {models}")
        return models
    
    def analyze_fraud_indicators(self, analysis_data: dict) -> dict:
        """
        Use Groq LLM to analyze fraud indicators from image analysis data
        
        Args:
            analysis_data: Dictionary containing image analysis results
            
        Returns:
            dict: LLM analysis results
        """
        try:
            # Build prompt with analysis data
            prompt = self._build_fraud_analysis_prompt(analysis_data)
            
            # Prepare request headers
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # Call Groq API
            payload = {
                "model": self.model,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.3,  # Lower temperature for consistency
                "max_tokens": 1000,
            }
            
            response = requests.post(
                self.api_url,
                json=payload,
                headers=headers,
                timeout=self.timeout
            )
            
            if response.status_code != 200:
                error_msg = response.text
                if response.status_code == 401:
                    error_msg = "Invalid API key"
                elif response.status_code == 429:
                    error_msg = "Rate limit exceeded"
                
                logger.error(f"Groq API error: {response.status_code} - {error_msg}")
                return {
                    'status': 'error',
                    'message': f'Groq analysis failed: {error_msg}'
                }
            
            result = response.json()
            
            # Parse the response
            analysis_text = result.get('choices', [{}])[0].get('message', {}).get('content', '')
            
            logger.info(f"LLM analysis completed")
            
            return {
                'status': 'success',
                'analysis_text': analysis_text,
                'model': self.model,
                'complete': True,
            }
            
        except requests.exceptions.Timeout:
            logger.error("Groq API request timeout")
            return {
                'status': 'error',
                'message': f'Analysis timeout (>{self.timeout}s)'
            }
        except Exception as e:
            logger.error(f"LLM analysis error: {str(e)}")
            return {'status': 'error', 'message': str(e)}
    
    def _build_fraud_analysis_prompt(self, analysis_data: dict) -> str:
        """
        Build a structured prompt for fraud analysis
        
        Args:
            analysis_data: Analysis results from visual/metadata/OCR
            
        Returns:
            str: Formatted prompt
        """
        prompt = f"""You are an expert document forensics analyst specializing in ID document fraud detection.

Analyze the following document analysis data and provide a fraud assessment:

METADATA ANALYSIS:
- File Format: {analysis_data.get('metadata', {}).get('format', 'unknown')}
- Image Dimensions: {analysis_data.get('metadata', {}).get('dimensions', 'unknown')}
- File Size: {analysis_data.get('metadata', {}).get('file_size_mb', 'unknown')} MB

TAMPERING DETECTION:
- ELA (Error Level Analysis) Suspicious Areas: {analysis_data.get('tampering', {}).get('ela_percentage', 0)}%
- Rectangular Cut Regions: {analysis_data.get('tampering', {}).get('cut_regions', 0)}
- Copy-Move Forgery Likelihood: {analysis_data.get('tampering', {}).get('copy_move_likelihood', 'unknown')}
- Histogram Consistency: {analysis_data.get('tampering', {}).get('histogram_consistency', 'unknown')}

IMAGE QUALITY:
- Blur Level: {analysis_data.get('quality', {}).get('blur_level', 'unknown')}
- Compression Quality: {analysis_data.get('quality', {}).get('compression_quality', 'unknown')}
- Edge Density: {analysis_data.get('quality', {}).get('edge_density', 'unknown')}%

TEXT ANALYSIS:
- OCR Confidence: {analysis_data.get('text', {}).get('ocr_confidence', 'unknown')}%
- Text Alignment Consistency: {analysis_data.get('text', {}).get('alignment', 'unknown')}
- Detected Words: {analysis_data.get('text', {}).get('word_count', 'unknown')}

Based on this analysis, provide:
1. Overall risk assessment (LOW/MEDIUM/HIGH)
2. Primary indicators of fraud (if any)
3. Confidence level (LOW/MEDIUM/HIGH)
4. Specific recommendations for verification

Format your response as JSON with keys: risk_assessment, indicators, confidence, recommendations
"""
        return prompt
    
    def generate_fraud_summary(self, risk_score: float, indicators: list) -> dict:
        """
        Generate a fraud summary using Groq LLM
        
        Args:
            risk_score: Calculated fraud risk score (0-100)
            indicators: List of detected fraud indicators
            
        Returns:
            dict: Summary with explanation
        """
        try:
            indicators_text = '\n'.join([f"- {ind}" for ind in indicators]) if indicators else "- No specific indicators"
            
            prompt = f"""Based on the following document analysis results, generate a brief professional summary of the fraud risk assessment:

Risk Score: {risk_score}%
Risk Level: {'HIGH' if risk_score > 70 else 'MEDIUM' if risk_score > 30 else 'LOW'}

Detected Issues:
{indicators_text}

Provide a 2-3 sentence professional assessment suitable for a report. Be concise and factual."""
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.2,
                "max_tokens": 300,
            }
            
            response = requests.post(
                self.api_url,
                json=payload,
                headers=headers,
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                summary = response.json().get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                return {'status': 'success', 'summary': summary}
            else:
                return {'status': 'error', 'message': 'Failed to generate summary'}
                
        except Exception as e:
            logger.error(f"Error generating summary: {str(e)}")
            return {'status': 'error', 'message': str(e)}


def check_groq_health() -> dict:
    """
    Check if Groq API is properly configured and accessible
    
    Returns:
        dict: Health status information
    """
    analyzer = GroqAnalyzer()
    
    is_connected = analyzer.check_connection()
    models = analyzer.get_available_models()
    
    return {
        'status': 'healthy' if is_connected else 'unhealthy',
        'connected': is_connected,
        'available_models': models,
        'configured_model': analyzer.model,
        'api_url': GROQ_API_URL,
        'setup_required': not is_connected,
    }


def initialize_groq() -> bool:
    """
    Initialize and verify Groq API connection
    
    Returns:
        bool: True if Groq is ready, False otherwise
    """
    logger.info("Initializing Groq LLM API...")
    health = check_groq_health()
    
    if health['status'] == 'healthy':
        logger.info(f"✓ Groq API is ready (Model: {health['configured_model']})")
        return True
    else:
        logger.warning("✗ Groq API is not accessible.")
        logger.warning(f"  Get API key: https://console.groq.com")
        logger.warning(f"  Set GROQ_API_KEY in .env file")
        logger.warning(f"  Configured model: {health['configured_model']}")
        return False
