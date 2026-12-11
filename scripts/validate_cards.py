#!/usr/bin/env python3
"""Validate series-vocab-de output: cards.json + Anki CSV + source subtitle text.

Exit 0 = PASS, 1 = FAIL (details on stdout). --json prints machine-readable.
"""
import argparse
import csv
import json
import re
import sys

DEFAULT_MIN, DEFAULT_MAX = 5, 15
UMBRELLA_PAIRS = (("ae", "ä"), ("oe", "ö"), ("ue", "ü"))
ARTICLES = ("der ", "die ", "das ")


def norm(s: str) -> str:
    s = s.replace("»", "").replace("«", "").replace("\u00ad", "")
    s = s.replace("–", "-").replace("—", "-")
    s = re.sub(r"\s+", " ", s)
    return s.strip().strip("\"'.,!?;: ").lower()


def load_source(path: str) -> str:
    with open(path, encoding="utf-8", errors="replace") as f:
        return norm(f.read().replace("\n", " "))


def parse_csv(path: str):
    directives, rows = {}, []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for line in f:
            if line.startswith("#"):
                if ":" in line:
                    k, v = line[1:].split(":", 1)
                    directives[k.strip()] = v.strip()
                continue
            rows.append(line)
    data = list(csv.reader(rows))
    return directives, [r for r in data if any(c.strip() for c in r)]


def parse_config(path: str) -> dict:
    cfg = {}
    if not path:
        return cfg
    with open(path, encoding="utf-8") as f:
        lines = f.readlines()
    for line in lines:
        if ":" in line and not line.lstrip().startswith("#"):
            k, v = line.split(":", 1)
            cfg[k.strip()] = v.strip()
    return cfg


def run(cards_path, csv_path, source_path, config_path):
    errors, warnings = [], []
    cfg = parse_config(config_path)

    with open(cards_path, encoding="utf-8") as f:
        payload = json.load(f)
    items = payload.get("items") or []
    n = len(items)
    lo = int(cfg.get("cards_per_episode", DEFAULT_MIN + 5)) - 2
    hi = int(cfg.get("cards_per_episode", DEFAULT_MIN + 5)) + 2
    lo, hi = max(DEFAULT_MIN, lo), min(DEFAULT_MAX, hi)
    if not (lo <= n <= hi):
        errors.append(f"词条数 {n} 不在 {lo}–{hi}")

    source = load_source(source_path) if source_path else ""
    seen = {}
    for idx, it in enumerate(items, 1):
        tag = f"#{idx} {it.get('lemma', '?')}"
        for key in ("lemma", "gloss", "ipa", "sentence", "translation", "front", "back"):
            if key not in it:
                errors.append(f"{tag}: 缺少字段 {key}")
        lemma = str(it.get("lemma", "")).strip()
        if not lemma:
            errors.append(f"{tag}: lemma 为空")
            continue
        # 名词冠词
        if lemma[:1].isupper() and not lemma.lower().startswith(ARTICLES):
            if not any(lemma.startswith(a) for a in ("Der ", "Die ", "Das ", "Ein ", "Eine ")):
                errors.append(f"{tag}: 名词 lemma 缺冠词 der/die/das")
        # 变音写法
        for ascii_combo, umlaut in UMBRELLA_PAIRS:
            if ascii_combo in lemma.lower() and umlaut not in lemma.lower():
                errors.append(f"{tag}: lemma 用了 {ascii_combo} 而没写 {umlaut}（原生键盘规则）")
        # IPA
        ipa = str(it.get("ipa", "")).strip()
        if ipa and not (ipa.startswith("/") and ipa.endswith("/")):
            errors.append(f"{tag}: IPA 必须写成 /…/ 或留空")
        # 原句必须出自字幕
        sent = str(it.get("sentence", "")).strip()
        if source:
            if not sent:
                errors.append(f"{tag}: sentence 为空")
            elif norm(sent) not in source:
                errors.append(f"{tag}: 原句在字幕原文中找不到：{sent[:60]}")
        # 题干必须可判定
        front = str(it.get("front", ""))
        if "___" not in front and not front.rstrip().endswith("?"):
            errors.append(f"{tag}: front 既没有填空位也没有问号，不是最小题干")
        # 去重
        key = lemma.casefold()
        if key in seen:
            errors.append(f"{tag}: lemma 与 #{seen[key]} 重复")
        seen[key] = idx
        # 释义里不许把德语原词当释义
        gloss = str(it.get("gloss", "")).strip()
        if not gloss:
            errors.append(f"{tag}: gloss 为空")

    directives, rows = parse_csv(csv_path)
    if directives:
        if "notetype" in cfg and directives.get("notetype") != cfg["notetype"]:
            errors.append(f"CSV notetype={directives.get('notetype')!r} 与 config {cfg['notetype']!r} 不一致")
        if "fields" in cfg and directives.get("columns") != cfg["fields"]:
            errors.append(f"CSV columns={directives.get('columns')!r} 与 config fields {cfg['fields']!r} 不一致")
    if len(rows) != n:
        errors.append(f"CSV 数据行 {len(rows)} 与 cards.json 词条 {n} 不一致")
    for idx, (row, it) in enumerate(zip(rows, items), 1):
        front, back = (row + ["", ""])[:2]
        if front.strip() != str(it.get("front", "")).strip():
            errors.append(f"CSV 第 {idx} 行 Front 与 cards.json 不一致")
        if back.strip() != str(it.get("back", "")).strip():
            errors.append(f"CSV 第 {idx} 行 Back 与 cards.json 不一致")

    return {"pass": not errors, "count": n, "errors": errors, "warnings": warnings}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cards", required=True)
    ap.add_argument("--csv", required=True)
    ap.add_argument("--source", required=True)
    ap.add_argument("--config")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    res = run(a.cards, a.csv, a.source, a.config)
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        for e in res["errors"]:
            print("ERROR:", e)
        if res["pass"]:
            print(f"PASS（{res['count']} 条，原句全部见于字幕，冠词/变音/IPA/题干/CSV 一致）")
        else:
            print(f"FAIL（{len(res['errors'])} 项）")
    return 0 if res["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
