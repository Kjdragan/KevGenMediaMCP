"""
Streamlit UI components for KevGen-MCP
"""

from .chat_interface import render_chat_message, handle_file_uploads
from .progress_tracker import show_progress_indicator
from .media_preview import display_media_gallery
from .capability_discovery import (
    CapabilityDiscovery, 
    render_capability_browser, 
    render_workflow_templates,
    render_smart_suggestions,
    get_contextual_hints
)
from .smart_prompting import (
    SmartPrompting,
    render_smart_prompt_input,
    render_prompt_templates,
    render_contextual_help,
    render_inspiration_generator
)
from .workflow_guidance import (
    WorkflowGuidance,
    render_workflow_browser,
    render_active_workflow_guidance,
    render_workflow_quick_start
)
from .onboarding import (
    OnboardingSystem,
    render_onboarding_modal,
    render_first_creation_helper,
    render_help_sidebar,
    render_contextual_tips,
    render_inspiration_panel,
    render_achievement_system,
    render_progress_tracker
)

__all__ = [
    # Core components
    "render_chat_message",
    "handle_file_uploads", 
    "show_progress_indicator",
    "display_media_gallery",
    
    # Capability discovery
    "CapabilityDiscovery",
    "render_capability_browser",
    "render_workflow_templates", 
    "render_smart_suggestions",
    "get_contextual_hints",
    
    # Smart prompting
    "SmartPrompting",
    "render_smart_prompt_input",
    "render_prompt_templates",
    "render_contextual_help",
    "render_inspiration_generator",
    
    # Workflow guidance
    "WorkflowGuidance",
    "render_workflow_browser",
    "render_active_workflow_guidance",
    "render_workflow_quick_start",
    
    # Onboarding and help
    "OnboardingSystem",
    "render_onboarding_modal",
    "render_first_creation_helper",
    "render_help_sidebar",
    "render_contextual_tips",
    "render_inspiration_panel",
    "render_achievement_system",
    "render_progress_tracker"
]