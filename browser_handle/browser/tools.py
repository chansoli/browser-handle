from __future__ import annotations

from typing import Any

from .session import SESSION
from ..research.notes import save_evidence_note
from ..research.state import ResearchState

STATE = ResearchState()


def search_web(query: str, top_k: int = 5) -> dict[str, Any]:
    result = SESSION.search_web(query=query, top_k=top_k)
    STATE.append_unique("searched_queries", query)
    STATE.append_unique("visited_urls", result["source"])
    return result


def open_url(url: str) -> dict[str, Any]:
    result = SESSION.open_url(url)
    STATE.append_unique("visited_urls", result["url"])
    return result


def open_search_result(index: int) -> dict[str, Any]:
    result = SESSION.open_search_result(index)
    STATE.append_unique("visited_urls", result["opened"]["url"])
    return result


def extract_main_text(max_chars: int = 4000) -> dict[str, Any]:
    return SESSION.extract_main_text(max_chars=max_chars)


def list_links() -> dict[str, Any]:
    return SESSION.list_links()


def follow_link(text: str) -> dict[str, Any]:
    result = SESSION.follow_link(text)
    STATE.append_unique("visited_urls", result["opened"]["url"])
    return result


def save_evidence(note: str, source_url: str) -> dict[str, Any]:
    entry = save_evidence_note(STATE, note=note, source_url=source_url)
    return {"saved": True, "entry": entry}


def search_confluence(query: str, confluence_host: str, top_k: int = 5) -> dict[str, Any]:
    result = SESSION.search_confluence(base_url=confluence_host, query=query, top_k=top_k)
    STATE.append_unique("searched_queries", f"confluence:{query}")
    STATE.append_unique("visited_urls", result["source"])
    return result
