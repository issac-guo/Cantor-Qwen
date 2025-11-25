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

MARKER = "\nSolution:\nSupplementary information:"

def extract_after_marker(text: str, marker: str) -> str:
    idx = text.find(marker)
    if idx == -1:
        return ""
    return text[idx + len(marker):].strip()

def process_item(item: Dict[str, Any]) -> int:
    prompt = item.get("prompt")
    if not isinstance(prompt, str):
        item["rationale_length"] = 0
        return 0
    tail = extract_after_marker(prompt, MARKER)
    length = len(tail)
    item["rationale_length"] = length
    return length

def main() -> None:
    if len(sys.argv) < 2:
        print("Error: Please provide the path to the JSON file.\nUsage: python add_rationale_length.py /path/to/file.json")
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

    updated = 0
    samples = []

    if isinstance(data, dict):
        for key, item in data.items():
            if isinstance(item, dict):
                length = process_item(item)
                updated += 1
                if len(samples) < 5:
                    samples.append((key, length))
            else:
                # Not a dict entry; skip
                pass
    elif isinstance(data, list):
        for i, item in enumerate(data):
            if isinstance(item, dict):
                length = process_item(item)
                updated += 1
                if len(samples) < 5:
                    samples.append((str(i), length))
    else:
        print("Error: Top-level JSON must be a dict or list of dicts.")
        sys.exit(1)

    # Write back to the same file, pretty-printed
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Error: Failed to write JSON: {e}")
        sys.exit(1)

    print(f"Updated items: {updated}")
    if samples:
        print("Sample rationale_length values:")
        for k, v in samples:
            print(f"  entry {k}: rationale_length={v}")

if __name__ == "__main__":
    main()
