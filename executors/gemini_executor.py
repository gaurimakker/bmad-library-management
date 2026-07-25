"""
Gemini executor.

Calls the Gemini API to actually generate each agent's artifact, using the
same free-tier GEMINI_API_KEY already configured for DeepEval evaluation.
Swap this in for executors.simulation to move from static placeholder
output to live LLM generation. workflow_runner.py imports only `execute`;
nothing else changes.
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
_MODEL = "gemini-flash-latest"


def _strip_code_fence(text: str) -> str:
    """
    Gemini often wraps generated code/markdown in ``` fences even when
    asked not to. Written straight to a .py file, a fence would break the
    module, so strip one if present.
    """
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines)
    return text.strip()


def execute(system_prompt: str, user_message: str, output_file: Path) -> str:
    """
    Real executor: sends the agent's role (system_prompt) and upstream
    artifact (user_message) to Gemini and returns the generated text.
    """
    response = _client.models.generate_content(
        model=_MODEL,
        contents=user_message,
        config=types.GenerateContentConfig(system_instruction=system_prompt),
    )
    return _strip_code_fence(response.text)
