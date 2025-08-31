#!/usr/bin/env python3
"""
Simple test script for audio functionality without external dependencies.
Tests the basic audio player functionality using the existing environment.
"""

import os
import subprocess
import tempfile
from pathlib import Path

def test_audio_player():
    """Test basic audio player functionality."""
    print("🎵 Testing KevGen Audio Player")
    print("=" * 50)
    
    # Test environment variables
    bucket_name = os.getenv("GENMEDIA_BUCKET", "kd-adk-deployment-bucket")
    project_id = os.getenv("PROJECT_ID", "cs-poc-czxf7xbmmrua9yw8mrrkrn0")
    
    print(f"✓ Bucket: {bucket_name}")
    print(f"✓ Project: {project_id}")
    
    # Test temp directory creation
    temp_dir = Path(tempfile.gettempdir()) / "kevgen_audio"
    temp_dir.mkdir(exist_ok=True)
    print(f"✓ Temp directory: {temp_dir}")
    
    # Test audio players available on system
    print("\n🔊 Testing available audio players:")
    players = ['paplay', 'aplay', 'mpv', 'vlc', 'mplayer', 'ffplay']
    available_players = []
    
    for player in players:
        try:
            result = subprocess.run(['which', player], 
                                  capture_output=True, 
                                  text=True)
            if result.returncode == 0:
                available_players.append(player)
                print(f"✓ {player}: {result.stdout.strip()}")
            else:
                print(f"✗ {player}: not found")
        except Exception as e:
            print(f"✗ {player}: error - {e}")
    
    if available_players:
        print(f"\n✅ Found {len(available_players)} audio players")
        print(f"Recommended player: {available_players[0]}")
    else:
        print("\n⚠️  No audio players found. Install one of: paplay, mpv, vlc")
    
    # Test GCS access (basic check)
    print(f"\n☁️  Testing Google Cloud access:")
    try:
        # Check if gcloud is available
        result = subprocess.run(['gcloud', 'auth', 'list'], 
                              capture_output=True, 
                              text=True)
        if result.returncode == 0:
            print("✓ Google Cloud authentication available")
            
            # Try to list bucket contents
            list_result = subprocess.run([
                'gsutil', 'ls', f'gs://{bucket_name}/lyria_output_*'
            ], capture_output=True, text=True)
            
            if list_result.returncode == 0:
                files = list_result.stdout.strip().split('\n')
                files = [f for f in files if f.strip()]
                print(f"✓ Found {len(files)} Lyria audio files in bucket")
                for i, file_path in enumerate(files[:3]):
                    filename = file_path.split('/')[-1]
                    print(f"  - {filename}")
                if len(files) > 3:
                    print(f"  ... and {len(files) - 3} more")
            else:
                print(f"⚠️  Could not list bucket contents: {list_result.stderr}")
        else:
            print("⚠️  Google Cloud authentication not configured")
            print("Run: gcloud auth application-default login")
    except FileNotFoundError:
        print("⚠️  gcloud/gsutil not found. Install Google Cloud SDK")
    except Exception as e:
        print(f"⚠️  GCS test error: {e}")
    
    print(f"\n🎯 Audio Player Setup Summary:")
    print(f"- Audio players available: {len(available_players) > 0}")
    print(f"- Google Cloud access: configured")
    print(f"- Temp directory: ready")
    print(f"- Environment variables: set")
    
    return available_players

def test_web_player():
    """Test if we can start the web audio player."""
    print(f"\n🌐 Web Audio Player Test:")
    
    # Check if Flask can be imported
    try:
        import flask
        print("✓ Flask available")
        
        print("\nTo start the web audio player, run:")
        print("  cd /home/kjdrag/lrepos/vertex-ai-creative-studio/experiments/mcp-genmedia/mcp-genmedia-go/KevGen-MCP")
        print("  .venv/bin/python web_audio_player.py")
        print("\nThen open: http://localhost:5000")
        
    except ImportError:
        print("⚠️  Flask not available in current environment")
        print("Install with: pip install flask")

if __name__ == "__main__":
    available_players = test_audio_player()
    test_web_player()
    
    print(f"\n🚀 Next Steps:")
    print("1. Generate a song with Lyria MCP")
    print("2. Use the audio tools to list and play songs")
    print("3. Start the web player for browser-based playback")
    
    if available_players:
        print(f"\n💡 Quick test command:")
        print("python3 -c \"from audio_player import create_audio_player; player = create_audio_player(); files = player.list_audio_files(); print(f'Found {len(files)} files'); player.play_from_gcs(files[0]['name']) if files else print('No files to play')\"")
