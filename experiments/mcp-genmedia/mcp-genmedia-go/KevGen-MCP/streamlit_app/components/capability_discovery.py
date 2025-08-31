"""
Capability Discovery and Guidance System
Helps users understand what MCP servers can do and provides examples
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple
import streamlit as st
import json

@dataclass
class ToolCapability:
    """Represents a tool capability with examples and guidance"""
    name: str
    server: str
    description: str
    category: str
    examples: List[str]
    parameters: Dict[str, Any]
    use_cases: List[str]
    difficulty: str  # "beginner", "intermediate", "advanced"
    estimated_time: str  # e.g., "30-60 seconds"
    output_type: str  # "image", "video", "audio", "text"


class CapabilityDiscovery:
    """Manages discovery and presentation of MCP server capabilities"""
    
    def __init__(self):
        self.capabilities = self._initialize_capabilities()
        self.workflow_templates = self._initialize_workflow_templates()
    
    def _initialize_capabilities(self) -> Dict[str, ToolCapability]:
        """Initialize known MCP server capabilities with examples"""
        
        capabilities = {
            # Imagen capabilities
            "imagen_t2i": ToolCapability(
                name="imagen_t2i",
                server="imagen",
                description="Generate high-quality images from text descriptions using Imagen 3/4",
                category="Image Generation",
                examples=[
                    "Create a photorealistic image of a sunset over mountains",
                    "Generate a minimalist logo design for a tech startup",
                    "Design a fantasy landscape with floating islands",
                    "Create a professional headshot of a businesswoman",
                    "Generate concept art for a cyberpunk cityscape"
                ],
                parameters={
                    "prompt": "Text description of the image to generate",
                    "aspect_ratio": "Image dimensions (1:1, 16:9, 9:16, etc.)",
                    "model": "Imagen model version (imagen-3 or imagen-4)",
                    "number_of_images": "How many variations to generate (1-8)"
                },
                use_cases=[
                    "Marketing materials and social media content",
                    "Concept art and creative brainstorming",
                    "Product mockups and prototypes", 
                    "Educational illustrations",
                    "Personal creative projects"
                ],
                difficulty="beginner",
                estimated_time="30-90 seconds",
                output_type="image"
            ),
            
            # Veo capabilities
            "veo_t2v": ToolCapability(
                name="veo_t2v",
                server="veo",
                description="Create videos from text descriptions using Google's Veo model",
                category="Video Generation",
                examples=[
                    "Generate a video of waves crashing on a beach at sunset",
                    "Create an animation of a cat walking through a garden",
                    "Make a time-lapse video of clouds moving across the sky",
                    "Generate a product demonstration video",
                    "Create a short film scene of rain falling on city streets"
                ],
                parameters={
                    "prompt": "Text description of the video to generate",
                    "duration": "Video length in seconds (typically 5-10s)",
                    "aspect_ratio": "Video dimensions (16:9, 9:16, 1:1)",
                    "motion_intensity": "How much movement in the video"
                },
                use_cases=[
                    "Social media content and marketing videos",
                    "Concept videos for presentations",
                    "Creative storytelling and filmmaking",
                    "Product demonstrations",
                    "Educational content"
                ],
                difficulty="intermediate",
                estimated_time="2-5 minutes",
                output_type="video"
            ),
            
            "veo_i2v": ToolCapability(
                name="veo_i2v",
                server="veo",
                description="Animate static images into videos using Veo",
                category="Video Generation",
                examples=[
                    "Animate a portrait photo to show subtle facial movements",
                    "Make a landscape photo come alive with moving elements",
                    "Add motion to a product photo for marketing",
                    "Create cinemagraph effects from still images",
                    "Animate artwork to show dynamic elements"
                ],
                parameters={
                    "image": "Input image to animate",
                    "prompt": "Description of desired animation",
                    "duration": "Animation length",
                    "motion_intensity": "Amount of movement"
                },
                use_cases=[
                    "Bringing photographs to life",
                    "Creating dynamic marketing content",
                    "Social media engagement content",
                    "Artistic expression and creativity",
                    "Product showcase videos"
                ],
                difficulty="intermediate",
                estimated_time="2-5 minutes",
                output_type="video"
            ),
            
            # Lyria capabilities
            "lyria_generate_music": ToolCapability(
                name="lyria_generate_music",
                server="lyria",
                description="Compose original music from text descriptions using Lyria",
                category="Music Generation",
                examples=[
                    "Create upbeat electronic music for a workout playlist",
                    "Generate a peaceful piano melody for meditation",
                    "Compose cinematic orchestral music for a film scene",
                    "Make a catchy pop song instrumental",
                    "Create ambient background music for studying"
                ],
                parameters={
                    "prompt": "Description of the music style and mood",
                    "duration": "Length of the composition",
                    "genre": "Musical genre or style",
                    "instruments": "Specific instruments to feature"
                },
                use_cases=[
                    "Background music for videos and presentations",
                    "Podcast intros and outros",
                    "Game soundtrack creation",
                    "Personal music composition",
                    "Commercial and advertising music"
                ],
                difficulty="beginner",
                estimated_time="1-3 minutes",
                output_type="audio"
            ),
            
            # Chirp3 capabilities
            "chirp_tts": ToolCapability(
                name="chirp_tts",
                server="chirp3",
                description="Convert text to high-quality speech using Chirp3-HD voices",
                category="Speech Synthesis",
                examples=[
                    "Create a professional voiceover for a presentation",
                    "Generate narration for an educational video",
                    "Make an audiobook reading from text",
                    "Create a podcast intro with custom voice",
                    "Generate multilingual announcements"
                ],
                parameters={
                    "text": "Text to convert to speech",
                    "voice": "Voice model and style",
                    "language": "Language and accent",
                    "speed": "Speaking rate",
                    "pitch": "Voice pitch adjustment"
                },
                use_cases=[
                    "Video narration and voiceovers",
                    "Accessibility features for text content",
                    "Language learning and pronunciation",
                    "Interactive applications and chatbots",
                    "Audio content creation"
                ],
                difficulty="beginner",
                estimated_time="10-30 seconds",
                output_type="audio"
            ),
            
            # AVTool capabilities
            "av_compose": ToolCapability(
                name="av_compose",
                server="avtool",
                description="Edit and compose audio/video content using ffmpeg tools",
                category="Media Editing",
                examples=[
                    "Combine a video with background music",
                    "Create a GIF from a video clip",
                    "Add a voiceover to a video",
                    "Trim and edit video segments",
                    "Convert between different media formats"
                ],
                parameters={
                    "input_files": "Source media files",
                    "operation": "Type of editing operation",
                    "output_format": "Desired output format",
                    "settings": "Quality and encoding settings"
                },
                use_cases=[
                    "Video post-production and editing",
                    "Social media content optimization",
                    "Format conversion and compression",
                    "Multi-media presentations",
                    "Creative video effects"
                ],
                difficulty="intermediate",
                estimated_time="30 seconds - 2 minutes",
                output_type="video"
            ),
            
            # Gemini capabilities
            "gemini_multimodal": ToolCapability(
                name="gemini_multimodal",
                server="gemini",
                description="AI assistant for analyzing images and generating creative content",
                category="AI Assistant",
                examples=[
                    "Analyze an image and suggest improvements",
                    "Generate creative writing based on a photo",
                    "Create detailed descriptions of visual content",
                    "Help brainstorm ideas for creative projects",
                    "Provide feedback on design concepts"
                ],
                parameters={
                    "prompt": "Your question or request",
                    "images": "Optional images for analysis",
                    "context": "Additional context or requirements"
                },
                use_cases=[
                    "Creative brainstorming and ideation",
                    "Image analysis and description",
                    "Content creation assistance",
                    "Design feedback and suggestions",
                    "Multi-modal conversation and help"
                ],
                difficulty="beginner",
                estimated_time="5-15 seconds",
                output_type="text"
            )
        }
        
        return capabilities
    
    def _initialize_workflow_templates(self) -> Dict[str, Dict[str, Any]]:
        """Initialize pre-built workflow templates"""
        
        return {
            "social_media_post": {
                "name": "📱 Social Media Content Creation",
                "title": "📱 Social Media Content Creation", 
                "description": "Create engaging social media content with image, video, and text",
                "difficulty": "beginner",
                "estimated_time": "3-5 minutes",
                "required_servers": ["imagen", "veo", "gemini"],
                "media_types": ["image", "video"],
                "steps": [
                    {
                        "tool": "imagen_t2i",
                        "description": "Generate an eye-catching image",
                        "example": "Create a vibrant image of [your topic]"
                    },
                    {
                        "tool": "veo_i2v", 
                        "description": "Animate the image for engagement",
                        "example": "Add subtle motion to make it more dynamic"
                    },
                    {
                        "tool": "gemini_multimodal",
                        "description": "Generate catchy caption text",
                        "example": "Write an engaging social media caption for this content"
                    }
                ],
                "use_cases": ["Instagram posts", "Twitter content", "LinkedIn updates", "Facebook posts"]
            },
            
            "marketing_video": {
                "name": "🎬 Marketing Video Production",
                "title": "🎬 Marketing Video Production",
                "description": "Create a complete marketing video with visuals, music, and narration",
                "difficulty": "intermediate", 
                "estimated_time": "8-12 minutes",
                "required_servers": ["imagen", "veo", "lyria", "chirp3"],
                "media_types": ["video", "audio"],
                "steps": [
                    {
                        "tool": "imagen_t2i",
                        "description": "Create product or concept visuals",
                        "example": "Generate professional product showcase images"
                    },
                    {
                        "tool": "veo_t2v",
                        "description": "Create dynamic video content",
                        "example": "Make a video showing the product in action"
                    },
                    {
                        "tool": "lyria_generate_music",
                        "description": "Compose background music",
                        "example": "Create upbeat commercial background music"
                    },
                    {
                        "tool": "chirp_tts",
                        "description": "Generate professional narration",
                        "example": "Create voiceover explaining the product benefits"
                    },
                    {
                        "tool": "av_compose",
                        "description": "Combine all elements into final video",
                        "example": "Mix video, music, and narration together"
                    }
                ],
                "use_cases": ["Product launches", "Brand videos", "Advertisements", "Explainer videos"]
            },
            
            "creative_story": {
                "name": "📖 Creative Storytelling",
                "title": "📖 Creative Storytelling",
                "description": "Bring stories to life with visuals, animation, and audio",
                "difficulty": "intermediate",
                "estimated_time": "10-15 minutes",
                "required_servers": ["gemini", "imagen", "veo", "lyria", "chirp3"],
                "media_types": ["image", "video", "audio"],
                "steps": [
                    {
                        "tool": "gemini_multimodal",
                        "description": "Develop the story concept",
                        "example": "Help me create a short story about [your theme]"
                    },
                    {
                        "tool": "imagen_t2i",
                        "description": "Visualize key story moments",
                        "example": "Create illustrations for each story scene"
                    },
                    {
                        "tool": "veo_i2v",
                        "description": "Animate story scenes",
                        "example": "Bring the illustrations to life with animation"
                    },
                    {
                        "tool": "chirp_tts",
                        "description": "Create narration",
                        "example": "Generate storyteller voice reading the story"
                    },
                    {
                        "tool": "lyria_generate_music",
                        "description": "Add atmospheric music",
                        "example": "Compose mood-appropriate background music"
                    }
                ],
                "use_cases": ["Children's stories", "Educational content", "Creative projects", "Presentations"]
            },
            
            "podcast_intro": {
                "name": "🎙️ Podcast Intro Creation",
                "title": "🎙️ Podcast Intro Creation",
                "description": "Design a professional podcast introduction with music and voiceover",
                "difficulty": "beginner",
                "estimated_time": "5-8 minutes",
                "required_servers": ["imagen", "lyria", "chirp3", "avtool"],
                "media_types": ["image", "audio"],
                "steps": [
                    {
                        "tool": "imagen_t2i",
                        "description": "Create podcast artwork",
                        "example": "Design a professional podcast logo and artwork"
                    },
                    {
                        "tool": "lyria_generate_music",
                        "description": "Compose intro music",
                        "example": "Create catchy 15-20 second intro music"
                    },
                    {
                        "tool": "chirp_tts",
                        "description": "Generate intro voiceover",
                        "example": "Welcome to [Podcast Name], where we discuss..."
                    },
                    {
                        "tool": "av_compose",
                        "description": "Mix music and voice",
                        "example": "Combine intro music with voiceover"
                    }
                ],
                "use_cases": ["New podcast launches", "Refreshing existing shows", "Episode intros", "Brand building"]
            }
        }
    
    def get_capabilities_by_server(self, server_name: str) -> List[ToolCapability]:
        """Get all capabilities for a specific server"""
        return [cap for cap in self.capabilities.values() if cap.server == server_name]
    
    def get_capabilities_by_category(self, category: str) -> List[ToolCapability]:
        """Get all capabilities in a specific category"""
        return [cap for cap in self.capabilities.values() if cap.category == category]
    
    def get_capabilities_by_difficulty(self, difficulty: str) -> List[ToolCapability]:
        """Get capabilities filtered by difficulty level"""
        return [cap for cap in self.capabilities.values() if cap.difficulty == difficulty]
    
    def get_random_examples(self, n: int = 5) -> List[Tuple[str, str]]:
        """Get random examples for inspiration"""
        import random
        examples = []
        for cap in self.capabilities.values():
            for example in cap.examples:
                examples.append((cap.name, example))
        return random.sample(examples, min(n, len(examples)))
    
    def suggest_prompts_for_capability(self, capability_name: str) -> List[str]:
        """Get example prompts for a specific capability"""
        if capability_name in self.capabilities:
            return self.capabilities[capability_name].examples
        return []
    
    def get_workflow_suggestions(self, user_goal: str) -> List[str]:
        """Suggest workflows based on user's goal"""
        user_goal_lower = user_goal.lower()
        suggestions = []
        
        for workflow_id, workflow in self.workflow_templates.items():
            # Simple keyword matching for suggestions
            if any(keyword in user_goal_lower for keyword in ["social", "post", "instagram", "twitter"]):
                if workflow_id == "social_media_post":
                    suggestions.append(workflow_id)
            elif any(keyword in user_goal_lower for keyword in ["video", "marketing", "commercial", "ad"]):
                if workflow_id == "marketing_video":
                    suggestions.append(workflow_id)
            elif any(keyword in user_goal_lower for keyword in ["story", "creative", "narrative"]):
                if workflow_id == "creative_story":
                    suggestions.append(workflow_id)
            elif any(keyword in user_goal_lower for keyword in ["podcast", "intro", "show"]):
                if workflow_id == "podcast_intro":
                    suggestions.append(workflow_id)
        
        return suggestions[:3]  # Return top 3 suggestions
    
    def analyze_user_intent(self, user_input: str) -> Dict[str, Any]:
        """Analyze user input to determine intent and context"""
        if not user_input:
            return {}
        
        user_input_lower = user_input.lower()
        context = {}
        
        # Detect intent keywords
        if any(keyword in user_input_lower for keyword in ["create", "generate", "make", "produce"]):
            context["intent"] = "create"
        elif any(keyword in user_input_lower for keyword in ["edit", "modify", "change", "update"]):
            context["intent"] = "edit"
        elif any(keyword in user_input_lower for keyword in ["convert", "transform", "change format"]):
            context["intent"] = "convert"
        else:
            context["intent"] = "unknown"
        
        # Detect media types
        media_types = []
        if any(keyword in user_input_lower for keyword in ["image", "picture", "photo", "visual"]):
            media_types.append("image")
        if any(keyword in user_input_lower for keyword in ["video", "clip", "movie", "film"]):
            media_types.append("video")
        if any(keyword in user_input_lower for keyword in ["music", "song", "audio", "sound"]):
            media_types.append("audio")
        if any(keyword in user_input_lower for keyword in ["voice", "speech", "narration", "talk"]):
            media_types.append("voice")
        
        context["media_types"] = media_types
        context["keywords"] = user_input_lower.split()
        
        return context
    
    def get_relevant_capabilities(self, available_servers: List[str], context: Dict[str, Any] = None) -> List[ToolCapability]:
        """Get capabilities relevant to user context and available servers"""
        relevant_caps = []
        
        # If no context provided, return random capabilities from available servers
        if not context:
            for server_name in available_servers:
                server_caps = self.get_capabilities_by_server(server_name)
                relevant_caps.extend(server_caps[:2])  # Add up to 2 capabilities per server
            return relevant_caps[:6]  # Return top 6
        
        # Filter capabilities based on context
        media_types = context.get("media_types", [])
        intent = context.get("intent", "")
        keywords = context.get("keywords", [])
        
        # Match capabilities to media types and intent
        for cap_name, capability in self.capabilities.items():
            # Skip if server not available
            if capability.server not in available_servers:
                continue
            
            # Match by media type
            if media_types:
                cap_media_match = False
                for media_type in media_types:
                    if (media_type == "image" and "image" in capability.output_type.lower()) or \
                       (media_type == "video" and "video" in capability.output_type.lower()) or \
                       (media_type == "audio" and "audio" in capability.output_type.lower()) or \
                       (media_type == "voice" and "audio" in capability.output_type.lower()):
                        cap_media_match = True
                        break
                
                if cap_media_match:
                    relevant_caps.append(capability)
            
            # Match by keywords in description or examples
            elif keywords:
                for keyword in keywords:
                    if keyword in capability.description.lower() or \
                       any(keyword in example.lower() for example in capability.examples):
                        relevant_caps.append(capability)
                        break
        
        # If no specific matches, return some capabilities from available servers
        if not relevant_caps:
            for server_name in available_servers:
                server_caps = self.get_capabilities_by_server(server_name)
                relevant_caps.extend(server_caps[:1])  # Add 1 capability per server
        
        return relevant_caps[:6]  # Return top 6 relevant capabilities
    
    def get_suggested_workflows(self, available_servers: List[str], context: Dict[str, Any] = None) -> Dict[str, Dict[str, Any]]:
        """Get workflow suggestions based on available servers and context"""
        suggested_workflows = {}
        
        if not available_servers:
            return suggested_workflows
        
        # If context is available, filter workflows based on intent and media types
        if context:
            intent = context.get("intent", "")
            media_types = context.get("media_types", [])
            keywords = context.get("keywords", [])
            
            # Match workflows to context
            for workflow_id, workflow in self.workflow_templates.items():
                # Check if required servers are available
                required_servers = workflow.get("required_servers", [])
                if not all(server in available_servers for server in required_servers):
                    continue
                
                # Match by media types
                workflow_media_types = workflow.get("media_types", [])
                if media_types and any(mt in workflow_media_types for mt in media_types):
                    suggested_workflows[workflow_id] = workflow
                    continue
                
                # Match by keywords
                workflow_desc = workflow.get("description", "").lower()
                workflow_name = workflow.get("name", "").lower()
                if keywords and any(keyword in workflow_desc or keyword in workflow_name for keyword in keywords):
                    suggested_workflows[workflow_id] = workflow
        
        # If no context matches or no context provided, return some workflows based on available servers
        if not suggested_workflows:
            for workflow_id, workflow in list(self.workflow_templates.items())[:3]:  # Return first 3
                required_servers = workflow.get("required_servers", [])
                if all(server in available_servers for server in required_servers):
                    suggested_workflows[workflow_id] = workflow
        
        return suggested_workflows


