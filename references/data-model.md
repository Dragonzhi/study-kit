# 数据契约 study.data.json（schema 2）

一个文件描述一整门课。四个视图共用它；v1 数据仍可渲染，v2 字段可选、渐进增强。

## 顶层

```json
{
  "schema": 2,
  "course": "云计算",
  "title": "云计算 · 期末复习",
  "meta": {
    "instructor": "纪泽宇",
    "term": "2026 秋",
    "updated": "2026-11-19",
    "source": ["课件/md", "笔记 第01–10周", "旧版 109 卡", "第5章微课 7 节"],
    "exam": {
      "date": "2026-12-05",
      "dateLabel": "第 13 周周末 · 笔试",
      "dateNote": "周六/周日待教务确认",
      "format": "笔试",
      "types": "选择 / 填空 / 判断 / 简答 / 综合",
      "scope": "PPT 全部内容；标红处与定义处是重点",
      "excluded": "不考计算、不编程；Hive 安装属上机内容",
      "grading": "期末 60% + 平时 40%",
      "advice": "老师原话：最多花三天把 PPT 过一遍"
    }
  },
  "chapters": [],
  "papers": [],
  "conflicts": [],
  "footer": "讲义与卡片依据课件与笔记整理。"
}
```

| 字段 | 必填 | 说明 |
|---|---|---|
| `schema` | 否 | 2 表示 v2；缺省按 v1 兼容 |
| `course` | 是 | 课程名，同时用于 localStorage 命名空间 |
| `title` | 否 | 页面标题，缺省 `course + ' · 复习'` |
| `meta` | 否 | 页头副标题与考试看板 |
| `meta.exam` | 否 | 考试看板；缺省时首页不显示考试条 |
| `meta.exam.date` | 否 | `YYYY-MM-DD`；有值时首页显示倒计时 |
| `meta.exam.dateLabel` | 否 | 人性化日期，如「第 13 周周末 · 笔试」 |
| `meta.exam.dateNote` | 否 | 日期备注（周六/周日待确认等） |
| `meta.exam.types` | 否 | 题型，如「选择 / 填空 / 判断 / 简答 / 综合」 |
| `meta.exam.scope` | 否 | 范围 |
| `meta.exam.excluded` | 否 | **不考什么**（比范围更能省时间） |
| `meta.mode` | 否 | `cram`（速通，只标有真题/总结依据的考点，难点配 `intuition`）或 `deep`（精读，全量标注）；缺省按 `deep` |
| `meta.modeLabel` | 否 | 页头徽章文字，如「速通」；有值才渲染模式徽章 |
| `meta.modeNote` | 否 | 模式说明，作为徽章 title |
| `chapters` | 是 | 非空数组 |
| `papers` | 否 | 真题演练；数组，**可放多套卷**，每套卷首页一个入口，卷内可切换 |
| `conflicts` | 否 | 课件与笔记口径差异台账 |
| `footer` | 否 | 页脚说明 |

## 章节 chapter

```json
{
  "id": "ch1",
  "num": 1,
  "title": "云计算技术概述",
  "range": "教材第1-2章",
  "weight": "高",
  "icon": "cloud",
  "lead": "这一章考什么、怎么出题，80–120 字。",
  "sections": [],
  "cards": [],
  "lessons": []
}
```

- `id`：英文字母开头，页面内唯一；`conflicts[].chId` 靠它关联
- `num`：整数，用于「第 N 章」显示与排序
- `range`：教材/课件页码范围，可空
- `weight`：`高 / 中 / 低`，首页显示「考频」；缺省不显示
- `icon`：可选，Lucide 图标名（如 `cloud`、`database`）；需在 `templates/icons.json` 的 `icons` 里，缺省/未知回退 `book-open`
- `lead`：章首导语，回答「这章考什么、怎么出题」

## 讲义小节 sections

