"""
ID Document Fraud Detection Service
Main Flask Application
"""
import os
import logging
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
from config import Config, get_config
from modules.image_validator import ImageValidator, save_uploaded_file, ValidationError
from werkzeug.utils import secure_filename

# Initialize Flask app
app = Flask(__name__, template_folder='app/templates', static_folder='app/static')

# Load configuration
config = get_config()
app.config.from_object(config)

# Initialize config
Config.init_app()

# Setup CORS
CORS(app)

# Setup logging
logging.basicConfig(
    level=getattr(logging, app.config['LOG_LEVEL']),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@app.before_request
def log_request():
    """Log incoming requests"""
    logger.debug(f"{request.method} {request.path}")


@app.route('/')
def index():
    """Serve main page"""
    return render_template('index.html')


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'service': 'ID Document Fraud Detection'
    }), 200


@app.route('/api/upload', methods=['POST'])
def upload_image():
    """
    Handle image upload and validation
    
    Returns:
        JSON response with validation results
    """
    try:
        # Check if file is in request
        if 'file' not in request.files:
            logger.warning("No file part in request")
            return jsonify({
                'status': 'error',
                'message': 'No file provided'
            }), 400
        
        file = request.files['file']
        
        # Validate file
        validation_result = ImageValidator.validate_file(file)
        
        if validation_result['status'] != 'valid':
            logger.warning(f"File validation failed: {validation_result['message']}")
            return jsonify({
                'status': 'error',
                'message': validation_result['message']
            }), 400
        
        # Check image quality
        file.seek(0)
        quality_result = ImageValidator.validate_image_quality(file)
        
        # Save file
        file.seek(0)
        file_path = save_uploaded_file(file)
        
        logger.info(f"File uploaded and validated: {validation_result['filename']}")
        
        return jsonify({
            'status': 'success',
            'message': 'File uploaded successfully',
            'file': {
                'name': validation_result['filename'],
                'size_mb': validation_result['file_size_mb'],
                'dimensions': validation_result['dimensions'],
                'format': validation_result['format']
            },
            'quality': quality_result,
            'file_path': file_path
        }), 200
        
    except ValidationError as e:
        logger.error(f"Validation error: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400
    except Exception as e:
        logger.error(f"Unexpected error during upload: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': 'Unexpected error during upload'
        }), 500


@app.route('/api/analyze', methods=['POST'])
def analyze_image():
    """
    Analyze image for fraud detection
    
    Expects:
        JSON with file_path
        
    Returns:
        JSON with analysis results
    """
    try:
        from modules.metadata_extractor import generate_metadata_report
        from modules.visual_analyzer import generate_visual_analysis_report
        from modules.ocr_processor import generate_ocr_report
        from modules.report_generator import compile_analysis_report
        
        data = request.get_json()
        
        if not data or 'file_path' not in data:
            return jsonify({
                'status': 'error',
                'message': 'No file path provided'
            }), 400
        
        file_path = data['file_path']
        
        # Verify file exists
        if not os.path.exists(file_path):
            return jsonify({
                'status': 'error',
                'message': 'File not found'
            }), 404
        
        logger.info(f"Starting analysis for: {file_path}")
        
        # Run all analysis modules
        logger.debug("Extracting metadata...")
        metadata_results = generate_metadata_report(file_path)
        
        logger.debug("Analyzing for visual tampering...")
        visual_results = generate_visual_analysis_report(file_path)
        
        logger.debug("Running OCR analysis...")
        ocr_results = generate_ocr_report(file_path)
        
        # Compile results into report
        logger.debug("Compiling analysis report...")
        report = compile_analysis_report(
            file_path,
            metadata_results,
            visual_results,
            ocr_results
        )
        
        logger.info(f"Analysis complete. Risk level: {report['risk_assessment']['level']}")
        
        return jsonify({
            'status': 'success',
            'document_type': 'ID Document',
            'risk_level': report['risk_assessment']['level'],
            'risk_score': report['risk_assessment']['score'],
            'findings': report['findings'],
            'summary': report['summary'],
            'timestamp': report['metadata']['timestamp']
        }), 200
        
    except Exception as e:
        logger.error(f"Error during analysis: {str(e)}", exc_info=True)
        return jsonify({
            'status': 'error',
            'message': f'Analysis error: {str(e)}'
        }), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'status': 'error',
        'message': 'Resource not found'
    }), 404


@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({
        'status': 'error',
        'message': 'Internal server error'
    }), 500


if __name__ == '__main__':
    logger.info(f"Starting application in {app.config['ENV']} mode")
    logger.info(f"Upload folder: {app.config['UPLOAD_FOLDER']}")
    logger.info(f"Max file size: {app.config['MAX_FILE_SIZE']} bytes")
    
    app.run(
        host='localhost',
        port=5000,
        debug=app.config['DEBUG'],
        use_reloader=True
    )
