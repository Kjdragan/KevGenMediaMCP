#!/usr/bin/env python3
"""
Test script to verify Arize tracing is working correctly.
This will create a simple agent interaction to generate traces.
"""

import asyncio
import os
import warnings
from dotenv import load_dotenv

# Suppress experimental warnings
warnings.filterwarnings("ignore", message=".*EXPERIMENTAL.*")
warnings.filterwarnings("ignore", message=".*auth_config.*")

# Load environment variables
load_dotenv()

# Set up Arize tracing first
from adk_agent.arize_config import setup_arize_tracing
tracer_provider = setup_arize_tracing()

if not tracer_provider:
    print("❌ Arize tracing not configured. Check your .env file.")
    exit(1)

from adk_agent.main_agent import root_agent
from google.adk.runners import InMemoryRunner
from google.genai import types

async def test_agent_interaction():
    """Test a simple agent interaction to generate traces"""
    
    print("\n🧪 Testing ADK agent interaction to generate Arize traces...")
    
    try:
        # Create runner for the agent
        runner = InMemoryRunner(agent=root_agent, app_name="arize_test_app")
        session_service = runner.session_service
        
        # Create session
        user_id = "test_user"
        session_id = "test_session"
        app_name = "arize_test_app"
        
        await session_service.create_session(
            app_name=app_name,
            user_id=user_id,
            session_id=session_id
        )
        
        # Create a simple message
        message = types.Content(
            role="user", 
            parts=[types.Part(text="Hello! Can you tell me what tools you have available?")]
        )
        
        print(f"📤 Sending message: {message.parts[0].text}")
        
        # Run the agent
        async for event in runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=message
        ):
            if event.is_final_response():
                response_text = event.content.parts[0].text.strip()
                print(f"📥 Agent response: {response_text[:200]}...")
                print("✅ Agent interaction completed - traces should now appear in Arize!")
                return True
        
        return True
        
    except Exception as e:
        print(f"❌ Error during agent interaction: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_tool_usage():
    """Test agent with tool usage to generate more detailed traces"""
    
    print("\n🔧 Testing agent tool usage...")
    
    try:
        # Create runner for the agent
        runner = InMemoryRunner(agent=root_agent, app_name="arize_test_app")
        session_service = runner.session_service
        
        # Create session
        user_id = "test_user_tools"
        session_id = "test_session_tools"
        app_name = "arize_test_app"
        
        await session_service.create_session(
            app_name=app_name,
            user_id=user_id,
            session_id=session_id
        )
        
        # Create a message that should trigger tool usage
        message = types.Content(
            role="user", 
            parts=[types.Part(text="Generate a simple image of a sunset over mountains")]
        )
        
        print(f"📤 Sending tool request: {message.parts[0].text}")
        
        # Run the agent
        async for event in runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=message
        ):
            if event.is_final_response():
                response_text = event.content.parts[0].text.strip()
                print(f"📥 Tool response: {response_text[:200]}...")
                print("✅ Tool interaction completed - detailed traces should appear in Arize!")
                return True
        
        return True
        
    except Exception as e:
        print(f"❌ Error during tool interaction: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """Main test function"""
    
    print("🚀 Starting Arize tracing test...")
    
    # Test basic interaction
    basic_success = await test_agent_interaction()
    
    if basic_success:
        # Test tool usage
        await test_tool_usage()
    
    print("\n📊 Check your Arize dashboard for new traces:")
    
    # Get dashboard URL from environment
    space_id = os.getenv("ARIZE_SPACE_ID")
    project_name = os.getenv("ARIZE_PROJECT_NAME", "KevGen-MCP")
    
    if space_id:
        dashboard_url = f"https://app.arize.com/organizations/{space_id}/projects/{project_name}"
        print(f"🔗 {dashboard_url}")
    
    print("\n⏰ Traces may take 1-2 minutes to appear in the dashboard.")

if __name__ == "__main__":
    asyncio.run(main())
