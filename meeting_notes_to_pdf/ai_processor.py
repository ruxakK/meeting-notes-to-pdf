import json
import requests
from prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE


def process_notes(raw_notes: str, model: str = "gemma4:latest", ollama_url: str = "http://localhost:11434") -> dict:
    """Send raw meeting notes to Ollama and get structured JSON back."""
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": USER_PROMPT_TEMPLATE.format(notes=raw_notes)},
        ],
        "stream": False,
        "options": {
            "temperature": 0.3,
            "num_predict": 4096,
        },
    }

    response = requests.post(f"{ollama_url}/api/chat", json=payload, timeout=120)
    response.raise_for_status()

    content = response.json()["message"]["content"]
    return _parse_json_response(content)


def _parse_json_response(content: str) -> dict:
    """Extract and parse JSON from the model response, handling common issues."""
    text = content.strip()

    # Strip markdown code fences if present
    if text.startswith("```"):
        lines = text.split("\n")
        # Remove first and last lines (fences)
        lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Try to find JSON object in the response
        start = text.find("{")
        end = text.rfind("}") + 1
        if start != -1 and end > start:
            return json.loads(text[start:end])
        raise ValueError(f"Could not parse AI response as JSON:\n{text[:500]}")
