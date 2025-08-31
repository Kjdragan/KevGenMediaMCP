"""
Arize AX Observability Configuration for KevGen-MCP

Sets up Arize AX tracing for monitoring and observing ADK agent interactions.
"""

import os
from typing import Optional
from dotenv import load_dotenv

# Global flag to prevent duplicate initialization
_arize_initialized = False
_tracer_provider = None

def setup_arize_tracing() -> Optional[object]:
    """
    Set up Arize AX tracing for the ADK agent.
    
    Returns:
        Tracer provider if successfully configured, None otherwise.
    """
    global _arize_initialized, _tracer_provider
    
    # Return existing tracer provider if already initialized
    if _arize_initialized:
        return _tracer_provider
    
    # Load environment variables
    load_dotenv()
    
    # Get Arize configuration from environment
    space_id = os.getenv("ARIZE_SPACE_ID")
    api_key = os.getenv("ARIZE_API_KEY") 
    project_name = os.getenv("ARIZE_PROJECT_NAME", "KevGen-MCP")
    
    if not space_id:
        print("⚠️  ARIZE_SPACE_ID not found - Arize tracing disabled")
        _arize_initialized = True
        return None
    
    if not api_key or api_key == "your-arize-api-key":
        print("⚠️  ARIZE_API_KEY not configured - Arize tracing disabled")
        _arize_initialized = True
        return None
    
    try:
        from arize.otel import register
        from openinference.instrumentation.google_adk import GoogleADKInstrumentor
        
        print(f"🔭 Setting up Arize AX tracing...")
        
        # Register with Arize AX (with global tracer provider setting disabled)
        _tracer_provider = register(
            space_id=space_id,
            api_key=api_key,
            project_name=project_name,
            set_global_tracer_provider=False  # Prevent global override warnings
        )
        
        # Configure automatic instrumentation only once
        try:
            GoogleADKInstrumentor().instrument(tracer_provider=_tracer_provider)
        except Exception:
            # Already instrumented, ignore
            pass
        
        # Generate Arize dashboard URL
        dashboard_url = f"https://app.arize.com/organizations/{space_id}/projects/{project_name}"
        
        print("✅ Arize AX tracing configured!")
        print(f"🔗 Dashboard: {dashboard_url}")
        
        _arize_initialized = True
        return _tracer_provider
        
    except ImportError as e:
        print(f"⚠️  Arize packages not available: {e}")
        _arize_initialized = True
        return None
    except Exception as e:
        print(f"⚠️  Arize tracing setup failed: {e}")
        _arize_initialized = True
        return None