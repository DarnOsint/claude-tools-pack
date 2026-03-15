"""Web tools: HTTP fetching and search via DuckDuckGo."""

from __future__ import annotations

import json
import urllib.parse
from typing import Any

import httpx

from ..base import BaseTool


class WebFetch(BaseTool):
    """Fetch content from a URL."""

    name = "web_fetch"
    description = "Fetch the content of a web page or API endpoint and return the response body."

    def execute(
        self,
        url: str,
        method: str = "GET",
        headers: dict[str, str] | None = None,
        body: str = "",
        timeout: int = 30,
    ) -> str:
        """Fetch a URL.

        Args:
            url: The URL to fetch.
            method: HTTP method (GET, POST, PUT, DELETE, etc.).
            headers: Optional HTTP headers as a dict.
            body: Optional request body (for POST/PUT).
            timeout: Request timeout in seconds.
        """
        try:
            with httpx.Client(timeout=timeout, follow_redirects=True) as client:
                response = client.request(
                    method=method.upper(),
                    url=url,
                    headers=headers or {},
                    content=body if body else None,
                )
                content_type = response.headers.get("content-type", "")
                result: dict[str, Any] = {
                    "status_code": response.status_code,
                    "content_type": content_type,
                }

                # Try to return JSON if applicable.
                if "json" in content_type:
                    result["body"] = response.json()
                else:
                    text = response.text
                    # Truncate very large responses.
                    if len(text) > 50_000:
                        text = text[:50_000] + "\n... [truncated]"
                    result["body"] = text

                return json.dumps(result, indent=2, default=str)
        except httpx.HTTPError as exc:
            return f"Error: {exc}"
        except Exception as exc:
            return f"Error: {type(exc).__name__}: {exc}"


class WebSearch(BaseTool):
    """Search the web using DuckDuckGo."""

    name = "web_search"
    description = "Search the web using DuckDuckGo and return a list of results with titles, URLs, and snippets."

    _DDG_URL = "https://html.duckduckgo.com/html/"

    def execute(self, query: str, max_results: int = 5) -> str:
        """Search the web.

        Args:
            query: The search query string.
            max_results: Maximum number of results to return.
        """
        try:
            with httpx.Client(
                timeout=15,
                follow_redirects=True,
                headers={
                    "User-Agent": "Mozilla/5.0 (compatible; ClaudeToolsPack/1.0)"
                },
            ) as client:
                resp = client.post(self._DDG_URL, data={"q": query})
                resp.raise_for_status()

            results = self._parse_results(resp.text, max_results)
            if not results:
                return json.dumps({"query": query, "results": [], "note": "No results found."})
            return json.dumps({"query": query, "results": results}, indent=2)
        except Exception as exc:
            return f"Error performing search: {exc}"

    @staticmethod
    def _parse_results(html: str, max_results: int) -> list[dict[str, str]]:
        """Minimal HTML parser for DuckDuckGo results page."""
        import re

        results: list[dict[str, str]] = []
        # DuckDuckGo wraps each result in <a class="result__a" ...>
        link_pattern = re.compile(
            r'<a[^>]+class="result__a"[^>]+href="([^"]+)"[^>]*>(.*?)</a>',
            re.DOTALL,
        )
        snippet_pattern = re.compile(
            r'<a[^>]+class="result__snippet"[^>]*>(.*?)</a>',
            re.DOTALL,
        )

        links = link_pattern.findall(html)
        snippets = snippet_pattern.findall(html)

        for i, (raw_url, title) in enumerate(links[:max_results]):
            # DuckDuckGo proxies URLs through a redirect.
            url = raw_url
            if "uddg=" in url:
                try:
                    url = urllib.parse.unquote(
                        urllib.parse.parse_qs(urllib.parse.urlparse(url).query)["uddg"][0]
                    )
                except (KeyError, IndexError):
                    pass

            # Strip HTML tags from title and snippet.
            clean_title = re.sub(r"<[^>]+>", "", title).strip()
            snippet = re.sub(r"<[^>]+>", "", snippets[i]).strip() if i < len(snippets) else ""

            results.append({"title": clean_title, "url": url, "snippet": snippet})

        return results
