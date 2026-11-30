import config
from core.llm import structured_llm
from core.schemas import Critique


def should_review(verdict) -> bool:
    return config.USE_CRITIC and (
        verdict.label == "supported" or verdict.confidence < config.CRITIC_MAX_CONFIDENCE
    )


def critique(claim: str, evidence: list[dict], verdict) -> Critique:
    ctx = "\n\n".join(f"[{e['url']}]\n{e['content']}" for e in evidence)
    prompt = (
        f"Claim: {claim}\nProposed verdict: {verdict.label}\n"
        f"Reasoning: {verdict.reasoning}\n\nEvidence:\n{ctx}\n\n"
        "You are a strict reviewer. Check whether a source EXPLICITLY states the "
        "claim's key detail (name, date, number, organization). Related or "
        "same-topic text is not enough for 'supported'. If the verdict is not fully "
        "justified, set agrees=false, explain the issue, and give the correct label."
    )
    return structured_llm(Critique).invoke(prompt)