"""
Interactive Onboarding and Help System
Guides new users through discovering and using MCP server capabilities
"""

from typing import Dict, List, Optional, Any
import streamlit as st
from .capability_discovery import CapabilityDiscovery
from .smart_prompting import SmartPrompting
from .workflow_guidance import WorkflowGuidance


class OnboardingSystem:
    """Manages interactive onboarding and help features"""
    
    def __init__(self):
        self.discovery = CapabilityDiscovery()
        self.smart_prompting = SmartPrompting()
        self.workflow_guidance = WorkflowGuidance()
        self.onboarding_steps = self._initialize_onboarding_steps()
    
    def _initialize_onboarding_steps(self) -> List[Dict[str, Any]]:
        """Initialize onboarding step definitions"""
        
        return [
            {
                "id": "welcome",
                "title": "Welcome to AI Creative Studio! 🎨",
                "content": """
                Transform your ideas into stunning multimedia content using AI-powered tools.
                
                **What you can create:**
                • 🖼️ Professional images and artwork
                • 🎬 Engaging videos and animations  
                • 🎵 Original music and soundtracks
                • 🎙️ High-quality voiceovers and narration
                • ✨ Complete multimedia projects
                """,
                "action": "Let's explore what's possible!",
                "skip_allowed": True
            },
            {
                "id": "server_status",
                "title": "Your Available Creative Tools 🔧",
                "content": """
                Let's see which AI tools are ready to use right now.
                
                Each tool specializes in different types of content:
                """,
                "action": "Check my available tools",
                "skip_allowed": False,
                "dynamic": True
            },
            {
                "id": "first_creation",
                "title": "Create Your First Masterpiece ✨",
                "content": """
                Ready to create something amazing? Let's start with a simple example.
                
                **Quick wins to try:**
                • "Create a sunset landscape"
                • "Generate upbeat background music"
                • "Make a professional headshot"
                
                Don't worry about getting it perfect - we'll guide you!
                """,
                "action": "Try my first creation",
                "skip_allowed": True
            },
            {
                "id": "advanced_features",
                "title": "Unlock Advanced Features 🚀", 
                "content": """
                **Ready for more?** Discover powerful features:
                
                • 🎯 **Guided Workflows** - Step-by-step project creation
                • 🎨 **Smart Templates** - Professional prompt templates
                • 🔍 **Capability Browser** - Explore all available tools
                • 💡 **AI Suggestions** - Get inspiration and ideas
                """,
                "action": "Show me advanced features",
                "skip_allowed": True
            },
            {
                "id": "completion",
                "title": "You're Ready to Create! 🎉",
                "content": """
                **Congratulations!** You're now ready to unleash your creativity.
                
                **Remember:**
                • Be descriptive in your prompts for better results
                • Try combining different tools for amazing effects
                • Use workflows for complex projects
                • Check the help section if you get stuck
                
                **Happy creating!** 🌟
                """,
                "action": "Start creating",
                "skip_allowed": False
            }
        ]
    
    def should_show_onboarding(self) -> bool:
        """Determine if onboarding should be shown"""
        
        # Show if user hasn't completed onboarding
        if not st.session_state.get("onboarding_completed", False):
            return True
        
        # Show if user explicitly requested it
        if st.session_state.get("show_onboarding", False):
            return True
        
        return False
    
    def get_current_onboarding_step(self) -> Dict[str, Any]:
        """Get the current onboarding step"""
        
        step_index = st.session_state.get("onboarding_step", 0)
        if step_index < len(self.onboarding_steps):
            return self.onboarding_steps[step_index]
        return self.onboarding_steps[-1]  # Return last step if out of range
    
    def advance_onboarding(self) -> bool:
        """Advance to next onboarding step"""
        
        current_step = st.session_state.get("onboarding_step", 0)
        if current_step < len(self.onboarding_steps) - 1:
            st.session_state.onboarding_step = current_step + 1
            return True
        else:
            # Onboarding complete
            st.session_state.onboarding_completed = True
            st.session_state.show_onboarding = False
            return False
    
    def skip_onboarding(self):
        """Skip the onboarding process"""
        st.session_state.onboarding_completed = True
        st.session_state.show_onboarding = False
    
    def restart_onboarding(self):
        """Restart onboarding from the beginning"""
        st.session_state.onboarding_step = 0
        st.session_state.onboarding_completed = False
        st.session_state.show_onboarding = True


