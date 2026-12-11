# series-vocab-de · 追剧学德语

德语版 [`pyang5166/gbro-series-vocab`](https://github.com/pyang5166/gbro-series-vocab)（MIT）：剧名/字幕 → 8–12 个最小词条 → Anki CSV + Markdown 笔记。

Derived from upstream commit `ed46e84` (see NOTICE.md). MIT.

## 和上游的三处不同

| | 上游 gbro-series-vocab | **series-vocab-de** |
|---|---|---|
| 每集词条 | 固定 50 条 | 默认 **10**（5–15 可配） |
| 词条结构 | 词/短语 + 释义 + IPA + 原句 + 译句 | 名词带 `der/die/das` + 复数；动词带 3. Sg. Präs. / Prät. / Perf. |
| Anki 卡片 | Basic，正面整句 | **最小题干**（带精准人称的填空/问答） |
| 字幕源 | Springfield / subslikescript（英语剧） | **本地 .srt/.vtt/.ass 优先**；OpenSubtitles 兜底 |
| 自检 | 无 | `scripts/validate_cards.py` + 9 个回归测试，PASS 才交付 |

## 用法

```
追剧学德语 Dark S01E03
追剧学德语 /path/to/folge05.srt
```

skill 会：

1. 用 `scripts/srt_text.py` 抽字幕纯文本
2. 按优先级挑 10 个最小单元（可分动词 → 功能动词组 → 习语 → B2–C1）
3. 生成 `cards.json`（结构化真源）+ `cards.csv`（Anki 导入）+ Markdown 笔记
4. 跑 `scripts/validate_cards.py`，**PASS 才交付**

## 校验器

```bash
python3 scripts/validate_cards.py \
  --cards examples/marmeladenvampire-05/cards.json \
  --csv   examples/marmeladenvampire-05/cards.csv \
  --source examples/marmeladenvampire-05/folge.txt \
  --config examples/marmeladenvampire-05/config.md
```

检查：词条数、原句必须逐字出自字幕、名词冠词、`ä/ö/ü/ß` 原生拼写、IPA 格式、题干可判定、重复 lemma、CSV 与 JSON 一致、CSV 指令头与 config 一致。

负例测试：

```bash
python3 -m unittest discover -s tests   # 9 passed
```

## 示例（真实跑出来的）

`examples/marmeladenvampire-05/` 是从 `Die_Marmeladenvampire_05.srt` 实测的 10 条，
校验器输出 `PASS（10 条，原句全部见于字幕…）`。

## 目录

```
SKILL.md                     # 给 agent 读的流程
scripts/srt_text.py          # .srt/.vtt/.ass → 纯文本
scripts/validate_cards.py    # 交付闸
tests/test_validate_cards.py # 9 个正负例
examples/marmeladenvampire-05/
config.example.md
```

## 已知限制

- **IPA 由模型生成**，校验器只验格式不验音值；拿不准的条目会留空，别当词典用。
- OpenSubtitles 免费档每天 5 次下载，需要 API key；没 key 就只能吃本地字幕。
- 德语剧的公开字幕源比英语少得多，新剧基本只能靠你自己的字幕或平台字幕。

## 许可

代码与模板 MIT（沿用上游）。上游版权：Copyright (c) 2026 狗哥笔记。
