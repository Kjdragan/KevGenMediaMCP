"""
KevGen-MCP: AI Creative Studio
Main Streamlit application entry point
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

from adk_agent.main_agent import KevGenADKAgent
from adk_agent.config import ADKAgentConfig
from streamlit_app.pages import multimodal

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

# Custom CSS for better styling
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
    
    .upload-area {
        border: 2px dashed #ccc;
        border-radius: 10px;
        padding: 20px;
        text-align: center;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def initialize_agent():
    """Initialize the ADK agent with caching"""
    try:
        config = ADKAgentConfig.load_from_env()
        agent = KevGenADKAgent(config)
        return agent
    except Exception as e:
        st.error(f"Failed to initialize ADK agent: {str(e)}")
        return None


def display_sidebar():
    """Display the sidebar with server status and controls"""
    with st.sidebar:
        st.logo("🎨")
        st.title("AI Creative Studio")
        
        # Server status section
        with st.expander("🔗 Server Status", expanded=True):
            if 'agent' in st.session_state and st.session_state.agent:
                agent = st.session_state.agent
                
                # Get server health status
                try:
                    health_status = asyncio.run(agent.get_server_health_status())
                    
                    for server_name, status in health_status.items():
                        if status['healthy']:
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
                            
                except Exception as e:
                    st.markdown(f"""
                        <div class="server-status server-unknown">
                            ⚠️ Status Check Failed
                            <br><small>{str(e)}</small>
                        </div>
                    """, unsafe_allow_html=True)
            else:
                st.warning("Agent not initialized")
        
        # Quick actions
        with st.expander("⚡ Quick Actions", expanded=False):
            if st.button("🔄 Refresh Servers"):
                if 'agent' in st.session_state and st.session_state.agent:
                    with st.spinner("Refreshing server connections..."):
                        try:
                            asyncio.run(st.session_state.agent.refresh_connections())
                            st.success("Servers refreshed!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Refresh failed: {str(e)}")
            
            if st.button("🗑️ Clear Chat"):
                st.session_state.messages = []
                st.rerun()
        
        # Generation stats
        with st.expander("📊 Generation Stats", expanded=False):
            if 'generation_stats' not in st.session_state:
                st.session_state.generation_stats = {
                    'images': 0,
                    'videos': 0,
                    'audio': 0,
                    'total': 0
                }
            
            stats = st.session_state.generation_stats
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Images", stats['images'])
                st.metric("Videos", stats['videos'])
            with col2:
                st.metric("Audio", stats['audio'])  
                st.metric("Total", stats['total'])


def main():
    """Main application function"""
    
    # Initialize session state
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    
    if 'agent' not in st.session_state:
        with st.spinner("Initializing AI Creative Studio..."):
            st.session_state.agent = initialize_agent()
    
    # Display sidebar
    display_sidebar()
    
    # Main content area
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
    
    # Navigation setup
    if 'current_page' not in st.session_state:
        st.session_state.current_page = 'multimodal'
    
    # Page navigation
    with st.container():
        st.markdown('<div class="main-header">', unsafe_allow_html=True)
        st.title("🎨 AI Creative Studio")
        st.markdown("*Generate images, videos, music, and more with AI*")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Tab-based navigation
        tab1, tab2, tab3, tab4 = st.tabs(["🤖 AI Assistant", "🖼️ Image Studio", "🎬 Video Studio", "🎵 Audio Studio"])
        
        with tab1:
            multimodal.render_page(st.session_state.agent)
        
        with tab2:
            st.info("🚧 Image Studio - Coming in Phase 3")
            multimodal.render_page(st.session_state.agent, media_focus="images")
        
        with tab3:
            st.info("🚧 Video Studio - Coming in Phase 3")
            multimodal.render_page(st.session_state.agent, media_focus="videos")
        
        with tab4:
            st.info("🚧 Audio Studio - Coming in Phase 3")
            multimodal.render_page(st.session_state.agent, media_focus="audio")


if __name__ == "__main__":
    main()