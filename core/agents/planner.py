import config
from core.llm import structured_llm
from core.schemas import Plan


def plan(claim: str) -> list[str]:
    if not config.USE_PLANNER:
        return [claim]
    prompt = (
        "Write 2 short web search queries that would find evidence to verify the "
        "claim below. Target the key entity and detail (name, date, number, "
        "organization). Do not just repeat the claim.\n\nCLAIM: " + claim
    )
    try:
        queries = structured_llm(Plan, cheap=True).invoke(prompt).queries
    except Exception:
        return [claim]
    queries = [q.strip() for q in queries if q.strip()][:2]
    return queries or [claim]