import logging
import time

from tavily import TavilyClient

import config

log = logging.getLogger(__name__)

_client = None


class SearchError(RuntimeError):
    


def _get_client() -> TavilyClient:
    global _client
    if _client is None:
        _client = TavilyClient(api_key=config.TAVILY_API_KEY)
    return _client


def _search(query: str, k: int, depth: str, domains) -> list[dict]:
    kwargs = {"max_results": k, "search_depth": depth, "timeout": config.SEARCH_TIMEOUT_S}
    if domains:
        kwargs["include_domains"] = domains

    last = None
    for attempt in range(config.SEARCH_ATTEMPTS):
        try:
            res = _get_client().search(query, **kwargs)
            return [
                {"title": r.get("title", ""), "url": r["url"], "content": r.get("content", "")}
                for r in res.get("results", [])
            ]
        except Exception as e:  # noqa: BLE001 - re-raised as SearchError below
            last = e
            log.warning("search attempt %d/%d failed: %s", attempt + 1,
                        config.SEARCH_ATTEMPTS, str(e)[:200])
            time.sleep(1.5 * (attempt + 1))
    raise SearchError(f"Web search failed after {config.SEARCH_ATTEMPTS} attempts: {str(last)[:200]}")


def get_evidence(query: str, k: int = None, depth: str = "basic") -> list[dict]:
    
    k = k or config.MAX_EVIDENCE
    if config.USE_TRUSTED_DOMAINS:
        results = _search(query, k, depth, config.TRUSTED_DOMAINS)
        if len(results) >= config.MIN_TRUSTED_RESULTS:
            return results
    return _search(query, k, depth, None)
        results = _search(query, k, depth, config.TRUSTED_DOMAINS)
        if len(results) >= config.MIN_TRUSTED_RESULTS:
            return results
    return _search(query, k, depth, None)
