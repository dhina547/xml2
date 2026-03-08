"""
XML Comparison Tool - Flask Backend

Production-ready API for comparing large XML files.
Provides upload, comparison, and result retrieval endpoints.
"""

import os
import json
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.exceptions import RequestEntityTooLarge
import io

from config import DEBUG, SECRET_KEY, UPLOAD_FOLDER, CORS_ORIGINS, PORT, HOST
from utils.file_utils import save_uploaded_file, delete_file, cleanup_session_files, get_file_path
from xml_compare_engine import compare_xml_files

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = SECRET_KEY
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500 MB

# Configure CORS
CORS(app, resources={r"/api/*": {"origins": CORS_ORIGINS.split(',')}})

# Store comparison results in memory (in production, use Redis/database)
comparison_results = {}


@app.before_request
def before_request():
    """Before request hook."""
    # Create uploads folder if it doesn't exist
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.errorhandler(RequestEntityTooLarge)
def handle_large_file(e):
    """Handle file too large errors."""
    return jsonify({
        'success': False,
        'error': 'File too large. Maximum size is 500MB.'
    }), 413


@app.route('/api/health', methods=['GET'])
def health_check():
    """
    Health check endpoint.
    
    Returns:
        JSON with health status
    """
    return jsonify({
        'status': 'healthy',
        'service': 'XML Comparison Tool',
        'version': '1.0.0'
    }), 200


@app.route('/api/compare', methods=['POST'])
def compare():
    """
    Compare two XML files.
    
    Expected form data:
        - file1: First XML file
        - file2: Second XML file
    
    Returns:
        JSON with comparison results including absolute XML and differences
    """
    try:
        # Check files present
        if 'file1' not in request.files or 'file2' not in request.files:
            return jsonify({
                'success': False,
                'error': 'Two XML files required (file1 and file2)'
            }), 400
        
        file1 = request.files['file1']
        file2 = request.files['file2']
        
        # Save uploaded files
        success1, filename1, error1 = save_uploaded_file(file1, UPLOAD_FOLDER)
        if not success1:
            return jsonify({
                'success': False,
                'error': f'File 1 error: {error1}'
            }), 400
        
        success2, filename2, error2 = save_uploaded_file(file2, UPLOAD_FOLDER)
        if not success2:
            delete_file(get_file_path(UPLOAD_FOLDER, filename1))
            return jsonify({
                'success': False,
                'error': f'File 2 error: {error2}'
            }), 400
        
        # Full paths to saved files
        filepath1 = get_file_path(UPLOAD_FOLDER, filename1)
        filepath2 = get_file_path(UPLOAD_FOLDER, filename2)
        
        # Perform comparison
        comparison_result = compare_xml_files(filepath1, filepath2)
        
        # Store result with ID for later retrieval
        result_id = filename1.split('_')[0]  # Use UUID from filename
        comparison_results[result_id] = comparison_result
        
        # Clean up uploaded files
        cleanup_session_files([filepath1, filepath2])
        
        # Return results
        return jsonify({
            'success': True,
            'result_id': result_id,
            'data': comparison_result
        }), 200
        
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': f'XML parsing error: {str(e)}'
        }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Comparison failed: {str(e)}'
        }), 500


@app.route('/api/comparison/<result_id>', methods=['GET'])
def get_comparison(result_id):
    """
    Retrieve previously computed comparison result.
    
    Args:
        result_id: ID of comparison result
    
    Returns:
        JSON with comparison results
    """
    if result_id not in comparison_results:
        return jsonify({
            'success': False,
            'error': 'Comparison result not found'
        }), 404
    
    return jsonify({
        'success': True,
        'data': comparison_results[result_id]
    }), 200


@app.route('/api/report/<result_id>', methods=['GET'])
def download_report(result_id):
    """
    Download comparison report as JSON or TXT.
    
    Query params:
        - format: 'json' or 'txt' (default: json)
    
    Args:
        result_id: ID of comparison result
    
    Returns:
        File download or error
    """
    if result_id not in comparison_results:
        return jsonify({
            'success': False,
            'error': 'Comparison result not found'
        }), 404
    
    result = comparison_results[result_id]
    format_type = request.args.get('format', 'json').lower()
    
    if format_type == 'json':
        # Return as JSON
        output_data = {
            'summary': result['summary'],
            'differences': result['differences']
        }
        
        file_content = json.dumps(output_data, indent=2)
        file_stream = io.BytesIO(file_content.encode('utf-8'))
        
        return send_file(
            file_stream,
            mimetype='application/json',
            as_attachment=True,
            download_name='diff_report.json'
        )
    
    elif format_type == 'txt':
        # Return as human-readable text
        lines = []
        lines.append("XML COMPARISON REPORT")
        lines.append("=" * 80)
        lines.append("")
        
        summary = result['summary']
        lines.append("SUMMARY")
        lines.append("-" * 80)
        lines.append(f"Added:    {summary['added']}")
        lines.append(f"Removed:  {summary['removed']}")
        lines.append(f"Modified: {summary['modified']}")
        lines.append("")
        
        lines.append("DIFFERENCES")
        lines.append("-" * 80)
        
        if result['differences']:
            for diff in result['differences']:
                lines.append(f"\nType: {diff['type'].upper()}")
                lines.append(f"Path: {diff.get('path', 'N/A')}")
                if 'old_value' in diff:
                    lines.append(f"Old:  {diff['old_value']}")
                if 'new_value' in diff:
                    lines.append(f"New:  {diff['new_value']}")
                if 'change' in diff:
                    lines.append(f"Note: {diff['change']}")
        else:
            lines.append("No differences found.")
        
        file_content = "\n".join(lines)
        file_stream = io.BytesIO(file_content.encode('utf-8'))
        
        return send_file(
            file_stream,
            mimetype='text/plain',
            as_attachment=True,
            download_name='diff_report.txt'
        )
    
    else:
        return jsonify({
            'success': False,
            'error': 'Invalid format. Use "json" or "txt"'
        }), 400


@app.route('/api/clear/<result_id>', methods=['DELETE'])
def clear_result(result_id):
    """
    Clear a comparison result from memory.
    
    Args:
        result_id: ID of comparison result to clear
    
    Returns:
        JSON confirmation
    """
    if result_id in comparison_results:
        del comparison_results[result_id]
    
    return jsonify({
        'success': True,
        'message': 'Result cleared'
    }), 200


@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors."""
    return jsonify({
        'success': False,
        'error': 'Endpoint not found'
    }), 404


@app.errorhandler(500)
def internal_error(e):
    """Handle 500 errors."""
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500


if __name__ == '__main__':
    app.run(
        host=HOST,
        port=PORT,
        debug=DEBUG
    )
