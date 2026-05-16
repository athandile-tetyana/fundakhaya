"""Security utilities for sanitizing sensitive information."""

from __future__ import annotations

import re


def sanitize_api_key(text: str, api_key: str | None = None) -> str:
    """
    Sanitize API keys from text to prevent accidental exposure in logs or error messages.
    
    Args:
        text: The text that may contain API keys
        api_key: Optional specific API key to redact. If not provided, will attempt to
                detect common API key patterns.
    
    Returns:
        Text with API keys replaced by [REDACTED_API_KEY]
    """
    if not text:
        return text
    
    sanitized = text
    
    # If a specific API key is provided, redact it
    if api_key and api_key.strip():
        sanitized = sanitized.replace(api_key.strip(), "[REDACTED_API_KEY]")
    
    # Redact common API key patterns (alphanumeric strings that look like keys)
    # Pattern: sequences of 20+ alphanumeric characters, dashes, or underscores
    # that might be API keys (e.g., AIzaSy..., sk-...)
    patterns = [
        r'\bAIzaSy[A-Za-z0-9_-]{15,}\b',  # Google API keys (AIzaSy + 15+ chars)
        r'\bsk-[A-Za-z0-9]{20,}\b',        # OpenAI-style keys
        r'\b[A-Za-z0-9_-]{32,}\b',         # Generic long alphanumeric strings
    ]
    
    for pattern in patterns:
        sanitized = re.sub(pattern, '[REDACTED_API_KEY]', sanitized)
    
    return sanitized


def sanitize_error_message(error: Exception, api_key: str | None = None) -> str:
    """
    Sanitize an exception message to remove API keys.
    
    Args:
        error: The exception to sanitize
        api_key: Optional specific API key to redact
    
    Returns:
        Sanitized error message
    """
    error_msg = str(error)
    return sanitize_api_key(error_msg, api_key)

# Made with Bob
