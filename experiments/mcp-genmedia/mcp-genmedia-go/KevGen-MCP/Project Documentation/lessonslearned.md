# Lessons Learned - KevGen-MCP Development

*This document captures important coding lessons, architectural decisions, and troubleshooting insights from KevGen-MCP development.*

## Code Architecture & Design Patterns

### ADK Agent Integration
- **Issue**: Streamlit app initially tried to import non-existent `KevGenADKAgent` class
- **Solution**: Import pre-configured `root_agent` directly from `main_agent.py`
- **Lesson**: ADK agents should be configured once at module level and imported as singleton instances rather than instantiated per request

### Streamlit Component Architecture
- **Issue**: `st.logo()` function doesn't accept emojis as parameters
- **Solution**: Use emojis directly in `st.title()` instead
- **Lesson**: Streamlit's `st.logo()` expects image files, not text/emoji strings

### Missing Method Implementation
- **Issue**: `CapabilityDiscovery` class missing `analyze_user_intent()`, `get_relevant_capabilities()`, and `get_suggested_workflows()` methods
- **Solution**: Implemented intent analysis using keyword matching and capability filtering based on media types and available servers
- **Lesson**: When building complex UI components, ensure all method dependencies are implemented before testing integration

### Data Structure Iteration Errors
- **Issue**: Code tried to iterate over lists using `.items()` method (which is for dictionaries)
- **Solution**: Changed `for cap_name, capability in relevant_caps.items():` to `for capability in relevant_caps:`
- **Follow-up Issue**: Remaining references to `cap_name` variable caused NameError after iteration fix
- **Complete Fix**: Update all variable references when changing iteration patterns
- **Lesson**: When changing iteration patterns, grep for all variable references to ensure consistency

## MCP Integration Patterns

### Server Discovery Architecture
- **Pattern**: Async server discovery with health checks and fallback mechanisms
- **Implementation**: `MCPServerDiscovery` class handles dynamic server availability
- **Lesson**: MCP server integration requires robust error handling since external servers may be unavailable

### Toolset Configuration
- **Pattern**: Pre-configured MCPToolset instances with stdio transport
- **Implementation**: Each MCP server gets dedicated toolset with specific timeouts
- **Lesson**: Different generative AI operations require different timeout values (60s for images, 120s for videos/music)

## Environment & Configuration

### Environment Variable Management
- **Required**: `PROJECT_ID` is critical - servers terminate without it
- **Optional**: Arize observability variables enhance monitoring but aren't required
- **Lesson**: Use `python-dotenv` for development environments and explicit env var validation

### Dependency Management
- **Tool**: Project uses `uv` for fast Python package management
- **Structure**: `pyproject.toml` for modern Python project configuration
- **Lesson**: `uv run` prefix required for all commands in this environment

## Debugging & Error Handling

### Import Resolution
- **Issue**: Import errors often stem from missing class definitions rather than path issues
- **Debug**: Check actual exports from modules using `grep` or direct file inspection
- **Lesson**: Verify class/function existence before assuming import path problems

### Streamlit Cache Management
- **Issue**: Code changes don't reflect due to Streamlit caching
- **Solution**: Use `streamlit cache clear` or restart with `--server.runOnSave true`
- **Lesson**: Streamlit aggressively caches `@st.cache_resource` decorated functions

### Component Dependencies
- **Pattern**: UI components should gracefully handle missing dependencies
- **Implementation**: Check for method existence before calling or provide default behavior
- **Lesson**: Defensive programming prevents cascading failures in complex UIs

### Data Structure Validation
- **Issue**: Runtime errors from incorrect iteration patterns on wrong data types
- **Solution**: Use proper iteration methods based on data structure type and validate return types
- **Lesson**: Proactively scan code for similar patterns to prevent repeated debugging cycles

### Streamlit Key Collision Errors
- **Issue**: Multiple UI elements with identical keys/IDs causing StreamlitDuplicateElementKey/ElementId errors
- **Root Cause**: Streamlit auto-generates IDs based on element type and parameters - identical parameters = identical IDs
- **Solution**: Add explicit unique keys to ALL interactive Streamlit elements, not just buttons
- **Elements Requiring Keys**: buttons, text_input, text_area, selectbox, multiselect, slider, checkbox, radio, file_uploader, etc.
- **Common Patterns**: 
  - Multiple "Close" buttons in modals
  - Filter dropdowns in repeated components  
  - Input elements without explicit keys
  - Components rendered multiple times with same parameters
- **Comprehensive Fix**: Search all `st.(element_type)(` patterns and ensure unique keys
- **Lesson**: EVERY interactive Streamlit element needs an explicit unique key when used in reusable components

### Streamlit Session State Integration
- **Issue**: Button clicks setting session state values but UI not reflecting changes
- **Root Cause**: Multiple issues: session state timing, key instability, and double-clearing
- **Solution**: Use `st.session_state.get('key', default)` as `value` parameter in input widgets
- **Pattern**: When buttons set session state, corresponding inputs must read from session state
- **Comprehensive Fix**: ALL buttons that set session state MUST call `st.rerun()` to trigger UI updates
- **Locations Fixed**: Found and fixed 11+ locations across files:
  - `app_enhanced.py`: Random Idea button, modal trigger buttons
  - `workflow_guidance.py`: Use This Prompt button  
  - `capability_discovery.py`: Example buttons (already had st.rerun())
  - `onboarding.py`: First creation buttons, inspiration buttons, random prompt, browse tools
  - `smart_prompting.py`: Templates/Examples buttons, random idea button
- **Critical Key Stability Issue**: Streamlit element keys were changing between reruns due to UUID generation
  - **Problem**: `unique_id = str(uuid.uuid4())[:8]` generated new UUID each rerun → different keys → broken state
  - **Fix**: Use stable keys based on context, not changing UUIDs
  - **Code**: Changed from `f"key_{unique_id}"` to stable context-based keys
- **Double-Clearing Issue**: Two places were clearing `suggested_prompt` causing conflicts
  - **Problem**: `smart_prompting.py` AND `multimodal.py` both clearing session state
  - **Fix**: Only clear in one location (smart_prompting.py)
- **Systematic Approach**: Search for `st.session_state.*= ` patterns and verify each has `st.rerun()`
- **Debug Strategy**: Add temporary debug output to trace session state flow during development
- **Lesson**: Streamlit session state requires: stable keys + single clearing location + st.rerun() calls

## Development Workflow

### Testing Strategy
- **Approach**: Start with simple components before complex integrations
- **Tools**: Individual test files for specific functionality (test_app.py, test_audio.py)
- **Lesson**: Test ADK agent separately from UI components

### File Structure
- **Pattern**: Modular component architecture in `streamlit_app/components/`
- **Organization**: Separate pages for different functionality types
- **Lesson**: Keep UI logic separate from business logic for better maintainability

---

*Last Updated: 2025-08-31*
*Next Review: When significant architectural changes occur*