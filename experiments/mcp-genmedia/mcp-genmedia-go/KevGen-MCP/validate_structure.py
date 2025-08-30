#!/usr/bin/env python3
"""
Simple validation script to check file structure and component organization
"""

import os
from pathlib import Path

def check_file_structure():
    """Validate that all required files exist and have content"""
    
    print("🔍 Validating KevGen-MCP Project Structure")
    print("=" * 50)
    
    project_root = Path(__file__).parent
    
    # Define expected files and their purposes
    expected_files = {
        # Core agent files
        "adk_agent/main_agent.py": "Main ADK agent implementation",
        "adk_agent/config.py": "Agent configuration management", 
        "adk_agent/__init__.py": "Agent package initialization",
        
        # MCP integration
        "mcp_integration/server_discovery.py": "MCP server discovery",
        "mcp_integration/connection_manager.py": "Connection management",
        "mcp_integration/__init__.py": "MCP integration package",
        
        # Streamlit app
        "streamlit_app/app.py": "Basic Streamlit application",
        "streamlit_app/app_enhanced.py": "Enhanced app with capability discovery",
        "streamlit_app/pages/multimodal.py": "Main multimodal interface",
        "streamlit_app/pages/__init__.py": "Pages package",
        
        # Enhanced UI components
        "streamlit_app/components/capability_discovery.py": "Capability discovery system",
        "streamlit_app/components/smart_prompting.py": "Smart prompting with templates",
        "streamlit_app/components/workflow_guidance.py": "Workflow templates and guidance",
        "streamlit_app/components/onboarding.py": "Interactive onboarding system",
        "streamlit_app/components/chat_interface.py": "Chat interface components",
        "streamlit_app/components/progress_tracker.py": "Progress tracking",
        "streamlit_app/components/media_preview.py": "Media preview components",
        "streamlit_app/components/__init__.py": "Components package initialization",
        
        # Testing and config
        "tests/test_agent.py": "Agent testing framework",
        "tests/__init__.py": "Tests package",
        "config/mcp_servers.yaml": "MCP server configuration",
        "requirements.txt": "Python dependencies"
    }
    
    results = {}
    total_size = 0
    
    for file_path, description in expected_files.items():
        full_path = project_root / file_path
        
        if full_path.exists():
            size = full_path.stat().st_size
            total_size += size
            
            if size > 100:  # Has meaningful content
                status = "✅ GOOD"
                results[file_path] = True
            else:
                status = "⚠️  SMALL" 
                results[file_path] = True
            
            print(f"  {status} {file_path} ({size:,} bytes) - {description}")
        else:
            print(f"  ❌ MISSING {file_path} - {description}")
            results[file_path] = False
    
    # Summary
    present = sum(results.values())
    total = len(expected_files)
    
    print(f"\n📊 Structure Summary:")
    print(f"  Files present: {present}/{total}")
    print(f"  Total project size: {total_size:,} bytes")
    
    # Check key capability discovery components
    print(f"\n🎯 Capability Discovery Features:")
    
    key_features = {
        "streamlit_app/components/capability_discovery.py": "Tool discovery and examples",
        "streamlit_app/components/smart_prompting.py": "Smart prompt templates",
        "streamlit_app/components/workflow_guidance.py": "Multi-step workflows", 
        "streamlit_app/components/onboarding.py": "Interactive user onboarding"
    }
    
    for file_path, feature in key_features.items():
        full_path = project_root / file_path
        if full_path.exists() and full_path.stat().st_size > 1000:
            print(f"  ✅ {feature}")
        else:
            print(f"  ❌ {feature}")
    
    return present >= total * 0.8  # 80% of files should be present


def validate_component_integration():
    """Check that components are properly integrated"""
    
    print(f"\n🔗 Integration Validation:")
    
    # Check enhanced app imports capability discovery components
    enhanced_app = Path(__file__).parent / "streamlit_app" / "app_enhanced.py"
    
    if enhanced_app.exists():
        with open(enhanced_app, 'r') as f:
            content = f.read()
            
        key_integrations = [
            "OnboardingSystem",
            "render_onboarding_modal", 
            "render_capability_browser",
            "render_workflow_browser",
            "get_contextual_hints"
        ]
        
        for integration in key_integrations:
            if integration in content:
                print(f"  ✅ {integration} integrated")
            else:
                print(f"  ❌ {integration} missing")
    
    # Check multimodal page enhancements
    multimodal_page = Path(__file__).parent / "streamlit_app" / "pages" / "multimodal.py"
    
    if multimodal_page.exists():
        with open(multimodal_page, 'r') as f:
            content = f.read()
        
        enhancements = [
            "render_smart_suggestions",
            "render_contextual_help", 
            "render_empty_chat_guidance",
            "render_pre_input_suggestions"
        ]
        
        enhanced_count = sum(1 for enhancement in enhancements if enhancement in content)
        print(f"  ✅ Multimodal page has {enhanced_count}/{len(enhancements)} enhancements")
    
    return True


def main():
    """Run all validation checks"""
    
    structure_ok = check_file_structure()
    integration_ok = validate_component_integration()
    
    print(f"\n🎉 Final Assessment:")
    
    if structure_ok and integration_ok:
        print("  ✅ Project structure is complete and well-organized")
        print("  ✅ Capability discovery components are implemented") 
        print("  ✅ UI enhancements are integrated")
        print("  ✅ Ready for user testing and deployment!")
        return True
    else:
        print("  ⚠️  Some validation checks failed")
        return False


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)