from core import verifier
from core.schemas import Verdict
from tests.conftest import fake_llm


def test_no_evidence_is_not_enough_info():
    v = verifier.verify("anything", [])
    assert v.label == "not_enough_info"
    assert v.confidence == 0.0
    assert v.sources == []


def test_confidence_is_clamped(monkeypatch, evidence):
    raw = Verdict(label="supported", confidence=1.7, reasoning="r", sources=[evidence[0]["url"]])
    monkeypatch.setattr(verifier, "structured_llm", fake_llm({Verdict: raw}))
    assert verifier.verify("c", evidence).confidence == 1.0


def test_invented_urls_are_dropped(monkeypatch, evidence):
    raw = Verdict(label="supported", confidence=0.9, reasoning="r",
                  sources=[evidence[0]["url"], "https://made-up.example/x"])
    monkeypatch.setattr(verifier, "structured_llm", fake_llm({Verdict: raw}))
    assert verifier.verify("c", evidence).sources == [evidence[0]["url"]]


def test_sources_fall_back_to_evidence_when_model_cites_nothing(monkeypatch, evidence):
    raw = Verdict(label="contradicted", confidence=0.8, reasoning="r", sources=["https://nope.example"])
    monkeypatch.setattr(verifier, "structured_llm", fake_llm({Verdict: raw}))
    assert verifier.verify("c", evidence).sources == [e["url"] for e in evidence]


def test_nei_keeps_empty_sources(monkeypatch, evidence):
    raw = Verdict(label="not_enough_info", confidence=0.3, reasoning="r", sources=[])
    monkeypatch.setattr(verifier, "structured_llm", fake_llm({Verdict: raw}))
    assert verifier.verify("c", evidence).sources == []