"""
Smart Prompting System
Provides contextual suggestions, templates, and guidance for effective prompts
"""

import random
from typing import Any, Dict, List, Optional, Tuple
import streamlit as st
from .capability_discovery import CapabilityDiscovery


class SmartPrompting:
    """Manages smart prompting features and contextual suggestions"""
    
    def __init__(self):
        self.discovery = CapabilityDiscovery()
        self.prompt_templates = self._initialize_prompt_templates()
        self.contextual_suggestions = self._initialize_contextual_suggestions()
    
    def _initialize_prompt_templates(self) -> Dict[str, Dict[str, Any]]:
        """Initialize prompt templates organized by category"""
        
        return {
            "image_generation": {
                "title": "🖼️ Image Generation",
                "templates": [
                    {
                        "name": "Professional Photography",
                        "template": "Create a professional {style} photo of {subject}, {lighting} lighting, {background} background, high quality, detailed",
                        "variables": {
                            "style": ["portrait", "headshot", "full-body", "product", "architectural"],
                            "subject": ["businesswoman", "businessman", "product", "building", "landscape"],
                            "lighting": ["soft", "dramatic", "natural", "studio", "golden hour"],
                            "background": ["clean white", "blurred", "natural", "urban", "minimal"]
                        },
                        "example": "Create a professional portrait photo of a businesswoman, soft lighting, clean white background, high quality, detailed"
                    },
                    {
                        "name": "Artistic Creation",
                        "template": "Generate {art_style} artwork of {subject}, {mood} mood, {color_scheme} color palette, {detail_level} detail",
                        "variables": {
                            "art_style": ["digital art", "oil painting", "watercolor", "sketch", "concept art"],
                            "subject": ["fantasy landscape", "abstract composition", "character design", "nature scene"],
                            "mood": ["peaceful", "dramatic", "mysterious", "vibrant", "melancholic"],
                            "color_scheme": ["warm", "cool", "monochrome", "vibrant", "pastel"],
                            "detail_level": ["highly detailed", "minimalist", "intricate", "simple", "complex"]
                        },
                        "example": "Generate digital art artwork of a fantasy landscape, mysterious mood, cool color palette, highly detailed detail"
                    },
                    {
                        "name": "Marketing & Branding",
                        "template": "Design a {brand_style} {item_type} for {industry}, {color_theme} colors, {style_descriptor}, modern and professional",
                        "variables": {
                            "brand_style": ["minimalist", "bold", "elegant", "playful", "corporate"],
                            "item_type": ["logo", "banner", "social media post", "advertisement", "brand identity"],
                            "industry": ["tech startup", "healthcare", "education", "fitness", "food & beverage"],
                            "color_theme": ["blue and white", "green and natural", "bold and colorful", "black and gold"],
                            "style_descriptor": ["clean lines", "organic shapes", "geometric patterns", "hand-drawn elements"]
                        },
                        "example": "Design a minimalist logo for a tech startup, blue and white colors, clean lines, modern and professional"
                    }
                ]
            },
            
            "video_creation": {
                "title": "🎬 Video Creation", 
                "templates": [
                    {
                        "name": "Nature & Landscapes",
                        "template": "Create a {duration} video of {scene}, {time_of_day}, {weather}, {camera_movement}, cinematic quality",
                        "variables": {
                            "duration": ["5-second", "10-second", "short"],
                            "scene": ["ocean waves", "mountain landscape", "forest path", "city skyline", "desert sunset"],
                            "time_of_day": ["golden hour", "sunrise", "sunset", "blue hour", "midday"],
                            "weather": ["clear skies", "dramatic clouds", "gentle rain", "misty atmosphere"],
                            "camera_movement": ["slow zoom", "gentle pan", "steady shot", "slight movement"]
                        },
                        "example": "Create a 10-second video of ocean waves, golden hour, clear skies, slow zoom, cinematic quality"
                    },
                    {
                        "name": "Product Showcase",
                        "template": "Generate a {style} product video of {product}, {background}, {lighting}, {movement}, professional marketing quality",
                        "variables": {
                            "style": ["rotating", "floating", "elegant", "dynamic", "minimalist"],
                            "product": ["smartphone", "cosmetic product", "watch", "food item", "tech gadget"],
                            "background": ["clean white", "gradient", "natural texture", "abstract", "solid color"],
                            "lighting": ["soft studio", "dramatic", "natural", "rim lighting"],
                            "movement": ["360-degree rotation", "gentle float", "zoom reveal", "sliding motion"]
                        },
                        "example": "Generate a rotating product video of a smartphone, clean white background, soft studio lighting, 360-degree rotation, professional marketing quality"
                    },
                    {
                        "name": "Character & Animation",
                        "template": "Animate {character} {action} in {setting}, {style} animation style, {mood} atmosphere",
                        "variables": {
                            "character": ["a cat", "a person", "a robot", "an animal", "a fantasy creature"],
                            "action": ["walking", "dancing", "waving", "running", "sitting"],
                            "setting": ["a garden", "a city street", "a cozy room", "a magical forest", "a modern office"],
                            "style": ["realistic", "cartoon", "stylized", "artistic", "cinematic"],
                            "mood": ["playful", "serene", "energetic", "magical", "professional"]
                        },
                        "example": "Animate a cat walking in a garden, realistic animation style, playful atmosphere"
                    }
                ]
            },
            
            "music_composition": {
                "title": "🎵 Music Composition",
                "templates": [
                    {
                        "name": "Mood-Based Music",
                        "template": "Compose {mood} {genre} music with {instruments}, {tempo} tempo, {duration}, perfect for {use_case}",
                        "variables": {
                            "mood": ["uplifting", "relaxing", "energetic", "melancholic", "inspiring", "mysterious"],
                            "genre": ["electronic", "acoustic", "orchestral", "jazz", "ambient", "pop"],
                            "instruments": ["piano and strings", "guitar and drums", "synthesizers", "full orchestra", "minimal piano"],
                            "tempo": ["slow", "medium", "fast", "variable"],
                            "duration": ["30 seconds", "1 minute", "2 minutes", "short loop"],
                            "use_case": ["meditation", "workout", "background music", "presentation", "studying"]
                        },
                        "example": "Compose uplifting electronic music with synthesizers, medium tempo, 1 minute, perfect for presentation"
                    },
                    {
                        "name": "Cinematic Scoring",
                        "template": "Create {emotion} cinematic music for {scene_type}, {orchestration}, {dynamics}, film score quality",
                        "variables": {
                            "emotion": ["dramatic", "romantic", "suspenseful", "heroic", "peaceful", "intense"],
                            "scene_type": ["action sequence", "love scene", "chase scene", "emotional moment", "opening credits"],
                            "orchestration": ["full orchestra", "strings and brass", "piano and strings", "electronic and orchestral"],
                            "dynamics": ["building crescendo", "soft and intimate", "powerful and bold", "subtle and nuanced"]
                        },
                        "example": "Create dramatic cinematic music for action sequence, full orchestra, building crescendo, film score quality"
                    }
                ]
            },
            
            "voice_synthesis": {
                "title": "🎙️ Voice & Speech",
                "templates": [
                    {
                        "name": "Professional Voiceover",
                        "template": "Create a {tone} {style} voiceover reading: '{text}', {pace} pace, {gender} voice, professional quality",
                        "variables": {
                            "tone": ["friendly", "professional", "authoritative", "warm", "confident", "conversational"],
                            "style": ["narrator", "presenter", "commercial", "educational", "storyteller"],
                            "pace": ["slow and clear", "medium", "quick and energetic", "natural"],
                            "gender": ["male", "female", "neutral"]
                        },
                        "example": "Create a friendly narrator voiceover reading: 'Welcome to our amazing product demo', medium pace, female voice, professional quality"
                    },
                    {
                        "name": "Character Voices",
                        "template": "Generate {character_type} voice saying '{dialogue}', {emotion} emotion, {accent} accent",
                        "variables": {
                            "character_type": ["child", "elderly person", "cartoon character", "robot", "fantasy character"],
                            "emotion": ["happy", "sad", "excited", "calm", "angry", "surprised"],
                            "accent": ["American", "British", "neutral", "regional"],
                            "dialogue": ["Hello there!", "What an adventure!", "Let me tell you a story", "Welcome friends"]
                        },
                        "example": "Generate cartoon character voice saying 'What an adventure!', excited emotion, neutral accent"
                    }
                ]
            }
        }
    
    def _initialize_contextual_suggestions(self) -> Dict[str, List[str]]:
        """Initialize contextual suggestions based on different contexts"""
        
        return {
            "first_time_user": [
                "👋 New here? Try: 'Create a sunset landscape image'",
                "🌟 Start simple: 'Generate upbeat background music'",
                "📸 Quick test: 'Make a professional headshot'",
                "🎬 Fun idea: 'Create a video of a cat walking'"
            ],
            "image_focused": [
                "🖼️ Try different styles: 'Create a watercolor painting of...'",
                "🎨 Experiment with moods: 'Generate a mysterious forest scene'",
                "📐 Play with formats: 'Make a square social media post about...'",
                "✨ Add details: 'Create highly detailed digital art of...'"
            ],
            "video_focused": [
                "🎬 Animate images: 'Turn my uploaded photo into a video'",
                "🌊 Nature scenes work great: 'Video of waves crashing on beach'",
                "🏙️ Try cityscapes: 'Time-lapse of city traffic at night'",
                "🎭 Character animation: 'Person waving hello in a garden'"
            ],
            "music_focused": [
                "🎵 Set the mood: 'Relaxing piano music for studying'",
                "🎸 Try genres: 'Upbeat electronic dance music'",
                "🎬 Cinematic scores: 'Dramatic orchestral music for film'",
                "🎤 Background tracks: 'Ambient music for podcast intro'"
            ],
            "multiple_servers": [
                "🌟 Combine tools: 'Create image, then animate it, add music'",
                "📱 Social content: 'Make a complete social media post'",
                "🎬 Full production: 'Create a marketing video with voiceover'",
                "📖 Tell a story: 'Illustrate and narrate a short story'"
            ]
        }
    
    def get_prompt_templates(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get prompt templates, optionally filtered by category"""
        
        if category and category in self.prompt_templates:
            return self.prompt_templates[category]["templates"]
        
        all_templates = []
        for cat_data in self.prompt_templates.values():
            all_templates.extend(cat_data["templates"])
        return all_templates
    
    def generate_prompt_from_template(self, template: Dict[str, Any], user_choices: Optional[Dict[str, str]] = None) -> str:
        """Generate a prompt from a template with user choices or random selections"""
        
        prompt_template = template["template"]
        variables = template["variables"]
        
        # Use user choices or random selections
        selections = {}
        for var_name, options in variables.items():
            if user_choices and var_name in user_choices:
                selections[var_name] = user_choices[var_name]
            else:
                selections[var_name] = random.choice(options)
        
        # Format the template
        return prompt_template.format(**selections)
    
    def get_contextual_suggestions(self, context: str, available_servers: List[str]) -> List[str]:
        """Get contextual suggestions based on context and available servers"""
        
        suggestions = []
        
        # Add context-specific suggestions
        if context in self.contextual_suggestions:
            suggestions.extend(self.contextual_suggestions[context])
        
        # Add server-specific suggestions
        if len(available_servers) > 1:
            suggestions.extend(self.contextual_suggestions.get("multiple_servers", []))
        elif "imagen" in available_servers:
            suggestions.extend(self.contextual_suggestions.get("image_focused", []))
        elif "veo" in available_servers:
            suggestions.extend(self.contextual_suggestions.get("video_focused", []))
        elif "lyria" in available_servers:
            suggestions.extend(self.contextual_suggestions.get("music_focused", []))
        
        return suggestions[:4]  # Return up to 4 suggestions
    
    def suggest_prompt_improvements(self, user_prompt: str) -> List[str]:
        """Analyze user prompt and suggest improvements"""
        
        improvements = []
        
        # Basic prompt analysis
        if len(user_prompt.split()) < 5:
            improvements.append("💡 Try adding more detail: describe style, mood, or specific elements")
        
        if "create" in user_prompt.lower() or "make" in user_prompt.lower():
            if "image" not in user_prompt.lower() and "video" not in user_prompt.lower():
                improvements.append("💡 Specify output type: 'image of...', 'video of...', 'music for...'")
        
        # Style suggestions
        style_words = ["professional", "artistic", "cinematic", "minimalist", "detailed"]
        if not any(word in user_prompt.lower() for word in style_words):
            improvements.append("💡 Add style descriptors: 'professional', 'artistic', 'cinematic', etc.")
        
        # Mood suggestions
        mood_words = ["peaceful", "dramatic", "vibrant", "mysterious", "uplifting"]
        if not any(word in user_prompt.lower() for word in mood_words):
            improvements.append("💡 Set the mood: 'peaceful', 'dramatic', 'vibrant', etc.")
        
        return improvements[:3]  # Return top 3 suggestions
    
    def get_example_prompts_for_server(self, server_name: str, count: int = 3) -> List[str]:
        """Get example prompts specific to a server"""
        
        capabilities = self.discovery.get_capabilities_by_server(server_name)
        examples = []
        
        for cap in capabilities:
            examples.extend(cap.examples[:2])  # Get 2 examples per capability
        
        return random.sample(examples, min(count, len(examples))) if examples else []


def render_smart_prompt_input(placeholder: str = "What would you like to create?"):
    """Render enhanced prompt input with smart suggestions"""
    
    # Use stable key based on context (without changing UUIDs)
    # Remove any changing UUID parts from placeholder for stable hashing
    stable_placeholder = placeholder.split('_')[0] if '_' in placeholder else placeholder
    import hashlib
    context_hash = hashlib.md5(stable_placeholder.encode()).hexdigest()[:8]
    input_key = f"smart_prompt_input_{context_hash}"
    
    smart_prompting = SmartPrompting()
    
    # Main prompt input
    col1, col2 = st.columns([4, 1])
    
    with col1:
        # Check for suggested prompt from session state
        suggested_prompt = st.session_state.get('suggested_prompt', '')
        print(f"🔥 SMART_PROMPT: render_smart_prompt_input() called")
        print(f"🔥 SMART_PROMPT: input_key = '{input_key}'")
        print(f"🔥 SMART_PROMPT: suggested_prompt = '{suggested_prompt}'")
        
        # If there's a suggested prompt, clear it after using it once
        if suggested_prompt:
            print(f"🔥 SMART_PROMPT: Clearing suggested_prompt from session state")
            st.session_state.suggested_prompt = ''
        
        print(f"🔥 SMART_PROMPT: Creating text_area with key='{input_key}', value='{suggested_prompt}'")
        user_input = st.text_area(
            label="Your creative prompt:",
            placeholder=placeholder,
            height=100,
            key=input_key,
            value=suggested_prompt,  # Use suggested prompt as initial value
            help="Describe what you want to create. Be specific about style, mood, and details!"
        )
        print(f"🔥 SMART_PROMPT: text_area returned: '{user_input}'")
    
    with col2:
        st.write("**Quick Actions**")
        
        if st.button("🎲 Random Idea", help="Get a random creative prompt", key=f"random_idea_btn_{context_hash}"):
            templates = smart_prompting.get_prompt_templates()
            if templates:
                random_template = random.choice(templates)
                generated_prompt = smart_prompting.generate_prompt_from_template(random_template)
                st.session_state.suggested_prompt = generated_prompt
                st.rerun()
        
        if st.button("✨ Templates", help="Browse prompt templates", key=f"templates_btn_{context_hash}"):
            st.session_state.show_templates = True
            st.rerun()
        
        if st.button("💡 Examples", help="Show example prompts", key=f"examples_btn_{context_hash}"):
            st.session_state.show_examples = True
            st.rerun()
    
    # Show prompt improvements if user has typed something
    if user_input:
        improvements = smart_prompting.suggest_prompt_improvements(user_input)
        if improvements:
            with st.expander("💡 Prompt Suggestions", expanded=False):
                for improvement in improvements:
                    st.write(improvement)
    
    print(f"🔥 SMART_PROMPT: Returning user_input: '{user_input}'")
    return user_input


def render_prompt_templates():
    """Render interactive prompt template browser"""
    
    smart_prompting = SmartPrompting()
    
    st.subheader("✨ Prompt Templates")
    st.write("Use these templates to create effective prompts quickly")
    
    # Category tabs
    categories = list(smart_prompting.prompt_templates.keys())
    selected_tab = st.selectbox("Choose category:", [cat.replace("_", " ").title() for cat in categories], key="template_category_select")
    selected_category = selected_tab.lower().replace(" ", "_")
    
    if selected_category in smart_prompting.prompt_templates:
        templates = smart_prompting.prompt_templates[selected_category]["templates"]
        
        for template in templates:
            with st.container(border=True):
                st.subheader(template["name"])
                
                # Show example
                st.write("**Example:**")
                st.code(template["example"], language=None)
                
                # Interactive template builder
                with st.expander("🎛️ Customize This Template", expanded=False):
                    st.write("**Template:** " + template["template"])
                    
                    user_choices = {}
                    cols = st.columns(2)
                    
                    for i, (var_name, options) in enumerate(template["variables"].items()):
                        col = cols[i % 2]
                        with col:
                            choice = st.selectbox(
                                f"Choose {var_name.replace('_', ' ')}:",
                                options,
                                key=f"template_{template['name']}_{var_name}"
                            )
                            user_choices[var_name] = choice
                    
                    # Generate custom prompt
                    if st.button(f"Generate Custom Prompt", key=f"gen_{template['name']}"):
                        custom_prompt = smart_prompting.generate_prompt_from_template(template, user_choices)
                        st.success("✨ Generated prompt:")
                        st.code(custom_prompt, language=None)
                        
                        if st.button(f"Use This Prompt", key=f"use_{template['name']}"):
                            st.session_state.smart_prompt_input = custom_prompt
                            st.success("Prompt added to input!")


def render_contextual_help(available_servers: List[str]):
    """Render contextual help and suggestions"""
    
    smart_prompting = SmartPrompting()
    
    # Determine user context
    context = "first_time_user"  # Default context
    if st.session_state.get("messages"):
        if len(st.session_state.messages) > 5:
            context = "multiple_servers" if len(available_servers) > 1 else "experienced_user"
    
    # Get suggestions
    suggestions = smart_prompting.get_contextual_suggestions(context, available_servers)
    
    if suggestions:
        st.subheader("💡 Suggestions for You")
        
        for suggestion in suggestions:
            st.info(suggestion)
        
        # Server-specific examples
        if available_servers:
            st.subheader("🎯 Try These Examples")
            
            for server in available_servers[:2]:  # Show examples for first 2 servers
                examples = smart_prompting.get_example_prompts_for_server(server, 2)
                if examples:
                    st.write(f"**{server.title()} Examples:**")
                    for example in examples:
                        if st.button(f"📝 {example[:50]}...", key=f"example_{server}_{example[:20]}"):
                            st.session_state.smart_prompt_input = example
                            st.success("Example added to prompt input!")


def render_inspiration_generator(key_prefix="main"):
    """Render creative inspiration generator"""
    
    import streamlit as st
    import uuid
    
    # Use unique ID to prevent duplicate keys
    unique_id = str(uuid.uuid4())[:8]
    
    smart_prompting = SmartPrompting()
    
    st.subheader("🎨 Creative Inspiration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🖼️ Image Ideas", use_container_width=True, key=f"{key_prefix}_inspiration_image_ideas_{unique_id}"):
            templates = smart_prompting.get_prompt_templates("image_generation")
            if templates:
                random_template = random.choice(templates)
                idea = smart_prompting.generate_prompt_from_template(random_template)
                st.success("💡 Image Idea:")
                st.write(idea)
    
    with col2:
        if st.button("🎬 Video Ideas", use_container_width=True, key=f"{key_prefix}_inspiration_video_ideas_{unique_id}"):
            templates = smart_prompting.get_prompt_templates("video_creation")
            if templates:
                random_template = random.choice(templates)
                idea = smart_prompting.generate_prompt_from_template(random_template)
                st.success("💡 Video Idea:")
                st.write(idea)
    
    col3, col4 = st.columns(2)
    
    with col3:
        if st.button("🎵 Music Ideas", use_container_width=True, key=f"{key_prefix}_inspiration_music_ideas_{unique_id}"):
            templates = smart_prompting.get_prompt_templates("music_composition")
            if templates:
                random_template = random.choice(templates)
                idea = smart_prompting.generate_prompt_from_template(random_template)
                st.success("💡 Music Idea:")
                st.write(idea)
    
    with col4:
        if st.button("🎙️ Voice Ideas", use_container_width=True, key=f"{key_prefix}_inspiration_voice_ideas_{unique_id}"):
            templates = smart_prompting.get_prompt_templates("voice_synthesis")
            if templates:
                random_template = random.choice(templates)
                idea = smart_prompting.generate_prompt_from_template(random_template)
                st.success("💡 Voice Idea:")
                st.write(idea)