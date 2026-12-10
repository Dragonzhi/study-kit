# 数据契约 study.data.json（schema 2）

一个文件描述一整门课。五个视图共用它；v1 数据仍可渲染，v2 字段可选、渐进增强。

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
  "graph": {
    "root": "云计算",
    "caption": "中心是课程，一圈是章，外圈是节；虚线弧是跨章关联。",
    "depth": 2,
    "links": [{ "from": "ch3-3", "to": "ch4-1", "label": "数据本地性" }]
  },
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
| `graph` | 否 | 知识图配置：节点从 `chapters` 自动派生，这里只写根名、层级与跨章关联；见下 |
| `papers` | 否 | 真题演练；数组，**可放多套卷**，每套卷首页一个入口，卷内可切换 |
| `conflicts` | 否 | 课件与笔记口径差异台账 |
| `footer` | 否 | 页脚说明 |

## 知识图 graph（可选）

节点分两种：**派生节点**（从 `chapters` 自动生成，不用写）和**手工节点**（`graph.nodes`，用来把一节再拆成阶段、要点）。这里没写的层级由派生提供，写了的按 `nodes` 挂。

| 字段 | 必填 | 说明 |
|---|---|---|
| `root` | 否 | 中心节点文字；缺省用 `course` |
| `caption` | 否 | 图注，一句话；>60 字会警告 |
| `depth` | 否 | 默认展开到第几层，2–6，缺省 2（章 + 节）。超出的层级默认折叠，点节点展开 |
| `showCards` | 否 | `true` 时把考点卡片也派生进来（默认关，143 张卡会撑爆画布） |
| `nodes[]` | 否 | **手工节点**：`{id, p, label, note?, sec?}`。`p` 指向章/节/卡/另一个手工节点，所以层数不设 3 层上限 |
| `links[]` | 否 | 跨节点关联：`{from, to, label?}`；两端可写任意已存在的节点 id |
| `labels{}` | 否 | 覆盖派生节点的显示文字：`{"ch4-3": "MapTask 五阶段"}`，不改原章节标题 |
| `hide[]` | 否 | 隐藏派生的章或节（连同子树） |

派生规则：

- 中心 → 章（id = `ch.id`）→ 节（id = `sec.id`）→ 卡片（`showCards: true` 时才派生，id = `card.id`）
- 手工节点的 `id` 不能与派生 id 撞（校验会报）；`note` 渲染成节点下方 10px 小字
- `sec` 写小节 id 时，点该节点直接跳讲义

折叠规则（三级优先）：

1. `localStorage` 里显式折叠过 → 折叠
2. 显式展开过 → 展开
3. 都没记录 → 子节点层 > `depth` 就折叠

折叠的节点右上角有蓝点，点了展开；「全部展开 / 全部折叠」按钮批量改这两份记录。

校验（`check.py`）：