def render_capability_browser():
    """Render the capability discovery interface"""
    
    discovery = CapabilityDiscovery()
    
    st.subheader("🔍 Discover What You Can Create")
    
    # Filter options
    col1, col2, col3 = st.columns(3)
    
    with col1:
        categories = list(set(cap.category for cap in discovery.capabilities.values()))
        selected_category = st.selectbox("Filter by category:", ["All"] + categories, key="capability_category_filter")
    
    with col2:
        difficulties = ["All", "beginner", "intermediate", "advanced"]
        selected_difficulty = st.selectbox("Filter by difficulty:", difficulties, key="capability_difficulty_filter")
    
    with col3:
        output_types = list(set(cap.output_type for cap in discovery.capabilities.values()))
        selected_output = st.selectbox("Filter by output:", ["All"] + output_types, key="capability_output_filter")
    
    # Get filtered capabilities
    capabilities = list(discovery.capabilities.values())
    
    if selected_category != "All":
        capabilities = [cap for cap in capabilities if cap.category == selected_category]
    
    if selected_difficulty != "All":
        capabilities = [cap for cap in capabilities if cap.difficulty == selected_difficulty]
    
    if selected_output != "All":
        capabilities = [cap for cap in capabilities if cap.output_type == selected_output]
    
    # Display capabilities
    for cap in capabilities:
        render_capability_card(cap)


