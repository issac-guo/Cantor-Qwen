#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Usage:
    python Count_attributes.py /path/to/file.json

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
import re
from typing import Any, Dict, List


def process_item(item: str) -> int:
    return len(item) if isinstance(item, str) else 0

def main():
    # if len(sys.argv) < 2:
    #     print("Error: Please provide the path to the JSON file.\nUsage: python add_rationale_length.py /path/to/file.json")
    #     sys.exit(1)

    # path = sys.argv[1]
    path = "/root/autodl-tmp/code/exp2_qwen_sciqa/results_qwen/exp0_test_CQM-A_3_seed_10.json"
    if not os.path.isfile(path):
        print(f"Error: File not found: {path}")
        sys.exit(1)
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    data_true_false = data["true_false"]
    data_image = data["image"]
    data_grade = data["grade"]
    data_subject = data["subject"]
    data_hint = data["hint"]

    image_correct = 0
    image_total = 0 
    text_correct =0
    text_total = 0
    total = 0 
    for i in data_image.keys():
        total += 1
        if total >= 3061:
            break
        if data_image[i] == "image.png":
            image_total += 1.0
            if data_true_false[i] == True:
                image_correct += 1.0
        elif data_image[i] is None:
            text_total += 1.0
            if data_true_false[i] == True:
                text_correct += 1.0
    # print(image_correct, image_total, text_correct, text_total)
    acc_image = image_correct / image_total
    acc_text = text_correct / text_total
    # print(acc_image, acc_text)

    grade1_6_correct = 0
    grade1_6_total = 0 
    grade7_12_correct =0
    grade7_12_total = 0
    total = 0 
    for i in data_grade.keys():
        total += 1
        if total >= 3061:
            break
        if data_image[i] is not None:
            numbers = re.findall(r'\d+', data_grade[i])
            result = int(numbers[0]) if numbers else None
            if (result >= 1) and (result <= 6):
                grade1_6_total += 1.0
                if data_true_false[i] == True:
                    grade1_6_correct += 1.0
            elif (result >= 7) and (result <= 12):
                grade7_12_total += 1.0
                if data_true_false[i] == True:
                    grade7_12_correct += 1.0
    acc_16 = grade1_6_correct / grade1_6_total
    acc_7_12 = grade7_12_correct / grade7_12_total
    print(acc_16, acc_7_12)

    NAT_correct = 0
    NAT_total = 0 
    SOC_correct =0
    SOC_total = 0
    LAN_correct = 0
    LAN_total = 0
    total = 0 
    for i in data_subject.keys():
        total += 1
        if total >= 3061:
            break
        if data_image[i] is not None:
            if data_subject[i] == "natural science":
                NAT_total += 1.0
                if data_true_false[i] == True:
                    NAT_correct += 1.0
            elif data_subject[i] == "social science":
                SOC_total += 1.0
                if data_true_false[i] == True:
                    SOC_correct += 1.0
            elif data_subject[i] == "language science":
                LAN_total += 1.0
                if data_true_false[i] == True:
                    LAN_correct += 1.0
    acc_NAT = NAT_correct / NAT_total
    acc_SOC = SOC_correct / SOC_total
    acc_LAN = LAN_correct / LAN_total
    print(LAN_correct,LAN_total)
    print(acc_NAT, acc_SOC, acc_LAN)

    No_correct = 0
    No_total = 0 
    total = 0 
    for i in data_hint.keys():
        total += 1
        if total >= 3061:
            break
        if data_hint[i] == "":
            No_total += 1.0
            if data_true_false[i] == True:
                No_correct += 1.0
    acc_No = No_correct / No_total
    # print(acc_No)

if __name__ == "__main__":
    main()