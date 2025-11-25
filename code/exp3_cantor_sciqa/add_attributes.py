#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Usage:
    python add_rationale_length.py /path/to/file.json

This script updates each item in a JSON file by adding a new key "rationale_length",
which is the character count of the substring in item["prompt"] that comes after:
    "\nSolution:\nSupplementary information:"

Notes:
- Counting is Unicode character count (Python len() after .strip()).
- If the marker is missing or "prompt" is absent/not a string, rationale_length is set to 0.
- The JSON can be a dict of items (e.g., {"1": {...}, "2": {...}}) or a list of items.
- The file is overwritten in-place using UTF-8 and ensure_ascii=False.
"""

import json
import sys
import os
from typing import Any, Dict, List

# def extract_after_marker(text: str, marker: str) -> str:
#     idx = text.find(marker)
#     if idx == -1:
#         return ""
#     return text[idx + len(marker):].strip()

def process_item(item: str) -> int:
    return len(item) if isinstance(item, str) else 0

def main() -> None:
    if len(sys.argv) < 3:
        print("Error: Please provide the path to the JSON file.\nUsage: python add_rationale_length.py /path/to/file.json")
        sys.exit(1)

    path = sys.argv[1]
    path_problems = sys.argv[2]
    if not os.path.isfile(path):
        print(f"Error: File not found: {path}")
        sys.exit(1)

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        with open(path_problems, "r", encoding="utf-8") as f:
            problems = json.load(f)
    except Exception as e:
        print(f"Error: Failed to read JSON: {e}")
        sys.exit(1)

    #add
    data_results = data['results']
    updated = 0
    data["image"] = {}
    data['grade'] = {}
    data['subject'] = {}
    data['hint'] = {}

    #判断类型
    for key in data_results.keys():
        updated += 1
        data["image"][key] = problems[key]["image"]
        data["grade"][key] = problems[key]["grade"]
        data["subject"][key] = problems[key]["subject"]
        data["hint"][key] = problems[key]["hint"]

    # Write back to the same file, pretty-printed
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Error: Failed to write JSON: {e}")
        sys.exit(1)

    print(f"Updated items: {updated}")

if __name__ == "__main__":
    main()
