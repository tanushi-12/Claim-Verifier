import time
from concurrent.futures import ThreadPoolExecutor

import config
from core.agents.orchestrator import run_agents
from core.extractor import extract_claims
from core.retriever import get_evidence
from core.verifier import verify
from db import store


def check_claim(claim: str, use_cache: bool = True) -> dict:
    claim = claim.strip()

    if use_cache:
        cached = store.get_cached(claim)
        if cached:
            return {**cached, "cached": True}

    start = time.time()
    trace = []
    second_pass = False

    if config.USE_AGENTS:
        verdict, evidence, trace = run_agents(claim)
    else:
        evidence = get_evidence(claim)
        verdict = verify(claim, evidence)
        if verdict.confidence < config.CONFIDENCE_THRESHOLD:
            second_pass = True
            deeper = get_evidence(claim, k=8, depth="advanced")
            if deeper:
                evidence = deeper
                verdict = verify(claim, evidence)

    result = {
        "claim": claim,
        **verdict.model_dump(),
        "evidence_count": len(evidence),
        "second_pass": second_pass,
        "trace": trace,
        "latency_s": round(time.time() - start, 2),
    }

    if use_cache and evidence:
        store.save_cached(claim, result)

    return {**result, "cached": False}


def check_text(text: str, use_cache: bool = True) -> list[dict]:
    claims = extract_claims(text)
    if not claims:
        return []
    with ThreadPoolExecutor(max_workers=3) as pool:
        return list(pool.map(lambda c: check_claim(c, use_cache), claims))