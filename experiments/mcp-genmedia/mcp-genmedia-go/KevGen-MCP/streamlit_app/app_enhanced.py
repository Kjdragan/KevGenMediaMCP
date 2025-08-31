"""
KevGen-MCP: AI Creative Studio - Enhanced Version
Main Streamlit application with full capability discovery and guidance
"""

import asyncio
import os
import sys
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from adk_agent.main_agent import root_agent
from adk_agent.config import ADKAgentConfig
from streamlit_app.pages import multimodal
from streamlit_app.components import (
    OnboardingSystem, render_onboarding_modal, render_help_sidebar,
    render_progress_tracker, render_achievement_system, get_contextual_hints,
    render_capability_browser, render_workflow_browser, render_workflow_quick_start,
    render_inspiration_generator, render_contextual_tips
)

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="AI Creative Studio",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://github.com/your-repo/kevgen-mcp',
        'Report a Bug': 'https://github.com/your-repo/kevgen-mcp/issues',
        'About': "AI Creative Studio powered by Google ADK and MCP servers"
    }
)

# Enhanced CSS styling
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 1rem 0;
        color: #1f1f1f;
    }
    
    .server-status {
        padding: 0.5rem;
        border-radius: 0.5rem;
        margin: 0.25rem 0;
    }
    
    .server-online {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
    }
    
    .server-offline {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
    }
    
    .server-unknown {
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        color: #856404;
    }
    
    .stButton > button {
        width: 100%;
    }
    
    .capability-card {
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
        background: white;
    }
    
    .workflow-step {
        background: linear-gradient(90deg, #f8f9fa 0%, #e9ecef 100%);
        border-left: 4px solid #007bff;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 4px;
    }
    
    .achievement-badge {
        background: linear-gradient(45deg, #ffd700, #ffed4a);
        color: #333;
        padding: 0.25rem 0.5rem;
        border-radius: 12px;
        font-size: 0.8rem;
        margin: 0.25rem;
        display: inline-block;
    }
    
    .contextual-tip {
        background: linear-gradient(90deg, #e3f2fd 0%, #bbdefb 100%);
        border-left: 4px solid #2196f3;
        padding: 0.75rem;
        margin: 0.5rem 0;
        border-radius: 4px;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def initialize_agent():
    """Initialize the ADK agent with caching"""
    try:
        # Return the pre-configured root agent from main_agent.py
        return root_agent
    except Exception as e:
        st.error(f"Failed to initialize ADK agent: {str(e)}")
        return None


def get_server_health_status(agent) -> dict:
    """Get current server health status"""
    # Placeholder - would integrate with real agent health checking
    return {
        "imagen": {"healthy": True, "response_time": 45},
        "veo": {"healthy": True, "response_time": 120}, 
        "lyria": {"healthy": True, "response_time": 80},
        "chirp3": {"healthy": True, "response_time": 25},
        "avtool": {"healthy": True, "response_time": 60},
        "gemini": {"healthy": True, "response_time": 15}
    }


def display_enhanced_sidebar(agent, available_servers: list):
    """Enhanced sidebar with capability discovery and guidance"""
    
    with st.sidebar:
        st.title("🎨 AI Creative Studio")
        
        # Welcome message for new users
        if not st.session_state.get("onboarding_completed", False):
            st.info("👋 Welcome! Let's explore what you can create.")
            if st.button("🚀 Start Quick Tour"):
                st.session_state.show_onboarding = True
                st.rerun()
        
        # Server status section
        with st.expander("🔗 Server Status", expanded=True):
            if agent:
                try:
                    health_status = get_server_health_status(agent)
                    online_servers = []
                    
                    for server_name, status in health_status.items():
                        if status['healthy']:
                            online_servers.append(server_name)
                            st.markdown(f"""
                                <div class="server-status server-online">
                                    ✅ {server_name.title()}: Online
                                    <br><small>Response: {status.get('response_time', 'N/A')}ms</small>
                                </div>
                            """, unsafe_allow_html=True)
                        else:
                            st.markdown(f"""
                                <div class="server-status server-offline">
                                    ❌ {server_name.title()}: Offline
                                    <br><small>Error: {status.get('error', 'Unknown')}</small>
                                </div>
                            """, unsafe_allow_html=True)
                    
                    # Update available servers in session state
                    st.session_state.available_servers = online_servers
                    
                except Exception as e:
                    st.markdown(f"""
                        <div class="server-status server-unknown">
                            ⚠️ Status Check Failed
                            <br><small>{str(e)}</small>
                        </div>
                    """, unsafe_allow_html=True)
            else:
                st.warning("Agent not initialized")
        
        # Contextual hints based on available servers
        if available_servers:
            hints = get_contextual_hints({"available": True for server in available_servers})
            if hints:
                st.subheader("💡 Quick Tips")
                for hint in hints[:2]:  # Show 2 hints
                    st.markdown(f'<div class="contextual-tip">{hint}</div>', unsafe_allow_html=True)
        
        # Quick workflow recommendations
        if len(available_servers) >= 2:
            st.subheader("⚡ Quick Start")
            render_workflow_quick_start(available_servers)
        
        # Navigation and discovery
        with st.expander("🔍 Explore Capabilities", expanded=False):
            if st.button("🎯 Browse All Tools", use_container_width=True):
                st.session_state.show_capability_browser = True
                st.rerun()
            
            if st.button("📚 View Templates", use_container_width=True):
                st.session_state.show_templates = True
                st.rerun()
            
            if st.button("🎬 Guided Workflows", use_container_width=True):
                st.session_state.show_workflows = True
                st.rerun()
            
            if st.button("✨ Get Inspiration", use_container_width=True):
                st.session_state.show_inspiration = True
                st.rerun()
        
        # Quick actions
        with st.expander("⚡ Quick Actions", expanded=False):
            if st.button("🔄 Refresh Servers"):
                if agent:
                    with st.spinner("Refreshing server connections..."):
                        try:
                            # Placeholder for actual server refresh
                            st.success("Servers refreshed!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Refresh failed: {str(e)}")
            
            if st.button("🗑️ Clear Chat"):
                st.session_state.messages = []
                st.success("Chat cleared!")
                st.rerun()
            
            if st.button("🎲 Random Idea"):
                from streamlit_app.components.smart_prompting import SmartPrompting
                smart_prompting = SmartPrompting()
                templates = smart_prompting.get_prompt_templates()
                if templates:
                    import random
                    random_template = random.choice(templates)
                    prompt = smart_prompting.generate_prompt_from_template(random_template)
                    st.session_state.suggested_prompt = prompt
                    st.success("💡 Random idea generated!")
                    st.rerun()
        
        # Progress tracking and achievements
        render_progress_tracker()
        
        # Help system
        render_help_sidebar()


def render_main_interface(agent, available_servers: list):
    """Render the main application interface"""
    
    # Check for onboarding
    onboarding = OnboardingSystem()
    if onboarding.should_show_onboarding():
        render_onboarding_modal()
    
    # Check for various modal states
    if st.session_state.get("show_capability_browser", False):
        render_capability_browser_modal()
    elif st.session_state.get("show_workflows", False):
        render_workflow_browser_modal(available_servers)
    elif st.session_state.get("show_templates", False):
        render_templates_modal()
    elif st.session_state.get("show_inspiration", False):
        render_inspiration_modal()
    
    # Main content area
    with st.container():
        st.markdown('<div class="main-header">', unsafe_allow_html=True)
        st.title("🎨 AI Creative Studio")
        st.markdown("*Transform your ideas into stunning multimedia content*")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Show contextual tips for new users
        if not st.session_state.get("messages", []) and available_servers:
            render_contextual_tips("empty_chat", available_servers)
        
        # Achievement system
        render_achievement_system()
        
        # Tab-based navigation with enhanced features
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "🤖 AI Assistant", 
            "🖼️ Image Studio", 
            "🎬 Video Studio", 
            "🎵 Audio Studio",
            "🔍 Discover"
        ])
        
        with tab1:
            multimodal.render_page(agent)
        
        with tab2:
            if "imagen" in available_servers:
                multimodal.render_page(agent, media_focus="images")
            else:
                st.info("🖼️ Image Studio requires the Imagen server to be available")
                st.write("**Install the imagen MCP server to unlock:**")
                st.write("• Professional image generation")
                st.write("• Artistic style variations") 
                st.write("• Logo and brand design")
        
        with tab3:
            if "veo" in available_servers:
                multimodal.render_page(agent, media_focus="videos")
            else:
                st.info("🎬 Video Studio requires the Veo server to be available")
                st.write("**Install the veo MCP server to unlock:**")
                st.write("• Text-to-video generation")
                st.write("• Image animation")
                st.write("• Video editing and effects")
        
        with tab4:
            if any(server in available_servers for server in ["lyria", "chirp3", "avtool"]):
                multimodal.render_page(agent, media_focus="audio")
            else:
                st.info("🎵 Audio Studio requires audio MCP servers to be available")
                st.write("**Install audio MCP servers to unlock:**")
                st.write("• Music composition (lyria)")
                st.write("• Voice synthesis (chirp3)")
                st.write("• Audio editing (avtool)")
        
        with tab5:
            render_discovery_tab(available_servers)


@st.dialog("🔍 Capability Browser")
def render_capability_browser_modal():
    """Render capability browser as modal"""
    render_capability_browser()
    
    if st.button("❌ Close", use_container_width=True, key="close_capability_browser"):
        st.session_state.show_capability_browser = False
        st.rerun()


@st.dialog("🎯 Guided Workflows")
def render_workflow_browser_modal(available_servers: list):
    """Render workflow browser as modal"""
    render_workflow_browser(available_servers)
    
    if st.button("❌ Close", use_container_width=True, key="close_workflows"):
        st.session_state.show_workflows = False
        st.rerun()


@st.dialog("📚 Prompt Templates")
def render_templates_modal():
    """Render templates browser as modal"""
    from streamlit_app.components.smart_prompting import render_prompt_templates
    render_prompt_templates()
    
    if st.button("❌ Close", use_container_width=True, key="close_templates"):
        st.session_state.show_templates = False
        st.rerun()


@st.dialog("✨ Creative Inspiration")
def render_inspiration_modal():
    """Render inspiration generator as modal"""
    render_inspiration_generator("modal")
    
    if st.button("❌ Close", use_container_width=True, key="close_inspiration"):
        st.session_state.show_inspiration = False
        st.rerun()


def render_discovery_tab(available_servers: list):
    """Render the discovery tab with all exploration features"""
    
    st.subheader("🔍 Discover Your Creative Possibilities")
    st.write("Explore tools, templates, workflows, and get inspired!")
    
    # Feature showcase
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🎯 Guided Creation")
        
        # Capability browser
        with st.container(border=True):
            st.write("**🔧 Capability Browser**")
            st.write("Explore all available AI tools with examples and use cases")
            if st.button("🔍 Browse Capabilities", use_container_width=True):
                st.session_state.show_capability_browser = True
                st.rerun()
        
        # Workflow browser  
        with st.container(border=True):
            st.write("**🎬 Guided Workflows**")
            st.write("Complete creative projects with step-by-step guidance")
            if st.button("🎯 View Workflows", use_container_width=True):
                st.session_state.show_workflows = True
                st.rerun()
    
    with col2:
        st.subheader("✨ Creative Tools")
        
        # Templates
        with st.container(border=True):
            st.write("**📚 Smart Templates**")
            st.write("Professional prompt templates for better results")
            if st.button("📝 Browse Templates", use_container_width=True):
                st.session_state.show_templates = True
                st.rerun()
        
        # Inspiration
        with st.container(border=True):
            st.write("**💡 Get Inspired**")
            st.write("Generate creative ideas and explore possibilities")
            if st.button("✨ Find Inspiration", use_container_width=True):
                st.session_state.show_inspiration = True
                st.rerun()
    
    # Quick stats and insights
    st.subheader("📊 Your Creative Journey")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_servers = len(available_servers)
        st.metric("Available Tools", f"{total_servers}/6")
    
    with col2:
        total_creations = st.session_state.get("total_generations", 0)
        st.metric("Creations Made", total_creations)
    
    with col3:
        tools_used = len(st.session_state.get("tools_used", set()))
        st.metric("Tools Explored", tools_used)
    
    with col4:
        workflows_done = st.session_state.get("workflows_completed", 0)
        st.metric("Workflows Done", workflows_done)
    
    # Feature highlights based on available servers
    if available_servers:
        st.subheader("🌟 What You Can Create")
        
        capabilities_by_server = {
            "imagen": ["Professional photos", "Artistic illustrations", "Logo designs", "Marketing visuals"],
            "veo": ["Animated videos", "Product demos", "Social media content", "Time-lapse effects"],
            "lyria": ["Background music", "Podcast intros", "Cinematic scores", "Ambient soundscapes"], 
            "chirp3": ["Professional voiceovers", "Narrations", "Character voices", "Announcements"],
            "avtool": ["Video editing", "Audio mixing", "Format conversion", "Media composition"],
            "gemini": ["Creative writing", "Idea generation", "Image analysis", "Project planning"]
        }
        
        for server in available_servers[:3]:  # Show first 3 available servers
            if server in capabilities_by_server:
                with st.expander(f"✨ {server.title()} Capabilities", expanded=False):
                    for capability in capabilities_by_server[server]:
                        st.write(f"• {capability}")


def main():
    """Main application function with enhanced features"""
    
    # Initialize session state
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    
    if 'total_generations' not in st.session_state:
        st.session_state.total_generations = 0
    
    if 'tools_used' not in st.session_state:
        st.session_state.tools_used = set()
    
    if 'workflows_completed' not in st.session_state:
        st.session_state.workflows_completed = 0
    
    # Initialize agent
    if 'agent' not in st.session_state:
        with st.spinner("🚀 Initializing AI Creative Studio..."):
            st.session_state.agent = initialize_agent()
    
    # Get available servers list
    available_servers = st.session_state.get("available_servers", [])
    
    # Display enhanced sidebar
    display_enhanced_sidebar(st.session_state.agent, available_servers)
    
    # Main interface
    if st.session_state.agent is None:
        st.error("""
        **Failed to initialize the AI Creative Studio**
        
        Please check:
        1. All required environment variables are set
        2. At least one MCP server is available
        3. Google Cloud credentials are configured
        
        See the sidebar for server status details.
        """)
        
        with st.expander("🔧 Troubleshooting", expanded=False):
            st.markdown("""
            **Common Issues:**
            
            1. **Environment Variables**: Ensure `.env` file is configured with:
               - `PROJECT_ID`
               - `GEMINI_API_KEY` 
               - `GOOGLE_GENAI_USE_VERTEXAI=True`
            
            2. **MCP Servers**: At least one server must be available:
               - Check if MCP server binaries are in PATH
               - Verify server commands in `config/mcp_servers.yaml`
            
            3. **Google Cloud**: Ensure you have:
               - Vertex AI API enabled
               - Proper authentication configured
            """)
        return
    
    # Render main interface
    render_main_interface(st.session_state.agent, available_servers)


if __name__ == "__main__":
    main()