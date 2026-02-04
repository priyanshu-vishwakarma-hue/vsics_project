"""
Secure file upload and handling utilities
"""

import os
import uuid
from werkzeug.utils import secure_filename
from flask import current_app
from typing import Tuple, Optional

try:
    import magic
    HAS_MAGIC = True
except ImportError:
    HAS_MAGIC = False


class SecureFileHandler:
    """Secure file upload handler with content validation"""
    
    # Allowed MIME types and their corresponding extensions
    ALLOWED_TYPES = {
        'image/jpeg': ['.jpg', '.jpeg'],
        'image/png': ['.png'],
        'image/gif': ['.gif'],
        'image/webp': ['.webp'],
        'video/mp4': ['.mp4'],
        'video/quicktime': ['.mov'],
        'video/x-msvideo': ['.avi'],
        'application/pdf': ['.pdf'],
        'text/plain': ['.txt'],
        'application/msword': ['.doc'],
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx']
    }
    
    # Maximum file sizes by type (in bytes)
    MAX_SIZES = {
        'image': 10 * 1024 * 1024,  # 10MB for images
        'video': 100 * 1024 * 1024,  # 100MB for videos
        'document': 5 * 1024 * 1024,  # 5MB for documents
    }
    
    def __init__(self, upload_folder: str = None):
        self.upload_folder = upload_folder or current_app.config.get('UPLOAD_FOLDER')
        if not os.path.exists(self.upload_folder):
            os.makedirs(self.upload_folder, mode=0o755)
    
    def validate_file(self, file) -> Tuple[bool, str]:
        """
        Validate uploaded file for security and content type
        
        Returns:
            Tuple[bool, str]: (is_valid, error_message)
        """
        if not file or file.filename == '':
            return False, "No file selected"
        
        # Check file size
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)  # Reset file pointer
        
        if file_size == 0:
            return False, "File is empty"
        
        if file_size > current_app.config.get('MAX_CONTENT_LENGTH', 100 * 1024 * 1024):
            return False, f"File size ({file_size} bytes) exceeds maximum allowed size"
        
        # Validate file extension
        filename = secure_filename(file.filename)
        if '.' not in filename:
            return False, "File must have an extension"
        
        file_ext = '.' + filename.rsplit('.', 1)[1].lower()
        
        # Read file content to determine MIME type
        file_content = file.read(1024)  # Read first 1KB for MIME detection
        file.seek(0)  # Reset file pointer
        
        if HAS_MAGIC:
            try:
                mime_type = magic.from_buffer(file_content, mime=True)
            except Exception as e:
                return False, f"Could not determine file type: {str(e)}"
        else:
            # Fallback: use file extension to guess MIME type
            mime_type = self._guess_mime_type_from_extension(file_ext)
            if not mime_type:
                return False, "Could not determine file type (python-magic not available)"
        
        # Validate MIME type and extension match
        if mime_type not in self.ALLOWED_TYPES:
            return False, f"File type '{mime_type}' is not allowed"
        
        if file_ext not in self.ALLOWED_TYPES[mime_type]:
            return False, f"File extension '{file_ext}' does not match content type '{mime_type}'"
        
        # Check file size limits by category
        file_category = self._get_file_category(mime_type)
        max_size = self.MAX_SIZES.get(file_category, 5 * 1024 * 1024)
        
        if file_size > max_size:
            return False, f"File size exceeds maximum allowed for {file_category} files ({max_size} bytes)"
        
        return True, "File is valid"
    
    def save_file(self, file, subfolder: str = None, user_id: int = None) -> Tuple[bool, str, Optional[dict]]:
        """
        Save file securely with validation
        
        Args:
            file: Uploaded file object
            subfolder: Optional subfolder within upload directory
            user_id: User ID for audit trail
        
        Returns:
            Tuple[bool, str, Optional[dict]]: (success, message, file_info)
        """
        # Validate file first
        is_valid, error_msg = self.validate_file(file)
        if not is_valid:
            return False, error_msg, None
        
        try:
            # Generate secure filename
            original_filename = secure_filename(file.filename)
            file_ext = '.' + original_filename.rsplit('.', 1)[1].lower()
            unique_filename = f"{uuid.uuid4().hex}{file_ext}"
            
            # Create directory structure
            save_dir = self.upload_folder
            if subfolder:
                save_dir = os.path.join(save_dir, subfolder)
                os.makedirs(save_dir, mode=0o755, exist_ok=True)
            
            # Save file
            file_path = os.path.join(save_dir, unique_filename)
            file.save(file_path)
            
            # Set secure file permissions
            os.chmod(file_path, 0o644)
            
            # Get file info
            file_size = os.path.getsize(file_path)
            if HAS_MAGIC:
                mime_type = magic.from_file(file_path, mime=True)
            else:
                file_ext = '.' + original_filename.rsplit('.', 1)[1].lower()
                mime_type = self._guess_mime_type_from_extension(file_ext)
            
            file_info = {
                'original_filename': original_filename,
                'stored_filename': unique_filename,
                'file_path': file_path,
                'relative_path': os.path.relpath(file_path, self.upload_folder),
                'file_size': file_size,
                'mime_type': mime_type,
                'file_category': self._get_file_category(mime_type)
            }
            
            return True, "File saved successfully", file_info
            
        except Exception as e:
            return False, f"Error saving file: {str(e)}", None
    
    def delete_file(self, file_path: str) -> Tuple[bool, str]:
        """
        Securely delete a file
        
        Args:
            file_path: Path to file to delete
        
        Returns:
            Tuple[bool, str]: (success, message)
        """
        try:
            # Ensure file is within upload directory (prevent path traversal)
            abs_file_path = os.path.abspath(file_path)
            abs_upload_folder = os.path.abspath(self.upload_folder)
            
            if not abs_file_path.startswith(abs_upload_folder):
                return False, "Invalid file path"
            
            if os.path.exists(abs_file_path):
                os.remove(abs_file_path)
                return True, "File deleted successfully"
            else:
                return False, "File not found"
                
        except Exception as e:
            return False, f"Error deleting file: {str(e)}"
    
    def _get_file_category(self, mime_type: str) -> str:
        """Get file category based on MIME type"""
        if mime_type.startswith('image/'):
            return 'image'
        elif mime_type.startswith('video/'):
            return 'video'
        else:
            return 'document'
    
    def _guess_mime_type_from_extension(self, file_ext: str) -> Optional[str]:
        """Guess MIME type from file extension (fallback when python-magic is not available)"""
        ext_to_mime = {
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.gif': 'image/gif',
            '.webp': 'image/webp',
            '.mp4': 'video/mp4',
            '.mov': 'video/quicktime',
            '.avi': 'video/x-msvideo',
            '.pdf': 'application/pdf',
            '.txt': 'text/plain',
            '.doc': 'application/msword',
            '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        }
        return ext_to_mime.get(file_ext.lower())
    
    def scan_for_malware(self, file_path: str) -> Tuple[bool, str]:
        """
        Scan file for malware (placeholder for ClamAV integration)
        
        Args:
            file_path: Path to file to scan
        
        Returns:
            Tuple[bool, str]: (is_clean, message)
        """
        # TODO: Integrate with ClamAV or similar antivirus
        # For now, perform basic checks
        
        try:
            # Check file size (extremely large files might be suspicious)
            file_size = os.path.getsize(file_path)
            if file_size > 500 * 1024 * 1024:  # 500MB
                return False, "File size is suspiciously large"
            
            # Check for suspicious file patterns
            with open(file_path, 'rb') as f:
                content = f.read(1024)  # Read first 1KB
                
                # Check for executable signatures
                suspicious_signatures = [
                    b'\x4d\x5a',  # PE executable
                    b'\x7f\x45\x4c\x46',  # ELF executable
                    b'\xca\xfe\xba\xbe',  # Mach-O executable
                ]
                
                for sig in suspicious_signatures:
                    if content.startswith(sig):
                        return False, "File contains executable code"
            
            return True, "File appears clean"
            
        except Exception as e:
            return False, f"Error scanning file: {str(e)}"