- `nodes[].id` 为空、重复、以 `__` 开头、与派生 id 撞 → **error**
- `nodes[].p` 不存在、父指针成环、层级 >9 → **error**
- `labels` / `hide` 引用未知节点 → **error**
- `links` 两端不存在或自连 → **error**；重复关联、`label` >10 字 → warning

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
  "map": { "root": "云计算", "caption": "章级横图，放章首", "nodes": [{ "id": "a", "p": "__root", "label": "是什么", "sec": "ch1-1" }] },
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
- `map`：可选，章级横向导图，渲染在章首工具栏之后；节点 schema 同 `map` 块，`sec` 可跨章跳转。整门课的总览图仍放第一章第一节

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
    { "t": "svg", "x": "<svg viewBox='0 0 720 330'>…</svg>", "caption": "图注" },
    { "t": "map", "root": "云计算", "nodes": [{ "id": "a", "p": "__root", "label": "怎么存", "sec": "ch3-3" }] },
    { "t": "tree", "root": "MapReduce", "open": 1, "nodes": [{ "id": "map", "p": "__root", "label": "Map 阶段", "note": "MapTask", "sec": "ch4-3" }] },
    { "t": "points", "items": ["Map 拆、Reduce 合", "Shuffle 按 key 归并", "同 key 进同一个 Reduce"] }
  ],
  "marks": [
    { "find": "先写 HLog 并落盘", "shape": "box", "note": "顺序反了就丢数据" }
  ]
}
```

| 字段 | 必填 | 说明 |
|---|---|---|
| `summary` | 建议 | 一句话结论，节首高亮显示；建议 ≤ 48 字 |
| `src` | 建议 | 本节出处，节末小字；`课件 第5章 P77 · 笔记 第08周` |
| `cardIds` | 建议 | 本节对应的卡片 id；用于「本节 N 张卡」与双向回链 |
| `blocks` | 是 | 非空块数组 |

**首屏预算**：`summary` + 首屏可见文字块（`intuition` / `points` / `lead` 块）合计 ≤ 260 字；图、表、舞台内文字不计。首屏固定为「一句话结论 + 一个结构（tree / map / flow / state / lead 表）+ 3–5 条要点」，其余长段落自动进折叠区。单段 `p` ≤ 140 字。

### 块类型

| t | 必填 | 用途 |
|---|---|---|
| `p` | `x` | 正文段落 |
| `ul` | `items[]` | 无序清单 |
| `ol` | `items[]` | 有序步骤（流程题优先） |
| `table` | `head[]`, `rows[][]` | 对比表；列数必须一致。**两个及以上并列对象横向对比，首选表格**，加 `"lead": true` 留在首屏 |
| `kv` | `items[{k,v}]` | 术语—释义 |
| `def` | `term`, `x` | 定义框 |
| `quote` | `x` | 老师原话（必须来自笔记原文） |
| `trap` | `x` | 易错提醒 |
| `exam` | `tag`, `x` | 考点提示；tag ∈ 必背/对比/机制/应用/易错/计算 |
| `intuition` | `x` | **人话**：一个类比讲清难点，渲染成米色块。只给真难的地方写，一节最多一条 |
| `svg` | `x` | 手写内联 SVG；唯一允许原始 HTML 的块；可带 `caption` |
| `img` | `src`, `caption` | 位图；`src` 为相对路径，禁止外链 |
| `map` | `root`, `nodes[]` | **横向思维导图**：整章/整门课总览，自动布局 + 逐层生长。见下 |
| `tree` | `root`, `nodes[]`, `open` | **节级竖树**：层级拆解，缩进 + 折叠，手机不横滚。见下 |
| `points` | `items[]` | **首屏要点**：3–5 条、每条 ≤ 20 字，两列网格；无条件留在首屏。见下 |
| `flow` | `nodes[]`, `modes[]`/`steps[]` | **分步流转动画**：声明节点网格与步进连线，圆点沿线飞行，标签固定在连线上。见下 |
| `state` | `modes[]` | **同一对象的状态切换**：2–5 档模式切换；两个以上并列对象改用 `table`。见下 |
| `marks` | `find`, `shape`, `note` | **圈画注记**（小节级字段，不是块）：圈/框/下划线 + 引线便签。见下 |

文本只支持 `**粗体**`、`[[术语]]`、```code``` 三个行内标记；其余转义。表格在手机端转成「行标签 + label—value」卡片，第一列当卡片标题。

**两层渐进披露的触发条件**：小节含 `tree` / `map` / `flow` / `state`，或含标了 `"lead": true` 的 `table`。触发后首屏只留 `intuition`、`tree` / `map`、舞台、`points`、`lead` 表与标 `lead` 的块，其余长段落、定义、表格自动收进底部「考场完整口径与细节」折叠区。其它块加 `"lead": true` 也可强制留在首屏；加 `"fold": true` 则相反，强制收进折叠区（例如把旧 `flow` 留作「动画演示」）。

### 分步流转动画 flow

专治机制、协议、读写路径类知识：只写节点网格坐标与每一步的连线/状态，不手写 SVG 坐标。

```json
{
  "t": "flow",
  "title": "HBase 三层寻址路径",
  "nodes": [
    { "id": "cli", "label": "Client", "sub": "客户端", "col": 0, "row": 0 },
    { "id": "zk", "label": "ZooKeeper", "col": 1, "row": 0 }
  ],
  "modes": [
    {
      "id": "read",
      "label": "读路径",
      "steps": [
        {
          "caption": "第 1 步：先问 ZooKeeper 拿入口位置。",
          "active": ["cli", "zk"],
          "states": { "zk": { "text": "返回入口", "tone": "ok" } },
          "edges": [{ "from": "cli", "to": "zk", "label": "RPC", "tone": "brand" }]
        }
      ]
    }
  ]
}
```

- `nodes[]`：`id`（英文/数字）、`label`（建议 ≤ 8 字）、`sub`（可选副标题）、`col` / `row`（非负整数网格位置，缺省按索引排单行）。两个节点不能落在同一格，否则盒子会叠在一起，`check.py` 直接报错。
- `modes[]` 或简写 `steps[]`：支持多模式切换（如「写文件 / 读文件」）；单模式可直接写顶层 `steps[]`。
- `steps[]`：`caption`（必填，建议 ≤ 28 字）、`active[]`（高亮节点 id）、`states`（节点状态牌，值为字符串或 `{text, tone}`）、`edges[]`（`from`、`to`、可选 `label` 与 `tone ∈ brand|ok|hot|danger`）。
- **连线标签 ≤ 3 个汉字**（英文约 6 个字符）；标签固定在连线中点上方，不塞进飞行圆点；完整解释放 `caption`。
- **长边不穿节点**：同排隔列或跨行的边会先按默认走法试画，碰到别的节点盒就自动绕到行间或网格下方的通道；同一 step 内的 `A→B` / `B→A` 各占一条通道。不要为了连线把节点硬塞成相邻列。
- 每步飞行 0.8–1.4 秒 + 1.5 秒停留；播放可暂停，另有「慢放」；离开视口自动停。

### 状态切换/谱系 state

只用于**同一个对象**在不同条件或状态下的变化：CAP 断网、W/R 组合、副本数变化、一致性五档这类「拨动一个开关看结果」的实验。

**并列对象（A vs B、A vs B vs C）都不要用 state**。IaaS/PaaS/SaaS、公有/私有/混合、行存/列存/列族、四类 NoSQL、三家厂商、三种虚拟化实现——一律用 `table` 一屏看全，并给表加 `"lead": true` 留在首屏。两个对象也做两列表，不要翻页；拆成多次点击，对照既不能横看，也不能打印。

```json
{
  "t": "state",
  "title": "CAP 拉闸实验",
  "defaultMode": "cp",
  "modes": [
    {
      "id": "cp",
      "label": "断网 · CP",
      "badge": "停服保一致",
      "tone": "danger",
      "caption": "CP：宁可拒绝服务，绝不返回旧余额。",
      "items": [
        { "id": "n1", "title": "节点 1", "value": "¥200", "tone": "brand" },
        { "id": "n2", "title": "节点 2", "value": "拒绝服务", "tone": "danger" }
      ],
      "links": [{ "from": "n1", "to": "n2", "broken": true, "label": "分区 P" }]
    }
  ]
}
```

- `modes[]`：至少 2 档；`label`、`caption`（建议 ≤ 28 字）、可选 `badge` 与 `tone`（`brand/ok/hot/danger`）。
- `items[]`：`title`、`value`、可选 `sub` 与 `tone`；存在 `links` 时每项需带唯一 `id`。
- `links[]`（可选）：带 `links` 时渲染横向因果链路图（`broken: true` 自动画红色断线与拦截粒子）；省略 `links` 时渲染大字状态泡泡网格。

### 思维导图 map

```json
{
  "t": "map",
  "root": "分布式存储",
  "caption": "四个问题：存什么、怎么一致、怎么组织、坏了怎么办",
  "nodes": [
    { "id": "what", "p": "__root", "label": "存什么", "note": "三种形态" },
    { "id": "file", "p": "what", "label": "文件：HDFS", "sec": "ch3-3" },
    { "id": "table", "p": "what", "label": "表：HBase", "sec": "ch5-6" }
  ]
}
```

- `root`：根节点文字；`nodes[].p` 写 `"__root"` 挂到根上
- `p`：父节点 id；层级越深越靠右，**不写坐标**，布局由渲染层按字宽算
- `note`：可选，节点第二行小字；有 note 的节点更高
- `sec`：可选，点击跳到该讲义小节；**必须是真实存在的小节 id**，否则 `check.py` 报错
- `caption`：可选，图注（也可写 `title`）
- 只用来表达**骨架与归属**（这章分几块、各自落在哪节）；流程、时序、拓扑仍用 `svg`
- 全课导图放第一章第一节；章导图写成 `chapter.map`（渲染在章首），不再塞进第一节；一节最多一张，节点 8–16 个

### 节级竖树 tree

一节的层级拆解：MapReduce → 5 阶段 → MapTask / ReduceTask。复用 `map` 的节点 schema，但竖着长、天然不横滚。

```json
{
  "t": "tree",
  "root": "MapReduce",
  "open": 1,
  "nodes": [
    { "id": "map", "p": "__root", "label": "Map 阶段", "note": "MapTask" },
    { "id": "buf", "p": "map", "label": "环形缓冲区", "note": "100MB / 80%", "sec": "ch4-3" }
  ]
}
```

- `nodes[]`：`id / p / label / note / sec`，与 `map` 完全一致；`p` 不存在或成环时挂回根，不丢节点
- `open`：默认展开层数（根 = 第 1 层）；如 `open: 1` 只显示根 + 第一层，其余收进「展开 N 项明细」
- 节点 5–20 个，层级 ≤ 4；`label` 建议 ≤ 10 个汉字，`note` ≤ 14 个；`sec` 必须真实存在
- 竖向缩进 + 导轨；行内 `sec` 可点跳小节；进视口逐行淡入，可「重播」；打印自动展开全部
- **一个结构焦点**：一节里 tree / map / flow / state / lead 表只选一个，别堆

### 首屏要点 points

```json
{ "t": "points", "items": ["Split 按块切，一片一个 MapTask", "Shuffle 按 key 分区、排序、分组", "同 key 必进同一个 Reduce"] }
```

- 3–5 条，每条 ≤ 20 字；渲染成两列网格（手机单列），主色小圆点
- `points` **无条件留在首屏**，和 `summary`、`intuition` 一起计入首屏字数预算（≤ 260 字）
- 只写「会考又容易漏」的数字、顺序、边界；不要把段落拆成 bullet

### 圈画注记 marks

小节与微课屏幕都可写 `marks`，渲染成老师红笔：圈、框、下划线 + 一句引线便签。

```json
"marks": [
  { "find": "先写 HLog（预写式日志）并落盘", "shape": "box", "note": "顺序反了就丢数据" },
  { "find": "再写 MemStore 缓存", "shape": "underline", "note": "第二步" }
]
```

- `find`：**正文里真实出现的一段纯文本**，按第一个匹配处圈画；必须落在同一个文本节点里，别跨 `**粗体**`、`[[术语]]` 的边界
- `shape`：`circle`（默认）/ `box` / `underline`
- `note`：可选，便签文字，建议 ≤ 20 字；会自动选右/左/下方并画引线
- 一节最多 3 处；只圈「顺序、数字、边界」这类一眼看不出、又真会考的点
- **锚点必须在首屏一直可见的正文里**：有 tree / map / 舞台 / `lead` 表的小节，别锚进会被折叠的段落；`fold: true` 的块、`flow` 步骤字幕、`state` 模式内容、树/图节点文字都不能当锚点。校验器会直接报错
- 坐标在渲染后测量，换字体/换屏宽/手机单列都不会错位；跨行锚句按行分段画，窗口缩放会重绘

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
- `flow`：可选，一屏一个分步流转动画舞台，结构同 `flow` 块
- `state`：可选，一屏一个状态切换舞台，结构同 `state` 块
- `map`：可选，一屏一张导图，结构同 `map` 块；用「导图屏」搭骨架，再用文字屏讲一层
- `marks`：可选，圈画该屏正文，结构同小节 `marks`；锚点必须在 `title` 或 `body` 文本里
- 当屏带有 `flow` / `state` / `map` / `quiz` 时，`body` 可省略或写 1–2 句短引导；禁止连续 ≥ 3 屏纯文字
- 只给 1–3 个难点章写，一节课 8–15 屏；**一节好微课的骨架通常是：场景 → 导图 → 交互动画 → 小结/自测**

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
