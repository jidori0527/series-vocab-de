#!/usr/bin/env python3
"""Extract plain text from German subtitle files (.srt / .vtt / .ass/.ssa)."""
import argparse
import re
import sys


def parse_srt(text: str) -> list[str]:
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = [l.rstrip("\r") for l in block.splitlines()]
        i = 0
        if lines and re.fullmatch(r"\d+", lines[0].strip()):
            i = 1
        if len(lines) > i and "-->" in lines[i]:
            i += 1
        body = " ".join(l.strip() for l in lines[i:] if l.strip())
        body = re.sub(r"<[^>]+>", "", body)
        if body:
            out.append(body.strip())
    return out


def parse_vtt(text: str) -> list[str]:
    out = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith(("WEBVTT", "NOTE", "STYLE", "Region:")):
            continue
        if "-->" in s or re.fullmatch(r"\d+", s):
            continue
        s = re.sub(r"<[^>]+>", "", s)
        out.append(s)
    return out


def parse_ass(text: str) -> list[str]:
    out = []
    for line in text.splitlines():
        if not line.lower().startswith("dialogue:"):
            continue
        parts = line.split(",", 9)
        if len(parts) < 10:
            continue
        body = parts[9]
        body = re.sub(r"\{[^}]*\}", "", body)  # ASS override tags
        body = body.replace(r"\N", " ").replace(r"\n", " ").replace(r"\h", " ")
        body = re.sub(r"<[^>]+>", "", body)
        body = " ".join(body.split())
        if body:
            out.append(body)
    return out


def extract(path: str) -> list[str]:
    raw = open(path, encoding="utf-8-sig", errors="replace").read()
    ext = path.lower().rsplit(".", 1)[-1]
    if ext == "srt":
        return parse_srt(raw)
    if ext == "vtt":
        return parse_vtt(raw)
    if ext in ("ass", "ssa"):
        return parse_ass(raw)
    # sniff by content
    if "WEBVTT" in raw[:200]:
        return parse_vtt(raw)
    if "Dialogue:" in raw:
        return parse_ass(raw)
    return parse_srt(raw)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("subtitle")
    a = ap.parse_args()
    lines = extract(a.subtitle)
    if not lines:
        print("no subtitle text extracted", file=sys.stderr)
        return 2
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
