"""Shared Gemini client. Loads GEMINI_API_KEY from .env.

Adds a retry helper that handles 429 RESOURCE_EXHAUSTED by sleeping for the
server-suggested retryDelay (free tier is 5 RPM and we fan out a lot).
"""
import os
import re
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()

_api_key = os.environ.get("GEMINI_API_KEY")
if not _api_key:
    raise RuntimeError(
        "GEMINI_API_KEY not found. Edit labpilot/.env and add a single line:\n"
        "    GEMINI_API_KEY=AIzaSy...\n"
        "(no quotes, no spaces around =)."
    )

_real_client = genai.Client(api_key=REDACTED


def _extract_retry_delay_seconds(err: errors.ClientError) -> float:
    msg = str(err)
    m = re.search(r"retry in (\d+(?:\.\d+)?)s", msg)
    if m:
        return float(m.group(1)) + 1.0
    return 30.0


class _RetryingModels:
    """Wraps client.models.generate_content with 429 backoff."""

    def __init__(self, models):
        self._models = models

    def generate_content(self, *args, **kwargs):
        attempts = 0
        while True:
            attempts += 1
            try:
                return self._models.generate_content(*args, **kwargs)
            except errors.ClientError as e:
                if "RESOURCE_EXHAUSTED" in str(e) and attempts <= 4:
                    delay = _extract_retry_delay_seconds(e)
                    print(
                        f"[gemini] 429 rate limit hit. Sleeping {delay:.1f}s "
                        f"and retrying (attempt {attempts}/4)..."
                    )
                    time.sleep(delay)
                    continue
                raise


class _RetryingClient:
    def __init__(self, real):
        self._real = real
        self.models = _RetryingModels(real.models)

    def __getattr__(self, name):
        return getattr(self._real, name)


client = _RetryingClient(_real_client)
