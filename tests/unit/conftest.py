"""
Unit tests must not depend on secrets or a local .env file (CI has neither).

Importing `app` eagerly instantiates `Settings()`, which requires
API_CARD_ASSISTANT_TOKEN and GEMINI_API_KEY with no default. Set dummy values
before any test module gets to import `app`, so collection doesn't fail in
environments without real secrets configured (e.g. Cloud Build).
"""

import os

os.environ.setdefault("API_CARD_ASSISTANT_TOKEN", "test-token")
os.environ.setdefault("GEMINI_API_KEY", "test-gemini-api-key")
