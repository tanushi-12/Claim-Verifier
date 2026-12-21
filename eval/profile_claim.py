import sys
import time

import config
from core.agents.critic import critique
from core.agents.planner import plan
from core.agents.researcher import research
from core.verifier import verify


def timed(label, fn, *args):
    t = time.time()
    out = fn(*args)
    print(f"{label:<12} {time.time() - t:5.1f}s")
    return out


claim = sys.argv[1] if len(sys.argv) > 1 else "The Pacific Ocean is the largest ocean on Earth."
trace = []
queries = timed("planner", plan, claim)
evidence = timed("researcher", research, claim, queries, trace)
verdict = timed("verifier", verify, claim, evidence)
timed("critic", critique, claim, evidence, verdict)
print("\n".join(trace))