@st.dialog("Welcome to AI Creative Studio")
def render_onboarding_modal():
    """Render onboarding as a modal dialog"""
    
    onboarding = OnboardingSystem()
    current_step = onboarding.get_current_onboarding_step()
    
    # Step indicator
    step_num = st.session_state.get("onboarding_step", 0) + 1
    total_steps = len(onboarding.onboarding_steps)
    st.progress(step_num / total_steps)
    st.caption(f"Step {step_num} of {total_steps}")
    
    # Step content
    st.markdown(current_step["content"])
    
    # Dynamic content for specific steps
    if current_step.get("dynamic"):
        if current_step["id"] == "server_status":
            render_server_status_onboarding()
    
    # Navigation buttons
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if current_step.get("skip_allowed", False):
            if st.button("⏩ Skip tour"):
                onboarding.skip_onboarding()
                st.rerun()
    
    with col2:
        if step_num > 1:
            if st.button("⬅️ Back"):
                st.session_state.onboarding_step = max(0, st.session_state.get("onboarding_step", 0) - 1)
                st.rerun()
    
    with col3:
        if st.button(current_step["action"]):
            print(f"🔥 ONBOARDING_MODAL: Action button clicked for step: {current_step['id']}")
            if current_step["id"] == "first_creation":
                # Set up first creation
                print(f"🔥 ONBOARDING_MODAL: Setting first_creation_mode = True")
                st.session_state.first_creation_mode = True
            elif current_step["id"] == "advanced_features":
                # Show advanced features
                print(f"🔥 ONBOARDING_MODAL: Setting show_advanced_features = True")
                st.session_state.show_advanced_features = True
            
            if not onboarding.advance_onboarding():
                # Onboarding complete
                st.balloons()
                st.success("🎉 Welcome to your creative journey!")
            
            print(f"🔥 ONBOARDING_MODAL: About to call st.rerun()")
            st.rerun()


def render_server_status_onboarding():
    """Render server status during onboarding"""
    
    # This would integrate with actual server status
    # For now, show example status
    st.subheader("🔧 Available Creative Tools")
    
    example_servers = {
        "imagen": {"status": "online", "description": "🖼️ Image generation and editing"},
        "veo": {"status": "online", "description": "🎬 Video creation and animation"},  
        "lyria": {"status": "online", "description": "🎵 Music composition"},
        "chirp3": {"status": "online", "description": "🎙️ Voice synthesis"},
        "gemini": {"status": "online", "description": "🤖 AI assistant and analysis"}
    }
    
    for server, info in example_servers.items():
        if info["status"] == "online":
            st.success(f"✅ **{server.title()}**: {info['description']}")
        else:
            st.error(f"❌ **{server.title()}**: {info['description']}")
    
    st.info("💡 More tools mean more creative possibilities! Each tool can work together to create amazing results.")


