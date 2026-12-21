import logging

from core.agents.critic import critique, should_review
from core.agents.planner import plan
from core.agents.researcher import research
from core.verifier import verify

log = logging.getLogger(__name__)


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
        except Exception as e:  # noqa: BLE001 - the critic is optional, never block a verdict
            log.warning("critic failed: %s", str(e)[:200])
            trace.append("Critic: unavailable")
            c = None
        if c is not None:
            if not c.agrees and c.suggested_label != verdict.label:
                trace.append(f"Critic overruled: {verdict.label} -> {c.suggested_label} ({c.issue})")
                verdict.label = c.suggested_label
                verdict.confidence = min(verdict.confidence, 0.6)
                verdict.reasoning += f" [Critic: {c.issue}]"
            else:
                trace.append("Critic: agrees")

    return verdict, evidence, trace