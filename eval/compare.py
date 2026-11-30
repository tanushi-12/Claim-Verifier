import math
import sys

import pandas as pd


def exact_mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, p)


def main(path_a, path_b):
    a = pd.read_csv(path_a)
    b = pd.read_csv(path_b)
    m = a.merge(b, on="claim", suffixes=("_a", "_b"))
    m = m[(m["pred_a"] != "error") & (m["pred_b"] != "error")]

    ok_a = m["label_a"] == m["pred_a"]
    ok_b = m["label_a"] == m["pred_b"]
    only_a = int((ok_a & ~ok_b).sum())
    only_b = int((~ok_a & ok_b).sum())

    print(f"Claims valid in both runs: {len(m)}")
    print(f"Accuracy A ({path_a}): {ok_a.mean():.1%}")
    print(f"Accuracy B ({path_b}): {ok_b.mean():.1%}")
    print(f"Only A correct: {only_a} | Only B correct: {only_b}")

    for name, col in [("A", "pred_a"), ("B", "pred_b")]:
        fs = ((m["label_a"] == "contradicted") & (m[col] == "supported")).sum()
        print(f"False 'supported' on false claims, {name}: {fs}")

    p = exact_mcnemar(only_a, only_b)
    print(f"\nMcNemar exact p-value: {p:.3f}")
    print("Difference is statistically significant at 0.05" if p < 0.05
          else "Difference is NOT significant at 0.05 (could be noise)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])