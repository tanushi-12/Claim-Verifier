from core.agents.critic import critique, should_review
from core.agents.planner import plan
from core.agents.researcher import research
from core.verifier import verify


def run_agents(claim: str):
    trace = []

    queries = plan(claim)
    trace.append(f"Planner: {queries}")

    evidence = research(claim, queries, trace)
    verdict = verify(claim, evidence)
    trace.append(f"Verifier: {verdict.label} ({verdict.confidence:.2f})")

    if evidence and should_review(verdict):
        try:
            c = critique(claim, evidence, verdict)
        except Exception:
            c = None
        if c and not c.agrees and c.suggested_label != verdict.label:
            trace.append(f"Critic overruled: {verdict.label} -> {c.suggested_label} ({c.issue})")
            verdict.label = c.suggested_label
            verdict.confidence = min(verdict.confidence, 0.6)
            verdict.reasoning += f" [Critic: {c.issue}]"
        else:
            trace.append("Critic: agrees")

    return verdict, evidence, trace