```json
{
  "id": "ch1-1",
  "title": "三次信息化浪潮与大数据",
  "summary": "一句话结论：三次浪潮解决的是信息处理、传输、爆炸。",
  "src": "课件 第1章 P5–P12 · 笔记 第01–02周",
  "cardIds": ["1-01", "1-02"],
  "blocks": [
    { "t": "p", "x": "正文段落，支持 **粗体**、[[术语]]、`code`。" },
    { "t": "ul", "items": ["条目一", "条目二"] },
    { "t": "ol", "items": ["第一步", "第二步"] },
    { "t": "table", "head": ["列1", "列2"], "rows": [["a", "b"]] },
    { "t": "kv", "items": [{ "k": "术语", "v": "释义" }] },
    { "t": "def", "term": "术语", "x": "定义。" },
    { "t": "quote", "x": "老师原话（只放笔记里确有的原话）。" },
    { "t": "trap", "x": "易错点：错在哪、正确是什么。" },
    { "t": "exam", "tag": "必背", "x": "考法：能默写/能区分/能举例。" },
    { "t": "svg", "x": "<svg viewBox='0 0 720 330'>…</svg>", "caption": "图注" }
  ]
}
```

| 字段 | 必填 | 说明 |
|---|---|---|
| `summary` | 建议 | 一句话结论，节首高亮显示 |
| `src` | 建议 | 本节出处，节末小字；`课件 第5章 P77 · 笔记 第08周` |
| `cardIds` | 建议 | 本节对应的卡片 id；用于「本节 N 张卡」与双向回链 |
| `blocks` | 是 | 非空块数组 |

### 块类型

| t | 必填 | 用途 |
|---|---|---|
| `p` | `x` | 正文段落 |
| `ul` | `items[]` | 无序清单 |
| `ol` | `items[]` | 有序步骤（流程题优先） |
| `table` | `head[]`, `rows[][]` | 对比表；列数必须一致 |
| `kv` | `items[{k,v}]` | 术语—释义 |
| `def` | `term`, `x` | 定义框 |
| `quote` | `x` | 老师原话（必须来自笔记原文） |
| `trap` | `x` | 易错提醒 |
| `exam` | `tag`, `x` | 考点提示；tag ∈ 必背/对比/机制/应用/易错/计算 |
| `intuition` | `x` | **人话**：一个类比讲清难点，渲染成米色块。只给真难的地方写，一节最多一条 |
| `svg` | `x` | 手写内联 SVG；唯一允许原始 HTML 的块；可带 `caption` |
| `img` | `src`, `caption` | 位图；`src` 为相对路径，禁止外链 |

文本只支持 `**粗体**`、`[[术语]]`、```code``` 三个行内标记；其余转义。表格在手机端自动转成「label—value」卡片。

## 考点卡片 cards

```json
{
  "id": "1-01",
  "secId": "ch1-1",
  "tag": "必背",
  "hot": true,
  "optional": false,
  "q": "三次信息化浪潮分别是什么？",
  "a": ["1980 前后个人计算机：信息处理", "1995 前后互联网：信息传输"],
  "tip": "易错：第三次是信息爆炸，不是信息传输。",
  "src": "课件 第1章 P5 · 笔记 第02周"
}
```

- `secId`：可选；指向本章小节，卡片底部出现「§ 小节」回链，小节底部出现「本节 N 张卡」
- `optional`：可选；`true` 表示考纲外/拓展（如计算题、细节算法），显示「拓展」徽章，「只看考纲」会隐藏
- `level`：可选；`A` = 真题原卷直接考过，`B` = 只在回忆版出现过，`C`/缺省 = 无真题依据。A 显示红色「真题」徽章，B 显示橙色「回忆版」
- `why`：`level` 为 A/B 时必填，写依据（如「2022 原卷 单选 8；简答 1」）；卡面与打印都会显示「依据：…」
- **`hot` 与 `level` 的关系**：有 `level` 时 `hot` 只用于「只看真题」筛选与总览清单，语义等同 A 级；无 `level` 的旧数据仍按 `hot` 渲染「高频」
- `tag`：必背 / 对比 / 机制 / 应用 / 易错 / 计算
- `hot`：是否计入「高频」与首页「高频必背」
- `a`：逐条要点，一条一句
- `tip`：可选，易错提示
- `src`：**必填**，出处

