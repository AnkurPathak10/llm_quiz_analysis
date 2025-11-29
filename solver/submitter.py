from typing import Dict, Any
import requests

REQUEST_TIMEOUT = 30  # seconds


def submit_answer(submit_url: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    POSTs JSON payload to given submit_url and returns parsed JSON response.
    """
    resp = requests.post(submit_url, json=payload, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()
    try:
        return resp.json()
    except ValueError:
        return {"raw_text": resp.text}
