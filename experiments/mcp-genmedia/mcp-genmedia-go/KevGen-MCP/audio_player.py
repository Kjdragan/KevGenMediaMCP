"""
Audio Player Module for KevGen-MCP

Handles downloading and playing audio files from Google Cloud Storage.
Supports both local playback and web-based streaming.
"""

import os
import tempfile
import logging
from typing import Optional, List, Dict, Any
from pathlib import Path
import subprocess
import json
from datetime import datetime

from google.cloud import storage
from google.api_core import exceptions as gcs_exceptions
import requests

logger = logging.getLogger(__name__)


class AudioPlayer:
    """Handles audio playback from Google Cloud Storage."""
    
    def __init__(self, bucket_name: str, project_id: str):
        """
        Initialize the AudioPlayer.
        
        Args:
            bucket_name: Name of the GCS bucket containing audio files
            project_id: Google Cloud project ID
        """
        self.bucket_name = bucket_name
        self.project_id = project_id
        self.temp_dir = Path(tempfile.gettempdir()) / "kevgen_audio"
        self.temp_dir.mkdir(exist_ok=True)
        
        # Initialize GCS client
        try:
            self.storage_client = storage.Client(project=project_id)
            self.bucket = self.storage_client.bucket(bucket_name)
            logger.info(f"Initialized AudioPlayer for bucket: {bucket_name}")
        except Exception as e:
            logger.error(f"Failed to initialize GCS client: {e}")
            raise
    
    def list_audio_files(self, prefix: str = "", limit: int = 50) -> List[Dict[str, Any]]:
        """
        List audio files in the GCS bucket.
        
        Args:
            prefix: Filter files by prefix (e.g., "lyria_output_")
            limit: Maximum number of files to return
            
        Returns:
            List of dictionaries containing file metadata
        """
        try:
            blobs = self.bucket.list_blobs(prefix=prefix, max_results=limit)
            audio_files = []
            
            for blob in blobs:
                # Filter for audio files
                if any(blob.name.lower().endswith(ext) for ext in ['.wav', '.mp3', '.flac', '.aac', '.m4a']):
                    file_info = {
                        'name': blob.name,
                        'size': blob.size,
                        'created': blob.time_created.isoformat() if blob.time_created else None,
                        'updated': blob.updated.isoformat() if blob.updated else None,
                        'content_type': blob.content_type,
                        'gcs_uri': f"gs://{self.bucket_name}/{blob.name}",
                        'public_url': None
                    }
                    
                    # Try to get public URL if blob is publicly accessible
                    try:
                        file_info['public_url'] = blob.public_url
                    except:
                        pass
                    
                    audio_files.append(file_info)
            
            logger.info(f"Found {len(audio_files)} audio files")
            return audio_files
            
        except Exception as e:
            logger.error(f"Failed to list audio files: {e}")
            return []
    
    def download_audio_file(self, blob_name: str, local_path: Optional[str] = None) -> Optional[str]:
        """
        Download an audio file from GCS to local storage.
        
        Args:
            blob_name: Name of the blob in GCS
            local_path: Local path to save the file (optional)
            
        Returns:
            Path to the downloaded file, or None if failed
        """
        try:
            blob = self.bucket.blob(blob_name)
            
            if not blob.exists():
                logger.error(f"Blob {blob_name} does not exist")
                return None
            
            if local_path is None:
                # Generate a temporary file path
                file_ext = Path(blob_name).suffix or '.wav'
                local_path = self.temp_dir / f"downloaded_{datetime.now().strftime('%Y%m%d_%H%M%S')}{file_ext}"
            
            local_path = Path(local_path)
            local_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Download the file
            blob.download_to_filename(str(local_path))
            logger.info(f"Downloaded {blob_name} to {local_path}")
            
            return str(local_path)
            
        except gcs_exceptions.NotFound:
            logger.error(f"File {blob_name} not found in bucket {self.bucket_name}")
            return None
        except Exception as e:
            logger.error(f"Failed to download {blob_name}: {e}")
            return None
    
    def play_audio_local(self, file_path: str) -> bool:
        """
        Play audio file using system audio player.
        
        Args:
            file_path: Path to the audio file
            
        Returns:
            True if playback started successfully, False otherwise
        """
        try:
            file_path = Path(file_path)
            if not file_path.exists():
                logger.error(f"Audio file not found: {file_path}")
                return False
            
            # Try different audio players based on the system
            players = []
            
            # Linux audio players
            if os.name == 'posix':
                players = ['paplay', 'aplay', 'mpv', 'vlc', 'mplayer', 'ffplay']
            # macOS audio players
            elif os.name == 'darwin':
                players = ['afplay', 'mpv', 'vlc', 'mplayer']
            # Windows audio players
            elif os.name == 'nt':
                players = ['start', 'vlc', 'mplayer']
            
            for player in players:
                try:
                    if player == 'start':  # Windows
                        subprocess.Popen(['start', str(file_path)], shell=True)
                    elif player in ['paplay', 'aplay']:  # Linux ALSA/PulseAudio
                        subprocess.Popen([player, str(file_path)])
                    else:  # Other players
                        subprocess.Popen([player, str(file_path)], 
                                       stdout=subprocess.DEVNULL, 
                                       stderr=subprocess.DEVNULL)
                    
                    logger.info(f"Started playback with {player}: {file_path}")
                    return True
                    
                except FileNotFoundError:
                    continue
                except Exception as e:
                    logger.warning(f"Failed to use {player}: {e}")
                    continue
            
            logger.error("No suitable audio player found")
            return False
            
        except Exception as e:
            logger.error(f"Failed to play audio: {e}")
            return False
    
    def play_from_gcs(self, blob_name: str) -> bool:
        """
        Download and play an audio file from GCS.
        
        Args:
            blob_name: Name of the blob in GCS
            
        Returns:
            True if playback started successfully, False otherwise
        """
        try:
            # Download the file
            local_path = self.download_audio_file(blob_name)
            if not local_path:
                return False
            
            # Play the file
            success = self.play_audio_local(local_path)
            
            # Clean up temporary file after a delay (optional)
            # You might want to keep files for repeated playback
            
            return success
            
        except Exception as e:
            logger.error(f"Failed to play from GCS: {e}")
            return False
    
    def get_signed_url(self, blob_name: str, expiration_minutes: int = 60) -> Optional[str]:
        """
        Generate a signed URL for streaming audio without downloading.
        
        Args:
            blob_name: Name of the blob in GCS
            expiration_minutes: URL expiration time in minutes
            
        Returns:
            Signed URL string, or None if failed
        """
        try:
            blob = self.bucket.blob(blob_name)
            
            if not blob.exists():
                logger.error(f"Blob {blob_name} does not exist")
                return None
            
            from datetime import timedelta
            url = blob.generate_signed_url(
                version="v4",
                expiration=timedelta(minutes=expiration_minutes),
                method="GET"
            )
            
            logger.info(f"Generated signed URL for {blob_name}")
            return url
            
        except Exception as e:
            logger.error(f"Failed to generate signed URL: {e}")
            return None
    
    def cleanup_temp_files(self, older_than_hours: int = 24):
        """
        Clean up temporary audio files older than specified hours.
        
        Args:
            older_than_hours: Remove files older than this many hours
        """
        try:
            from datetime import datetime, timedelta
            cutoff_time = datetime.now() - timedelta(hours=older_than_hours)
            
            removed_count = 0
            for file_path in self.temp_dir.glob("*"):
                if file_path.is_file():
                    file_time = datetime.fromtimestamp(file_path.stat().st_mtime)
                    if file_time < cutoff_time:
                        file_path.unlink()
                        removed_count += 1
            
            logger.info(f"Cleaned up {removed_count} temporary audio files")
            
        except Exception as e:
            logger.error(f"Failed to cleanup temp files: {e}")


def create_audio_player() -> AudioPlayer:
    """Create an AudioPlayer instance using environment variables."""
    from dotenv import load_dotenv
    load_dotenv()
    
    bucket_name = os.getenv("GENMEDIA_BUCKET", "kd-adk-deployment-bucket")
    project_id = os.getenv("PROJECT_ID", "cs-poc-czxf7xbmmrua9yw8mrrkrn0")
    
    return AudioPlayer(bucket_name=bucket_name, project_id=project_id)


if __name__ == "__main__":
    # Example usage
    logging.basicConfig(level=logging.INFO)
    
    player = create_audio_player()
    
    # List available audio files
    print("Available audio files:")
    files = player.list_audio_files(prefix="lyria_output_")
    for file_info in files:
        print(f"- {file_info['name']} ({file_info['size']} bytes)")
    
    # Play the most recent file if available
    if files:
        latest_file = files[0]['name']
        print(f"\nPlaying: {latest_file}")
        success = player.play_from_gcs(latest_file)
        if success:
            print("Playback started successfully!")
        else:
            print("Failed to start playback")
