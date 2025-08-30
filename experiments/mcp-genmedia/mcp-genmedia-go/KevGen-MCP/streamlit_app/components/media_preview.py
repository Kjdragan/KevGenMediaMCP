"""
Media preview and gallery components
"""

from typing import Any, Dict, List, Optional
import streamlit as st


def display_media_gallery(media_items: List[Dict[str, Any]], columns: int = 3):
    """
    Display a gallery of media items
    
    Args:
        media_items: List of media item dictionaries
        columns: Number of columns in the gallery
    """
    
    if not media_items:
        st.info("📁 No media items to display")
        return
    
    # Create columns for gallery layout
    cols = st.columns(columns)
    
    for i, media_item in enumerate(media_items):
        col_idx = i % columns
        
        with cols[col_idx]:
            display_media_card(media_item, i)


def display_media_card(media_item: Dict[str, Any], index: int):
    """
    Display a single media item as a card
    
    Args:
        media_item: Media item dictionary
        index: Item index for unique keys
    """
    
    with st.container(border=True):
        media_type = media_item.get("type", "unknown")
        
        # Display media preview
        if media_type in ["image", "png", "jpg", "jpeg"]:
            display_image_preview(media_item)
        elif media_type in ["video", "mp4", "mov"]:
            display_video_preview(media_item)
        elif media_type in ["audio", "mp3", "wav"]:
            display_audio_preview(media_item)
        else:
            st.text(f"📄 {media_item.get('name', 'Unknown file')}")
        
        # Media metadata
        display_media_metadata(media_item)
        
        # Action buttons
        display_media_actions(media_item, index)


def display_image_preview(media_item: Dict[str, Any]):
    """Display image preview"""
    
    if media_item.get("url"):
        st.image(
            media_item["url"], 
            caption=media_item.get("caption", ""),
            use_container_width=True
        )
    elif media_item.get("data"):
        st.image(
            media_item["data"],
            caption=media_item.get("caption", ""),
            use_container_width=True
        )
    else:
        st.text("🖼️ Image preview not available")


def display_video_preview(media_item: Dict[str, Any]):
    """Display video preview"""
    
    if media_item.get("url"):
        st.video(media_item["url"])
    elif media_item.get("data"):
        st.video(media_item["data"])
    else:
        st.text("🎬 Video preview not available")


def display_audio_preview(media_item: Dict[str, Any]):
    """Display audio preview"""
    
    if media_item.get("url"):
        st.audio(media_item["url"])
    elif media_item.get("data"):
        st.audio(media_item["data"])
    else:
        st.text("🎵 Audio preview not available")


def display_media_metadata(media_item: Dict[str, Any]):
    """Display media metadata"""
    
    # Basic info
    name = media_item.get("name", "Untitled")
    media_type = media_item.get("type", "unknown")
    
    st.caption(f"📄 {name}")
    st.caption(f"🏷️ {media_type.upper()}")
    
    # Additional metadata
    if media_item.get("size"):
        size_mb = media_item["size"] / (1024 * 1024)
        st.caption(f"📏 {size_mb:.1f} MB")
    
    if media_item.get("duration"):
        st.caption(f"⏱️ {media_item['duration']}s")
    
    if media_item.get("dimensions"):
        st.caption(f"📐 {media_item['dimensions']}")


def display_media_actions(media_item: Dict[str, Any], index: int):
    """Display action buttons for media item"""
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("💾", key=f"gallery_save_{index}", help="Download"):
            download_media_item(media_item)
    
    with col2:
        if st.button("🗑️", key=f"gallery_delete_{index}", help="Delete"):
            delete_media_item(media_item, index)


