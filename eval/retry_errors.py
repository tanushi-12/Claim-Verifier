import argparse
import os
import time
from datetime import datetime

import pandas as pd

import config
from eval.run_eval import LABELS, run_one


def report(df, tag):
    valid = df[df["pred"] != "error"]
    acc = (valid["label"] == valid["pred"]).mean()
    print(f"\nAccuracy: {acc:.1%} on {len(valid)} claims "
          f"({len(df) - len(valid)} errors remaining)")
    print("\nPer-class recall:")
    for label in LABELS:
        s = valid[valid["label"] == label]
        if len(s):
            print(f"  {label:<16} {(s['pred'] == label).mean():.1%}  (n={len(s)})")
    print("\nConfusion matrix (rows = true, columns = predicted):")
    print(pd.crosstab(valid["label"], valid["pred"]).reindex(
        index=LABELS, columns=LABELS, fill_value=0))
    fs = ((valid["label"] == "contradicted") & (valid["pred"] == "supported")).sum()
    print(f"\nFalse 'supported' on false claims: {fs}")

    if len(df) - len(valid) == 0:
        log = pd.DataFrame([{
            "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "tag": tag + "_complete",
            "model": config.MODEL,
            "trusted_domains": config.USE_TRUSTED_DOMAINS,
            "threshold": config.CONFIDENCE_THRESHOLD,
            "agents": config.USE_AGENTS,
            "planner": config.USE_PLANNER,
            "loop": config.USE_RESEARCHER_LOOP,
            "critic": config.USE_CRITIC,
            "n": len(valid),
            "errors": 0,
            "accuracy": round(acc, 3),
            "false_supported": int(fs),
            "avg_latency_s": round(valid["latency_s"].astype(float).mean(), 2),
        }])
        path = "eval/experiments.csv"
        log.to_csv(path, mode="a", header=not os.path.exists(path), index=False)
        print(f"Logged {tag}_complete to {path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--trusted", choices=["on", "off"], required=True)
    ap.add_argument("--agents", choices=["on", "off"], default="off")
    ap.add_argument("--planner", choices=["on", "off"], default=None)
    ap.add_argument("--loop", choices=["on", "off"], default=None)
    ap.add_argument("--critic", choices=["on", "off"], default=None)
    ap.add_argument("--threshold", type=float, default=None)
    ap.add_argument("--pause", type=float, default=2.0)
    args = ap.parse_args()

    # Settings must match the original run being completed
    config.USE_TRUSTED_DOMAINS = args.trusted == "on"
    config.USE_AGENTS = args.agents == "on"
    if args.threshold is not None:
        config.CONFIDENCE_THRESHOLD = args.threshold
    for flag, name in [(args.planner, "USE_PLANNER"), (args.loop, "USE_RESEARCHER_LOOP"),
                       (args.critic, "USE_CRITIC")]:
        if flag:
            setattr(config, name, flag == "on")

    path = f"eval/results_{args.tag}.csv"
    df = pd.read_csv(path)
    todo = df.index[df["pred"] == "error"].tolist()
    print(f"{len(todo)} errored claims to retry")

    consecutive = 0
    for i in todo:
        res = run_one(df.at[i, "claim"], retries=2)
        if res is None:
            consecutive += 1
            print(f"[row {i}] still failing")
            if consecutive >= 3:
                print("3 failures in a row: rate limit is probably still active. "
                      "Saving progress and stopping.")
                break
            continue
        consecutive = 0
        df.at[i, "pred"] = res["label"]
        df.at[i, "latency_s"] = res["latency_s"]
        if "reasoning" in df.columns:
            df.at[i, "reasoning"] = res["reasoning"]
            df.at[i, "sources"] = " | ".join(res["sources"])
        print(f"[row {i}] true={df.at[i, 'label']:<16} pred={res['label']}")
        time.sleep(args.pause)

    df.to_csv(path, index=False)
    report(df, args.tag)


if __name__ == "__main__":
    main()