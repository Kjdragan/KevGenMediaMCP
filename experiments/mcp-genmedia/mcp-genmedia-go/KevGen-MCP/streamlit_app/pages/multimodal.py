"""
Multimodal AI Assistant Page
Primary chat interface for multimedia generation
"""

import asyncio
import datetime
import io
import uuid
from typing import Any, Dict, List, Optional

import streamlit as st
from PIL import Image

from streamlit_app.components.chat_interface import render_chat_message, handle_file_uploads
from streamlit_app.components.progress_tracker import show_progress_indicator
from streamlit_app.components.capability_discovery import CapabilityDiscovery, render_smart_suggestions, get_contextual_hints
from streamlit_app.components.smart_prompting import render_smart_prompt_input, render_inspiration_generator, render_contextual_help
from streamlit_app.components.workflow_guidance import render_workflow_quick_start, render_active_workflow_guidance
from streamlit_app.components.onboarding import render_onboarding_modal, render_first_creation_helper, render_contextual_tips


def render_page(agent, media_focus: Optional[str] = None):
    """
    Render the multimodal AI assistant page
    
    Args:
        agent: KevGenADKAgent instance
        media_focus: Optional media type focus ("images", "videos", "audio")
    """
    
    # Initialize session state for this page
    if 'conversation_id' not in st.session_state:
        st.session_state.conversation_id = str(uuid.uuid4())
    
    if 'current_generation_tasks' not in st.session_state:
        st.session_state.current_generation_tasks = {}
    
    # Initialize capability discovery
    if 'capability_discovery' not in st.session_state:
        st.session_state.capability_discovery = CapabilityDiscovery()
    
    # Show onboarding modal if needed
    if st.session_state.get('show_onboarding', False):
        render_onboarding_modal()
        return
    
    # Media focus header
    if media_focus:
        focus_icons = {
            "images": "🖼️",
            "videos": "🎬", 
            "audio": "🎵"
        }
        st.subheader(f"{focus_icons.get(media_focus, '🎨')} {media_focus.title()} Focus Mode")
        st.info(f"I'll prioritize {media_focus} generation and related workflows.")
    
    # Show first creation helper if active
    render_first_creation_helper()
    
    # Chat interface
    render_chat_interface(agent, media_focus)
    
    # Show contextual tips and suggestions
    render_contextual_enhancements(agent, media_focus)


def render_chat_interface(agent, media_focus: Optional[str] = None):
    """Render the main chat interface"""
    
    # Show empty state guidance if no messages
    if not st.session_state.get('messages', []):
        render_empty_chat_guidance(agent, media_focus)
    
    # Chat history container
    chat_container = st.container(height=400)  # Slightly shorter to make room for suggestions
    
    with chat_container:
        # Display existing messages
        for i, message in enumerate(st.session_state.messages):
            render_chat_message(message, i)
    
    # Smart suggestions above input
    render_pre_input_suggestions(agent, media_focus)
    
    # File upload area
    render_file_upload_area()
    
    # Enhanced chat input with smart prompting
    render_enhanced_chat_input(agent, media_focus)


def render_file_upload_area():
    """Render file upload interface"""
    
    import uuid
    unique_id = str(uuid.uuid4())[:8]
    
    with st.expander("📁 Upload Reference Files", expanded=False):
        uploaded_files = st.file_uploader(
            "Upload images, videos, audio files, or documents",
            accept_multiple_files=True,
            type=['png', 'jpg', 'jpeg', 'gif', 'webp', 'mp4', 'mov', 'avi', 'mp3', 'wav', 'flac', 'txt', 'pdf'],
            key=f"multimodal_file_uploader_{unique_id}",
            help="Upload files to use as references for generation"
        )
        
        if uploaded_files:
            handle_file_uploads(uploaded_files)


def render_enhanced_chat_input(agent, media_focus: Optional[str] = None):
    """Render enhanced chat input with smart prompting"""
    
    # Generate contextual placeholder
    placeholder = get_contextual_placeholder(media_focus, agent)
    
    # Smart prompt input with templates and suggestions
    print(f"🔥 MULTIMODAL: About to call render_smart_prompt_input with placeholder='{placeholder}'")
    user_input = render_smart_prompt_input(
        placeholder=placeholder
    )
    print(f"🔥 MULTIMODAL: render_smart_prompt_input returned: '{user_input}'")
    
    # Note: suggested_prompt is cleared by render_smart_prompt_input() itself
    
    if user_input:
        print(f"🔥 MULTIMODAL: User input detected, calling handle_user_input")
        handle_user_input(user_input, agent, media_focus)
    else:
        print(f"🔥 MULTIMODAL: No user input detected")


