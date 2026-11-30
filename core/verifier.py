from core.llm import structured_llm
from core.schemas import Verdict


def verify(claim: str, evidence: list[dict]) -> Verdict:
    if not evidence:
        return Verdict(
            label="not_enough_info",
            confidence=0.0,
            reasoning="No evidence could be retrieved for this claim.",
            sources=[],
        )

    context = "\n\n".join(f"[{e['url']}]\n{e['content']}" for e in evidence)
    prompt = (
        f"Claim: {claim}\n\nEvidence:\n{context}\n\n"
        "Decide using ONLY the evidence above.\n"
        "- supported: the evidence clearly confirms the claim\n"
        "- contradicted: the evidence clearly disproves the claim\n"
        "- not_enough_info: the evidence does not settle it\n"
        "Give confidence from 0 to 1, a short reasoning, and the URLs you relied on."
    )
    verdict = structured_llm(Verdict).invoke(prompt)

    verdict.confidence = max(0.0, min(1.0, float(verdict.confidence)))
    valid_urls = {e["url"] for e in evidence}
    verdict.sources = [u for u in verdict.sources if u in valid_urls]
    return verdict