def render_first_creation_helper():
    """Render helper for user's first creation"""
    
    first_creation_mode = st.session_state.get("first_creation_mode", False)
    print(f"🔥 ONBOARDING: render_first_creation_helper() called, first_creation_mode = {first_creation_mode}")
    
    if not first_creation_mode:
        print(f"🔥 ONBOARDING: first_creation_mode is False, returning early")
        return
    
    st.info("🌟 **First Creation Mode Active** - We'll guide you through your first creation!")
    
    with st.container(border=True):
        st.subheader("✨ Let's Create Something Amazing!")
        
        # Suggest easy first prompts
        st.write("**Try one of these beginner-friendly prompts:**")
        
        easy_prompts = [
            "Create a beautiful sunset landscape",
            "Generate a friendly cartoon cat",
            "Make a professional logo design",
            "Compose relaxing piano music",
            "Create a motivational quote image"
        ]
        
        # Use stable key that doesn't change between reruns
        stable_prefix = "first_creation"
        print(f"🔥 ONBOARDING: About to render {len(easy_prompts)} suggestion buttons with stable prefix")
        
        for i, prompt in enumerate(easy_prompts):
            stable_key = f"{stable_prefix}_{i}"
            print(f"🔥 ONBOARDING: Rendering button {i}: '{prompt}' with key='{stable_key}'")
            if st.button(f"💡 {prompt}", key=stable_key):
                print(f"🔥 ONBOARDING: Button '{prompt}' clicked!")
                print(f"🔥 ONBOARDING: Setting suggested_prompt = '{prompt}'")
                st.session_state.suggested_prompt = prompt
                print(f"🔥 ONBOARDING: Set first_creation_mode = False")
                st.session_state.first_creation_mode = False
                st.success(f"Great choice! Prompt added to input. Now hit Enter to create!")
                print(f"🔥 ONBOARDING: About to call st.rerun()")
                st.rerun()
        
        # Option to use custom prompt
        st.write("**Or describe what you want to create:**")
        custom_prompt = st.text_input("Your idea:", placeholder="Describe what you want to create...", key="first_creation_custom_input")
        
        if custom_prompt and st.button("✨ Create This", key="first_creation_custom_btn"):
            st.session_state.suggested_prompt = custom_prompt
            st.session_state.first_creation_mode = False
            st.success("Perfect! Your prompt is ready. Hit Enter to create!")
            st.rerun()
        
        # Exit first creation mode
        if st.button("❌ Exit Helper", key="first_creation_exit_btn"):
            st.session_state.first_creation_mode = False
            st.rerun()


def render_help_sidebar():
    """Render contextual help in the sidebar"""
    
    st.sidebar.markdown("---")
    st.sidebar.subheader("🆘 Need Help?")
    
    # Quick help sections
    with st.sidebar.expander("💡 Getting Started", expanded=False):
        st.write("""
        **New here?**
        1. Check server status above
        2. Try a simple prompt like "sunset landscape"
        3. Explore templates and workflows
        4. Ask for help anytime!
        """)
    
    with st.sidebar.expander("🎯 Writing Great Prompts", expanded=False):
        st.write("""
        **Tips for better results:**
        • Be specific about style and mood
        • Include details like colors, lighting
        • Mention the intended use
        • Try different variations
        """)
    
    with st.sidebar.expander("🔧 Troubleshooting", expanded=False):
        st.write("""
        **Common issues:**
        • Server offline? Check status above
        • Slow generation? Some tools take time
        • Unexpected results? Try being more specific
        • Need inspiration? Use templates!
        """)
    
    # Quick actions
    st.sidebar.markdown("**Quick Actions:**")
    
    if st.sidebar.button("🎓 Restart Tour"):
        onboarding = OnboardingSystem()
        onboarding.restart_onboarding()
        st.rerun()
    
    if st.sidebar.button("🎲 Random Prompt"):
        smart_prompting = SmartPrompting()
        templates = smart_prompting.get_prompt_templates()
        if templates:
            import random
            random_template = random.choice(templates)
            prompt = smart_prompting.generate_prompt_from_template(random_template)
            st.session_state.suggested_prompt = prompt
            st.sidebar.success("Random prompt generated!")
            st.rerun()
    
    if st.sidebar.button("🔍 Browse Tools"):
        st.session_state.show_capability_browser = True
        st.rerun()


