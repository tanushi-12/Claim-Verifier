from types import SimpleNamespace

import pytest

import config


@pytest.fixture(autouse=True)
def isolated_db(tmp_path, monkeypatch):
   
    monkeypatch.setattr(config, "DB_PATH", str(tmp_path / "test_cache.db"))


def fake_llm(responses):
   
    def factory(schema, cheap=False):
        def invoke(_prompt):
            out = responses[schema]
            if isinstance(out, Exception):
                raise out
            return out
        return SimpleNamespace(invoke=invoke)
    return factory


@pytest.fixture
def evidence():
    return [
        {"title": "A", "url": "https://a.example/1", "content": "Canberra is the capital of Australia."},
        {"title": "B", "url": "https://b.example/2", "content": "Sydney is the largest city."},
    ]
