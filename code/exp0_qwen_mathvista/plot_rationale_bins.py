#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Plot binned statistics for rationale length.

Usage examples:
    python plot_rationale_bins.py /path/to/file_summary.csv --bins 10
    python plot_rationale_bins.py /path/to/file_summary.csv --bin-size 50

Notes:
- The CSV is expected to have columns:
    - "数据的序号"
    - either "rantionale_length" (typo) or "rationale_length" (correct)
    - "true_false" (1 for correct, 0 for incorrect)
- If both length columns exist, "rantionale_length" is preferred to match prior generation.
- Output images will be saved alongside the CSV as:
    <base>_bar.png and <base>_scatter.png
"""

import argparse
import os
import math
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("csv_path", help="Path to the CSV file")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--bins", type=int, default=10, help="Number of equal-width bins (default: 10)")
    group.add_argument("--bin-size", type=float, help="Use fixed bin width instead of --bins")
    p.add_argument("--min", dest="min_val", type=float, default=None, help="Optional lower bound for binning")
    p.add_argument("--max", dest="max_val", type=float, default=None, help="Optional upper bound for binning")
    return p.parse_args()

def choose_length_column(df):
    if "rantionale_length" in df.columns:
        return "rantionale_length"
    raise ValueError("CSV 中未找到 'rantionale_length' 或 'rationale_length' 列")

def make_bins(series, bins=None, bin_size=None, min_val=None, max_val=None):
    x = pd.to_numeric(series, errors="coerce").dropna()
    if x.empty:
        raise ValueError("长度列为空或无法解析为数值")
    lo = min_val if min_val is not None else float(np.floor(x.min()))
    hi = max_val if max_val is not None else float(np.ceil(x.max()))
    if hi <= lo:
        hi = lo + 1.0

    if bin_size is not None and bin_size > 0:
        n = max(1, int(math.ceil((hi - lo) / bin_size)))
        edges = [lo + i * bin_size for i in range(n + 1)]
        if edges[-1] < hi:
            edges.append(hi)
        return np.array(edges, dtype=float)
    else:
        if bins is None or bins < 1:
            bins = 10
        return np.linspace(lo, hi, bins + 1, dtype=float)

def labels_from_edges(edges):
    labs = []
    for i in range(len(edges) - 1):
        a = edges[i]
        b = edges[i + 1]
        labs.append(f"[{int(a)}–{int(b)})")
    labs[-1] = labs[-1].replace(")", "]")
    return labs

def main():
    args = parse_args()
    csv_path = args.csv_path
    if not os.path.isfile(csv_path):
        raise FileNotFoundError(csv_path)

    df = pd.read_csv(csv_path)
    len_col = choose_length_column(df)

    df = df.copy()
    df[len_col] = pd.to_numeric(df[len_col], errors="coerce")
    df["true_false"] = pd.to_numeric(df["true_false"], errors="coerce")
    df = df.dropna(subset=[len_col])

    edges = make_bins(df[len_col], bins=args.bins, bin_size=args.bin_size, min_val=args.min_val, max_val=args.max_val)

    cats = pd.cut(df[len_col], bins=edges, right=False, include_lowest=True)
    grp = df.groupby(cats)
    total = grp.size().rename("total").reindex(cats.cat.categories, fill_value=0)
    correct = grp["true_false"].sum(min_count=1).rename("correct").reindex(cats.cat.categories, fill_value=0)
    correct = correct.fillna(0).astype(int)

    import numpy as np
    with np.errstate(divide="ignore", invalid="ignore"):
        acc = (correct / total.replace(0, np.nan)).fillna(0.0)

    labels = labels_from_edges(edges)
    x = np.arange(len(labels))

    # Figure 1: grouped bar
    import matplotlib.pyplot as plt
    plt.figure()
    width = 0.4
    plt.bar(x - width/2, total.values, width=width, label="total")
    plt.bar(x + width/2, correct.values, width=width, label="correct")
    plt.xticks(x, labels, rotation=45, ha="right")
    plt.xlabel("rationale_length interval")
    plt.ylabel("Quantity")
    plt.title("For each rationale_length interval: Total vs Correct")
    plt.legend()
    base, _ = os.path.splitext(csv_path)
    bar_path = base + "_bar.png"
    plt.tight_layout()
    plt.savefig(bar_path, dpi=180)
    plt.show()

    # Figure 2: scatter accuracy
    plt.figure()
    plt.scatter(x, acc.values)
    plt.xticks(x, labels, rotation=45, ha="right")
    plt.xlabel("rationale_length interval")
    plt.ylabel("Accuracy")
    plt.title("Each rationale_length interval: accuracy")
    plt.ylim(0, 1)
    scatter_path = base + "_scatter.png"
    plt.tight_layout()
    plt.savefig(scatter_path, dpi=180)
    plt.show()

    summary = pd.DataFrame({
        "bin": labels,
        "total": total.values,
        "correct": correct.values,
        "accuracy": acc.values
    })
    print(summary.to_string(index=False))
    print("Saved:", bar_path)
    print("Saved:", scatter_path)

if __name__ == "__main__":
    main()
