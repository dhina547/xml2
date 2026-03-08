"""
File Utilities

Handles file operations including upload, validation, and cleanup.
"""

import os
import uuid
from pathlib import Path
from typing import Tuple
from werkzeug.utils import secure_filename


ALLOWED_EXTENSIONS = {'xml'}
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500 MB


def allowed_file(filename: str) -> bool:
    """
    Check if file has allowed extension.
    
    Args:
        filename: Name of file to check
        
    Returns:
        True if file extension is allowed
    """
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def validate_file_size(file_size: int) -> bool:
    """
    Validate file size doesn't exceed maximum.
    
    Args:
        file_size: Size of file in bytes
        
    Returns:
        True if file size is within limits
    """
    return file_size <= MAX_FILE_SIZE


def generate_unique_filename(original_filename: str) -> str:
    """
    Generate unique filename to avoid collisions.
    
    Args:
        original_filename: Original filename
        
    Returns:
        Unique filename with original extension
    """
    ext = original_filename.rsplit('.', 1)[1].lower()
    unique_id = str(uuid.uuid4())[:8]
    return f"{unique_id}_{secure_filename(original_filename)}"


def save_uploaded_file(file, upload_folder: str) -> Tuple[bool, str, str]:
    """
    Save uploaded file securely.
    
    Args:
        file: File object from request
        upload_folder: Path to uploads directory
        
    Returns:
        Tuple of (success, filename, error_message)
    """
    if not file or file.filename == '':
        return False, '', 'No file selected'
    
    if not allowed_file(file.filename):
        return False, '', 'Only XML files allowed'
    
    if file.content_length and not validate_file_size(file.content_length):
        return False, '', f'File too large (max {MAX_FILE_SIZE / 1024 / 1024}MB)'
    
    # Create uploads directory if it doesn't exist
    Path(upload_folder).mkdir(parents=True, exist_ok=True)
    
    # Generate unique filename
    filename = generate_unique_filename(file.filename)
    filepath = os.path.join(upload_folder, filename)
    
    try:
        file.save(filepath)
        return True, filename, ''
    except Exception as e:
        return False, '', f'Failed to save file: {str(e)}'


def delete_file(filepath: str) -> None:
    """
    Delete file safely.
    
    Args:
        filepath: Path to file to delete
    """
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
    except Exception:
        pass  # Silently fail if file can't be deleted


def get_file_path(uploads_folder: str, filename: str) -> str:
    """
    Get full path to uploaded file.
    
    Args:
        uploads_folder: Path to uploads directory
        filename: Name of file
        
    Returns:
        Full path to file
    """
    return os.path.join(uploads_folder, secure_filename(filename))


def cleanup_session_files(file_paths: list) -> None:
    """
    Clean up multiple uploaded files.
    
    Args:
        file_paths: List of file paths to delete
    """
    for filepath in file_paths:
        delete_file(filepath)