def display_media_filter(media_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Display media filter controls and return filtered items
    
    Args:
        media_items: List of media items to filter
        
    Returns:
        Filtered list of media items
    """
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Media type filter
        media_types = list(set([item.get("type", "unknown") for item in media_items]))
        selected_types = st.multiselect(
            "Filter by type:",
            options=media_types,
            default=media_types,
            key="media_type_filter"
        )
    
    with col2:
        # Sort options
        sort_options = ["Recent", "Name", "Type", "Size"]
        sort_by = st.selectbox(
            "Sort by:",
            options=sort_options,
            key="media_sort"
        )
    
    with col3:
        # View options
        view_options = ["Gallery", "List"]
        view_mode = st.selectbox(
            "View mode:",
            options=view_options,
            key="media_view_mode"
        )
    
    # Apply filters
    filtered_items = [
        item for item in media_items 
        if item.get("type", "unknown") in selected_types
    ]
    
    # Apply sorting
    if sort_by == "Recent":
        filtered_items.sort(
            key=lambda x: x.get("created_at", ""), 
            reverse=True
        )
    elif sort_by == "Name":
        filtered_items.sort(key=lambda x: x.get("name", ""))
    elif sort_by == "Type":
        filtered_items.sort(key=lambda x: x.get("type", ""))
    elif sort_by == "Size":
        filtered_items.sort(
            key=lambda x: x.get("size", 0), 
            reverse=True
        )
    
    return filtered_items, view_mode


def display_media_list(media_items: List[Dict[str, Any]]):
    """Display media items in list format"""
    
    for i, media_item in enumerate(media_items):
        with st.container(border=True):
            col1, col2, col3, col4 = st.columns([1, 3, 2, 1])
            
            with col1:
                # Media type icon
                media_type = media_item.get("type", "unknown")
                type_icons = {
                    "image": "🖼️",
                    "video": "🎬", 
                    "audio": "🎵",
                    "unknown": "📄"
                }
                st.text(type_icons.get(media_type.lower(), "📄"))
            
            with col2:
                # Media name and info
                name = media_item.get("name", "Untitled")
                st.text(name)
                if media_item.get("caption"):
                    st.caption(media_item["caption"])
            
            with col3:
                # Metadata
                if media_item.get("size"):
                    size_mb = media_item["size"] / (1024 * 1024)
                    st.caption(f"Size: {size_mb:.1f} MB")
                
                if media_item.get("created_at"):
                    st.caption(f"Created: {media_item['created_at']}")
            
            with col4:
                # Actions
                if st.button("👁️", key=f"list_view_{i}", help="View"):
                    view_media_item(media_item, i)


def view_media_item(media_item: Dict[str, Any], index: int):
    """Open media item in viewer"""
    
    # Store selected item for modal view
    st.session_state[f"view_media_{index}"] = True
    st.rerun()


def download_media_item(media_item: Dict[str, Any]):
    """Download media item (placeholder)"""
    
    # TODO: Implement actual download functionality
    st.success(f"💾 Downloaded {media_item.get('name', 'file')}")


def delete_media_item(media_item: Dict[str, Any], index: int):
    """Delete media item"""
    
    # Confirmation dialog
    if f"confirm_delete_{index}" not in st.session_state:
        st.session_state[f"confirm_delete_{index}"] = False
    
    if not st.session_state[f"confirm_delete_{index}"]:
        st.session_state[f"confirm_delete_{index}"] = True
        st.warning(f"Delete {media_item.get('name', 'this item')}?")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ Confirm", key=f"confirm_delete_yes_{index}"):
                # Remove from session state (placeholder)
                st.success("🗑️ Item deleted")
                st.session_state[f"confirm_delete_{index}"] = False
                st.rerun()
        
        with col2:
            if st.button("❌ Cancel", key=f"confirm_delete_no_{index}"):
                st.session_state[f"confirm_delete_{index}"] = False
                st.rerun()


def display_media_stats(media_items: List[Dict[str, Any]]):
    """Display media statistics"""
    
    if not media_items:
        return
    
    # Calculate statistics
    total_items = len(media_items)
    total_size = sum([item.get("size", 0) for item in media_items])
    total_size_mb = total_size / (1024 * 1024)
    
    # Count by type
    type_counts = {}
    for item in media_items:
        media_type = item.get("type", "unknown")
        type_counts[media_type] = type_counts.get(media_type, 0) + 1
    
    # Display stats
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Items", total_items)
    
    with col2:
        st.metric("Total Size", f"{total_size_mb:.1f} MB")
    
    with col3:
        images = type_counts.get("image", 0)
        st.metric("Images", images)
    
    with col4:
        videos = type_counts.get("video", 0)
        st.metric("Videos", videos)


@st.dialog("Media Viewer")
def display_media_viewer(media_item: Dict[str, Any]):
    """Display media item in a modal viewer"""
    
    # Display media
    media_type = media_item.get("type", "unknown")
    
    if media_type in ["image", "png", "jpg", "jpeg"]:
        if media_item.get("url"):
            st.image(media_item["url"], use_container_width=True)
        elif media_item.get("data"):
            st.image(media_item["data"], use_container_width=True)
    
    elif media_type in ["video", "mp4", "mov"]:
        if media_item.get("url"):
            st.video(media_item["url"])
        elif media_item.get("data"):
            st.video(media_item["data"])
    
    elif media_type in ["audio", "mp3", "wav"]:
        if media_item.get("url"):
            st.audio(media_item["url"])
        elif media_item.get("data"):
            st.audio(media_item["data"])
    
    # Display metadata
    st.subheader("Details")
    
    details = {
        "Name": media_item.get("name", "Unknown"),
        "Type": media_item.get("type", "Unknown"),
        "Size": f"{media_item.get('size', 0) / (1024*1024):.1f} MB" if media_item.get('size') else "Unknown",
        "Created": media_item.get("created_at", "Unknown")
    }
    
    for key, value in details.items():
        st.text(f"{key}: {value}")
    
    # Action buttons
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("💾 Download", use_container_width=True):
            download_media_item(media_item)
    
    with col2:
        if st.button("📤 Share", use_container_width=True):
            st.success("🔗 Link copied!")
    
    with col3:
        if st.button("❌ Close", use_container_width=True):
            st.rerun()