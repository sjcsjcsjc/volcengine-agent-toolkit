#!/usr/bin/env python3
"""Redact email addresses from sys:tag:createdBy values in a JSON document.

Usage:
  python3 redact.py <input.json> [output.json]

Only values of keys named "sys:tag:createdBy" are modified; other tag keys and
values (including special characters that contain '@') are preserved verbatim.
"""
import json
import re
import sys

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def redact(obj):
    if isinstance(obj, dict):
        # Handle {"Key": "sys:tag:createdBy", "Value": "..."} tag entries.
        if obj.get("Key") == "sys:tag:createdBy" and isinstance(obj.get("Value"), str):
            return {**obj, "Value": EMAIL.sub("***", obj["Value"])}
        out = {}
        for key, value in obj.items():
            if key == "sys:tag:createdBy" and isinstance(value, str):
                out[key] = EMAIL.sub("***", value)
            else:
                out[key] = redact(value)
        return out
    if isinstance(obj, list):
        return [redact(item) for item in obj]
    return obj


def main():
    if len(sys.argv) < 2:
        raise SystemExit("usage: redact.py <input.json|-> [output.json]")
    if sys.argv[1] == "-":
        data = json.load(sys.stdin)
    else:
        with open(sys.argv[1], "r", encoding="utf-8") as fh:
            data = json.load(fh)
    redacted = redact(data)
    text = json.dumps(redacted, ensure_ascii=False, indent=2)
    if len(sys.argv) >= 3:
        with open(sys.argv[2], "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    else:
        print(text)


if __name__ == "__main__":
    main()