def render_capability_card(capability: ToolCapability):
    """Render a single capability card"""
    
    with st.container(border=True):
        # Header
        col1, col2, col3 = st.columns([3, 1, 1])
        
        with col1:
            st.subheader(f"{capability.name}")
            st.caption(f"🔧 {capability.server} • {capability.category}")
        
        with col2:
            difficulty_colors = {
                "beginner": "🟢",
                "intermediate": "🟡", 
                "advanced": "🔴"
            }
            st.caption(f"{difficulty_colors.get(capability.difficulty, '⚪')} {capability.difficulty}")
        
        with col3:
            st.caption(f"⏱️ {capability.estimated_time}")
        
        # Description
        st.write(capability.description)
        
        # Examples section
        with st.expander("💡 Example Prompts", expanded=False):
            for i, example in enumerate(capability.examples[:3]):  # Show first 3 examples
                st.code(example, language=None)
                if st.button(f"Try this example", key=f"try_{capability.name}_{i}"):
                    st.session_state.suggested_prompt = example
                    st.success(f"✨ Prompt added to chat input!")
                    st.rerun()
        
        # Use cases
        with st.expander("🎯 Use Cases", expanded=False):
            for use_case in capability.use_cases:
                st.write(f"• {use_case}")
        
        # Parameters
        if capability.parameters:
            with st.expander("⚙️ Parameters", expanded=False):
                for param, description in capability.parameters.items():
                    st.write(f"**{param}**: {description}")


