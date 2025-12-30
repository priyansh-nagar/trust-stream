"""
API Routes for DeepFake Detector
RESTful API endpoints for integration
"""

import os
import json
import uuid
import time
from datetime import datetime
from flask import Blueprint, request, jsonify, send_file
from werkzeug.utils import secure_filename

# Create blueprint
api_bp = Blueprint('api', __name__, url_prefix='/api/v1')

# Configure upload folder
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), '..', 'uploads', 'api')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'webp', 'mp4', 'avi', 'mov'}


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def get_user_by_api_key(api_key):
    """Get user from API key"""
    from database import get_user_by_api_key as db_get_user
    return db_get_user(api_key)


def require_api_key(f):
    """Decorator to require API key authentication"""
    def decorated(*args, **kwargs):
        api_key = request.headers.get('X-API-Key') or request.args.get('api_key')
        
        if not api_key:
            return jsonify({
                'error': 'API key required',
                'message': 'Please provide your API key in the X-API-Key header or api_key query parameter'
            }), 401
        
        user = get_user_by_api_key(api_key)
        
        if not user:
            return jsonify({
                'error': 'Invalid API key',
                'message': 'The provided API key is not valid'
            }), 401
        
        # Convert User object to dictionary for consistent access
        request.api_user = user.to_dict() if hasattr(user, 'to_dict') else user
        return f(*args, **kwargs)
    
    decorated.__name__ = f.__name__
    return decorated


@api_bp.route('/docs', methods=['GET'])
def api_docs():
    """API documentation endpoint"""
    return jsonify({
        'name': 'DeepFake Detector API',
        'version': '1.0.0',
        'description': 'AI-powered API for detecting deepfakes and AI-generated images',
        'endpoints': {
            'POST /analyze': {
                'description': 'Analyze an image or video for AI manipulation',
                'authentication': 'API Key (X-API-Key header)',
                'input': 'Multipart form data with file field',
                'output': {
                    'result': 'String: authentic, synthetic, manipulated, or uncertain',
                    'confidenceScore': 'Number: 0-100',
                    'authenticScore': 'Number: 0-100',
                    'syntheticScore': 'Number: 0-100',
                    'manipulationScore': 'Number: 0-100',
                    'artifactsDetected': 'Array of detected artifacts',
                    'metadata': 'Object with analysis metadata'
                }
            },
            'POST /analyze/batch': {
                'description': 'Analyze multiple files at once (max 10)',
                'authentication': 'API Key (X-API-Key header)',
                'input': 'Multipart form data with files array',
                'output': {
                    'totalFiles': 'Number of files analyzed',
                    'results': 'Array of individual results'
                }
            },
            'GET /analysis/<id>': {
                'description': 'Get analysis result by ID',
                'authentication': 'API Key (X-API-Key header)',
                'output': 'Full analysis result object'
            },
            'GET /health': {
                'description': 'Check API health status',
                'authentication': 'None',
                'output': 'Health status object'
            }
        },
        'examples': {
            'curl': 'curl -X POST http://localhost:8501/api/v1/analyze -H "X-API-Key: YOUR_API_KEY" -F "file=@image.jpg"'
        }
    })


@api_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'version': '1.0.0',
        'services': {
            'api': 'operational',
            'detection': 'operational',
            'database': 'operational'
        }
    })


@api_bp.route('/analyze', methods=['POST'])
@require_api_key
def analyze():
    """Analyze a single image or video"""
    start_time = time.time()
    
    # Check if file was uploaded
    if 'file' not in request.files:
        return jsonify({
            'error': 'No file uploaded',
            'message': 'Please provide a file in the request'
        }), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({
            'error': 'No file selected',
            'message': 'Please select a file to analyze'
        }), 400
    
    if not allowed_file(file.filename):
        return jsonify({
            'error': 'Invalid file type',
            'message': 'Only images (JPEG, PNG, BMP, WebP) and videos (MP4, AVI, MOV) are allowed'
        }), 400
    
    try:
        # Save uploaded file
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4()}_{filename}"
        file_path = os.path.join(UPLOAD_FOLDER, unique_filename)
        file.save(file_path)
        
        # Determine file type
        is_video = filename.lower().endswith(('.mp4', '.avi', '.mov', '.mkv'))
        
        # Import detection service
        from services.detection import detector
        
        # Analyze file
        if is_video:
            result = detector.analyze_video(file_path, filename)
        else:
            result = detector.analyze_image(file_path, filename)
        
        # Calculate processing time
        processing_time = int((time.time() - start_time) * 1000)
        
        # Log API usage
        from database import log_api_usage
        log_api_usage(
            request.api_user.get('api_key'),
            '/analyze',
            {'filename': filename, 'file_type': 'video' if is_video else 'image'},
            200,
            processing_time
        )
        
        # Clean up uploaded file
        os.remove(file_path)
        
        # Convert result to dictionary for consistent access
        result_dict = result.to_dict() if hasattr(result, 'to_dict') else result
        
        # Return result
        response = {
            'success': True,
            'analysisId': result_dict.get('analysis_id'),
            'result': result_dict.get('result'),
            'confidenceScore': result_dict.get('confidence_score'),
            'authenticScore': result_dict.get('authentic_score'),
            'syntheticScore': result_dict.get('synthetic_score'),
            'manipulationScore': result_dict.get('manipulation_score'),
            'artifactsDetected': result_dict.get('artifacts_detected', []),
            'metadata': result_dict.get('metadata', {}),
            'processingTime': processing_time
        }
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({
            'error': 'Analysis failed',
            'message': str(e)
        }), 500