## 微课 lessons

```json
{
  "id": "l1",
  "title": "为什么关系型数据库撑不住？",
  "minutes": 10,
  "secId": "ch5-1",
  "screens": [
    {
      "type": "hook",
      "title": "加一个字段，为什么要停机 4 小时？",
      "body": ["场景段落", "- 清单条目", "- 清单条目", "结论段落"],
      "question": "如果只有 8 万行，答案会不一样吗？",
      "quiz": {
        "questions": [
          { "q": "为什么停机？", "options": ["A", "B", "C", "D"], "answer": 1, "explain": "…" }
        ]
      }
    }
  ]
}
```

- `secId`：可选；微课底部出现「对应讲义 · 小节」链接
- `body`：按数组顺序渲染；连续 `- ` 行自动合并为 `<ul>`，**不再把列表移到末尾**
- `type`：hook / concept / example / check / summary
- 只给 1–3 个难点章写，一节课 8–15 屏

## 真题演练 papers

可选。`papers` 是**数组，可放多套卷**：首页考试条会为每套卷各出一个按钮，卷面视图顶部有套卷切换标签，各卷的作答记录按 `paper.id` 分开存在本地。

```json
{
  "id": "paper-2025",
  "title": "2025 期末真题",
  "badge": "回忆版",
  "note": "选择、填空原题未留存；简答与综合为考场回忆。",
  "groups": [
    {
      "kind": "short",
      "title": "简答题",
      "score": 5,
      "note": "4 × 5 分 · 真题回忆",
      "items": [
        { "q": "大数据的 4V+1C 指什么？", "a": ["Volume 体量大", "Variety 多样"], "cards": ["1-02"] }
      ]
    },
    {
      "kind": "judge",
      "title": "判断改错",
      "score": 2,
      "note": "错要写出改正",
      "items": [
        { "q": "SecondaryNameNode 是 NameNode 的热备。", "wrong": true, "fix": "错。它只做 Checkpoint。", "cards": ["3-12"] }
      ]
    }
  ]
}
```

- `kind`：`choice`（选择题）/ `short`（简答）/ `judge`（判断）/ `essay`（综合）；四类共用 `q`
- `choice` 的题：`options`（≥2 个选项字符串）+ `answer`（正确项下标，整数）+ `explain`（解析）；页面上点选项即时判分并展开解析
- `short` / `essay` 的题：`a` 参考答案，逐条列；判断用 `wrong`（布尔）+ `fix`（改正文本）
- `score`：单题分值，页脚按自评累计总分；选择题与判断题自动计分
- `cards`：可选，关联卡片 id，答案下显示「卡 x-x」跳转；id 不存在会报错
- `note` / `badge`：可选，写来源与是否回忆版
- **只放确有其事的真题**；缺题就写清缺失，不虚构选择/填空题

## 口径冲突 conflicts

```json
{
  "chId": "ch1",
  "topic": "4V+1C",
  "slides": "4V+1C，C 指 Complexity",
  "notes": "第 02 周笔记写成 4V+1V",
  "conclusion": "以课件与考试口径为准",
  "src": "课件 第1章 P5；笔记 第02周"
}
```

对应章节末尾出现橙色「口径提醒」；`chId` 为空时只在页脚计数。

## 校验与构建

```bash
python scripts/check.py --data 云计算/复习资料/云计算/study.data.json
python scripts/build.py --data 云计算/复习资料/云计算/study.data.json --out 云计算/复习资料/云计算/云计算_复习.html
```

`check.py` 会校验：块类型/字段、表格列数、卡片↔小节双向引用、`cardIds` 存在性、SVG 无脚本、图片路径（v1）、考试元信息格式。`build.py` 只注入数据，不改内容。

## 兼容性

- v1 字段（无 `schema` / `summary` / `src` / `secId` / `optional` / `ol`）仍可渲染；模板自动降级。
- v2 新字段全部可选，但建议补齐，否则会失去考试看板、节首结论、出处与双向回链。