def render_workflow_templates():
    """Render workflow template browser"""
    
    discovery = CapabilityDiscovery()
    
    st.subheader("🎯 Workflow Templates")
    st.write("Complete workflows that combine multiple tools for common tasks")
    
    for workflow_id, workflow in discovery.workflow_templates.items():
        with st.container(border=True):
            # Header
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.subheader(workflow["title"])
                st.write(workflow["description"])
            
            with col2:
                difficulty_colors = {
                    "beginner": "🟢",
                    "intermediate": "🟡",
                    "advanced": "🔴"
                }
                st.caption(f"{difficulty_colors.get(workflow['difficulty'], '⚪')} {workflow['difficulty']}")
                st.caption(f"⏱️ {workflow['estimated_time']}")
            
            # Steps
            with st.expander("📋 Workflow Steps", expanded=False):
                for i, step in enumerate(workflow["steps"], 1):
                    st.write(f"**Step {i}: {step['tool']}**")
                    st.write(f"   {step['description']}")
                    st.code(step['example'], language=None)
                    st.write("")
            
            # Use cases
            st.write("**Perfect for:**")
            for use_case in workflow["use_cases"]:
                st.write(f"• {use_case}")
            
            if st.button(f"🚀 Start this workflow", key=f"start_{workflow_id}"):
                st.session_state.active_workflow = workflow_id
                st.success(f"✨ {workflow['title']} workflow activated!")


