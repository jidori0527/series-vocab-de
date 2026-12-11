# NOTICE

本仓库是 [`pyang5166/gbro-series-vocab`](https://github.com/pyang5166/gbro-series-vocab) 的德语改写版本。

- 上游 commit：`ed46e8491f6fd8a6f5501b74a5f68b488ecfb9ff`（2026-07-17）
- 上游许可：MIT，Copyright (c) 2026 狗哥笔记（见 LICENSE）
- 本改写：保留 MIT 许可；变更内容为德语词条结构、最小题干、字幕源策略、
  `cards.json` 结构化真源与 `validate_cards.py` 交付闸。

上游原始思路：剧名+集数 → 抓字幕 → 提取词汇 → Anki CSV + Markdown 笔记。
本版把英语剧源替换为德语优先（本地字幕 / OpenSubtitles），每集词条从 50 降到 8–12。
