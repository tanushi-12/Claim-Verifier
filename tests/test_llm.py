import pytest
from langchain_core.runnables import RunnableLambda

from core import llm
from core.schemas import Claims, Plan


@pytest.mark.parametrize("raw", [
    '{"queries": ["a", "b"]}',
    '```json\n{"queries": ["a", "b"]}\n```',
    'Sure! Here you go:\n{"queries": ["a", "b"]}\nHope that helps.',
])
def test_extract_json_handles_fences_and_chatter(raw):
    assert Plan.model_validate_json(llm.extract_json(raw)).queries == ["a", "b"]


def test_extract_json_rejects_text_without_json():
    with pytest.raises(ValueError):
        llm.extract_json("1. first query\n2. second query")


def _broken(_prompt):
    raise RuntimeError("Tool choice is required, but model did not call a tool")


def test_falls_through_native_failure_to_plain_json(monkeypatch):
    monkeypatch.setattr(llm, "_native", lambda n, s, e: RunnableLambda(_broken))
    monkeypatch.setattr(llm, "_plain", lambda n, s, e: RunnableLambda(lambda p: Claims(claims=["ok."])))
    llm.structured_llm.cache_clear()
    assert llm.structured_llm(Claims).invoke("x").claims == ["ok."]


def test_plain_json_failure_moves_on_to_the_next_strategy(monkeypatch):
    order = []

    def native(name, schema, effort):
        order.append(("native", name))
        return RunnableLambda(_broken)

    def plain(name, schema, effort):
        order.append(("plain", name))
        return RunnableLambda(lambda p: Plan(queries=["q"]))

    monkeypatch.setattr(llm, "_native", native)
    monkeypatch.setattr(llm, "_plain", plain)
    llm.structured_llm.cache_clear()
    assert llm.structured_llm(Plan, cheap=True).invoke("x").queries == ["q"]
    # both the cheap model and the backup model are wired into the chain
    assert {name for _, name in order} == {"openai/gpt-oss-20b", "openai/gpt-oss-120b"}
    assert {kind for kind, _ in order} == {"native", "plain"}


def test_cheap_calls_use_low_reasoning_effort(monkeypatch):
    seen = []
    monkeypatch.setattr(llm, "_native", lambda n, s, e: seen.append(e) or RunnableLambda(_broken))
    monkeypatch.setattr(llm, "_plain", lambda n, s, e: RunnableLambda(_broken))
    llm.structured_llm.cache_clear()
    llm.structured_llm(Plan, cheap=True)
    assert seen[0] == "low"