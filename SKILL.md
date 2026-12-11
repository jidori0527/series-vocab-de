---
name: series-vocab-de
description: 追剧学德语 / Serien-Vokabeln：德语剧集字幕 → 8–12 个最小词条 → Anki CSV + Markdown 笔记。触发：「追剧学德语」「剧学德语」「Serien-Vokabeln」+ 剧名集数或字幕路径。
---

# series-vocab-de · 追剧学德语

从一集德语剧（或你手上的任何德语字幕）里提取**最小知识单元**，输出 Anki 导入 CSV + Markdown 词汇笔记。

Derived from [`pyang5166/gbro-series-vocab`](https://github.com/pyang5166/gbro-series-vocab) (MIT)，按德语学习与 Anki 最小卡片习惯改写。

与上游的三处关键差异：

1. **8–12 条/集**，不是 50 条。默认 10，配置可改。目标是能刷完，不是能看完。
2. **德语词条结构**：名词必带 `der/die/das` + 复数；动词必带 3. Person Singular Präsens、Präteritum、Perfekt（含助动词）；形容词带比较级（不规则才写）。题干必须带**精准人称**。
3. **字幕源以本地文件优先**：德语没有像 Springfield 那样稳定的免费剧本站，优先吃你已有的 `.srt/.vtt/.ass`；在线检索只做兜底。

---

## 首次使用（配置）

skill 目录下没有 `config.md` 时，先问用户三件事，写入 `config.md`：

1. **笔记保存目录**（Obsidian 用户填 vault 内路径，默认 `/opt/data/vault/hermes/30-Learning/德语/剧集词汇/`）
2. **Anki note type 与字段**（默认 `DeckMasterPro`，字段 `Front,Back`；字段名不同就改这里）
3. **每集词条数**（默认 10，范围 5–15）

```markdown
notes_dir: /opt/data/vault/hermes/30-Learning/德语/剧集词汇/
notetype: DeckMasterPro
fields: Front,Back
deck: 德语::追剧
cards_per_episode: 10
```

---

## 输入解析

用户会说类似：

- `追剧学德语 Dark S01E03`
- `追剧学德语 Tatort Münster`（无集数 → 只处理给到字幕的那一集）
- 直接丢字幕路径：`追剧学德语 /path/to/folge.srt`

提取：剧名（原文拼写）+ `SxxExx`（可缺）+ 字幕路径（可缺）。

---

## 第一步：拿字幕

按顺序尝试，命中即停。

### 方法 A：本地字幕文件（首选）

支持 `.srt / .vtt / .ass`。用 `scripts/srt_text.py` 抽成纯文本（去掉序号、时间轴、样式）：

```bash
python3 scripts/srt_text.py "<字幕路径>" > /tmp/folge.txt
```

**成功判据**：输出行数 ≥ 30，且含连续德语句子（不是只有标题卡或舞台说明）。
含 `{\an8}`、`Dialogue:` 这类 ASS 标签的，脚本会剥掉；剥不干净的说明文件损坏，换一个。

### 方法 B：用户直接粘剧本

用户把该集台词贴进对话，直接拿这段文本当源。

### 方法 C：OpenSubtitles 在线检索（需要 key，兜底）

`config.md` 里有 `opensubtitles_api_key` 才走这条；没有就跳过，别浪费轮次。

```bash
curl -s "https://api.opensubtitles.com/api/v1/subtitles?query=$(python3 -c 'import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))' "<剧名>")&languages=de&season_number=<S>&episode_number=<E>" \
  -H "Api-Key: $OPENSUBTITLES_API_KEY" -H "User-Agent: series-vocab-de v1"
```

- 免费档每天 5 次下载；下载接口要 `POST /api/v1/download` 拿链接，不能直连文件。
- 只用 `de` 语言；机翻字幕（`machine_translated: true`）不用。
- 找不到就告诉用户：「未找到《X》SxxExx 的德语字幕，请把 .srt 或台词文本发我。」

**不要**去爬 springfield / subslikescript：前者没有德语库，后者德语覆盖极差且被 JS 验证码挡。

---

## 第二步：提取 8–12 个最小单元

默认 10 个。**从字幕原文里挑，不自己造句。** 同一句原文只出一条。

优先级（前面的先要）：

1. **Trennbare Verben / Verben mit Präpositionen**（`anfangen mit`、`sich erinnern an`、`aufhören`）
2. **Funktionsverbgefüge**（`eine Entscheidung treffen`、`Angst haben vor`、`in Frage kommen`）
3. **Redewendungen / Umgangssprache**（`die Augen verdrehen`、`schlechte Laune bekommen`、`zum Anbeißen aussehen`）
4. **B2–C1 实用词**（跳过 hallo/danke 这种，除非句子里有特殊用法）
5. **名词优先带冠词与复数**（`der Geheimgang, -gänge`）

每个词条的字段：

```
lemma | 中文释义 | IPA | 原句（逐字，含标点） | 译句 | 题干
```

- **名词**：`der/die/das + 单数`，逗号后写复数（`das Erdgeschoss, -e`）
- **动词**：`Infinitiv · 3. Sg. Präs. · Prät. · Perf.`（`schleichen · sie schleicht · schlich · ist geschlichen`）
- **形容词**：原级 + 比较级/最高级（规则的也可省略）
- **IPA**：德语标准音，`/.../`，重音 `ˈ`；拿不准就留空，**不要编**
- **题干**：带精准人称的填空题，见下节

### 题干规则（最小知识单元）

Anki 正面不许是整句，必须是**一个可判定的问题**：

| 类型 | 正面（Front） | 背面（Back） |
|---|---|---|
| 名词 | `___ Knoblauchwürstchen (Nom. Pl.) — 冠词？` | `die · 蒜香小香肠` |
| 动词变位 | `schleichen — 3. Person Singular Präsens?` | `sie schleicht · schlich · ist geschlichen` |
| 可分动词 | `anfangen — 可分前缀放句末：Ich ___ morgen ___ .` | `fange … an` |
| 搭配 | `schlechte Laune ___ (bekommen/nehmen/machen)?` | `bekommen · 心情变差` |
| 习语 | `die Augen ___ (verdrehen/drehen)?` | `verdrehen · 翻白眼` |

同一集里，名词题的冠词、动词题的人称都要写死在题干里，不许出现「变位？」这种含糊问法。

---

## 第三步：生成结构化真源 + Anki CSV

先写 `cards.json`（唯一的机器可读真源，校验器就吃它）：

```json
{
  "episode": "{剧名} {SxxExx}",
  "source": "local srt | OpenSubtitles",
  "items": [
    {"lemma": "das Erdgeschoss, -e", "gloss": "一楼；底层", "ipa": "/ˈeːɐ̯tɡəˌʃɔs/",
     "sentence": "Nächste Woche macht er sich ein Erdgeschoss und Keller.",
     "translation": "下周他要给自己弄一层底楼和地下室。",
     "front": "___ Erdgeschoss (Nom. Sg.) — 冠词？", "back": "das Erdgeschoss · 一楼/底层"}
  ]
}
```

再生成 Anki CSV，路径 `~/Downloads/anki-{剧名slug}-{SxxExx}.csv`（无集数用 `-folge`）。
文件开头写 Anki 指令头，导入时不用手动映射：

```
#separator:Comma
#html:false
#notetype:{notetype}
#deck:{deck}::{剧名}
#columns:{fields}
"题干...","答案..."
```

规则：

- 字段用英文双引号包裹，内部引号写成两个双引号
- 指令头之后**不再加表头行**
- `#deck` 用 `::` 分层，集数不要进 deck 名
- 若 `fields` 只有 `Front,Back`，就是两列；多字段按 config 顺序拼

---

## 第四步：保存 Markdown 笔记

路径：`{notes_dir}/{剧名}/{YYYY-MM-DD}-{剧名}-{SxxExx}.md`

```markdown
---
title: "{剧名} {SxxExx} 词汇"
date: YYYY-MM-DD
tags: [deutsch, serien-vokabeln]
source: {本地 srt / OpenSubtitles}
---

# {剧名} {SxxExx} 词汇

共 {N} 个词条。Anki 文件：`~/Downloads/{csv文件名}`

| # | 词条 | 释义 | IPA | 原句 | 译句 |
|---|------|------|-----|------|------|
| 1 | ... | ... | ... | ... | ... |

## 复习提示

- 本集最该先刷的 3 条：...
```

---

## 第五步：自检（必跑，不许跳过）

```bash
python3 scripts/validate_cards.py   --cards "<cards.json>" --csv "<cards.csv>"   --source /tmp/folge.txt --config config.md
```

检查项：

1. 词条数在 5–15（默认 10 ± 2）
2. 每条「原句」必须在字幕原文里逐字存在（去标点与空白后比对）
3. 名词词条必须带 `der/die/das`
4. 德语变音：`ä/ö/ü/ß` 不许被写成 `ae/oe/ue/ss`（原生键盘规则）
5. IPA 必须是 `/.../` 或留空，不许写 `[ ]` 或裸音标
6. 同一 lemma 不许重复
7. CSV 指令头与 config 的 notetype/fields 一致

**任何一项失败 → 修到全过再交付。** 校验器退出码非 0 时，把失败项原文贴给用户，不要口头说「检查过了」。

---

## 交付格式

给用户回：

1. 一句话：这集提取了 N 条，源是本地字幕 / OpenSubtitles
2. `cards.json` 绝对路径（真源，别只交 CSV）
3. CSV 绝对路径
4. Markdown 笔记绝对路径
5. 校验器最后的 `PASS` 行原样贴出
6. 一句提示：IPA 由模型生成，拿不准的条目已留空，可对照 DWDS 复核

不要贴整张表，用户会自己打开笔记看。
