import config
from core import pipeline
from core.schemas import Verdict


def _verdict():
    return Verdict(label="supported", confidence=0.9, reasoning="r", sources=["https://a.example/1"])


def test_cache_key_changes_with_settings(monkeypatch):
    base = pipeline.cache_key("Paris is in France.")
    assert base == pipeline.cache_key("  paris is in FRANCE.  ")
    monkeypatch.setattr(config, "USE_AGENTS", not config.USE_AGENTS)
    assert pipeline.cache_key("Paris is in France.") != base


def test_second_call_is_served_from_cache(monkeypatch, evidence):
    calls = {"n": 0}

    def fake_agents(claim):
        calls["n"] += 1
        return _verdict(), evidence, ["Planner: ['q']"]

    monkeypatch.setattr(config, "USE_AGENTS", True)
    monkeypatch.setattr(pipeline, "run_agents", fake_agents)
    first = pipeline.check_claim("Paris is in France.")
    second = pipeline.check_claim("Paris is in France.")
    assert first["cached"] is False and second["cached"] is True
    assert calls["n"] == 1
    assert second["trace"] == ["Planner: ['q']"]


def test_changing_settings_does_not_reuse_cache(monkeypatch, evidence):
    monkeypatch.setattr(pipeline, "run_agents", lambda c: (_verdict(), evidence, []))
    monkeypatch.setattr(pipeline, "get_evidence", lambda *a, **k: evidence)
    monkeypatch.setattr(pipeline, "verify", lambda c, e: _verdict())

    monkeypatch.setattr(config, "USE_AGENTS", True)
    pipeline.check_claim("same claim")
    monkeypatch.setattr(config, "USE_AGENTS", False)
    assert pipeline.check_claim("same claim")["cached"] is False


def test_failed_claim_does_not_sink_the_batch(monkeypatch, evidence):
    monkeypatch.setattr(config, "MAX_CLAIMS", 8)
    monkeypatch.setattr(pipeline, "extract_claims", lambda t: ["good claim", "bad claim"])

    def fake_check(claim, use_cache=True):
        if claim == "bad claim":
            raise RuntimeError("search exploded")
        return {"claim": claim, "label": "supported", "confidence": 0.9, "reasoning": "r",
                "sources": [], "trace": [], "cached": False}

    monkeypatch.setattr(pipeline, "check_claim", fake_check)
    results, total = pipeline.check_text("text")
    assert total == 2 and len(results) == 2
    bad = next(r for r in results if r["claim"] == "bad claim")
    assert bad["error"] is True and bad["confidence"] == 0.0
    assert next(r for r in results if r["claim"] == "good claim")["label"] == "supported"


def test_total_reports_claims_beyond_the_cap(monkeypatch):
    monkeypatch.setattr(config, "MAX_CLAIMS", 2)
    monkeypatch.setattr(pipeline, "extract_claims", lambda t: ["a", "b", "c", "d"])
    monkeypatch.setattr(pipeline, "_safe_check", lambda c, u: {"claim": c})
    results, total = pipeline.check_text("text")
    assert len(results) == 2 and total == 4


def test_no_claims_returns_empty(monkeypatch):
    monkeypatch.setattr(pipeline, "extract_claims", lambda t: [])
    assert pipeline.check_text("opinions only") == ([], 0)