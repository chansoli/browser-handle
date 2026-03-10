from __future__ import annotations

import atexit
import tempfile
from pathlib import Path
from typing import Any
from urllib.parse import quote_plus

from bs4 import BeautifulSoup
from playwright.sync_api import BrowserContext, Page, Playwright, sync_playwright
from readability import Document


class BrowserSession:
    """Persistent Chromium browser session reused across tool calls."""

    def __init__(self) -> None:
        self._playwright: Playwright | None = None
        self._context: BrowserContext | None = None
        self._page: Page | None = None
        self._last_search_results: list[dict[str, str]] = []
        self._profile_dir = Path(tempfile.gettempdir()) / "browser_handle_profile"
        self._profile_dir.mkdir(parents=True, exist_ok=True)

    @property
    def page(self) -> Page:
        if self._page is None:
            self._launch()
        assert self._page is not None
        return self._page

    def _launch(self) -> None:
        if self._playwright is None:
            self._playwright = sync_playwright().start()

        if self._context is None:
            self._context = self._playwright.chromium.launch_persistent_context(
                user_data_dir=str(self._profile_dir),
                headless=True,
                viewport={"width": 1366, "height": 768},
            )

        pages = self._context.pages
        self._page = pages[0] if pages else self._context.new_page()

    def close(self) -> None:
        if self._context is not None:
            self._context.close()
            self._context = None
            self._page = None
        if self._playwright is not None:
            self._playwright.stop()
            self._playwright = None

    def open_url(self, url: str) -> dict[str, Any]:
        page = self.page
        response = page.goto(url, wait_until="domcontentloaded", timeout=30_000)
        page.wait_for_timeout(400)
        return {
            "url": page.url,
            "title": page.title(),
            "status": response.status if response else None,
        }

    def search_web(self, query: str, top_k: int = 5) -> dict[str, Any]:
        search_url = f"https://duckduckgo.com/html/?q={quote_plus(query)}"
        self.open_url(search_url)
        results = self._extract_search_results(top_k=top_k)
        self._last_search_results = results
        return {"query": query, "results": results, "source": self.page.url}

    def search_confluence(self, base_url: str, query: str, top_k: int = 5) -> dict[str, Any]:
        base = base_url.rstrip("/")
        url = f"{base}/dosearchsite.action?queryString={quote_plus(query)}"
        self.open_url(url)
        results = self._extract_search_results(top_k=top_k)
        self._last_search_results = results
        return {"query": query, "results": results, "source": self.page.url}

    def open_search_result(self, index: int) -> dict[str, Any]:
        if not self._last_search_results:
            raise ValueError("No search results available. Run search_web/search_confluence first.")
        if index < 0 or index >= len(self._last_search_results):
            raise IndexError(f"Search result index {index} is out of range.")
        target = self._last_search_results[index]
        opened = self.open_url(target["url"])
        return {"selected": target, "opened": opened}

    def extract_main_text(self, max_chars: int = 4000) -> dict[str, Any]:
        html = self.page.content()
        readable = Document(html).summary(html_partial=True)
        soup = BeautifulSoup(readable, "html.parser")
        text = soup.get_text("\n", strip=True)

        if not text.strip():
            fallback = BeautifulSoup(html, "html.parser")
            text = fallback.get_text("\n", strip=True)

        return {
            "url": self.page.url,
            "title": self.page.title(),
            "text": text[:max_chars],
            "truncated": len(text) > max_chars,
        }

    def list_links(self, limit: int = 30) -> dict[str, Any]:
        links = self.page.eval_on_selector_all(
            "a[href]",
            """
            (els) => els.map((a) => ({
              text: (a.innerText || a.textContent || '').trim(),
              href: a.href
            }))
            """,
        )

        seen: set[str] = set()
        cleaned: list[dict[str, str]] = []
        for link in links:
            href = (link.get("href") or "").strip()
            text = (link.get("text") or "").strip()
            if not href or href in seen:
                continue
            seen.add(href)
            cleaned.append({"text": text, "url": href})
            if len(cleaned) >= limit:
                break

        return {"url": self.page.url, "links": cleaned}

    def follow_link(self, text: str) -> dict[str, Any]:
        links = self.list_links(limit=200)["links"]
        target = next(
            (
                link
                for link in links
                if text.lower() in (link.get("text") or "").lower()
                or text.lower() in (link.get("url") or "").lower()
            ),
            None,
        )
        if target is None:
            raise ValueError(f"No link found containing text '{text}'.")

        opened = self.open_url(target["url"])
        return {"selected": target, "opened": opened}

    def _extract_search_results(self, top_k: int) -> list[dict[str, str]]:
        selectors = [
            "div.result h2 a",
            "a.result__a",
            "li.search-result a",
            "a[href]",
        ]

        entries: list[dict[str, str]] = []
        seen: set[str] = set()
        for selector in selectors:
            handles = self.page.query_selector_all(selector)
            for handle in handles:
                href = (handle.get_attribute("href") or "").strip()
                title = (handle.inner_text() or "").strip()
                if not href or href.startswith("javascript:") or href in seen:
                    continue
                if not title:
                    title = href
                seen.add(href)
                entries.append({"title": title, "url": href})
                if len(entries) >= top_k:
                    return entries
        return entries


SESSION = BrowserSession()
atexit.register(SESSION.close)
