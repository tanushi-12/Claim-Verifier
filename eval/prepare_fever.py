import json
import sys

import pandas as pd

LABEL_MAP = {
    "SUPPORTS": "supported",
    "REFUTES": "contradicted",
    "NOT ENOUGH INFO": "not_enough_info",
}


def main(src="eval/shared_task_dev.jsonl", out="eval/fever_100.csv", per_class=34, seed=42):
    rows = []
    with open(src, encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            if d["label"] in LABEL_MAP:
                rows.append({"claim": d["claim"].strip(), "label": LABEL_MAP[d["label"]]})

    df = pd.DataFrame(rows).drop_duplicates(subset="claim")

    # Balanced sample so accuracy isn't inflated by one dominant class
    parts = [g.sample(min(per_class, len(g)), random_state=seed) for _, g in df.groupby("label")]
    sample = pd.concat(parts).sample(frac=1, random_state=seed).reset_index(drop=True)

    sample.to_csv(out, index=False)
    print(f"Saved {len(sample)} claims to {out}")
    print(sample["label"].value_counts())


if __name__ == "__main__":
    main(*sys.argv[1:3])