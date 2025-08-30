#!/usr/bin/env python3
"""
KevGen-MCP Test Script
Quick validation of the basic implementation
"""

import asyncio
import os
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from dotenv import load_dotenv

# Load environment variables
load_dotenv()


async def test_agent_initialization():
    """Test ADK agent initialization"""
    
    print("🧪 Testing ADK Agent Initialization...")
    
    try:
        from adk_agent.config import ADKAgentConfig
        from adk_agent.main_agent import KevGenADKAgent
        
        # Load configuration
        config = ADKAgentConfig.load_from_env()
        print(f"✅ Configuration loaded successfully")
        print(f"   Project ID: {config.project_id}")
        print(f"   Location: {config.location}")
        print(f"   Available servers: {len(config.mcp_servers)}")
        
        # Initialize agent
        agent = KevGenADKAgent(config)
        print(f"✅ Agent initialized successfully")
        
        return True, agent
        
    except Exception as e:
        print(f"❌ Agent initialization failed: {str(e)}")
        return False, None


async def test_server_discovery():
    """Test MCP server discovery"""
    
    print("\n🔍 Testing MCP Server Discovery...")
    
    try:
        from mcp_integration.server_discovery import MCPServerDiscovery
        from adk_agent.config import ADKAgentConfig
        
        config = ADKAgentConfig.load_from_env()
        discovery = MCPServerDiscovery(config.mcp_servers)
        
        # Discover available servers
        available_servers = await discovery.discover_available_servers()
        
        print(f"✅ Server discovery completed")
        print(f"   Available servers: {len(available_servers)}")
        
        for server_name in available_servers:
            print(f"   - {server_name}")
        
        if not available_servers:
            print("⚠️  No MCP servers are currently available")
            print("   Make sure MCP server binaries are in your PATH")
        
        return True, available_servers
        
    except Exception as e:
        print(f"❌ Server discovery failed: {str(e)}")
        return False, []


def test_streamlit_imports():
    """Test Streamlit application imports"""
    
    print("\n📦 Testing Streamlit Application Imports...")
    
    try:
        # Test main app imports
        from streamlit_app.app import initialize_agent, display_sidebar
        print("✅ Main app components imported successfully")
        
        # Test page imports
        from streamlit_app.pages import multimodal
        print("✅ Page components imported successfully")
        
        # Test component imports
        from streamlit_app.components import chat_interface, progress_tracker, media_preview
        print("✅ UI components imported successfully")
        
        # Test media handler imports
        from media_handler import FileManager, MediaFile
        print("✅ Media handler imported successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Import test failed: {str(e)}")
        return False


def test_configuration():
    """Test configuration loading"""
    
    print("\n⚙️  Testing Configuration...")
    
    # Check required environment variables
    required_vars = ['PROJECT_ID', 'GOOGLE_GENAI_USE_VERTEXAI']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing required environment variables: {', '.join(missing_vars)}")
        print("   Please check your .env file")
        return False
    
    print("✅ Required environment variables are set")
    
    # Test configuration files
    config_files = [
        'config/mcp_servers.yaml',
        '.env.example',
        'requirements.txt'
    ]
    
    for config_file in config_files:
        file_path = project_root / config_file
        if not file_path.exists():
            print(f"❌ Missing configuration file: {config_file}")
            return False
        else:
            print(f"✅ Found configuration file: {config_file}")
    
    return True


async def test_file_manager():
    """Test file manager functionality"""
    
    print("\n📁 Testing File Manager...")
    
    try:
        from media_handler import FileManager
        
        # Initialize file manager
        file_manager = FileManager()
        print("✅ File manager initialized successfully")
        
        # Test directory creation
        print(f"   Base directory: {file_manager.base_dir}")
        print(f"   Uploads directory: {file_manager.uploads_dir}")
        print(f"   Generated directory: {file_manager.generated_dir}")
        
        # Test storage usage
        usage = file_manager.get_storage_usage()
        print(f"   Storage usage: {usage['total']} bytes")
        
        return True
        
    except Exception as e:
        print(f"❌ File manager test failed: {str(e)}")
        return False


async def main():
    """Run all tests"""
    
    print("🚀 KevGen-MCP Phase 1 Validation")
    print("=" * 50)
    
    # Track test results
    test_results = []
    
    # Test 1: Configuration
    config_success = test_configuration()
    test_results.append(("Configuration", config_success))
    
    # Test 2: Streamlit imports
    import_success = test_streamlit_imports()
    test_results.append(("Streamlit Imports", import_success))
    
    # Test 3: File manager
    file_manager_success = await test_file_manager()
    test_results.append(("File Manager", file_manager_success))
    
    # Test 4: Agent initialization (only if config is good)
    if config_success:
        agent_success, agent = await test_agent_initialization()
        test_results.append(("ADK Agent", agent_success))
        
        # Test 5: Server discovery (only if agent is good)
        if agent_success:
            discovery_success, servers = await test_server_discovery()
            test_results.append(("Server Discovery", discovery_success))
    
    # Summary
    print("\n📊 Test Summary")
    print("=" * 50)
    
    passed = 0
    total = len(test_results)
    
    for test_name, success in test_results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{test_name:20} {status}")
        if success:
            passed += 1
    
    print(f"\nResults: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Phase 1 implementation is ready.")
        print("\nNext steps:")
        print("1. Set up your .env file with proper credentials")
        print("2. Ensure MCP server binaries are in PATH")
        print("3. Run: streamlit run streamlit_app/app.py")
    else:
        print("⚠️  Some tests failed. Please address the issues above.")
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)