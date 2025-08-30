"""
KevGen-MCP Streamlit Application

A modern multimedia generation interface built with Streamlit and Google ADK.
"""

__version__ = "0.1.0"
__author__ = "KevGen-MCP Team"

from .components import chat_interface, media_preview, progress_tracker

__all__ = [
    "chat_interface",
    "media_preview", 
    "progress_tracker"
]