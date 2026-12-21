import logging
import time
from concurrent.futures import ThreadPoolExecutor

import config
from core.agents.orchestrator import run_agents
from core.extractor import extract_claims
from core.retriever import get_evidence
from core.verifier import verify
from db import store

log = logging.getLogger(__name__)


def cache_key(claim: str) -> str:
    """Claim text plus every setting that can change the verdict."""
    return "|".join(map(str, [
        claim.strip().lower(), config.MODEL, config.USE_AGENTS, config.USE_PLANNER,
        config.USE_RESEARCHER_LOOP, config.USE_CRITIC, config.CRITIC_REVIEW_ALL,
        config.USE_TRUSTED_DOMAINS, config.CONFIDENCE_THRESHOLD,
    ]))


def check_claim(claim: str, use_cache: bool = True) -> dict:
    """Verify one claim. Raises if search or the LLM fails; check_text handles that per claim."""
    claim = claim.strip()
    key = cache_key(claim)

    if use_cache:
        cached = store.get_cached(key)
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
        store.save_cached(claim, key, result)

    return {**result, "cached": False}


def _safe_check(claim: str, use_cache: bool) -> dict:
    """One failing claim must not discard the rest of the batch."""
    try:
        return check_claim(claim, use_cache)
    except Exception as e:  # noqa: BLE001 - reported to the user as an error card
        log.exception("check failed for claim: %s", claim[:80])
        return {
            "claim": claim.strip(),
            "label": "not_enough_info",
            "confidence": 0.0,
            "reasoning": f"This check could not be completed: {str(e)[:200]}",
            "sources": [],
            "evidence_count": 0,
            "second_pass": False,
            "trace": [],
            "latency_s": 0,
            "cached": False,
            "error": True,
        }


def check_text(text: str, use_cache: bool = True) -> tuple[list[dict], int]:
    """Return (results, total_claims_found). Only the first MAX_CLAIMS are checked."""
    claims = extract_claims(text)
    total = len(claims)
    if not claims:
        return [], 0
    claims = claims[: config.MAX_CLAIMS]
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(lambda c: _safe_check(c, use_cache), claims))
    return results, total