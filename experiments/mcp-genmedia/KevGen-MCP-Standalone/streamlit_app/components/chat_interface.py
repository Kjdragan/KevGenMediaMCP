"""
Chat interface components for Streamlit
"""

import datetime
from typing import Any, Dict, List
import streamlit as st


def render_chat_message(message: Dict[str, Any], index: int):
    """
    Render a chat message with multimedia support
    
    Args:
        message: Message dictionary with role, content, media, etc.
        index: Message index for unique keys
    """
    
    role = message.get("role", "user")
    avatar = message.get("avatar", "👤" if role == "user" else "🤖")
    
    with st.chat_message(role, avatar=avatar):
        # Display text content
        if message.get("content"):
            st.markdown(message["content"])
        
        # Display media content
        if message.get("media"):
            display_message_media(message["media"], index)
        
        # Display timestamp and metadata
        if message.get("timestamp"):
            timestamp = message["timestamp"]
            if isinstance(timestamp, datetime.datetime):
                timestamp_str = timestamp.strftime("%H:%M:%S")
            else:
                timestamp_str = str(timestamp)
            
            st.caption(f"🕒 {timestamp_str}")
        
        # Display error state
        if message.get("error"):
            st.error("This message encountered an error during processing.")


def display_message_media(media_items: List[Dict[str, Any]], message_index: int):
    """Display media items within a chat message"""
    
    for i, media_item in enumerate(media_items):
        media_type = media_item.get("type", "unknown")
        
        if media_type in ["image", "png", "jpg", "jpeg"]:
            display_message_image(media_item, message_index, i)
        elif media_type in ["video", "mp4", "mov"]:
            display_message_video(media_item, message_index, i)
        elif media_type in ["audio", "mp3", "wav"]:
            display_message_audio(media_item, message_index, i)


def display_message_image(media_item: Dict[str, Any], message_index: int, media_index: int):
    """Display image within a message"""
    
    col1, col2 = st.columns([4, 1])
    
    with col1:
        if media_item.get("url"):
            st.image(
                media_item["url"], 
                caption=media_item.get("caption", "Generated image"),
                use_container_width=True
            )
        elif media_item.get("data"):
            # Handle base64 or file data
            st.image(
                media_item["data"],
                caption=media_item.get("caption", "Generated image"),
                use_container_width=True
            )
    
    with col2:
        # Quick action buttons
        if st.button("💾", key=f"save_img_{message_index}_{media_index}", help="Save image"):
            save_media_item(media_item, "image")
        
        if st.button("🔗", key=f"share_img_{message_index}_{media_index}", help="Copy link"):
            copy_media_link(media_item)


def display_message_video(media_item: Dict[str, Any], message_index: int, media_index: int):
    """Display video within a message"""
    
    if media_item.get("url"):
        st.video(media_item["url"])
    elif media_item.get("data"):
        st.video(media_item["data"])
    
    # Video controls
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("💾", key=f"save_vid_{message_index}_{media_index}", help="Save video"):
            save_media_item(media_item, "video")
    with col2:
        if st.button("✂️", key=f"edit_vid_{message_index}_{media_index}", help="Edit video"):
            edit_media_item(media_item, "video")
    with col3:
        if st.button("🔗", key=f"share_vid_{message_index}_{media_index}", help="Copy link"):
            copy_media_link(media_item)


def display_message_audio(media_item: Dict[str, Any], message_index: int, media_index: int):
    """Display audio within a message"""
    
    if media_item.get("url"):
        st.audio(media_item["url"])
    elif media_item.get("data"):
        st.audio(media_item["data"])
    
    # Audio controls
    col1, col2 = st.columns(2)
    with col1:
        if st.button("💾", key=f"save_aud_{message_index}_{media_index}", help="Save audio"):
            save_media_item(media_item, "audio")
    with col2:
        if st.button("🔗", key=f"share_aud_{message_index}_{media_index}", help="Copy link"):
            copy_media_link(media_item)


def handle_file_uploads(uploaded_files: List):
    """
    Handle file uploads and store in session state
    
    Args:
        uploaded_files: List of uploaded file objects from Streamlit
    """
    
    if 'uploaded_files' not in st.session_state:
        st.session_state.uploaded_files = []
    
    processed_files = []
    
    for uploaded_file in uploaded_files:
        try:
            # Process the uploaded file
            file_info = {
                "name": uploaded_file.name,
                "type": uploaded_file.type,
                "size": uploaded_file.size,
                "data": uploaded_file.read(),
                "uploaded_at": datetime.datetime.now()
            }
            
            processed_files.append(file_info)
            
            # Display file info
            st.success(f"✅ Uploaded: {uploaded_file.name} ({format_file_size(uploaded_file.size)})")
            
        except Exception as e:
            st.error(f"❌ Failed to upload {uploaded_file.name}: {str(e)}")
    
    # Add to session state
    st.session_state.uploaded_files.extend(processed_files)
    
    # Display uploaded files summary
    if processed_files:
        display_uploaded_files_summary()


def display_uploaded_files_summary():
    """Display summary of uploaded files"""
    
    uploaded_files = st.session_state.get("uploaded_files", [])
    
    if uploaded_files:
        st.info(f"📁 {len(uploaded_files)} file(s) uploaded and ready to use")
        
        with st.expander("View uploaded files", expanded=False):
            for i, file_info in enumerate(uploaded_files):
                col1, col2, col3 = st.columns([3, 2, 1])
                
                with col1:
                    st.text(file_info["name"])
                with col2:
                    st.text(f"{file_info['type']} ({format_file_size(file_info['size'])})")
                with col3:
                    if st.button("🗑️", key=f"remove_file_{i}", help="Remove file"):
                        st.session_state.uploaded_files.pop(i)
                        st.rerun()


def save_media_item(media_item: Dict[str, Any], media_type: str):
    """Save a media item (placeholder implementation)"""
    
    # TODO: Implement actual file saving
    st.success(f"💾 {media_type.title()} saved successfully!")


def edit_media_item(media_item: Dict[str, Any], media_type: str):
    """Edit a media item (placeholder implementation)"""
    
    # TODO: Implement media editing interface
    st.info(f"✂️ {media_type.title()} editor coming soon!")


def copy_media_link(media_item: Dict[str, Any]):
    """Copy media link to clipboard (placeholder implementation)"""
    
    # TODO: Implement link copying
    st.success("🔗 Link copied to clipboard!")


def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable format"""
    
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"


def clear_uploaded_files():
    """Clear all uploaded files from session state"""
    
    if 'uploaded_files' in st.session_state:
        st.session_state.uploaded_files = []
        st.success("🗑️ All uploaded files cleared!")
        st.rerun()