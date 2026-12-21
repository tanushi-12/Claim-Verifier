import config
from core import extractor
from core.schemas import Claims
from tests.conftest import fake_llm


def test_dedups_case_insensitively_and_strips(monkeypatch):
    claims = Claims(claims=["Paris is in France.", "  paris is in france. ", "Water is wet.", ""])
    monkeypatch.setattr(extractor, "structured_llm", fake_llm({Claims: claims}))
    assert extractor.extract_claims("whatever") == ["Paris is in France.", "Water is wet."]


def test_returns_all_claims_without_capping(monkeypatch):
    many = Claims(claims=[f"Claim number {i}." for i in range(config.MAX_CLAIMS + 5)])
    monkeypatch.setattr(extractor, "structured_llm", fake_llm({Claims: many}))
    assert len(extractor.extract_claims("x")) == config.MAX_CLAIMS + 5


def test_input_is_truncated(monkeypatch):
    seen = {}

    def factory(schema, cheap=False):
        def invoke(prompt):
            seen["prompt"] = prompt
            return Claims(claims=[])
        return type("S", (), {"invoke": staticmethod(invoke)})()

    monkeypatch.setattr(extractor, "structured_llm", factory)
    extractor.extract_claims("z" * (config.MAX_INPUT_CHARS + 500))
    assert seen["prompt"].count("z") == config.MAX_INPUT_CHARS