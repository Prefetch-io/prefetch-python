"""Synchronous client for the Prefetch API."""

import json
import os
from typing import Any
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener


class PrefetchError(Exception):
    def __init__(self, status: int, body: dict[str, Any]):
        self.status = status
        self.body = body
        super().__init__(body.get("error") or f"Unexpected Prefetch response (HTTP {status})")


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def _segment(value: str) -> str:
    if not value or value in {".", ".."} or "/" in value or "\\" in value:
        raise ValueError("Invalid path segment")
    return quote(value, safe="")


class Prefetch:
    def __init__(
        self, api_key: str | None = None, *,
        base_url: str = "https://api.prefetch.io", timeout: float = 120,
    ):
        self._key = (api_key if api_key is not None else os.getenv("PREFETCH_API_KEY", "")).strip()
        if not self._key:
            raise ValueError("Missing PREFETCH_API_KEY")
        self._base = base_url.rstrip("/")
        self._timeout = timeout
        self._http = build_opener(_NoRedirect)

    def _request(
        self, method: str, path: str, params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        url = self._base + path
        headers = {"X-API-Key": self._key}
        data = None
        if method == "GET":
            if params:
                query = {
                    k: str(v).lower() if isinstance(v, bool) else v
                    for k, v in params.items() if v is not None
                }
                url += "?" + urlencode(query)
        elif params is not None:
            data = json.dumps(params).encode()
            headers["Content-Type"] = "application/json"

        request = Request(url, data=data, headers=headers, method=method)
        try:
            response = self._http.open(request, timeout=self._timeout)
        except HTTPError as exc:
            response = exc
        with response:
            try:
                result = json.load(response)
            except (ValueError, UnicodeError) as exc:
                raise PrefetchError(response.status, {}) from exc
            if not isinstance(result, dict):
                raise PrefetchError(response.status, {})
            if not 200 <= response.status < 300 or result.get("success") is False:
                raise PrefetchError(response.status, result)
            return result

    def open_browser(self, **params: Any) -> dict[str, Any]:
        return self._request("POST", "/browser", params)

    def list_browsers(self) -> dict[str, Any]:
        return self._request("GET", "/browser")

    def get_browser(self, id: str) -> dict[str, Any]:
        return self._request("GET", f"/browser/{_segment(id)}")

    def close_browser(self, id: str) -> dict[str, Any]:
        return self._request("DELETE", f"/browser/{_segment(id)}")

    def browser_actions(self, id: str, **params: Any) -> dict[str, Any]:
        return self._request("POST", f"/browser/{_segment(id)}/actions", params)

    def brand(self, **params: Any) -> dict[str, Any]:
        return self._request("GET", "/brand", params)

    def enrich(self, **params: Any) -> dict[str, Any]:
        return self._request("GET", "/enrich", params)

    def classify(self, **params: Any) -> dict[str, Any]:
        return self._request("GET", "/classify", params)

    def company(self, **params: Any) -> dict[str, Any]:
        return self._request("GET", "/company", params)

    def screenshot(self, **params: Any) -> dict[str, Any]:
        return self._request("GET", "/screenshot", params)

    def styleguide(self, **params: Any) -> dict[str, Any]:
        return self._request("GET", "/styleguide", params)

    def resolve(self, **params: Any) -> dict[str, Any]:
        return self._request("GET", "/resolve", params)

    def transaction(self, **params: Any) -> dict[str, Any]:
        return self._request("POST", "/transaction", params)

    def scrape(self, **params: Any) -> dict[str, Any]:
        return self._request("POST", "/scrape", params)

    def google_search(self, **params: Any) -> dict[str, Any]:
        return self._request("POST", "/scrape/google/search", params)

    def amazon_search(self, **params: Any) -> dict[str, Any]:
        return self._request("POST", "/scrape/amazon/search", params)

    def amazon_product(self, **params: Any) -> dict[str, Any]:
        return self._request("POST", "/scrape/amazon/product", params)

    def map(self, **params: Any) -> dict[str, Any]:
        return self._request("GET", "/map", params)

    def search(self, **params: Any) -> dict[str, Any]:
        return self._request("POST", "/search", params)

    def answers(self, **params: Any) -> dict[str, Any]:
        return self._request("POST", "/answers", params)

    def crawl(self, **params: Any) -> dict[str, Any]:
        return self._request("POST", "/crawl", params)

    def crawl_status(self, id: str, **params: Any) -> dict[str, Any]:
        return self._request("GET", f"/crawl/{_segment(id)}", params)

    def cancel_crawl(self, id: str) -> dict[str, Any]:
        return self._request("DELETE", f"/crawl/{_segment(id)}")

    def crawl_errors(self, id: str, **params: Any) -> dict[str, Any]:
        return self._request("GET", f"/crawl/{_segment(id)}/errors", params)

    def batch(self, endpoint: str, **params: Any) -> dict[str, Any]:
        return self._request("POST", f"/batch/{_segment(endpoint)}", params)

    def batch_status(self, endpoint: str, id: str, **params: Any) -> dict[str, Any]:
        return self._request("GET", f"/batch/{_segment(endpoint)}/{_segment(id)}", params)

    def cancel_batch(self, endpoint: str, id: str) -> dict[str, Any]:
        return self._request("DELETE", f"/batch/{_segment(endpoint)}/{_segment(id)}")

    def batch_errors(self, endpoint: str, id: str, **params: Any) -> dict[str, Any]:
        return self._request("GET", f"/batch/{_segment(endpoint)}/{_segment(id)}/errors", params)

    def create_monitor(self, **params: Any) -> dict[str, Any]:
        return self._request("POST", "/monitor", params)

    def list_monitors(self, **params: Any) -> dict[str, Any]:
        return self._request("GET", "/monitor", params)

    def preview_monitor(self, **params: Any) -> dict[str, Any]:
        return self._request("POST", "/monitor/preview", params)

    def get_monitor(self, id: str) -> dict[str, Any]:
        return self._request("GET", f"/monitor/{_segment(id)}")

    def update_monitor(self, id: str, **params: Any) -> dict[str, Any]:
        return self._request("PATCH", f"/monitor/{_segment(id)}", params)

    def delete_monitor(self, id: str) -> dict[str, Any]:
        return self._request("DELETE", f"/monitor/{_segment(id)}")

    def run_monitor(self, id: str) -> dict[str, Any]:
        return self._request("POST", f"/monitor/{_segment(id)}/run")

    def monitor_checks(self, id: str, **params: Any) -> dict[str, Any]:
        return self._request("GET", f"/monitor/{_segment(id)}/checks", params)

    def monitor_check(self, id: str, check_id: str, **params: Any) -> dict[str, Any]:
        return self._request("GET", f"/monitor/{_segment(id)}/checks/{_segment(check_id)}", params)

    def logo_token(self) -> dict[str, Any]:
        return self._request("GET", "/logo/token")

    def rotate_logo_token(self) -> dict[str, Any]:
        return self._request("POST", "/logo/token/rotate")
