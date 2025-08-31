"""
Progress tracking components for real-time feedback
"""

import time
from typing import Optional
import streamlit as st


def show_progress_indicator(message: str, progress: int = 0, max_progress: int = 100):
    """
    Show a progress indicator with message
    
    Args:
        message: Status message to display
        progress: Current progress value (0-100)
        max_progress: Maximum progress value (default 100)
    """
    
    # Normalize progress to 0-1 range
    normalized_progress = min(progress / max_progress, 1.0)
    
    # Create progress bar
    progress_bar = st.progress(normalized_progress)
    status_text = st.empty()
    
    # Update status text
    status_text.text(f"⚙️ {message} ({progress}%)")
    
    return progress_bar, status_text


def show_generation_status(task_name: str, stages: list, current_stage: int = 0):
    """
    Show multi-stage generation progress
    
    Args:
        task_name: Name of the generation task
        stages: List of stage descriptions
        current_stage: Current stage index
    """
    
    st.subheader(f"🔄 {task_name}")
    
    # Overall progress
    overall_progress = (current_stage / len(stages)) * 100
    st.progress(overall_progress / 100)
    st.caption(f"Stage {current_stage + 1} of {len(stages)}")
    
    # Stage list
    for i, stage in enumerate(stages):
        if i < current_stage:
            st.success(f"✅ {stage}")
        elif i == current_stage:
            st.info(f"🔄 {stage}")
        else:
            st.text(f"⏳ {stage}")


def show_server_connection_status(server_name: str, status: str, details: Optional[str] = None):
    """
    Show server connection status
    
    Args:
        server_name: Name of the MCP server
        status: Connection status ("connecting", "connected", "failed")
        details: Optional details or error message
    """
    
    status_icons = {
        "connecting": "🔄",
        "connected": "✅", 
        "failed": "❌",
        "disconnected": "⚪"
    }
    
    status_colors = {
        "connecting": "info",
        "connected": "success",
        "failed": "error", 
        "disconnected": "warning"
    }
    
    icon = status_icons.get(status, "❓")
    color = status_colors.get(status, "info")
    
    if color == "success":
        st.success(f"{icon} {server_name}: {status.title()}")
    elif color == "error":
        st.error(f"{icon} {server_name}: {status.title()}")
    elif color == "warning":
        st.warning(f"{icon} {server_name}: {status.title()}")
    else:
        st.info(f"{icon} {server_name}: {status.title()}")
    
    if details:
        st.caption(details)


def show_workflow_progress(workflow_name: str, steps: list, current_step: int, step_details: Optional[dict] = None):
    """
    Show workflow progress with detailed step information
    
    Args:
        workflow_name: Name of the workflow
        steps: List of step names
        current_step: Current step index
        step_details: Optional details for the current step
    """
    
    with st.container(border=True):
        st.subheader(f"🎯 {workflow_name}")
        
        # Overall progress
        progress = (current_step / len(steps)) * 100
        st.progress(progress / 100)
        st.caption(f"Step {current_step + 1} of {len(steps)}")
        
        # Current step details
        if step_details:
            with st.expander(f"Current: {steps[current_step]}", expanded=True):
                if step_details.get("description"):
                    st.text(step_details["description"])
                
                if step_details.get("progress"):
                    st.progress(step_details["progress"] / 100)
                
                if step_details.get("eta"):
                    st.caption(f"ETA: {step_details['eta']}")
        
        # Step checklist
        with st.expander("Workflow Steps", expanded=False):
            for i, step in enumerate(steps):
                if i < current_step:
                    st.success(f"✅ {step}")
                elif i == current_step:
                    st.info(f"🔄 {step}")
                else:
                    st.text(f"⏳ {step}")


def show_media_generation_progress(media_type: str, generation_params: dict, elapsed_time: Optional[float] = None):
    """
    Show media generation progress with parameters and timing
    
    Args:
        media_type: Type of media being generated
        generation_params: Parameters used for generation
        elapsed_time: Elapsed time in seconds
    """
    
    media_icons = {
        "image": "🖼️",
        "video": "🎬",
        "audio": "🎵",
        "music": "🎶"
    }
    
    icon = media_icons.get(media_type.lower(), "🎨")
    
    with st.status(f"{icon} Generating {media_type.title()}...", expanded=True) as status:
        
        # Generation parameters
        st.text("Parameters:")
        for key, value in generation_params.items():
            st.text(f"  • {key}: {value}")
        
        # Timing information
        if elapsed_time:
            st.text(f"Elapsed time: {elapsed_time:.1f}s")
        
        # Estimated completion times by media type
        estimated_times = {
            "image": "30-60 seconds",
            "video": "2-5 minutes",
            "audio": "1-3 minutes",
            "music": "1-3 minutes"
        }
        
        if media_type.lower() in estimated_times:
            st.caption(f"Typical generation time: {estimated_times[media_type.lower()]}")
        
        # Simulate progress updates
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # This would be replaced with actual progress updates from the agent
        for i in range(101):
            progress_bar.progress(i / 100)
            if i < 20:
                status_text.text("🧠 Analyzing prompt...")
            elif i < 40:
                status_text.text("🎨 Initializing generation...")
            elif i < 80:
                status_text.text("⚡ Generating content...")
            elif i < 95:
                status_text.text("✨ Applying final touches...")
            else:
                status_text.text("✅ Complete!")
            
            time.sleep(0.1)  # Simulated delay
        
        status.update(label=f"{icon} {media_type.title()} Generated Successfully!", state="complete")


def show_error_status(error_message: str, error_type: str = "Generation Error", retry_callback=None):
    """
    Show error status with retry option
    
    Args:
        error_message: Error message to display
        error_type: Type of error
        retry_callback: Optional callback function for retry button
    """
    
    st.error(f"❌ {error_type}")
    st.text(error_message)
    
    if retry_callback:
        col1, col2 = st.columns([1, 4])
        with col1:
            if st.button("🔄 Retry", key="retry_generation"):
                retry_callback()
        with col2:
            st.caption("Try again or check server status")


def show_completion_celebration(media_type: str, generation_time: float):
    """
    Show celebration UI for successful generation
    
    Args:
        media_type: Type of media generated
        generation_time: Time taken for generation
    """
    
    st.success(f"🎉 {media_type.title()} generated successfully!")
    st.caption(f"⏱️ Generated in {generation_time:.1f} seconds")
    
    # Celebration balloons for special occasions
    if generation_time < 30:  # Fast generation
        st.balloons()
    
    # Quick actions
    col1, col2, col3 = st.columns(3)
    with col1:
        st.button("💾 Save", help="Save to downloads", key="celebration_save")
    with col2:
        st.button("🔄 Generate Another", help="Create variation", key="celebration_generate_another")  
    with col3:
        st.button("📤 Share", help="Share this creation", key="celebration_share")