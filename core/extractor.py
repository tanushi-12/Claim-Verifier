import config
from core.llm import structured_llm
from core.schemas import Claims


def extract_claims(text: str) -> list[str]:
    prompt = (
        "Extract the distinct, checkable factual claims from the text below. "
        "Each claim must be a single self-contained sentence. "
        "Skip opinions, questions and vague statements.\n\n"
        f"TEXT:\n{text}"
    )
    claims = structured_llm(Claims).invoke(prompt).claims

    seen, unique = set(), []
    for c in claims:
        key = c.strip().lower()
        if key and key not in seen:
            seen.add(key)
            unique.append(c.strip())
    return unique[: config.MAX_CLAIMS]