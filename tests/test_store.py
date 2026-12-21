from db import store


def _result(claim, label="supported"):
    return {"claim": claim, "label": label, "confidence": 0.9, "reasoning": "r", "sources": []}


def test_cache_miss_then_hit():
    assert store.get_cached("k1") is None
    store.save_cached("Paris is in France.", "k1", _result("Paris is in France."))
    assert store.get_cached("k1")["label"] == "supported"


def test_different_keys_do_not_collide():
    store.save_cached("same claim", "claim|agents=True", _result("same claim", "supported"))
    store.save_cached("same claim", "claim|agents=False", _result("same claim", "contradicted"))
    assert store.get_cached("claim|agents=True")["label"] == "supported"
    assert store.get_cached("claim|agents=False")["label"] == "contradicted"


def test_history_has_one_row_per_claim():
    store.save_cached("same claim", "a", _result("same claim"))
    store.save_cached("same claim", "b", _result("same claim"))
    store.save_cached("other claim", "c", _result("other claim"))
    claims = [h["claim"] for h in store.get_history(10)]
    assert sorted(claims) == ["other claim", "same claim"]


def test_clear_cache():
    store.save_cached("x", "k", _result("x"))
    store.clear_cache()
    assert store.get_cached("k") is None
    assert store.get_history() == []