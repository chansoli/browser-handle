from __future__ import annotations

import os
from typing import Any

from fastmcp import FastMCP

from ..browser import tools

mcp = FastMCP("browser-handle-research")


@mcp.tool()
def search_web(query: str, top_k: int = 5) -> dict[str, Any]:
    """Search the web and return top_k results for interactive research."""
    return tools.search_web(query=query, top_k=top_k)


@mcp.tool()
def open_url(url: str) -> dict[str, Any]:
    """Open a URL in the persistent browser session."""
    return tools.open_url(url=url)


@mcp.tool()
def open_search_result(index: int) -> dict[str, Any]:
    """Open one of the last captured search results by zero-based index."""
    return tools.open_search_result(index=index)


@mcp.tool()
def extract_main_text(max_chars: int = 4000) -> dict[str, Any]:
    """Extract readable article/main text from current page."""
    return tools.extract_main_text(max_chars=max_chars)


@mcp.tool()
def list_links() -> dict[str, Any]:
    """List visible links on the current page."""
    return tools.list_links()


@mcp.tool()
def follow_link(text: str) -> dict[str, Any]:
    """Follow a link whose text or URL contains the provided string."""
    return tools.follow_link(text=text)


@mcp.tool()
def save_evidence(note: str, source_url: str) -> dict[str, Any]:
    """Save an evidence note into research_state.json."""
    return tools.save_evidence(note=note, source_url=source_url)


@mcp.tool()
def search_confluence(query: str, top_k: int = 5) -> dict[str, Any]:
    """Search Confluence using existing browser cookies/session.

    Set CONFLUENCE_HOST (e.g. https://wiki.example.com) in your environment.
    """
    host = os.getenv("CONFLUENCE_HOST", "").strip()
    if not host:
        return {
            "error": "CONFLUENCE_HOST is not set.",
            "hint": "Set CONFLUENCE_HOST to e.g. https://wiki.example.com and retry.",
        }
    return tools.search_confluence(query=query, confluence_host=host, top_k=top_k)


if __name__ == "__main__":
    mcp.run()
