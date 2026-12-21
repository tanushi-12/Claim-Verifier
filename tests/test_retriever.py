import pytest

import config
from core import retriever


class FakeClient:
    def __init__(self, results=None, fail_times=0):
        self.results, self.fail_times, self.calls = results or [], fail_times, 0

    def search(self, query, **kwargs):
        self.calls += 1
        if self.calls <= self.fail_times:
            raise RuntimeError("429 rate limited")
        return {"results": self.results}


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    monkeypatch.setattr(retriever.time, "sleep", lambda _s: None)


def test_persistent_failure_raises_instead_of_returning_empty(monkeypatch):
    client = FakeClient(fail_times=99)
    monkeypatch.setattr(retriever, "_get_client", lambda: client)
    with pytest.raises(retriever.SearchError):
        retriever.get_evidence("q")
    assert client.calls == config.SEARCH_ATTEMPTS


def test_transient_failure_is_retried(monkeypatch):
    client = FakeClient(results=[{"url": "https://a.example", "content": "c"}] * 3, fail_times=1)
    monkeypatch.setattr(retriever, "_get_client", lambda: client)
    out = retriever.get_evidence("q")
    assert len(out) == 3 and out[0]["url"] == "https://a.example"


def test_falls_back_to_open_web_when_trusted_results_are_thin(monkeypatch):
    calls = []

    class Client:
        def search(self, query, **kwargs):
            calls.append(kwargs.get("include_domains"))
            if kwargs.get("include_domains"):
                return {"results": [{"url": "https://wikipedia.org/x", "content": "c"}]}
            return {"results": [{"url": "https://open.example/1", "content": "c"},
                                {"url": "https://open.example/2", "content": "c"}]}

    monkeypatch.setattr(retriever, "_get_client", lambda: Client())
    monkeypatch.setattr(config, "USE_TRUSTED_DOMAINS", True)
    out = retriever.get_evidence("q")
    assert calls[0] == config.TRUSTED_DOMAINS and calls[1] is None
    assert [r["url"] for r in out] == ["https://open.example/1", "https://open.example/2"]