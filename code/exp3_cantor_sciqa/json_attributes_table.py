#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Usage:
    python json_true_false_rationale_table.py /path/to/file.json

Outputs:
    /path/to/file_summary.csv
    /path/to/file_summary.xlsx

Columns:
    数据的序号, rantionale_length, true_false
"""

import os, json, sys
import pandas as pd
from typing import Any, Dict, List

HEADERS = ["idx", "rantionale_length", "true_false"]

def tf_to_int(v: Any):
    if isinstance(v, bool):
        return 1 if v else 0
    if isinstance(v, str):
        vs = v.strip().lower()
        if vs in ("true", "1", "yes", "y"):
            return 1
        if vs in ("false", "0", "no", "n"):
            return 0
    if isinstance(v, (int, float)):
        return 1 if int(v) != 0 else 0
    return ""  # unknown/empty

def main():
    if len(sys.argv) < 2:
        print("Error: Please provide the path to the JSON file.\nUsage: python json_true_false_rationale_table.py /path/to/file.json")
        sys.exit(1)

    path = sys.argv[1]
    if not os.path.isfile(path):
        print(f"Error: File not found: {path}")
        sys.exit(1)

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print(f"Error: Failed to read JSON: {e}")
        sys.exit(1)

    rows: List[Dict[str, Any]] = []

    rationale_length=data["rationale_length"]
    true_false=data["true_false"]
    indexs = data["indexes"]
    for id in indexs.keys():
        rows.append({"idx": indexs[id], "rantionale_length": rationale_length[id], "true_false": tf_to_int(true_false[id])})

    # if isinstance(data, dict):
    #     iterable = list(data.items())
    #     # Optional: sort by numeric key if possible
    #     try:
    #         iterable.sort(key=lambda kv: int(kv[0]))
    #     except Exception:
    #         pass
    #     for key, item in iterable:
    #         if isinstance(item, dict):
    #             rationale_len = item.get("rationale_length", "")
    #             tf_val = tf_to_int(item.get("true_false", ""))
    #             rows.append({"数据的序号": key, "rantionale_length": rationale_len, "true_false": tf_val})
    # elif isinstance(data, list):
    #     for i, item in enumerate(data, start=1):
    #         if isinstance(item, dict):
    #             rationale_len = item.get("rationale_length", "")
    #             tf_val = tf_to_int(item.get("true_false", ""))
    #             rows.append({"数据的序号": str(i), "rantionale_length": rationale_len, "true_false": tf_val})
    # else:
    #     print("Error: Top-level JSON must be a dict or list of dicts.")
    #     sys.exit(1)

    df = pd.DataFrame(rows, columns=HEADERS)

    base, ext = os.path.splitext(path)
    csv_path = base + "_summary.csv"
    xlsx_path = base + "_summary.xlsx"

    df.to_csv(csv_path, index=False, encoding="utf-8-sig")
    with pd.ExcelWriter(xlsx_path, engine="xlsxwriter") as writer:
        df.to_excel(writer, index=False, sheet_name="summary")

    print("Done.")
    print("CSV:", csv_path)
    print("XLSX:", xlsx_path)

if __name__ == "__main__":
    main()
