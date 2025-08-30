"""
File management utilities for media handling
"""

import os
import tempfile
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import shutil

from PIL import Image
import cv2


@dataclass
class MediaFile:
    """Represents a media file with metadata"""
    
    id: str
    name: str
    path: str
    type: str
    size: int
    mime_type: Optional[str] = None
    dimensions: Optional[tuple] = None
    duration: Optional[float] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class FileManager:
    """Manages file operations for media content"""
    
    def __init__(self, base_dir: Optional[str] = None):
        """
        Initialize file manager
        
        Args:
            base_dir: Base directory for file operations (defaults to temp)
        """
        self.base_dir = Path(base_dir) if base_dir else Path(tempfile.gettempdir()) / "kevgen_mcp"
        self.base_dir.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories
        self.uploads_dir = self.base_dir / "uploads"
        self.generated_dir = self.base_dir / "generated"
        self.temp_dir = self.base_dir / "temp"
        
        for dir_path in [self.uploads_dir, self.generated_dir, self.temp_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)
    
    def save_uploaded_file(self, file_data: bytes, filename: str, file_type: str) -> MediaFile:
        """
        Save an uploaded file and return MediaFile object
        
        Args:
            file_data: Raw file data
            filename: Original filename
            file_type: MIME type
            
        Returns:
            MediaFile object with metadata
        """
        # Generate unique ID and filename
        file_id = str(uuid.uuid4())
        file_extension = Path(filename).suffix
        unique_filename = f"{file_id}{file_extension}"
        file_path = self.uploads_dir / unique_filename
        
        # Save file
        with open(file_path, 'wb') as f:
            f.write(file_data)
        
        # Extract metadata
        metadata = self._extract_metadata(file_path, file_type)
        
        return MediaFile(
            id=file_id,
            name=filename,
            path=str(file_path),
            type=self._get_media_type(file_type),
            size=len(file_data),
            mime_type=file_type,
            dimensions=metadata.get("dimensions"),
            duration=metadata.get("duration"),
            metadata=metadata
        )
    
    def save_generated_content(self, 
                             content: Union[bytes, str], 
                             filename: str, 
                             media_type: str,
                             metadata: Optional[Dict[str, Any]] = None) -> MediaFile:
        """
        Save generated content and return MediaFile object
        
        Args:
            content: Generated content (bytes or base64 string)
            filename: Desired filename
            media_type: Type of media (image, video, audio)
            metadata: Optional metadata dictionary
            
        Returns:
            MediaFile object
        """
        # Generate unique ID and filename
        file_id = str(uuid.uuid4())
        file_extension = Path(filename).suffix
        unique_filename = f"{file_id}_{filename}" if not file_extension else f"{file_id}{file_extension}"
        file_path = self.generated_dir / unique_filename
        
        # Handle different content types
        if isinstance(content, str):
            # Assume base64 encoded
            import base64
            content = base64.b64decode(content)
        
        # Save content
        with open(file_path, 'wb') as f:
            f.write(content)
        
        # Extract metadata if not provided
        if metadata is None:
            metadata = self._extract_metadata(file_path, media_type)
        
        return MediaFile(
            id=file_id,
            name=filename,
            path=str(file_path),
            type=media_type,
            size=len(content),
            mime_type=self._get_mime_type(media_type, file_extension),
            dimensions=metadata.get("dimensions"),
            duration=metadata.get("duration"),
            metadata=metadata or {}
        )
    
    def get_file_url(self, media_file: MediaFile) -> str:
        """
        Get URL for accessing a media file
        
        Args:
            media_file: MediaFile object
            
        Returns:
            File URL or path
        """
        # For now, return file path
        # In production, this would return a proper URL
        return media_file.path
    
    def delete_file(self, media_file: MediaFile) -> bool:
        """
        Delete a media file
        
        Args:
            media_file: MediaFile to delete
            
        Returns:
            True if successful, False otherwise
        """
        try:
            file_path = Path(media_file.path)
            if file_path.exists():
                file_path.unlink()
                return True
            return False
        except Exception:
            return False
    
    def create_temp_file(self, extension: str = "") -> Path:
        """
        Create a temporary file path
        
        Args:
            extension: File extension (with or without dot)
            
        Returns:
            Path to temporary file
        """
        if extension and not extension.startswith('.'):
            extension = f'.{extension}'
        
        temp_id = str(uuid.uuid4())
        temp_filename = f"temp_{temp_id}{extension}"
        return self.temp_dir / temp_filename
    
    def cleanup_temp_files(self, max_age_hours: int = 24):
        """
        Clean up temporary files older than max_age_hours
        
        Args:
            max_age_hours: Maximum age in hours before deletion
        """
        import time
        
        current_time = time.time()
        max_age_seconds = max_age_hours * 3600
        
        for temp_file in self.temp_dir.glob("*"):
            if temp_file.is_file():
                file_age = current_time - temp_file.stat().st_mtime
                if file_age > max_age_seconds:
                    try:
                        temp_file.unlink()
                    except Exception:
                        pass  # Ignore errors during cleanup
    
    def get_storage_usage(self) -> Dict[str, int]:
        """
        Get storage usage statistics
        
        Returns:
            Dictionary with storage usage in bytes
        """
        def get_dir_size(directory: Path) -> int:
            total_size = 0
            if directory.exists():
                for file_path in directory.rglob("*"):
                    if file_path.is_file():
                        total_size += file_path.stat().st_size
            return total_size
        
        return {
            "uploads": get_dir_size(self.uploads_dir),
            "generated": get_dir_size(self.generated_dir),
            "temp": get_dir_size(self.temp_dir),
            "total": get_dir_size(self.base_dir)
        }
    
    def _extract_metadata(self, file_path: Path, file_type: str) -> Dict[str, Any]:
        """Extract metadata from a media file"""
        
        metadata = {}
        
        try:
            if file_type.startswith('image/'):
                metadata.update(self._extract_image_metadata(file_path))
            elif file_type.startswith('video/'):
                metadata.update(self._extract_video_metadata(file_path))
            elif file_type.startswith('audio/'):
                metadata.update(self._extract_audio_metadata(file_path))
        except Exception:
            pass  # Ignore metadata extraction errors
        
        return metadata
    
    def _extract_image_metadata(self, file_path: Path) -> Dict[str, Any]:
        """Extract image metadata"""
        
        metadata = {}
        
        try:
            with Image.open(file_path) as img:
                metadata["dimensions"] = img.size
                metadata["format"] = img.format
                metadata["mode"] = img.mode
                
                # Extract EXIF data if available
                if hasattr(img, '_getexif') and img._getexif():
                    metadata["exif"] = img._getexif()
        except Exception:
            pass
        
        return metadata
    
    def _extract_video_metadata(self, file_path: Path) -> Dict[str, Any]:
        """Extract video metadata"""
        
        metadata = {}
        
        try:
            cap = cv2.VideoCapture(str(file_path))
            if cap.isOpened():
                # Get video properties
                frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                fps = cap.get(cv2.CAP_PROP_FPS)
                width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                
                metadata["dimensions"] = (width, height)
                metadata["fps"] = fps
                metadata["frame_count"] = frame_count
                
                if fps > 0:
                    metadata["duration"] = frame_count / fps
                
                cap.release()
        except Exception:
            pass
        
        return metadata
    
    def _extract_audio_metadata(self, file_path: Path) -> Dict[str, Any]:
        """Extract audio metadata"""
        
        metadata = {}
        
        try:
            # Use librosa if available
            import librosa
            
            duration = librosa.get_duration(path=str(file_path))
            sr = librosa.get_samplerate(str(file_path))
            
            metadata["duration"] = duration
            metadata["sample_rate"] = sr
            
        except ImportError:
            pass  # librosa not available
        except Exception:
            pass
        
        return metadata
    
    def _get_media_type(self, mime_type: str) -> str:
        """Determine media type from MIME type"""
        
        if mime_type.startswith('image/'):
            return 'image'
        elif mime_type.startswith('video/'):
            return 'video'
        elif mime_type.startswith('audio/'):
            return 'audio'
        else:
            return 'unknown'
    
    def _get_mime_type(self, media_type: str, extension: str) -> str:
        """Get MIME type from media type and extension"""
        
        mime_types = {
            'image': {
                '.jpg': 'image/jpeg',
                '.jpeg': 'image/jpeg', 
                '.png': 'image/png',
                '.gif': 'image/gif',
                '.webp': 'image/webp'
            },
            'video': {
                '.mp4': 'video/mp4',
                '.mov': 'video/quicktime',
                '.avi': 'video/x-msvideo',
                '.mkv': 'video/x-matroska'
            },
            'audio': {
                '.mp3': 'audio/mpeg',
                '.wav': 'audio/wav',
                '.flac': 'audio/flac',
                '.aac': 'audio/aac'
            }
        }
        
        extension = extension.lower()
        return mime_types.get(media_type, {}).get(extension, 'application/octet-stream')
    
    def copy_file(self, source: Union[str, Path], destination: Union[str, Path]) -> bool:
        """
        Copy a file from source to destination
        
        Args:
            source: Source file path
            destination: Destination file path
            
        Returns:
            True if successful, False otherwise
        """
        try:
            shutil.copy2(str(source), str(destination))
            return True
        except Exception:
            return False
    
    def move_file(self, source: Union[str, Path], destination: Union[str, Path]) -> bool:
        """
        Move a file from source to destination
        
        Args:
            source: Source file path
            destination: Destination file path
            
        Returns:
            True if successful, False otherwise
        """
        try:
            shutil.move(str(source), str(destination))
            return True
        except Exception:
            return False