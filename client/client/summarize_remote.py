import requests
from .config import API_BASE, REQUEST_TIMEOUT

def summarize_text(text: str) -> str:
    r = requests.post(f"{API_BASE}/ml/summarize", json={"text": text}, timeout=REQUEST_TIMEOUT)
    r.raise_for_status()
    return r.json().get("summary", "")
