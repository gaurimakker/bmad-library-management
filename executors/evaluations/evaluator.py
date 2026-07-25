from dotenv import load_dotenv
import os
import json
import hashlib
from pathlib import Path

from deepeval.metrics import AnswerRelevancyMetric
from deepeval.test_case import LLMTestCase
from deepeval.models import GeminiModel

load_dotenv()

gemini = GeminiModel(
    model="gemini-flash-latest",
    api_key=os.getenv("GEMINI_API_KEY")
)

# Free-tier Gemini quota is limited (e.g. 20 requests/day), so we cache
# successful evaluations on disk and skip re-spending quota on an agent
# step that has already passed evaluation for the same output content.
CACHE_FILE = Path(__file__).resolve().parents[2] / "outputs" / "eval_cache.json"


def _load_cache() -> dict:
    if CACHE_FILE.exists():
        return json.loads(CACHE_FILE.read_text())
    return {}


def _save_cache(cache: dict) -> None:
    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    CACHE_FILE.write_text(json.dumps(cache, indent=2))


def evaluate_output(input_text: str, output_text: str):
    metric = AnswerRelevancyMetric(
        threshold=0.7,
        model=gemini
    )

    test_case = LLMTestCase(
        input=input_text,
        actual_output=output_text,
    )

    metric.measure(test_case)

    print(f"Score: {metric.score}")
    print(f"Reason: {metric.reason}")

    return {
    "score": metric.score,
    "reason": metric.reason
}


def evaluate_with_cache(agent_name: str, input_text: str, output_text: str) -> dict:
    """
    Evaluate output_text, reusing a cached score if this exact output for
    this agent already passed evaluation. Only agents that haven't
    succeeded yet spend a Gemini call.
    """
    content_hash = hashlib.sha256(output_text.encode()).hexdigest()
    cache = _load_cache()
    cached = cache.get(agent_name)

    if cached and cached.get("content_hash") == content_hash and cached.get("success"):
        return {
            "score": cached["score"],
            "reason": cached["reason"] + " (cached result - not re-evaluated)",
        }

    try:
        result = evaluate_output(input_text, output_text)
        cache[agent_name] = {
            "content_hash": content_hash,
            "score": result["score"],
            "reason": result["reason"],
            "success": True,
        }
        return result
    except Exception as e:
        cache[agent_name] = {
            "content_hash": content_hash,
            "score": None,
            "reason": str(e),
            "success": False,
        }
        raise
    finally:
        _save_cache(cache)