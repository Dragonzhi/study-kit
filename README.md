# Study Kit

一个学习与复习 skill，把五件事收进一个入口：

| 路径 | 干什么 | 用来解决 |
|---|---|---|
| 破冰 | 一张大图少字的图解 + 类比的失效边界 | 概念第一次接触时全是字 |
| 教学循环 | 讲解 → 举例 → 复述 → 评估 → 迁移 | 以为懂了，其实讲不出来 |
| 测验 | 4 题零提示单选 + 判卷 + 排程 | 没有提取练习 |
| 材料消化 | 课件/PDF/笔记 → 按主题重组的讲义 | 上课听懂了，复习没法看 |
| 面板 | 掌握度、到期清单、最弱领域 | 不知道还剩多少没弄明白 |

用户不需要指定用哪条，说一句「教我 XX」「考考我」「这是啥意思」「帮我整理这堆课件」，由 skill 自己路由。

复习页 v3 是五视图：总览（考试看板 + 章行 + 真题命中）、讲义（一句话结论 + **首屏结构树/章导图 + 3–5 条要点** + 人话块 + 交互舞台 + 考场口径折叠 + 出处 + 本节卡片/微课）、卡片（列表 + 闪卡 + 未掌握/模糊/已掌握 + 导出导入）、微课（接回讲义）、**知识图**（径向树：课程 → 章 → 节 → 手工拆的更细一层，跨章关联画弧、hover 聚焦一行、点节点进讲义；可轻量编辑——改名/加子节点/删除/连线/微调位置，草稿存本地，导出 JSON 贴回数据才固化），外加考试条里的「真题演练」（选择题/简答/综合/判断改错 + 自评，支持多套卷切换）。讲义与微课都能放**会生长的横向导图**（整章骨架、节点跳小节）、**节级竖树**（层级拆解、可折叠、手机不横滚）、**分步流转动画（`flow`）**、**状态切换实验（`state`）**、**首屏要点（`points`）**与**红笔圈画**（圈/框/下划线 + 引线便签，按文字锚点定位，换屏宽不跑位）；对比一律一张表（两个对象也是），长段落与考场口径自动收进底部折叠区（章首可一键全展）。生成前先问一句「速通还是精读」：速通只标有真题依据的考点（A＝原卷、B＝回忆版）并给难点配人话类比，精读则全量覆盖。支持 `#/doc/ch5/ch5-7` 深链、`⌘K` 全站搜索、A4 打印（本章/全书/速查），移动端表格自动转卡片。

UI 图标统一来自 Lucide，经 better-icons 检索后内联成 sprite；禁止手绘 UI SVG/emoji，品牌 Logo 例外。

## 安装

### Claude Code

```bash
# Windows（PowerShell）
mkdir -p "$env:USERPROFILE\.claude\skills"
xcopy /E /I study-kit "$env:USERPROFILE\.claude\skills\study-kit"

# macOS / Linux
mkdir -p ~/.claude/skills
cp -r study-kit ~/.claude/skills/
```

装完在会话里说「教我 xxx」就会触发。想确认是否识别到，可以问「你现在有哪些 skill」。

复制时排除 `.git`（macOS 的 `cp -r` 会带上）；仓库只保留本地历史。

### Hana

放进 `~/.hanako/skills/study-kit/`，重启会话生效。

如果之前装过 `tutor`，可以卸掉，study-kit 包含它的教学循环、出题规则、FSRS 排程，并且补了破冰与材料消化两条路。

### Codex CLI / 其他只用 AGENTS.md 的 harness

没有 skills 目录的话，在项目根目录的 `AGENTS.md` 里加一行指向本文件：

```markdown
学习类任务先读 ~/.claude/skills/study-kit/SKILL.md，按其中的路由执行。
```

## 数据

学习记录存在 `~/.learn/`，不放在 skill 目录里，所以更新 skill 不会丢进度。

```
~/.learn/
├── profile.md                学习偏好，跨科目共用
└── topics/
    └── {主题}/
        ├── knowledge-base.md     概念地图 + FSRS 排程 + 会话日志
        ├── concepts/{领域}.md    分领域追踪 + 错误笔记
        └── materials/            讲义与抽取物
```

想迁移到另一台机器，整个 `~/.learn/` 拷走即可。

## 结构

```
study-kit/
├── SKILL.md                    路由表 + 核心规则
├── references/
│   ├── eli5.md                 破冰的形态规则与三条硬规矩
│   ├── teaching-loop.md        教学五步与反模式
│   ├── quiz-rules.md           零提示出题规则
│   ├── fsrs.md                 FSRS 参数与计算
│   ├── templates.md            三份学习文件 + 考前推进表的模板
│   ├── materials.md            材料消化与讲义生成流程
│   ├── landscape.md            同类学习工具的选型决策表
│   ├── graph-libs.md           知识图图形库选型（布局内核 d3-hierarchy）
│   ├── data-model.md           复习页数据契约（讲义/卡片/微课）
│   ├── design.md               复习页视觉规范（版心/字号/色板/组件）
│   ├── icons.md                UI 图标来源、sprite 与维护
│   ├── style.md                复习页交互与结构规范
│   └── source-rules.md         出处格式与课件-笔记口径冲突
├── templates/
│   ├── icons.json              图标清单（Lucide）
│   ├── vendor/                 第三方库原样落盘（manifest + 许可 + js）
│   └── study.html              五视图单文件模板（v3，含 sprite 与 vendor 区块）
├── scripts/
│   ├── check.py                校验 study.data.json
│   ├── icons.py                生成/校验图标 sprite
│   ├── vendor.py               生成/校验第三方库内联区块
│   └── build.py                JSON 注入模板，产出 HTML
├── examples/
│   └── sample.data.json        最小可运行样例
├── NOTICE.md                   第三方许可（Lucide ISC）
└── LICENSE
```

## 图标

- UI 图标只用 Lucide：`better-icons search "..." --prefix lucide` 选名，`get lucide:<name>` 取 SVG；不手绘、不用 emoji。
- 图标清单在 `templates/icons.json`，sprite 由 `scripts/icons.py` 生成并内联在 `study.html`；页面不联网。
- 维护命令：

  ```powershell
  python scripts\icons.py --search "database"
  python scripts\icons.py --add cloud
  python scripts\icons.py --update
  python scripts\icons.py --check
  ```

- 品牌 Logo 可放宽到其他集合；内容示意图（`svg` 块）不算 UI 图标。

## 设计上的一个取舍

破冰和测验在认知科学上是相反的：一个降低难度，一个故意加难度。

放在同一个包里是有意的。只破冰不测验，理解感会代替掌握；只测验不破冰，第一次接触就卡死。

代价是必须有一条硬规矩把它们焊起来：**每次破冰之后，点出一个失效边界，再给一个迁移问题。** 这条写进了 SKILL.md，是这套东西能不能用的关键。

## 许可

教学循环、出题规则、FSRS、模板四份来自 Bhala Srinivash 的 [agent-tutor-skill](https://github.com/Bhala-Srinivash/agent-tutor-skill)（MIT），做了中文化与课程跟学扩展。

破冰规则与材料消化流程为本包新增，同样以 MIT 释出。

UI 图标来自 [Lucide](https://lucide.dev)（ISC），版权与许可见 [NOTICE.md](NOTICE.md)。
