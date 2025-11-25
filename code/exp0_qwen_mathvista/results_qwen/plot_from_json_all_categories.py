#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import os
import argparse
import matplotlib.pyplot as plt
from collections import defaultdict
from typing import Dict, Any, List, Tuple, Iterable, Union

CATEGORIES = ["question_type","answer_type","language","source","category","task","context","grade","skills"]

def to_bool01(v: Any) -> int:
    if isinstance(v, bool):
        return 1 if v else 0
    if isinstance(v, (int, float)):
        return 1 if int(v) != 0 else 0
    if isinstance(v, str):
        s = v.strip().lower()
        if s in ("true","1","yes","y","t"):
            return 1
        if s in ("false","0","no","n","f"):
            return 0
    return 0

def ensure_iterable(val: Union[str, List[str]]) -> Iterable[str]:
    if val is None:
        return []
    if isinstance(val, list):
        return [str(x) for x in val if x is not None]
    return [str(val)]

def aggregate_by_category(items: Dict[str, Any], category: str) -> Dict[str, Tuple[int,int,float]]:
    tallies: Dict[str, List[int]] = defaultdict(lambda: [0,0])  # [correct, total]
    for _, obj in items.items():
        if not isinstance(obj, dict):
            continue
        tf = to_bool01(obj.get("true_false", 0))
        meta = obj.get("metadata", {})
        if not isinstance(meta, dict):
            continue
        vals = meta.get(category)
        for sub in ensure_iterable(vals):
            if sub == "" or sub is None:
                continue
            tallies[sub][1] += 1
            tallies[sub][0] += tf
    out: Dict[str, Tuple[int,int,float]] = {}
    for sub, (corr, tot) in tallies.items():
        acc = (corr / tot) if tot > 0 else 0.0
        out[sub] = (corr, tot, acc)
    return out

def plot_accuracy_bar(data: Dict[str, Tuple[int,int,float]], title_prefix: str, out_path: str) -> None:
    subs = list(data.keys())
    subs.sort()
    acc = [data[s][2] for s in subs]
    width_inches = max(8.0, 0.5 * len(subs))
    x = range(len(subs))
    plt.figure(figsize=(width_inches, 5))
    plt.bar(x, acc)
    plt.xticks(ticks=x, labels=subs, rotation=45, ha="right")
    plt.ylim(0, 1)
    plt.ylabel("Accuracy")
    plt.xlabel(f"{title_prefix} subcategory")
    plt.title(f"{title_prefix}: accuracy by subcategory")
    plt.tight_layout()
    plt.savefig(out_path, dpi=180)
    plt.close()

def plot_stacked_counts(data: Dict[str, Tuple[int,int,float]], title_prefix: str, out_path: str) -> None:
    subs = list(data.keys())
    subs.sort()
    correct = [data[s][0] for s in subs]
    total = [data[s][1] for s in subs]
    width_inches = max(8.0, 0.5 * len(subs))
    x = range(len(subs))
    plt.figure(figsize=(width_inches, 5))
    plt.bar(x, correct, label="correct")
    plt.bar(x, total, bottom=correct, label="total")
    plt.xticks(ticks=x, labels=subs, rotation=45, ha="right")
    plt.ylabel("Count")
    plt.xlabel(f"{title_prefix} subcategory")
    plt.title(f"{title_prefix}: stacked counts (correct + total)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=180)
    plt.close()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json_path", help="Path to the JSON file (items dict)")
    ap.add_argument("--outdir", default=None, help="Directory to save figures (default: alongside the JSON)")
    args = ap.parse_args()

    if not os.path.isfile(args.json_path):
        raise FileNotFoundError(args.json_path)
    with open(args.json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError("Top-level JSON must be a dict of items.")

    outdir = args.outdir or os.path.dirname(os.path.abspath(args.json_path)) or "."
    os.makedirs(outdir, exist_ok=True)

    for cat in CATEGORIES:
        agg = aggregate_by_category(data, cat)
        if not agg:
            continue
        acc_path = os.path.join(outdir, f"{cat}_accuracy_bar_en.png")
        stk_path = os.path.join(outdir, f"{cat}_stacked_counts_en.png")
        plot_accuracy_bar(agg, cat, acc_path)
        plot_stacked_counts(agg, cat, stk_path)
        print(f"Saved: {acc_path}")
        print(f"Saved: {stk_path}")

if __name__ == "__main__":
    main()