def handle_user_input(user_input: str, agent, media_focus: Optional[str] = None):
    """Handle user input and generate response"""
    
    # Add user message to chat
    user_message = {
        "role": "user",
        "content": user_input,
        "timestamp": datetime.datetime.now(),
        "avatar": "👤"
    }
    st.session_state.messages.append(user_message)
    
    # Show user message immediately
    with st.chat_message("user", avatar="👤"):
        st.markdown(user_input)
    
    # Generate AI response
    with st.chat_message("assistant", avatar="🤖"):
        response_container = st.empty()
        progress_container = st.empty()
        
        try:
            # Show initial thinking indicator
            with progress_container:
                with st.spinner("🧠 Thinking..."):
                    # Prepare context for the agent
                    context = prepare_agent_context(user_input, media_focus)
                    
                    # Execute agent workflow
                    response = execute_agent_workflow(agent, context, progress_container)
                    
                    # Display response
                    display_agent_response(response, response_container)
                    
                    # Add to message history
                    assistant_message = {
                        "role": "assistant",
                        "content": response.get("text", ""),
                        "media": response.get("media", []),
                        "timestamp": datetime.datetime.now(),
                        "avatar": "🤖",
                        "generation_id": response.get("generation_id")
                    }
                    st.session_state.messages.append(assistant_message)
                    
        except Exception as e:
            st.error(f"❌ Generation failed: {str(e)}")
            error_message = {
                "role": "assistant", 
                "content": f"I encountered an error: {str(e)}",
                "timestamp": datetime.datetime.now(),
                "avatar": "🤖",
                "error": True
            }
            st.session_state.messages.append(error_message)
    
    # Rerun to show the new messages
    st.rerun()


def prepare_agent_context(user_input: str, media_focus: Optional[str] = None) -> Dict[str, Any]:
    """Prepare context for the agent"""
    
    context = {
        "user_input": user_input,
        "conversation_id": st.session_state.conversation_id,
        "media_focus": media_focus,
        "uploaded_files": st.session_state.get("uploaded_files", []),
        "conversation_history": st.session_state.messages[-5:] if len(st.session_state.messages) > 5 else st.session_state.messages  # Last 5 messages for context
    }
    
    return context


def execute_agent_workflow(agent, context: Dict[str, Any], progress_container) -> Dict[str, Any]:
    """Execute the agent workflow with progress tracking"""
    
    try:
        # Create a unique task ID
        task_id = str(uuid.uuid4())
        
        # Show progress indicator
        with progress_container:
            show_progress_indicator("Analyzing request...", 10)
            
            # Execute agent
            result = asyncio.run(agent.execute_workflow(context))
            
            show_progress_indicator("Finalizing response...", 90)
            
            # Process results
            response = process_agent_result(result, task_id)
            
            show_progress_indicator("Complete!", 100)
            
        return response
        
    except Exception as e:
        st.error(f"Workflow execution failed: {str(e)}")
        raise


def process_agent_result(result, task_id: str) -> Dict[str, Any]:
    """Process the agent result into a structured response"""
    
    response = {
        "generation_id": task_id,
        "text": "",
        "media": [],
        "metadata": {}
    }
    
    if isinstance(result, str):
        response["text"] = result
    elif isinstance(result, dict):
        response["text"] = result.get("text", "")
        response["media"] = result.get("media", [])
        response["metadata"] = result.get("metadata", {})
    else:
        response["text"] = str(result)
    
    # Update generation stats
    if response["media"]:
        update_generation_stats(response["media"])
    
    return response


def update_generation_stats(media_items: List[Dict[str, Any]]):
    """Update generation statistics"""
    
    if 'generation_stats' not in st.session_state:
        st.session_state.generation_stats = {
            'images': 0,
            'videos': 0,
            'audio': 0,
            'total': 0
        }
    
    for item in media_items:
        media_type = item.get("type", "unknown")
        if media_type in ["image", "png", "jpg", "jpeg"]:
            st.session_state.generation_stats['images'] += 1
        elif media_type in ["video", "mp4", "mov"]:
            st.session_state.generation_stats['videos'] += 1  
        elif media_type in ["audio", "mp3", "wav"]:
            st.session_state.generation_stats['audio'] += 1
        
        st.session_state.generation_stats['total'] += 1


