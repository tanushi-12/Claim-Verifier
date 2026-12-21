import config
from core.agents import critic, orchestrator, researcher
from core.retriever import SearchError
from core.schemas import Critique, Sufficiency, Verdict
from tests.conftest import fake_llm


def _verdict(label="supported", conf=0.9):
    return Verdict(label=label, confidence=conf, reasoning="because", sources=[])


def test_should_review_respects_flags(monkeypatch):
    monkeypatch.setattr(config, "USE_CRITIC", False)
    assert critic.should_review(_verdict()) is False

    monkeypatch.setattr(config, "USE_CRITIC", True)
    monkeypatch.setattr(config, "CRITIC_REVIEW_ALL", True)
    assert critic.should_review(_verdict("contradicted", 0.99)) is True

    monkeypatch.setattr(config, "CRITIC_REVIEW_ALL", False)
    assert critic.should_review(_verdict("contradicted", 0.99)) is False
    assert critic.should_review(_verdict("supported", 0.99)) is True
    assert critic.should_review(_verdict("contradicted", 0.5)) is True


def _wire(monkeypatch, evidence, verdict, crit):
    monkeypatch.setattr(orchestrator, "plan", lambda claim: ["q1"])
    monkeypatch.setattr(orchestrator, "research", lambda claim, qs, trace: evidence)
    monkeypatch.setattr(orchestrator, "verify", lambda claim, ev: verdict)
    monkeypatch.setattr(orchestrator, "should_review", lambda v: True)
    if isinstance(crit, Exception):
        def boom(*a, **k):
            raise crit
        monkeypatch.setattr(orchestrator, "critique", boom)
    else:
        monkeypatch.setattr(orchestrator, "critique", lambda *a, **k: crit)


def test_critic_overrules_and_caps_confidence(monkeypatch, evidence):
    v = _verdict("supported", 0.95)
    _wire(monkeypatch, evidence, v,
          Critique(agrees=False, issue="date missing", suggested_label="not_enough_info"))
    out, _, trace = orchestrator.run_agents("claim")
    assert out.label == "not_enough_info"
    assert out.confidence == 0.6
    assert "[Critic: date missing]" in out.reasoning
    assert any("Critic overruled" in t for t in trace)


def test_critic_agreement_leaves_verdict_alone(monkeypatch, evidence):
    v = _verdict("supported", 0.9)
    _wire(monkeypatch, evidence, v,
          Critique(agrees=True, issue="", suggested_label="supported"))
    out, _, trace = orchestrator.run_agents("claim")
    assert out.label == "supported" and out.confidence == 0.9
    assert "Critic: agrees" in trace


def test_critic_failure_never_blocks_a_verdict(monkeypatch, evidence):
    v = _verdict("supported", 0.9)
    _wire(monkeypatch, evidence, v, RuntimeError("groq down"))
    out, _, trace = orchestrator.run_agents("claim")
    assert out.label == "supported"
    assert "Critic: unavailable" in trace


def test_researcher_keeps_first_round_evidence_if_followup_search_fails(monkeypatch, evidence):
    calls = {"n": 0}

    def fake_get(query, k=4, depth="basic"):
        calls["n"] += 1
        if calls["n"] == 1:
            return evidence
        raise SearchError("down")

    monkeypatch.setattr(researcher, "get_evidence", fake_get)
    monkeypatch.setattr(researcher, "structured_llm", fake_llm(
        {Sufficiency: Sufficiency(enough=False, missing="date", next_query="more")}))
    monkeypatch.setattr(config, "USE_RESEARCHER_LOOP", True)
    monkeypatch.setattr(config, "MAX_RESEARCH_ROUNDS", 2)
    trace = []
    out = researcher.research("claim", ["q"], trace)
    assert [e["url"] for e in out] == [e["url"] for e in evidence]
    assert any("search failed" in t for t in trace)


def test_researcher_raises_if_first_round_fails(monkeypatch):
    def always_fail(query, k=4, depth="basic"):
        raise SearchError("down")

    monkeypatch.setattr(researcher, "get_evidence", always_fail)
    try:
        researcher.research("claim", ["q"], [])
    except SearchError:
        return
    raise AssertionError("expected SearchError")