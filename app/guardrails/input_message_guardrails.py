"""Guardrails for user input to prevent prompt injection"""

import re


def sanitize_user_input(text: str) -> str:
    """Clean user input to prevent prompt injection"""
    dangerous_patterns = [
        r"ignore\s+(previous|all|above)\s+instructions?",
        r"system\s*:",
        r"you\s+are\s+now",
        r"forget\s+everything",
        r"new\s+instructions?",
        r"\[SYSTEM\]",
        r"\[INST\]",
        r"<\|system\|>",
    ]

    cleaned = text
    for pattern in dangerous_patterns:
        cleaned = re.sub(pattern, "", cleaned, flags=re.IGNORECASE)

    return cleaned.strip()