def render_smart_suggestions(user_input: str = ""):
    """Render smart suggestions based on available capabilities"""
    
    import uuid
    unique_id = str(uuid.uuid4())[:8]
    
    discovery = CapabilityDiscovery()
    
    # Get available servers from session state or detect them
    available_servers = st.session_state.get('available_servers', [])
    
    if not available_servers:
        st.info("🔌 Connect MCP servers to see smart suggestions")
        return
    
    # Analyze user input for context
    context = discovery.analyze_user_intent(user_input) if user_input else None
    
    # Get relevant capabilities
    relevant_caps = discovery.get_relevant_capabilities(available_servers, context)
    
    if not relevant_caps:
        st.info("🤔 No specific suggestions available. Try describing what you want to create!")
        return
    
    # Show capability suggestions
    st.subheader("✨ Smart Suggestions")
    
    for capability in relevant_caps:
        with st.expander(f"🔧 {capability.name}", expanded=False):
            st.write(capability.description)
            
            # Show examples
            if capability.examples:
                st.write("**Examples:**")
                for i, example in enumerate(capability.examples[:2]):  # Show first 2 examples
                    if st.button(f"💡 {example}", key=f"example_{capability.name}_{i}_{unique_id}"):
                        st.session_state.suggested_prompt = example
                        st.rerun()
    
    # Show workflow suggestions if available
    workflows = discovery.get_suggested_workflows(available_servers, context)
    
    if workflows:
        st.subheader("🔄 Suggested Workflows")
        
        for workflow_id, workflow in workflows.items():
            with st.container(border=True):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**{workflow['name']}**")
                    if 'description' in workflow:
                        st.caption(workflow['description'])
                    
                with col2:
                    if st.button("Try it", key=f"suggest_{workflow_id}_{unique_id}"):
                        st.session_state.active_workflow = workflow_id
                        st.success("Workflow activated!")
    
    # Random inspiration
    st.subheader("✨ Need Inspiration?")
    
    if st.button("🎲 Show me random examples", key=f"random_examples_{unique_id}"):
        examples = discovery.get_random_examples(3)
        
        for tool_name, example in examples:
            tool_cap = discovery.capabilities.get(tool_name)
            if tool_cap:
                st.info(f"**{tool_cap.category}**: {example}")


def get_contextual_hints(server_status: Dict[str, bool]) -> List[str]:
    """Get contextual hints based on available servers"""
    
    discovery = CapabilityDiscovery()
    hints = []
    
    available_servers = [server for server, available in server_status.items() if available]
    
    if "imagen" in available_servers:
        hints.append("💡 Try: 'Create a professional headshot' or 'Generate concept art'")
    
    if "veo" in available_servers:
        hints.append("💡 Try: 'Make a video of waves on a beach' or 'Animate my uploaded image'")
    
    if "lyria" in available_servers:
        hints.append("💡 Try: 'Compose relaxing piano music' or 'Create upbeat workout music'")
    
    if "chirp3" in available_servers:
        hints.append("💡 Try: 'Read this text aloud' or 'Create a professional voiceover'")
    
    if len(available_servers) > 1:
        hints.append("🌟 Pro tip: Try workflows that combine multiple tools for amazing results!")
    
    return hints