@api_bp.route('/analyze/batch', methods=['POST'])
@require_api_key
def analyze_batch():
    """Analyze multiple files at once"""
    start_time = time.time()
    
    # Check if files were uploaded
    if 'files' not in request.files:
        return jsonify({
            'error': 'No files uploaded',
            'message': 'Please provide files in the request'
        }), 400
    
    files = request.files.getlist('files')
    
    if len(files) == 0:
        return jsonify({
            'error': 'No files selected',
            'message': 'Please select files to analyze'
        }), 400
    
    if len(files) > 10:
        return jsonify({
            'error': 'Too many files',
            'message': 'Maximum 10 files per batch request'
        }), 400
    
    try:
        # Import detection service
        from services.detection import detector
        
        results = []
        analysis_ids = []
        
        for file in files:
            if file.filename == '' or not allowed_file(file.filename):
                continue
            
            # Save uploaded file
            filename = secure_filename(file.filename)
            unique_filename = f"{uuid.uuid4()}_{filename}"
            file_path = os.path.join(UPLOAD_FOLDER, unique_filename)
            file.save(file_path)
            
            # Determine file type
            is_video = filename.lower().endswith(('.mp4', '.avi', '.mov', '.mkv'))
            
            # Analyze file
            if is_video:
                result = detector.analyze_video(file_path, filename)
            else:
                result = detector.analyze_image(file_path, filename)
            
            # Clean up
            os.remove(file_path)
            
            # Convert result to dictionary for consistent access
            result_dict = result.to_dict() if hasattr(result, 'to_dict') else result
            
            results.append({
                'fileName': filename,
                'analysisId': result_dict.get('analysis_id'),
                'result': result_dict.get('result'),
                'confidenceScore': result_dict.get('confidence_score'),
                'success': result_dict.get('success', True)
            })
            analysis_ids.append(result_dict.get('analysis_id'))
        
        total_time = int((time.time() - start_time) * 1000)
        
        # Log API usage
        from database import log_api_usage
        log_api_usage(
            request.api_user.get('api_key'),
            '/analyze/batch',
            {'fileCount': len(results)},
            200,
            total_time
        )
        
        return jsonify({
            'success': True,
            'totalFiles': len(results),
            'totalTime': total_time,
            'results': results,
            'analysisIds': analysis_ids
        })
        
    except Exception as e:
        return jsonify({
            'error': 'Batch analysis failed',
            'message': str(e)
        }), 500


@api_bp.route('/analysis/<analysis_id>', methods=['GET'])
@require_api_key
def get_analysis(analysis_id):
    """Get analysis result by ID"""
    try:
        from database import get_analysis_by_id
        
        analysis = get_analysis_by_id(analysis_id)
        
        if not analysis:
            return jsonify({
                'error': 'Analysis not found',
                'message': 'No analysis found with the provided ID'
            }), 404
        
        # Check if user has access (optional: verify ownership)
        # For now, we return the analysis
        
        return jsonify({
            'analysisId': analysis.get('id'),
            'fileName': analysis.get('file_name'),
            'fileType': analysis.get('file_type'),
            'analysisType': analysis.get('analysis_type'),
            'result': analysis.get('result'),
            'confidenceScore': analysis.get('confidence_score'),
            'authenticScore': analysis.get('authentic_score'),
            'syntheticScore': analysis.get('synthetic_score'),
            'manipulationScore': analysis.get('manipulation_score'),
            'artifactsDetected': analysis.get('artifacts_detected', []),
            'metadata': analysis.get('metadata', {}),
            'processingTime': analysis.get('processing_time'),
            'status': analysis.get('status'),
            'createdAt': analysis.get('created_at')
        })
        
    except Exception as e:
        return jsonify({
            'error': 'Retrieval failed',
            'message': str(e)
        }), 500


@api_bp.route('/stats', methods=['GET'])
@require_api_key
def get_stats():
    """Get platform statistics"""
    try:
        from database import get_statistics
        
        stats = get_statistics()
        
        return jsonify({
            'totalAnalyses': stats.get('total_analyses', 0),
            'todayAnalyses': stats.get('today_analyses', 0),
            'authenticCount': stats.get('authentic_count', 0),
            'syntheticCount': stats.get('synthetic_count', 0),
            'authenticPercentage': stats.get('authentic_percentage', 0),
            'syntheticPercentage': stats.get('synthetic_percentage', 0)
        })
        
    except Exception as e:
        return jsonify({
            'error': 'Stats retrieval failed',
            'message': str(e)
        }), 500
