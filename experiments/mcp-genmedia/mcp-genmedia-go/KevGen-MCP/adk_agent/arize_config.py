"""
Arize AX Observability Configuration for KevGen-MCP

Sets up Arize AX tracing for monitoring and observing ADK agent interactions.
"""

import os
from typing import Optional
from dotenv import load_dotenv

def setup_arize_tracing() -> Optional[object]:
    """
    Set up Arize AX tracing for the ADK agent.
    
    Returns:
        Tracer provider if successfully configured, None otherwise.
    """
    # Load environment variables
    load_dotenv()
    
    # Get Arize configuration from environment
    space_id = os.getenv("ARIZE_SPACE_ID")
    api_key = os.getenv("ARIZE_API_KEY") 
    project_name = os.getenv("ARIZE_PROJECT_NAME", "KevGen-MCP")
    
    if not space_id:
        print("Warning: ARIZE_SPACE_ID not found in environment. Arize tracing disabled.")
        return None
    
    if not api_key or api_key == "your-arize-api-key":
        print("Warning: ARIZE_API_KEY not configured. Arize tracing disabled.")
        print("Please set your Arize API key in the .env file.")
        return None
    
    try:
        from arize.otel import register
        from openinference.instrumentation.google_adk import GoogleADKInstrumentor
        
        print(f"Setting up Arize AX tracing...")
        print(f"  Space ID: {space_id}")
        print(f"  Project: {project_name}")
        
        # Register with Arize AX
        tracer_provider = register(
            space_id=space_id,
            api_key=api_key,
            project_name=project_name
        )
        
        # Configure automatic instrumentation
        GoogleADKInstrumentor().instrument(tracer_provider=tracer_provider)
        
        print("✅ Arize AX tracing successfully configured!")
        return tracer_provider
        
    except ImportError as e:
        print(f"Warning: Failed to import Arize packages: {e}")
        print("Arize tracing disabled. Install with: pip install arize-otel openinference-instrumentation-google-adk")
        return None
    except Exception as e:
        print(f"Warning: Failed to configure Arize tracing: {e}")
        return None