import argparse
import os
import time
from datetime import datetime

import pandas as pd

import config
from core.pipeline import check_claim

LABELS = ["supported", "contradicted", "not_enough_info"]


def run_one(claim: str, retries: int = 3):
    for attempt in range(retries):
        try:
            return check_claim(claim, use_cache=False)
        except Exception as e:
            wait = 5 * (attempt + 1)
            print(f"   error ({str(e)[:300]}), retrying in {wait}s")
            time.sleep(wait)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--path", default="eval/sample_claims.csv")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--pause", type=float, default=1.5)
    ap.add_argument("--trusted", choices=["on", "off"], default=None)
    ap.add_argument("--threshold", type=float, default=None)
    ap.add_argument("--agents", choices=["on", "off"], default=None)
    ap.add_argument("--critic", choices=["on", "off"], default=None)
    ap.add_argument("--planner", choices=["on", "off"], default=None)
    ap.add_argument("--loop", choices=["on", "off"], default=None)
    ap.add_argument("--tag", default="run")
    args = ap.parse_args()

    if args.trusted:
        config.USE_TRUSTED_DOMAINS = args.trusted == "on"
    if args.threshold is not None:
        config.CONFIDENCE_THRESHOLD = args.threshold
    for flag, name in [(args.agents, "USE_AGENTS"), (args.critic, "USE_CRITIC"),
                       (args.planner, "USE_PLANNER"), (args.loop, "USE_RESEARCHER_LOOP")]:
        if flag:
            setattr(config, name, flag == "on")

    df = pd.read_csv(args.path)
    if args.limit:
        df = df.head(args.limit)

    preds, latencies, reasons, sources = [], [], [], []
    for i, row in df.iterrows():
        res = run_one(row["claim"])
        if res is None:
            preds.append("error")
            latencies.append(None)
            reasons.append("")
            sources.append("")
        else:
            preds.append(res["label"])
            latencies.append(res["latency_s"])
            reasons.append(res["reasoning"])
            sources.append(" | ".join(res["sources"]))
        print(f"[{i + 1}/{len(df)}] true={row['label']:<16} pred={preds[-1]}")
        time.sleep(args.pause)

    df["pred"] = preds
    df["latency_s"] = latencies
    df["reasoning"] = reasons
    df["sources"] = sources
    valid = df[df["pred"] != "error"]

    accuracy = (valid["label"] == valid["pred"]).mean()
    avg_latency = valid["latency_s"].astype(float).mean()
    print(f"\nTrusted domains: {config.USE_TRUSTED_DOMAINS} | "
          f"Threshold: {config.CONFIDENCE_THRESHOLD} | Agents: {config.USE_AGENTS} | "
          f"Planner: {config.USE_PLANNER} | Loop: {config.USE_RESEARCHER_LOOP} | "
          f"Critic: {config.USE_CRITIC}")
    print(f"Accuracy: {accuracy:.1%} on {len(valid)} claims "
          f"({len(df) - len(valid)} errors skipped)")
    print(f"Average latency: {avg_latency:.1f}s")

    print("\nPer-class recall:")
    for label in LABELS:
        subset = valid[valid["label"] == label]
        if len(subset):
            print(f"  {label:<16} {(subset['pred'] == label).mean():.1%}  (n={len(subset)})")

    print("\nConfusion matrix (rows = true, columns = predicted):")
    print(pd.crosstab(valid["label"], valid["pred"]).reindex(
        index=LABELS, columns=LABELS, fill_value=0))

    false_support = ((valid["label"] == "contradicted") & (valid["pred"] == "supported")).sum()
    missed = ((valid["label"] == "supported") & (valid["pred"] == "contradicted")).sum()
    print(f"\nFalse 'supported' on false claims: {false_support}")
    print(f"False 'contradicted' on true claims: {missed}")

    os.makedirs("eval", exist_ok=True)
    df.to_csv(f"eval/results_{args.tag}.csv", index=False)

    log = pd.DataFrame([{
        "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "tag": args.tag,
        "model": config.MODEL,
        "trusted_domains": config.USE_TRUSTED_DOMAINS,
        "threshold": config.CONFIDENCE_THRESHOLD,
        "agents": config.USE_AGENTS,
        "planner": config.USE_PLANNER,
        "loop": config.USE_RESEARCHER_LOOP,
        "critic": config.USE_CRITIC,
        "n": len(valid),
        "errors": len(df) - len(valid),
        "accuracy": round(accuracy, 3),
        "false_supported": int(false_support),
        "avg_latency_s": round(avg_latency, 2),
    }])
    log_path = "eval/experiments.csv"
    log.to_csv(log_path, mode="a", header=not os.path.exists(log_path), index=False)
    print(f"\nSaved eval/results_{args.tag}.csv and appended to {log_path}")


if __name__ == "__main__":
    main()