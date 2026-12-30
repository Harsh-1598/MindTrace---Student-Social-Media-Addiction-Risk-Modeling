import asyncio, json, os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from schema.chat import ChatRequest

DEFAULT_OLLAMA_URL = "http://127.0.0.1:11434"
DEFAULT_OLLAMA_MODEL = "gemma3:4b"

SYSTEM_PROMPT = """You are MindTrace's informational assistant.
Focus on social media habits, screen time, sleep, stress, and digital wellbeing.
Give general educational information. Do not diagnose or prescribe treatment.
If a question is outside this scope, briefly say what topics you can help with."""
HEALTH_TOPIC_HINTS = (
    "health",
    "medical",
    "wellbeing",
    "well-being",
    "sleep",
    "stress",
    "anxiety",
    "depression",
    "mental",
    "addiction",
    "addicted",
    "substance",
    "alcohol",
    "nicotine",
    "tobacco",
    "social media",
    "screen time",
    "scrolling",
    "exercise",
    "diet",
    "symptom",
    "medicine",
    "doctor",
    "therapy",
    "pain",
    "fever",
    "tired",
    "fatigue",
    "sehat",
    "neend",
    "tension",
    "chinta",
    "nasha",
    "dawa",
    "dard",
    "bukhar",
)

def is_health_related(text: str) -> bool:
    normalised_text = text.lower()
    return any(
        hint in normalised_text
        for hint in HEALTH_TOPIC_HINTS
    )

class ChatProviderError(Exception):
    """Raised when the local Ollama service cannot return a reply."""

def build_ollama_request(data: ChatRequest) -> tuple[Request, str]:
    base_url = os.getenv("OLLAMA_BASE_URL", DEFAULT_OLLAMA_URL).rstrip("/")
    model_name = os.getenv("OLLAMA_MODEL", DEFAULT_OLLAMA_MODEL)

    messages = [{"role" : "system", "content": SYSTEM_PROMPT}]
    messages.extend({"role": item.role, "content": item.content} for item in data.history)
    messages.append({"role": "user", "content": data.message})

    body = json.dumps({
        "model": model_name, "messages": messages, "stream": False
    }).encode("utf-8")

    request = Request(
        f"{base_url}/api/chat",
        data = body,
        headers = {"Content-Type": "application/json"},
        method = "POST",
    )
    return request, model_name

def call_ollama(data: ChatRequest) -> tuple[str, str]:
    model_name = os.getenv("OLLAMA_MODEL", DEFAULT_OLLAMA_MODEL)
    if not is_health_related(data.message):
        return (
            "I can help with health and digital wellbeing topics only.",
            model_name,
        )

    request, model_name = build_ollama_request(data)

    try: 
        with urlopen(request, timeout=90) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        raise ChatProviderError("Ollama returned an error. Check that the model is installed.") from error
    except (URLError, TimeoutError, OSError) as error:
        raise ChatProviderError("Ollama is not responding. Start Ollama and check the model.") from error

    reply = result.get("message", {}).get("content", "").strip()
    if not reply:
        raise ChatProviderError("Ollama returned an empty response.")

    return reply, model_name

async def generate_local_reply(data: ChatRequest) -> tuple[str, str]:
    return await asyncio.to_thread(call_ollama, data)
