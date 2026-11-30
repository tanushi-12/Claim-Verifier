# eval/fetch_fever.py
import json
import os
import urllib.request

OUT = "eval/shared_task_dev.jsonl"
URLS = [
    "https://fever.ai/download/fever/shared_task_dev.jsonl",
    "https://s3-eu-west-1.amazonaws.com/fever.public/shared_task_dev.jsonl",
]


def try_direct():
    for url in URLS:
        try:
            print("Trying", url)
            urllib.request.urlretrieve(url, OUT)
            with open(OUT, encoding="utf-8") as f:
                first = json.loads(f.readline())
            if "claim" in first and "label" in first:
                return True
        except Exception as e:
            print("  failed:", str(e)[:100])
    return False


def try_hf_parquet():
    try:
        from datasets import load_dataset
        print("Trying Hugging Face parquet conversion")
        ds = load_dataset("fever/fever", "v1.0", split="labelled_dev",
                          revision="refs/convert/parquet")
        with open(OUT, "w", encoding="utf-8") as f:
            for row in ds:
                f.write(json.dumps({"claim": row["claim"], "label": row["label"]}) + "\n")
        return True
    except Exception as e:
        print("  failed:", str(e)[:150])
        return False


if __name__ == "__main__":
    os.makedirs("eval", exist_ok=True)
    if try_direct() or try_hf_parquet():
        with open(OUT, encoding="utf-8") as f:
            n = sum(1 for _ in f)
        print(f"Done: {n} claims saved to {OUT}")
    else:
        print("All automatic sources failed. See the manual option.")