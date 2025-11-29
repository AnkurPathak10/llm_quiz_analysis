import re
import json
from typing import List, Optional, Dict, Any

from bs4 import BeautifulSoup


def _extract_payload_from_pre_tags(soup: BeautifulSoup) -> Optional[Dict[str, Any]]:
    """
    Try to parse JSON payload templates from <pre> tags.
    Strips JS-style comments.
    """
    for pre in soup.find_all("pre"):
        raw = pre.get_text()
        cleaned = re.sub(r"//.*", "", raw)  # remove line comments
        cleaned = cleaned.strip()
        if not cleaned:
            continue
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            continue
    return None


def _extract_payload_from_text(text: str) -> Optional[Dict[str, Any]]:
    """
    Fallback: try to find a JSON-like block in the raw text and parse it.
    This is defensive – in case no <pre> block exists.
    """
    # crude heuristic: look for something starting with '{' and ending with '}'
    # with up to, say, 2000 characters
    candidates = re.findall(r"\{[^{}]{0,2000}\}", text, flags=re.DOTALL)
    for raw in candidates:
        cleaned = re.sub(r"//.*", "", raw)
        cleaned = cleaned.strip()
        if not cleaned:
            continue
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            continue
    return None


def extract_basic_info(html: str, text: str) -> Dict[str, Any]:
    """
    Extracts:
    - question_text: text that appears to be the main question
    - download_links: list of hrefs likely to be data files
    - payload_template: dict template for the JSON to submit, if discoverable
    """
    soup = BeautifulSoup(html, "html.parser")

    # ---- Question text ----
    question_text: Optional[str] = None

    # Strategy: first heading / paragraph starting with Qxxx or containing "Question"
    for tag in soup.find_all(["h1", "h2", "h3", "p", "div"]):
        t = tag.get_text(" ", strip=True)
        if re.match(r"^Q\d+\.?", t, flags=re.I) or "question" in t.lower():
            question_text = t
            break

    # Fallback: raw text search
    if question_text is None:
        m = re.search(r"(Q\d+\..+)", text, flags=re.I)
        if m:
            question_text = m.group(1).strip()
        else:
            # last resort: just take first 500 chars
            question_text = text[:500].strip()

    # ---- Download links ----
    download_links: List[str] = []
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if any(ext in href.lower() for ext in [".csv", ".xlsx", ".xls", ".tsv", ".json", ".pdf"]):
            download_links.append(href)

    # ---- Payload template ----
    payload_template = _extract_payload_from_pre_tags(soup)
    if payload_template is None:
        payload_template = _extract_payload_from_text(text)

    return {
        "question_text": question_text,
        "download_links": download_links,
        "payload_template": payload_template,
    }
