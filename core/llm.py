from functools import lru_cache

from langchain_groq import ChatGroq

import config


@lru_cache(maxsize=None)
def structured_llm(schema, cheap: bool = False):
    """Structured-output model with automatic fallback if it errors or is rate limited."""
    main = config.CHEAP_MODEL if (cheap and config.USE_CHEAP_FOR_AUX) else config.MODEL
    backup = config.FALLBACK_MODEL if main == config.MODEL else config.MODEL
    primary = ChatGroq(model=main, temperature=0).with_structured_output(schema)
    fallback = ChatGroq(model=backup, temperature=0).with_structured_output(schema)
    return primary.with_fallbacks([fallback])