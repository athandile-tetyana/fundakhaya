"""Smoke test for Gemini/Gemma API integration.

This module provides a simple smoke test to verify that the Gemini API
is properly configured and can generate text responses.

Usage:
    python -m fundakhaya.gemma_smoke_test --prompt "Your test prompt here"
"""

from __future__ import annotations

import argparse
import logging
import sys

from .config import get_settings
from .gemma_client import GemmaClient
from .security_utils import sanitize_api_key, sanitize_error_message

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
LOGGER = logging.getLogger(__name__)


def run_smoke_test(prompt: str) -> int:
    """
    Run a smoke test with the given prompt.
    
    Args:
        prompt: The test prompt to send to the model
    
    Returns:
        Exit code: 0 for success, 1 for failure
    """
    settings = None
    try:
        # Load settings
        LOGGER.info("Loading application settings...")
        settings = get_settings()
        
        # Verify API key is present (without exposing it)
        if not settings.google_api_key:
            LOGGER.error("No API key found. Set GEMINI_API_KEY or GOOGLE_API_KEY in your environment.")
            return 1
        
        api_key_preview = settings.google_api_key[:8] + "..." if len(settings.google_api_key) > 8 else "***"
        LOGGER.info(f"API key found: {api_key_preview}")
        LOGGER.info(f"Model: {settings.model_name}")
        LOGGER.info(f"Backend mode: {settings.backend_mode}")
        
        # Create client
        LOGGER.info("Creating Gemma client...")
        client = GemmaClient(
            api_key=settings.google_api_key,
            model_name=settings.model_name,
        )
        
        # Generate text
        LOGGER.info(f"Sending prompt: {prompt[:50]}...")
        response = client.generate_text(prompt)
        
        # Display results
        LOGGER.info("✓ Smoke test PASSED")
        print("\n" + "=" * 80)
        print("SMOKE TEST RESULT")
        print("=" * 80)
        print(f"\nPrompt: {prompt}")
        print(f"\nModel: {settings.model_name}")
        print(f"\nResponse:\n{response}")
        print("\n" + "=" * 80)
        
        return 0
        
    except ValueError as exc:
        # Configuration errors
        LOGGER.error(f"Configuration error: {exc}")
        return 1
        
    except Exception as exc:
        # Sanitize error message to prevent API key exposure
        api_key_for_sanitization = settings.google_api_key if settings else None
        sanitized_msg = sanitize_error_message(exc, api_key_for_sanitization)
        
        LOGGER.error("✗ Smoke test FAILED")
        LOGGER.error(f"Error type: {type(exc).__name__}")
        LOGGER.error(f"Error details: {sanitized_msg}")
        
        # Provide helpful guidance based on error type
        error_str = str(exc).lower()
        if "api key" in error_str or "authentication" in error_str or "unauthorized" in error_str:
            LOGGER.error("\nPossible causes:")
            LOGGER.error("  - API key is invalid or suspended")
            LOGGER.error("  - API key doesn't have access to the Gemini API")
            LOGGER.error("  - Check your Google Cloud Console for API key status")
        elif "not found" in error_str or "does not exist" in error_str:
            model_name = settings.model_name if settings else "unknown"
            LOGGER.error("\nPossible causes:")
            LOGGER.error(f"  - Model '{model_name}' may not be available")
            LOGGER.error("  - Model name may be incorrect")
            LOGGER.error("  - Your API key may not have access to this model")
        elif "quota" in error_str or "rate limit" in error_str:
            LOGGER.error("\nPossible causes:")
            LOGGER.error("  - API quota exceeded")
            LOGGER.error("  - Rate limit reached")
            LOGGER.error("  - Wait a moment and try again")
        
        return 1


def main() -> int:
    """Main entry point for the smoke test."""
    parser = argparse.ArgumentParser(
        description="Run a smoke test for Gemini/Gemma API integration",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--prompt",
        type=str,
        default="Explain photosynthesis in 3 short bullets.",
        help="Test prompt to send to the model (default: photosynthesis explanation)",
    )
    
    args = parser.parse_args()
    
    if not args.prompt.strip():
        LOGGER.error("Prompt cannot be empty")
        return 1
    
    return run_smoke_test(args.prompt.strip())


if __name__ == "__main__":
    sys.exit(main())

# Made with Bob