def display_agent_response(response: Dict[str, Any], container):
    """Display the agent response in the UI"""
    
    with container:
        # Display text response
        if response.get("text"):
            st.markdown(response["text"])
        
        # Display media content
        if response.get("media"):
            display_media_content(response["media"])
        
        # Display metadata if available
        if response.get("metadata") and st.session_state.get("debug_mode", False):
            with st.expander("🔍 Debug Info", expanded=False):
                st.json(response["metadata"])


def display_media_content(media_items: List[Dict[str, Any]]):
    """Display generated media content"""
    
    for i, media_item in enumerate(media_items):
        media_type = media_item.get("type", "unknown")
        
        st.subheader(f"Generated {media_type.title()}")
        
        if media_type in ["image", "png", "jpg", "jpeg"]:
            display_image_content(media_item, i)
        elif media_type in ["video", "mp4", "mov"]:
            display_video_content(media_item, i)
        elif media_type in ["audio", "mp3", "wav"]:
            display_audio_content(media_item, i)
        else:
            st.write(f"Unknown media type: {media_type}")


def display_image_content(media_item: Dict[str, Any], index: int):
    """Display image content with controls"""
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        if media_item.get("url"):
            st.image(media_item["url"], caption=media_item.get("caption", "Generated image"))
        elif media_item.get("data"):
            # Handle base64 or bytes data
            try:
                image_data = media_item["data"]
                if isinstance(image_data, str):
                    import base64
                    image_data = base64.b64decode(image_data)
                
                image = Image.open(io.BytesIO(image_data))
                st.image(image, caption=media_item.get("caption", "Generated image"))
            except Exception as e:
                st.error(f"Failed to display image: {str(e)}")
    
    with col2:
        # Media controls
        st.button(f"💾 Download", key=f"download_img_{index}", help="Download image")
        st.button(f"✨ Enhance", key=f"enhance_img_{index}", help="Enhance this image")
        st.button(f"🔄 Variations", key=f"vary_img_{index}", help="Generate variations")
        
        # Metadata
        if media_item.get("metadata"):
            with st.expander("Details", expanded=False):
                st.json(media_item["metadata"])


def display_video_content(media_item: Dict[str, Any], index: int):
    """Display video content with controls"""
    
    if media_item.get("url"):
        st.video(media_item["url"])
    
    # Video controls
    col1, col2, col3 = st.columns(3)
    with col1:
        st.button(f"💾 Download", key=f"download_vid_{index}")
    with col2:
        st.button(f"✂️ Edit", key=f"edit_vid_{index}")
    with col3:
        if st.button("🔄 Refresh Suggestions", use_container_width=True, key=f"refresh_suggestions_{index}"):
            # Force refresh of suggestions
            st.rerun()


def display_audio_content(media_item: Dict[str, Any], index: int):
    """Display audio content with controls"""
    
    if media_item.get("url"):
        st.audio(media_item["url"])
    
    # Audio controls  
    col1, col2 = st.columns(2)
    with col1:
        st.button(f"💾 Download", key=f"download_aud_{index}")
    with col2:
        st.button(f"🎚️ Edit", key=f"edit_aud_{index}")


def render_empty_chat_guidance(agent, media_focus: Optional[str] = None):
    """Render guidance when chat is empty"""
    
    st.markdown("### 🎨 Ready to Create Something Amazing?")
    
    # Get available servers for contextual suggestions
    try:
        available_servers = asyncio.run(get_available_servers(agent)) if agent else []
    except:
        available_servers = []
    
    # Show contextual tips for empty chat
    render_contextual_tips("empty_chat", available_servers)
    
    # Show inspiration generator
    with st.expander("✨ Need Inspiration?", expanded=True):
        render_inspiration_generator("empty_chat")
    
    # Quick workflow suggestions
    if available_servers:
        render_workflow_quick_start(available_servers)


