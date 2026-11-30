import config
from core.llm import structured_llm
from core.retriever import get_evidence
from core.schemas import Sufficiency


def _collect(queries, seen, evidence, k=4):
    for q in queries:
        for e in get_evidence(q, k=k):
            if e["url"] not in seen:
                seen.add(e["url"])
                evidence.append(e)


def research(claim: str, queries: list[str], trace: list) -> list[dict]:
    seen, evidence = set(), []
    rounds = config.MAX_RESEARCH_ROUNDS if config.USE_RESEARCHER_LOOP else 1

    for r in range(rounds):
        _collect(queries, seen, evidence)
        trace.append(f"Researcher round {r + 1}: queries={queries}, evidence={len(evidence)}")
        if r == rounds - 1 or not evidence:
            break

        ctx = "\n\n".join(f"[{e['url']}]\n{e['content'][:600]}" for e in evidence)
        prompt = (
            f"Claim: {claim}\n\nEvidence so far:\n{ctx}\n\n"
            "Does the evidence EXPLICITLY state the claim's key detail (name, date, "
            "number, organization)? If not, say what is missing and give ONE new "
            "search query that would find it."
        )
        try:
            s = structured_llm(Sufficiency, cheap=True).invoke(prompt)
        except Exception:
            break
        if s.enough or not s.next_query.strip():
            trace.append("Researcher: evidence sufficient")
            break
        trace.append(f"Researcher: missing '{s.missing}', searching again")
        queries = [s.next_query.strip()]

    return evidence[: config.MAX_EVIDENCE * 2]