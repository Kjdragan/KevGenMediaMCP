"""
Workflow Templates and Guidance System
Helps users create complex multi-step creative workflows
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple
import streamlit as st
import uuid


@dataclass
class WorkflowStep:
    """Represents a single step in a workflow"""
    id: str
    tool: str
    title: str
    description: str
    prompt_template: str
    expected_input: Optional[str] = None
    expected_output: str = "Generated content"
    estimated_time: str = "1-2 minutes"
    tips: List[str] = None
    
    def __post_init__(self):
        if self.tips is None:
            self.tips = []


@dataclass
class WorkflowTemplate:
    """Represents a complete workflow template"""
    id: str
    title: str
    description: str
    category: str
    difficulty: str  # "beginner", "intermediate", "advanced"
    estimated_total_time: str
    steps: List[WorkflowStep]
    final_output: str
    use_cases: List[str]
    requirements: List[str]  # Required servers
    tags: List[str]


class WorkflowGuidance:
    """Manages workflow templates and step-by-step guidance"""
    
    def __init__(self):
        self.workflows = self._initialize_workflow_templates()
        self.active_workflows = {}  # Track active workflows per session
    
    def _initialize_workflow_templates(self) -> Dict[str, WorkflowTemplate]:
        """Initialize comprehensive workflow templates"""
        
        workflows = {}
        
        # Social Media Content Workflow
        social_media_steps = [
            WorkflowStep(
                id="sm_image",
                tool="imagen_t2i",
                title="Create Eye-Catching Visual",
                description="Generate a compelling image that will grab attention on social media",
                prompt_template="Create a vibrant, eye-catching {style} image of {subject}, perfect for social media, {color_scheme} colors, high contrast, engaging composition",
                expected_output="Social media optimized image",
                estimated_time="30-60 seconds",
                tips=[
                    "Use bright, contrasting colors for social media",
                    "Keep compositions simple and clear",
                    "Consider your platform's image ratio (1:1 for Instagram, 16:9 for Twitter)",
                    "Include visual elements that represent your brand or message"
                ]
            ),
            WorkflowStep(
                id="sm_animate",
                tool="veo_i2v",
                title="Add Motion for Engagement",
                description="Animate your image to create more engaging content",
                prompt_template="Add subtle, engaging motion to this image: {animation_description}",
                expected_input="Generated image from previous step",
                expected_output="Animated social media video",
                estimated_time="2-3 minutes",
                tips=[
                    "Subtle animations work better than dramatic ones",
                    "Keep it short (3-5 seconds) for social media",
                    "Focus on one main element moving",
                    "Ensure the animation loops smoothly"
                ]
            ),
            WorkflowStep(
                id="sm_caption",
                tool="gemini_multimodal",
                title="Generate Engaging Caption",
                description="Create compelling caption text that drives engagement",
                prompt_template="Write an engaging social media caption for this {content_type} about {topic}. Include relevant hashtags, call-to-action, and make it {tone}",
                expected_input="Generated visual content",
                expected_output="Social media caption with hashtags",
                estimated_time="10-20 seconds",
                tips=[
                    "Include a clear call-to-action",
                    "Use 3-5 relevant hashtags",
                    "Ask questions to encourage comments",
                    "Keep the tone consistent with your brand"
                ]
            )
        ]
        
        workflows["social_media_content"] = WorkflowTemplate(
            id="social_media_content",
            title="📱 Complete Social Media Post",
            description="Create engaging social media content with visuals, animation, and compelling captions",
            category="Marketing",
            difficulty="beginner",
            estimated_total_time="5-8 minutes",
            steps=social_media_steps,
            final_output="Complete social media post package",
            use_cases=[
                "Instagram posts and stories",
                "Twitter/X content",
                "LinkedIn updates",
                "Facebook posts",
                "Brand awareness campaigns"
            ],
            requirements=["imagen", "veo", "gemini"],
            tags=["social media", "marketing", "visual content", "engagement"]
        )
        
        # Marketing Video Production
        marketing_video_steps = [
            WorkflowStep(
                id="mv_concept",
                tool="gemini_multimodal",
                title="Develop Video Concept",
                description="Create a comprehensive concept and script for your marketing video",
                prompt_template="Create a marketing video concept for {product_or_service}. Include: 1) Hook/opening, 2) Problem/solution, 3) Benefits, 4) Call-to-action. Target audience: {target_audience}. Style: {video_style}",
                expected_output="Video concept and script",
                estimated_time="30-60 seconds",
                tips=[
                    "Start with a strong hook in the first 3 seconds",
                    "Focus on benefits, not just features",
                    "Include a clear call-to-action",
                    "Keep it concise and focused"
                ]
            ),
            WorkflowStep(
                id="mv_visuals",
                tool="imagen_t2i",
                title="Create Product/Concept Visuals",
                description="Generate professional images that support your video concept",
                prompt_template="Create professional marketing visuals for {product_or_service}, {style} style, clean background, high quality, commercial photography look",
                expected_output="Professional marketing images",
                estimated_time="1-2 minutes",
                tips=[
                    "Use consistent lighting and style",
                    "Keep backgrounds clean and professional",
                    "Show products in use when possible",
                    "Consider your brand colors and aesthetic"
                ]
            ),
            WorkflowStep(
                id="mv_video",
                tool="veo_t2v",
                title="Create Dynamic Video Content",
                description="Generate video content that brings your concept to life",
                prompt_template="Create a professional marketing video showing {scene_description}, {camera_movement}, clean and professional style, commercial quality",
                expected_output="Professional video footage",
                estimated_time="3-5 minutes",
                tips=[
                    "Use smooth, professional camera movements",
                    "Keep scenes short and impactful",
                    "Match the energy to your brand",
                    "Consider how scenes will flow together"
                ]
            ),
            WorkflowStep(
                id="mv_music",
                tool="lyria_generate_music",
                title="Compose Background Music",
                description="Create music that enhances your video's message and mood",
                prompt_template="Compose {mood} {genre} background music for a marketing video, {tempo} tempo, professional commercial quality, suitable for {brand_personality}",
                expected_output="Background music track",
                estimated_time="1-3 minutes",
                tips=[
                    "Music should support, not overpower the message",
                    "Match the energy to your brand personality",
                    "Consider fade-in and fade-out points",
                    "Keep it professional and on-brand"
                ]
            ),
            WorkflowStep(
                id="mv_voiceover",
                tool="chirp_tts",
                title="Create Professional Narration",
                description="Generate professional voiceover that delivers your message clearly",
                prompt_template="Create a professional {tone} voiceover reading this script: '{script_text}'. Use {voice_style} voice, clear pronunciation, {pace} pace",
                expected_input="Script from concept step",
                expected_output="Professional voiceover audio",
                estimated_time="30-60 seconds",
                tips=[
                    "Match voice tone to your brand personality",
                    "Use appropriate pacing for your message",
                    "Consider pauses for impact",
                    "Test different voice styles"
                ]
            ),
            WorkflowStep(
                id="mv_final",
                tool="av_compose",
                title="Compose Final Video",
                description="Combine all elements into a polished marketing video",
                prompt_template="Combine video footage, background music, and voiceover into a professional marketing video. Balance audio levels, ensure smooth transitions",
                expected_input="Video, music, and voiceover from previous steps",
                expected_output="Final marketing video",
                estimated_time="2-4 minutes",
                tips=[
                    "Balance all audio elements carefully",
                    "Ensure visuals match the narration timing",
                    "Add smooth transitions between scenes",
                    "Check final video meets platform requirements"
                ]
            )
        ]
        
        workflows["marketing_video"] = WorkflowTemplate(
            id="marketing_video",
            title="🎬 Professional Marketing Video",
            description="Create a complete marketing video with concept, visuals, music, and narration",
            category="Marketing",
            difficulty="advanced",
            estimated_total_time="15-25 minutes",
            steps=marketing_video_steps,
            final_output="Professional marketing video",
            use_cases=[
                "Product launches",
                "Service explanations",
                "Brand awareness videos",
                "Website hero videos",
                "Social media ads"
            ],
            requirements=["gemini", "imagen", "veo", "lyria", "chirp3", "avtool"],
            tags=["marketing", "video production", "professional", "complete package"]
        )
        
        # Creative Storytelling
        storytelling_steps = [
            WorkflowStep(
                id="story_concept",
                tool="gemini_multimodal",
                title="Develop Story Concept",
                description="Create an engaging story with characters, plot, and emotional arc",
                prompt_template="Create a {story_length} story about {theme}. Include: characters, setting, conflict, and resolution. Target audience: {audience}. Style: {narrative_style}",
                expected_output="Complete story outline and script",
                estimated_time="1-2 minutes",
                tips=[
                    "Start with relatable characters",
                    "Create clear conflict and resolution", 
                    "Include emotional moments",
                    "Keep pacing appropriate for your medium"
                ]
            ),
            WorkflowStep(
                id="story_scenes",
                tool="imagen_t2i",
                title="Illustrate Key Scenes",
                description="Create visual representations of important story moments",
                prompt_template="Create a {art_style} illustration of {scene_description}, {mood} atmosphere, detailed and expressive, suitable for storytelling",
                expected_output="Story scene illustrations",
                estimated_time="2-4 minutes",
                tips=[
                    "Focus on emotional key moments",
                    "Use consistent art style throughout",
                    "Include environmental storytelling details",
                    "Consider character expressions and body language"
                ]
            ),
            WorkflowStep(
                id="story_animation",
                tool="veo_i2v",
                title="Animate Story Scenes",
                description="Bring your illustrations to life with subtle animation",
                prompt_template="Add gentle, storytelling-appropriate animation to this scene: {animation_description}",
                expected_input="Scene illustrations from previous step",
                expected_output="Animated story scenes",
                estimated_time="4-8 minutes",
                tips=[
                    "Use subtle animations that enhance emotion",
                    "Consider pacing for narrative flow",
                    "Animation should support, not distract from story",
                    "Think about transitions between scenes"
                ]
            ),
            WorkflowStep(
                id="story_narration",
                tool="chirp_tts",
                title="Create Story Narration",
                description="Generate expressive narration that brings the story to life",
                prompt_template="Create {narrator_style} narration for this story: '{story_text}'. Use {emotional_tone} delivery, {pace} pacing, engaging storytelling voice",
                expected_input="Story script from concept step",
                expected_output="Story narration audio",
                estimated_time="1-2 minutes",
                tips=[
                    "Match voice energy to story moments",
                    "Use pauses for dramatic effect",
                    "Consider different character voices",
                    "Practice emotional range in delivery"
                ]
            ),
            WorkflowStep(
                id="story_music",
                tool="lyria_generate_music",
                title="Compose Atmospheric Music",
                description="Create music that supports the emotional journey of your story",
                prompt_template="Compose {mood} {genre} music for storytelling, {emotional_arc} emotional progression, cinematic quality, suitable for {story_genre}",
                expected_output="Atmospheric background music",
                estimated_time="2-4 minutes",
                tips=[
                    "Music should follow the emotional arc",
                    "Consider different themes for characters/locations",
                    "Leave space for narration",
                    "Build to emotional climax"
                ]
            )
        ]
        
        workflows["creative_storytelling"] = WorkflowTemplate(
            id="creative_storytelling",
            title="📖 Interactive Story Creation",
            description="Develop and produce a complete multimedia story with visuals, animation, narration, and music",
            category="Creative",
            difficulty="intermediate",
            estimated_total_time="12-20 minutes",
            steps=storytelling_steps,
            final_output="Complete multimedia story",
            use_cases=[
                "Children's stories",
                "Educational narratives",
                "Brand storytelling",
                "Personal creative projects",
                "Interactive presentations"
            ],
            requirements=["gemini", "imagen", "veo", "chirp3", "lyria"],
            tags=["storytelling", "creative", "multimedia", "narrative"]
        )
        
        return workflows
    
    def get_workflows_by_category(self, category: str) -> List[WorkflowTemplate]:
        """Get workflows filtered by category"""
        return [w for w in self.workflows.values() if w.category == category]
    
    def get_workflows_by_difficulty(self, difficulty: str) -> List[WorkflowTemplate]:
        """Get workflows filtered by difficulty"""
        return [w for w in self.workflows.values() if w.difficulty == difficulty]
    
    def get_workflows_by_requirements(self, available_servers: List[str]) -> List[WorkflowTemplate]:
        """Get workflows that can be completed with available servers"""
        compatible_workflows = []
        for workflow in self.workflows.values():
            if all(server in available_servers for server in workflow.requirements):
                compatible_workflows.append(workflow)
        return compatible_workflows
    
    def start_workflow(self, workflow_id: str, session_key: str = "default") -> bool:
        """Start a workflow session"""
        if workflow_id in self.workflows:
            self.active_workflows[session_key] = {
                "workflow_id": workflow_id,
                "current_step": 0,
                "step_results": {},
                "started_at": st.session_state.get("workflow_start_time", None),
                "status": "active"
            }
            return True
        return False
    
    def get_active_workflow(self, session_key: str = "default") -> Optional[Dict[str, Any]]:
        """Get currently active workflow for session"""
        return self.active_workflows.get(session_key)
    
    def advance_workflow_step(self, session_key: str = "default", step_result: Optional[Any] = None) -> bool:
        """Advance to next step in active workflow"""
        if session_key in self.active_workflows:
            workflow_session = self.active_workflows[session_key]
            current_step = workflow_session["current_step"]
            
            # Save result from current step
            if step_result:
                workflow_session["step_results"][current_step] = step_result
            
            # Advance to next step
            workflow = self.workflows[workflow_session["workflow_id"]]
            if current_step < len(workflow.steps) - 1:
                workflow_session["current_step"] += 1
                return True
            else:
                # Workflow complete
                workflow_session["status"] = "completed"
                return False
        return False
    
    def get_current_step(self, session_key: str = "default") -> Optional[WorkflowStep]:
        """Get current step for active workflow"""
        if session_key in self.active_workflows:
            workflow_session = self.active_workflows[session_key]
            workflow = self.workflows[workflow_session["workflow_id"]]
            current_step_index = workflow_session["current_step"]
            
            if current_step_index < len(workflow.steps):
                return workflow.steps[current_step_index]
        return None


def render_workflow_browser(available_servers: List[str]):
    """Render the workflow template browser"""
    
    guidance = WorkflowGuidance()
    
    st.subheader("🎯 Guided Workflows")
    st.write("Complete creative projects with step-by-step guidance")
    
    # Filter options
    col1, col2, col3 = st.columns(3)
    
    with col1:
        categories = list(set(w.category for w in guidance.workflows.values()))
        selected_category = st.selectbox("Filter by category:", ["All"] + categories, key="workflow_category_filter")
    
    with col2:
        difficulties = ["All", "beginner", "intermediate", "advanced"]
        selected_difficulty = st.selectbox("Filter by difficulty:", difficulties, key="workflow_difficulty_filter")
    
    with col3:
        show_compatible = st.checkbox("Only show compatible workflows", value=True, key="workflow_compatibility_filter")
    
    # Get filtered workflows
    workflows = list(guidance.workflows.values())
    
    if selected_category != "All":
        workflows = [w for w in workflows if w.category == selected_category]
    
    if selected_difficulty != "All":
        workflows = [w for w in workflows if w.difficulty == selected_difficulty]
    
    if show_compatible:
        workflows = guidance.get_workflows_by_requirements(available_servers)
    
    # Display workflows
    if not workflows:
        st.info("No workflows match your filters. Try adjusting the filters or ensure more MCP servers are available.")
        return
    
    for workflow in workflows:
        render_workflow_card(workflow, available_servers, guidance)


def render_workflow_card(workflow: WorkflowTemplate, available_servers: List[str], guidance: WorkflowGuidance):
    """Render a workflow template card"""
    
    with st.container(border=True):
        # Header
        col1, col2, col3 = st.columns([3, 1, 1])
        
        with col1:
            st.subheader(workflow.title)
            st.write(workflow.description)
        
        with col2:
            difficulty_colors = {
                "beginner": "🟢",
                "intermediate": "🟡",
                "advanced": "🔴"
            }
            st.caption(f"{difficulty_colors.get(workflow.difficulty, '⚪')} {workflow.difficulty}")
        
        with col3:
            st.caption(f"⏱️ {workflow.estimated_total_time}")
        
        # Requirements check
        missing_servers = [req for req in workflow.requirements if req not in available_servers]
        if missing_servers:
            st.warning(f"⚠️ Missing servers: {', '.join(missing_servers)}")
        else:
            st.success("✅ All required servers available")
        
        # Workflow details
        col1, col2 = st.columns(2)
        
        with col1:
            with st.expander("📋 Workflow Steps", expanded=False):
                for i, step in enumerate(workflow.steps, 1):
                    st.write(f"**Step {i}: {step.title}**")
                    st.write(f"🔧 Tool: {step.tool}")
                    st.write(f"📝 {step.description}")
                    st.caption(f"⏱️ {step.estimated_time}")
                    st.write("")
        
        with col2:
            st.write("**Perfect for:**")
            for use_case in workflow.use_cases:
                st.write(f"• {use_case}")
            
            st.write("**Tags:**")
            tag_text = " • ".join([f"#{tag}" for tag in workflow.tags])
            st.caption(tag_text)
        
        # Action buttons
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🚀 Start this workflow", key=f"start_{workflow.id}_{unique_id}", disabled=bool(missing_servers)):
                if guidance.start_workflow(workflow.id):
                    st.session_state.active_workflow_id = workflow.id
                    st.session_state.workflow_mode = True
                    st.success(f"✨ {workflow.title} workflow started!")
                    st.rerun()
        
        with col2:
            if st.button("📋 View Details", key=f"details_{workflow.id}_{unique_id}"):
                st.session_state.preview_workflow_id = workflow.id
        
        with col3:
            if st.button(f"📖 Full Guide", key=f"guide_{workflow.id}"):
                st.session_state.show_workflow_guide = workflow.id


def render_active_workflow_guidance():
    """Render guidance for currently active workflow"""
    
    guidance = WorkflowGuidance()
    active_workflow = guidance.get_active_workflow()
    
    if not active_workflow:
        return
    
    workflow = guidance.workflows[active_workflow["workflow_id"]]
    current_step = guidance.get_current_step()
    step_index = active_workflow["current_step"]
    
    # Workflow progress header
    st.subheader(f"🎯 Active: {workflow.title}")
    
    # Progress indicator
    progress = (step_index + 1) / len(workflow.steps)
    st.progress(progress)
    st.caption(f"Step {step_index + 1} of {len(workflow.steps)}")
    
    if current_step:
        # Current step guidance
        with st.container(border=True):
            st.subheader(f"Step {step_index + 1}: {current_step.title}")
            st.write(current_step.description)
            
            # Expected input/output
            if current_step.expected_input:
                st.info(f"📥 **Input needed:** {current_step.expected_input}")
            
            st.info(f"📤 **Expected output:** {current_step.expected_output}")
            st.caption(f"⏱️ Estimated time: {current_step.estimated_time}")
            
            # Prompt template
            st.write("**🎯 Suggested prompt:**")
            st.code(current_step.prompt_template, language=None)
            
            if st.button("📝 Use This Prompt", key=f"use_step_prompt_{step_index}"):
                st.session_state.suggested_prompt = current_step.prompt_template
                st.success("Prompt added to chat input!")
                st.rerun()
            
            # Tips
            if current_step.tips:
                with st.expander("💡 Pro Tips", expanded=False):
                    for tip in current_step.tips:
                        st.write(f"• {tip}")
        
        # Workflow navigation
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if step_index > 0 and st.button("⬅️ Previous Step"):
                active_workflow["current_step"] -= 1
                st.rerun()
        
        with col2:
            if st.button("✅ Mark Step Complete"):
                if guidance.advance_workflow_step():
                    st.success("Moving to next step!")
                    st.rerun()
                else:
                    st.success("🎉 Workflow completed!")
                    st.session_state.workflow_mode = False
                    st.balloons()
        
        with col3:
            if st.button("❌ Exit Workflow"):
                st.session_state.workflow_mode = False
                if "active_workflow_id" in st.session_state:
                    del st.session_state.active_workflow_id
                st.rerun()
    
    # Step checklist
    with st.expander("📋 All Workflow Steps", expanded=False):
        for i, step in enumerate(workflow.steps):
            if i < step_index:
                st.success(f"✅ Step {i+1}: {step.title}")
            elif i == step_index:
                st.info(f"🔄 Step {i+1}: {step.title} (Current)")
            else:
                st.write(f"⏳ Step {i+1}: {step.title}")


def render_workflow_quick_start(available_servers: List[str]):
    """Render quick workflow recommendations"""
    
    import time
    import streamlit as st
    
    guidance = WorkflowGuidance()
    compatible_workflows = guidance.get_workflows_by_requirements(available_servers)
    
    if not compatible_workflows:
        st.info("🔧 Install more MCP servers to unlock guided workflows!")
        return
    
    st.subheader("⚡ Quick Start Workflows")
    st.write("Jump into popular workflows you can complete right now")
    
    # Show top 3 recommended workflows
    beginner_workflows = [w for w in compatible_workflows if w.difficulty == "beginner"]
    recommended = beginner_workflows[:2] if beginner_workflows else compatible_workflows[:2]
    
    for workflow in recommended:
        import uuid
        unique_id = str(uuid.uuid4())[:8]
        with st.container(border=True):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.write(f"**{workflow.title}**")
                st.caption(workflow.description)
                st.caption(f"⏱️ {workflow.estimated_total_time} • 🟢 {workflow.difficulty}")
            
            with col2:
                if st.button("⏭️ Next Step", key=f"next_step_{unique_id}", use_container_width=True):
                    if guidance.start_workflow(workflow.id):
                        st.session_state.active_workflow_id = workflow.id
                        st.session_state.workflow_mode = True
                        st.success(f"Started {workflow.title}!")
                        st.rerun()