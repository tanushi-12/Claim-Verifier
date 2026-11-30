import config
from tavily import TavilyClient

_client = None


def _get_client() -> TavilyClient:
    global _client
    if _client is None:
        _client = TavilyClient(api_key=config.TAVILY_API_KEY)
    return _client


def _search(query: str, k: int, depth: str, domains) -> list[dict]:
    kwargs = {"max_results": k, "search_depth": depth}
    if domains:
        kwargs["include_domains"] = domains
    try:
        res = _get_client().search(query, **kwargs)
    except Exception:
        return []
    return [
        {"title": r.get("title", ""), "url": r["url"], "content": r.get("content", "")}
        for r in res.get("results", [])
    ]


def get_evidence(query: str, k: int = None, depth: str = "basic") -> list[dict]:
    """Trusted domains first; fall back to the open web if too few results."""
    k = k or config.MAX_EVIDENCE
    if config.USE_TRUSTED_DOMAINS:
        results = _search(query, k, depth, config.TRUSTED_DOMAINS)
        if len(results) >= config.MIN_TRUSTED_RESULTS:
            return results
    return _search(query, k, depth, None)