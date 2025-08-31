"""
Web-based Audio Player for KevGen-MCP

Creates a simple web interface for playing generated audio files from Google Cloud Storage.
"""

import os
import json
from typing import List, Dict, Any
from flask import Flask, render_template, jsonify, request, send_file
from audio_player import create_audio_player
import logging

logger = logging.getLogger(__name__)

app = Flask(__name__)
audio_player = create_audio_player()


@app.route('/')
def index():
    """Main audio player interface."""
    return render_template('audio_player.html')


@app.route('/api/audio/list')
def list_audio_files():
    """API endpoint to list available audio files."""
    try:
        prefix = request.args.get('prefix', 'lyria_output_')
        limit = int(request.args.get('limit', 50))
        
        files = audio_player.list_audio_files(prefix=prefix, limit=limit)
        return jsonify({
            'success': True,
            'files': files,
            'count': len(files)
        })
    except Exception as e:
        logger.error(f"Failed to list audio files: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/audio/stream/<path:blob_name>')
def stream_audio(blob_name: str):
    """Generate a signed URL for streaming audio."""
    try:
        signed_url = audio_player.get_signed_url(blob_name, expiration_minutes=60)
        if signed_url:
            return jsonify({
                'success': True,
                'stream_url': signed_url
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to generate stream URL'
            }), 404
    except Exception as e:
        logger.error(f"Failed to generate stream URL: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/audio/download/<path:blob_name>')
def download_audio(blob_name: str):
    """Download audio file locally and serve it."""
    try:
        local_path = audio_player.download_audio_file(blob_name)
        if local_path and os.path.exists(local_path):
            return send_file(
                local_path,
                as_attachment=True,
                download_name=blob_name
            )
        else:
            return jsonify({
                'success': False,
                'error': 'File not found'
            }), 404
    except Exception as e:
        logger.error(f"Failed to download audio: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/audio/play/<path:blob_name>')
def play_audio_local(blob_name: str):
    """Play audio file using local system player."""
    try:
        success = audio_player.play_from_gcs(blob_name)
        return jsonify({
            'success': success,
            'message': 'Playback started' if success else 'Failed to start playback'
        })
    except Exception as e:
        logger.error(f"Failed to play audio: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    
    port = int(os.getenv('AUDIO_PLAYER_PORT', 5000))
    debug = os.getenv('DEBUG_MODE', 'false').lower() == 'true'
    
    print(f"Starting KevGen Audio Player on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=debug)
