import json
import logging
import re
from functools import lru_cache

from langchain_core.runnables import RunnableLambda
from langchain_groq import ChatGroq

import config

log = logging.getLogger(__name__)


def _chat(name: str, effort):
    kwargs = {}
    if effort:
        kwargs["reasoning_effort"] = effort
    return ChatGroq(
        model=name,
        temperature=0,
        timeout=config.LLM_TIMEOUT_S,
        max_retries=config.LLM_MAX_RETRIES,
        **kwargs,
    )


def extract_json(text: str) -> str:
    
    text = re.sub(r"```(?:json)?", "", text or "").strip()
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end <= start:
        raise ValueError("no JSON object found in model reply")
    return text[start : end + 1]


def _native(name: str, schema, effort):
    
    return _chat(name, effort).with_structured_output(schema, method="json_schema")


def _plain(name: str, schema, effort):
    
    llm = _chat(name, effort)
    spec = json.dumps(schema.model_json_schema())

    def run(prompt):
        reply = llm.invoke(
            f"{prompt}\n\nRespond with ONLY a JSON object (no markdown, no commentary) "
            f"that matches this JSON schema:\n{spec}"
        )
        return schema.model_validate_json(extract_json(getattr(reply, "content", str(reply))))

    return RunnableLambda(run)


@lru_cache(maxsize=None)
def structured_llm(schema, cheap: bool = False):
    
    use_cheap = cheap and config.USE_CHEAP_FOR_AUX
    main = config.CHEAP_MODEL if use_cheap else config.MODEL
    backup = config.FALLBACK_MODEL if main == config.MODEL else config.MODEL
    effort = config.REASONING_EFFORT_AUX if use_cheap else config.REASONING_EFFORT_MAIN

    chain = [_plain(main, schema, effort), _native(backup, schema, effort), _plain(backup, schema, effort)]
    return _native(main, schema, effort).with_fallbacks(chain)
