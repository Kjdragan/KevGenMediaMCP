#!/usr/bin/env python3
"""
Test script to verify all capability discovery components integrate correctly
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_component_imports():
    """Test that all components can be imported successfully"""
    
    print("Testing component imports...")
    
    try:
        # Test capability discovery imports
        from streamlit_app.components.capability_discovery import (
            CapabilityDiscovery,
            render_capability_browser,
            render_smart_suggestions,
            get_contextual_hints
        )
        print("✅ Capability discovery imports successful")
        
        # Test smart prompting imports
        from streamlit_app.components.smart_prompting import (
            SmartPrompting,
            render_smart_prompt_input,
            render_inspiration_generator,
            render_contextual_help
        )
        print("✅ Smart prompting imports successful")
        
        # Test workflow guidance imports
        from streamlit_app.components.workflow_guidance import (
            WorkflowGuidance,
            render_workflow_browser,
            render_workflow_quick_start,
            render_active_workflow_guidance
        )
        print("✅ Workflow guidance imports successful")
        
        # Test onboarding imports
        from streamlit_app.components.onboarding import (
            OnboardingSystem,
            render_onboarding_modal,
            render_first_creation_helper,
            render_help_sidebar,
            render_contextual_tips
        )
        print("✅ Onboarding system imports successful")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


def test_component_initialization():
    """Test that components can be initialized without errors"""
    
    print("\nTesting component initialization...")
    
    try:
        # Test capability discovery initialization
        from streamlit_app.components.capability_discovery import CapabilityDiscovery
        capability_discovery = CapabilityDiscovery()
        print("✅ CapabilityDiscovery initialized")
        
        # Test smart prompting initialization
        from streamlit_app.components.smart_prompting import SmartPrompting
        smart_prompting = SmartPrompting()
        print("✅ SmartPrompting initialized")
        
        # Test workflow guidance initialization
        from streamlit_app.components.workflow_guidance import WorkflowGuidance
        workflow_guidance = WorkflowGuidance()
        print("✅ WorkflowGuidance initialized")
        
        # Test onboarding system initialization
        from streamlit_app.components.onboarding import OnboardingSystem
        onboarding_system = OnboardingSystem()
        print("✅ OnboardingSystem initialized")
        
        return True
        
    except Exception as e:
        print(f"❌ Initialization error: {e}")
        return False


def test_basic_functionality():
    """Test basic functionality of key components"""
    
    print("\nTesting basic functionality...")
    
    try:
        from streamlit_app.components.capability_discovery import CapabilityDiscovery
        from streamlit_app.components.smart_prompting import SmartPrompting
        from streamlit_app.components.workflow_guidance import WorkflowGuidance
        from streamlit_app.components.onboarding import OnboardingSystem
        
        # Test capability discovery
        discovery = CapabilityDiscovery()
        capabilities = discovery.get_available_capabilities()
        print(f"✅ Found {len(capabilities)} capabilities")
        
        # Test smart prompting
        prompting = SmartPrompting()
        templates = prompting.get_prompt_templates()
        print(f"✅ Found {len(templates)} prompt templates")
        
        # Test workflow guidance
        workflows = WorkflowGuidance()
        workflow_list = workflows.get_available_workflows()
        print(f"✅ Found {len(workflow_list)} workflows")
        
        # Test onboarding
        onboarding = OnboardingSystem()
        steps = onboarding.onboarding_steps
        print(f"✅ Found {len(steps)} onboarding steps")
        
        return True
        
    except Exception as e:
        print(f"❌ Functionality test error: {e}")
        return False


def test_data_integrity():
    """Test that components have valid data structures"""
    
    print("\nTesting data integrity...")
    
    try:
        from streamlit_app.components.capability_discovery import CapabilityDiscovery
        
        discovery = CapabilityDiscovery()
        
        # Test server capabilities structure
        for server_name, server_data in discovery.server_capabilities.items():
            assert "name" in server_data, f"Missing 'name' in {server_name}"
            assert "description" in server_data, f"Missing 'description' in {server_name}"
            assert "tools" in server_data, f"Missing 'tools' in {server_name}"
            assert "examples" in server_data, f"Missing 'examples' in {server_name}"
            
            # Test tools structure
            for tool in server_data["tools"]:
                assert "name" in tool, f"Missing tool 'name' in {server_name}"
                assert "description" in tool, f"Missing tool 'description' in {server_name}"
            
            # Test examples structure
            for example in server_data["examples"]:
                assert "prompt" in example, f"Missing example 'prompt' in {server_name}"
                assert "description" in example, f"Missing example 'description' in {server_name}"
        
        print("✅ Data integrity checks passed")
        return True
        
    except Exception as e:
        print(f"❌ Data integrity error: {e}")
        return False


def run_all_tests():
    """Run all tests and report results"""
    
    print("🧪 Testing KevGen-MCP Capability Discovery Integration")
    print("=" * 60)
    
    tests = [
        ("Component Imports", test_component_imports),
        ("Component Initialization", test_component_initialization),
        ("Basic Functionality", test_basic_functionality),
        ("Data Integrity", test_data_integrity)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Results Summary:")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"  {test_name}: {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Capability discovery system is ready to use.")
        return True
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)