def render_pre_input_suggestions(agent, media_focus: Optional[str] = None):
    """Render pre-input suggestions and contextual help"""
    
    import uuid
    unique_id = str(uuid.uuid4())[:8]
    
    # Quick action buttons
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("💡 Help", help="Show contextual help", key=f"help_btn_{unique_id}"):
            pass  # Add functionality here
    
    try:
        available_servers = asyncio.run(get_available_servers(agent)) if agent else []
    except:
        available_servers = []
    
    # Show smart suggestions if we have context
    if available_servers:
        with st.container():
            col1, col2 = st.columns([3, 1])
            
            with col1:
                render_smart_suggestions(
                    user_input=""
                )
            
            with col2:
                # Quick help toggle
                if st.button("🎯 Focus Mode", help="Enter focused creation mode", key=f"focus_btn_{unique_id}"):
                    st.session_state.show_contextual_help = not st.session_state.get('show_contextual_help', False)


def render_contextual_enhancements(agent, media_focus: Optional[str] = None):
    """Render contextual enhancements and guidance"""
    
    # Show contextual help if toggled
    if st.session_state.get('show_contextual_help', False):
        with st.expander("🎯 Contextual Help", expanded=True):
            try:
                available_servers = asyncio.run(get_available_servers(agent)) if agent else []
                render_contextual_help(
                    context={
                        'media_focus': media_focus,
                        'recent_messages': st.session_state.get('messages', [])[-2:],
                        'available_servers': available_servers
                    }
                )
            except Exception as e:
                st.write("💡 Try being more specific in your prompts for better results!")
    
    # Show active workflow guidance if in workflow mode
    if st.session_state.get('active_workflow'):
        render_active_workflow_guidance(
            st.session_state.active_workflow,
            st.session_state.get('workflow_step', 0)
        )


def get_contextual_placeholder(media_focus: Optional[str], agent) -> str:
    """Get contextual placeholder based on focus and available tools"""
    
    try:
        available_servers = asyncio.run(get_available_servers(agent)) if agent else []
    except:
        available_servers = []
    
    # Focus-specific placeholders
    if media_focus == "images" and "imagen" in available_servers:
        return "Describe the image you want to create - be specific about style, mood, and details..."
    elif media_focus == "videos" and "veo" in available_servers:
        return "Describe your video concept - include motion, scene, and visual style..."
    elif media_focus == "audio" and "lyria" in available_servers:
        return "Describe the music or audio you want - genre, mood, instruments, tempo..."
    elif len(available_servers) > 3:
        return "What creative project would you like to work on? I can help with images, videos, music, and more!"
    else:
        return "Tell me what you'd like to create and I'll guide you through the process!"


async def get_available_servers(agent) -> List[str]:
    """Get list of available MCP servers"""
    
    if not agent:
        return []
    
    try:
        # This would integrate with the actual agent's server discovery
        # For now, return a mock list based on common servers
        health_status = await agent.get_server_health_status()
        return [name for name, status in health_status.items() if status.get('healthy', False)]
    except:
        # Fallback to common server names
        return ["imagen", "veo", "lyria", "chirp3", "gemini"]


# Example agent workflow execution (placeholder for now)
async def example_agent_execution(context: Dict[str, Any]) -> Dict[str, Any]:
    """Example agent execution - will be replaced with real ADK integration"""
    
    user_input = context["user_input"].lower()
    
    # Simple keyword-based response for testing
    if "image" in user_input or "picture" in user_input:
        return {
            "text": "I would generate an image for you, but I'm still connecting to the image generation server. Here's what I would create based on your request.",
            "media": [],
            "metadata": {"requested_type": "image"}
        }
    elif "video" in user_input:
        return {
            "text": "I would create a video for you, but the video generation server is not yet connected. Here's what I would generate based on your description.",
            "media": [],
            "metadata": {"requested_type": "video"}
        }
    elif "music" in user_input or "audio" in user_input:
        return {
            "text": "I would compose music for you, but the music generation server needs to be initialized. Here's what I would create based on your prompt.",
            "media": [],
            "metadata": {"requested_type": "audio"}
        }
    else:
        return {
            "text": f"I understand you want to create something based on: '{context['user_input']}'. Once all the MCP servers are connected, I'll be able to help you generate multimedia content. For now, I can discuss ideas and help you plan your creative project!",
            "media": [],
            "metadata": {"status": "planning_mode"}
        }