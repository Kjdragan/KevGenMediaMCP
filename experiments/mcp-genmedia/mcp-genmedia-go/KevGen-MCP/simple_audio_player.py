#!/usr/bin/env python3
"""
Simplified Audio Player for KevGen-MCP
Works with existing environment using gsutil and system audio players.
"""

import os
import subprocess
import tempfile
import json
from pathlib import Path
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class SimpleAudioPlayer:
    """Simple audio player using gsutil and system audio players."""
    
    def __init__(self, bucket_name: str):
        self.bucket_name = bucket_name
        self.temp_dir = Path(tempfile.gettempdir()) / "kevgen_audio"
        self.temp_dir.mkdir(exist_ok=True)
    
    def list_audio_files(self, prefix: str = "lyria_output_") -> list:
        """List audio files using gsutil."""
        try:
            cmd = ['gsutil', 'ls', '-l', f'gs://{self.bucket_name}/{prefix}*']
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                logger.error(f"gsutil error: {result.stderr}")
                return []
            
            files = []
            for line in result.stdout.strip().split('\n'):
                if line.strip() and not line.startswith('TOTAL'):
                    parts = line.strip().split()
                    if len(parts) >= 3 and parts[0].isdigit():
                        size = int(parts[0])
                        # Extract filename from gs:// path
                        gs_path = parts[-1]
                        filename = gs_path.split('/')[-1]
                        
                        files.append({
                            'name': filename,
                            'size': size,
                            'gcs_uri': gs_path
                        })
            
            return files
            
        except Exception as e:
            logger.error(f"Failed to list files: {e}")
            return []
    
    def download_file(self, filename: str) -> str:
        """Download file using gsutil."""
        try:
            local_path = self.temp_dir / filename
            gs_path = f"gs://{self.bucket_name}/{filename}"
            
            cmd = ['gsutil', 'cp', gs_path, str(local_path)]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"Downloaded {filename} to {local_path}")
                return str(local_path)
            else:
                logger.error(f"Download failed: {result.stderr}")
                return None
                
        except Exception as e:
            logger.error(f"Download error: {e}")
            return None
    
    def play_audio(self, file_path: str) -> bool:
        """Play audio using available system player."""
        try:
            players = ['paplay', 'ffplay', 'aplay']
            
            for player in players:
                try:
                    if player == 'paplay':
                        subprocess.Popen([player, file_path])
                    elif player == 'ffplay':
                        subprocess.Popen([player, '-nodisp', '-autoexit', file_path])
                    else:
                        subprocess.Popen([player, file_path])
                    
                    logger.info(f"Playing with {player}: {file_path}")
                    return True
                    
                except FileNotFoundError:
                    continue
                except Exception as e:
                    logger.warning(f"Player {player} failed: {e}")
                    continue
            
            logger.error("No audio player available")
            return False
            
        except Exception as e:
            logger.error(f"Playback error: {e}")
            return False
    
    def play_from_gcs(self, filename: str) -> bool:
        """Download and play audio file."""
        local_path = self.download_file(filename)
        if local_path and os.path.exists(local_path):
            return self.play_audio(local_path)
        return False

def main():
    """Test the simple audio player."""
    logging.basicConfig(level=logging.INFO)
    
    bucket_name = os.getenv("GENMEDIA_BUCKET", "kd-adk-deployment-bucket")
    player = SimpleAudioPlayer(bucket_name)
    
    print("🎵 KevGen Simple Audio Player")
    print("=" * 40)
    
    # List files
    print("📁 Listing audio files...")
    files = player.list_audio_files()
    
    if not files:
        print("No audio files found.")
        return
    
    print(f"Found {len(files)} audio files:")
    for i, file_info in enumerate(files[:5]):
        size_mb = file_info['size'] / (1024 * 1024)
        print(f"{i+1}. {file_info['name']} ({size_mb:.1f} MB)")
    
    if len(files) > 5:
        print(f"... and {len(files) - 5} more files")
    
    # Play the most recent file
    if files:
        latest_file = files[0]['name']
        print(f"\n🎵 Playing: {latest_file}")
        success = player.play_from_gcs(latest_file)
        
        if success:
            print("✅ Playback started successfully!")
            print("🎧 Audio should now be playing through your speakers/headphones")
        else:
            print("❌ Failed to start playback")

if __name__ == "__main__":
    main()
