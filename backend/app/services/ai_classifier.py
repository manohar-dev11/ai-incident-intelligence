
import json
from urllib import request, error

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL_NAME = "qwen2.5:1.5b"

VALID_CATEGORIES = {
    "Database",
    "Memory",
    "Network",
    "Authentication",
    "Application",
    "Unknown",
}


def classify_with_ai(title: str, description: str) -> str:
    """
    Classify an incident using only Ollama.

    No rule-based fallback is applied.
    Raises an exception when inference fails.
    """

    prompt = f"""
You are an incident classification assistant.

Classify the incident into exactly one category:
Database, Memory, Network, Authentication, Application, Unknown.

Categories:
- Database: database connections, SQL, queries, transactions
- Memory: memory exhaustion, allocation failures, heap issues
- Network: DNS, network connectivity, packet loss, TLS connections
- Authentication: login, credentials, tokens, permissions
- Application: application crashes, code exceptions, runtime errors
- Unknown: not enough information

Return only a JSON object in this format:
{{"category": "Database"}}

Incident title:
{title}

Incident description:
{description}
"""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {
            "temperature": 0
        },
    }

    data = json.dumps(payload).encode("utf-8")

    http_request = request.Request(
        OLLAMA_URL,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with request.urlopen(http_request, timeout=60) as response:
            result = json.loads(response.read().decode("utf-8"))
    except (error.URLError, TimeoutError, ValueError) as exc:
        raise RuntimeError(f"Ollama request failed: {exc}") from exc

    try:
        ai_output = json.loads(result["response"])
        category = ai_output["category"]
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("Invalid AI classification response") from exc

    if not isinstance(category, str) or category not in VALID_CATEGORIES:
        raise ValueError(f"Invalid AI category: {category}")

    return category
