# Study Kit

一个学习与复习 skill，把五件事收进一个入口：

| 路径 | 干什么 | 用来解决 |
|---|---|---|
| 破冰 | 短类比 + 失效边界 + 一个迁移问题 | 概念第一次接触全是字 |
| 教学循环 | 预测 → 讲解 → 举例 → 复述 → 评估 → 迁移 | 以为懂了，其实讲不出来 |
| 测验 | 4 题零提示单选 + 判卷 + FSRS 排程 | 没有提取练习 |
| 材料消化 | 课件/PDF/笔记 → 按主题重组的 markdown 讲义 | 上课听懂了，复习没法看 |
| 面板 | 掌握度、到期清单、最弱领域 | 不知道还剩多少没弄明白 |

用户不需要指定用哪条，说一句「教我 XX」「考考我」「这是啥意思」「帮我整理这堆课件」，由 skill 自己路由。

## 讲义默认是 markdown

材料消化的产出是一份按主题重组的 `.md`，加一张题卡表和必要的图。它有四件事是网页做不到的：

- 能全文搜索、能 grep、能 diff
- 改一个定义只改一行，不用动源码
- 能打印、能导进 Anki、能整段丢给任意模型重写
- 复习是反复进入的动作，第 30 次打开时它还是那个速度

图画成 SVG 或 Mermaid 嵌在正文里。**只有读者不动手就看不见那个现象的内容**，才升级成一个独立的小交互件：单文件 html，放 `assets/`，正文链接过去。四条判据和门禁见 `references/visual-form.md`。

整页 HTML 留给「过程本身就是内容」的科目（算法可视化、web 布局、协议状态机）。这类内容确实是做出来比写出来快，但**没有统一模板**：一份讲布局的页面和一份讲进程调度的页面，骨架本来就该不一样。`optional/page/` 里那套五视图流水线是一个历史参考实现，对口就拿去改，不对口就从空文件开始。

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
        └── plan.md               考前推进表
```

课程讲义留在课程目录里：

```
<课程>/复习资料/
  讲义.md          # 主体
  卡片.md          # 题卡表
  assets/          # 需要动手的交互件与图
```

想迁移到另一台机器，整个 `~/.learn/` 拷走即可。

## 结构

```
study-kit/
├── SKILL.md                    路由表 + 硬规则 + 讲义形态
├── references/
│   ├── eli5.md                 破冰的形态规则与三条硬规矩
│   ├── teaching-loop.md        教学五步与反模式
│   ├── quiz-rules.md           零提示出题规则
│   ├── fsrs.md                 FSRS 参数与计算
│   ├── templates.md            学习档案、知识库、推进表的模板
│   ├── materials.md            材料消化七步、讲义骨架、反模式
│   ├── visual-form.md          呈现形态判定：四档、接口约定、门禁
│   ├── source-rules.md         出处格式与课件-笔记口径冲突
│   └── landscape.md            同类工具选型表
├── scripts/
│   └── verify_page.py          单文件页面的静态底线检查
├── optional/
│   └── page/                   整页档历史参考实现（五视图流水线，默认不用）
└── LICENSE
```

## 两个取舍

**破冰与测验方向相反。** 一个降低难度，一个故意加难度。放在同一个包里是有意的：只破冰不测验，理解感会代替掌握；只测验不破冰，第一次接触就卡死。代价是必须有一条硬规矩把它们焊起来：每次破冰之后，点出一个失效边界，再给一个迁移问题。

**markdown 为主，HTML 为辅。** 不是不喜欢做页面，是因为复习是反复进入的动作，而网页是终点：它锁死内容，改一个定义要动源码，发出去还得转存。可视化也不给模板，模板适合重复且同质的产物（学习档案、概念表、题卡），不适合每件都要为内容定型的产物。该固定的是接口和底线，不是长相。

## 许可

教学循环、出题规则、FSRS、模板四份来自 Bhala Srinivash 的 [agent-tutor-skill](https://github.com/Bhala-Srinivash/agent-tutor-skill)（MIT），做了中文化与课程跟学扩展。

破冰规则、材料消化流程、呈现形态判定为本包新增，同样以 MIT 释出。

`optional/page/` 里的第三方库许可见 [NOTICE.md](NOTICE.md)。