def render_contextual_tips(context: str, available_servers: List[str]):
    """Render contextual tips based on current context"""
    
    tips = {
        "empty_chat": [
            "💡 **First time?** Try 'Create a sunset landscape' to get started",
            "🎯 **Pro tip:** Be specific about style, mood, and details",
            "⚡ **Quick start:** Use the templates for ready-made prompts"
        ],
        "image_focus": [
            "🖼️ **Image tips:** Specify style (realistic, artistic, professional)",
            "🎨 **Color matters:** Mention color schemes for better results",  
            "📐 **Size counts:** Consider aspect ratios for your use case"
        ],
        "video_focus": [
            "🎬 **Video tips:** Keep descriptions clear and focused",
            "⏱️ **Timing:** Videos take 2-5 minutes to generate",
            "🎭 **Motion:** Describe the movement you want to see"
        ],
        "multi_server": [
            "🌟 **Combine tools:** Create an image, then animate it!",
            "🎵 **Add audio:** Combine visuals with music or narration",
            "📱 **Complete projects:** Use workflows for full productions"
        ]
    }
    
    # Determine best tip set
    if not available_servers:
        return
    elif len(available_servers) > 2:
        tip_set = tips["multi_server"]
    elif "imagen" in available_servers:
        tip_set = tips["image_focus"]
    elif "veo" in available_servers:
        tip_set = tips["video_focus"]
    else:
        tip_set = tips["empty_chat"]
    
    # Show tips
    for tip in tip_set[:2]:  # Show 2 tips max
        st.info(tip)


def render_inspiration_panel():
    """Render inspiration and examples panel"""
    
    st.subheader("✨ Need Inspiration?")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**🎨 Creative Prompts**")
        inspiration_prompts = [
            "Mystical forest with glowing mushrooms",
            "Cyberpunk city street at night",
            "Peaceful zen garden with koi pond",
            "Vintage travel poster for Mars"
        ]
        
        for prompt in inspiration_prompts[:2]:
            if st.button(f"💡 {prompt}", key=f"inspire_{prompt[:20]}"):
                st.session_state.suggested_prompt = prompt
                st.success("Inspiration added to input!")
                st.rerun()
    
    with col2:
        st.write("**🎬 Project Ideas**")
        project_ideas = [
            "Social media post with animation",
            "Product showcase video",
            "Podcast intro with music", 
            "Educational story with narration"
        ]
        
        for idea in project_ideas[:2]:
            if st.button(f"🚀 {idea}", key=f"project_{idea[:20]}"):
                st.session_state.suggested_workflow = idea
                st.success("Project idea selected!")
                st.rerun()


def render_achievement_system():
    """Render achievement/milestone system"""
    
    # Initialize achievements
    if 'achievements' not in st.session_state:
        st.session_state.achievements = {
            "first_creation": False,
            "multi_tool_user": False,
            "workflow_master": False,
            "creative_explorer": False
        }
    
    # Check for new achievements
    achievements_earned = []
    
    # First creation achievement
    if st.session_state.get("total_generations", 0) >= 1 and not st.session_state.achievements["first_creation"]:
        st.session_state.achievements["first_creation"] = True
        achievements_earned.append("🎉 First Creation - You've made your first AI-generated content!")
    
    # Multi-tool user achievement
    if st.session_state.get("tools_used", set()) and len(st.session_state.tools_used) >= 3 and not st.session_state.achievements["multi_tool_user"]:
        st.session_state.achievements["multi_tool_user"] = True
        achievements_earned.append("🌟 Multi-Tool Master - You've used 3 different creative tools!")
    
    # Show new achievements
    for achievement in achievements_earned:
        st.success(achievement)
        st.balloons()


def render_progress_tracker():
    """Render user progress and learning tracker"""
    
    with st.sidebar.expander("📈 Your Creative Journey", expanded=False):
        
        # Basic stats
        total_gens = st.session_state.get("total_generations", 0)
        tools_used = len(st.session_state.get("tools_used", set()))
        workflows_completed = st.session_state.get("workflows_completed", 0)
        
        st.metric("Creations Made", total_gens)
        st.metric("Tools Explored", tools_used)
        st.metric("Workflows Completed", workflows_completed)
        
        # Progress indicators
        if total_gens > 0:
            st.success("✅ First creation completed!")
        
        if tools_used >= 3:
            st.success("✅ Multi-tool explorer!")
        
        if workflows_completed > 0:
            st.success("✅ Workflow master!")
        
        # Next milestone
        if total_gens < 5:
            st.info(f"🎯 Next: Create {5 - total_gens} more items to unlock new features!")
        elif tools_used < 6:
            st.info(f"🎯 Next: Try {6 - tools_used} more tools to become a power user!")
        else:
            st.success("🌟 You're a creative master! Keep exploring!")