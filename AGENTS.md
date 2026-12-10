# AGENTS.md — study-kit 维护指南

> 使用这个 skill（教学、测验、做讲义）读 [SKILL.md](SKILL.md)；修改这个 skill 读本文。

## 一、职责边界

| 路径 | 职责 | 改动注意 |
|---|---|---|
| `SKILL.md` | 路由、硬规则、讲义形态四档 | 改路由/硬规则时同步 README 与 references |
| `references/materials.md` | 材料消化七步与讲义骨架 | 与 SKILL.md 的交付形态一致 |
| `references/visual-form.md` | 呈现形态判定、接口约定、门禁 | 这是「要不要做网页」的唯一裁量处 |
| `references/eli5.md` | 破冰三条硬规矩 | 硬规矩不可删改，只能补例 |
| `references/templates.md` | 学习档案/知识库/推进表模板 | 只放同质文件模板，不放页面模板 |
| `scripts/verify_page.py` | 单页面的静态底线（外链、viewport、体积） | 只做静态能判死的，别假装验过渲染 |
| `optional/page/` | 整页档历史参考实现（五视图流水线） | 独立子目录，改动不影响默认路径 |

- 仓库只放**通用能力**：不放某门课的讲义、卡片表、课件、`~/.learn` 学习记录。
- 课程产物留在 `{课程}/复习资料/`，本仓库不带任何课程数据。

## 二、默认路径与可选路径

**默认交付是 markdown。** 任何改动都不能把「做网页」重新变成默认动作。

- prose → 静态图 → 小型交互件 → 整页，四档只在 `visual-form.md` 的三条判据都满足时才升档
- 新增「页面能力」前先问：这是不是模板在替内容做决定
- `optional/page/` 是参考实现不是标准答案。改它的时候，不要顺手把 SKILL.md 的默认路径改成走它

## 三、改动流程

1. 先读相关 reference。形态规则只有 `visual-form.md` 一处，别在多处重复定义口径。
2. 改 `verify_page.py` 后拿一个真实页面跑一遍：

   ```bash
   python scripts/verify_page.py path/to/page.html
   ```

   期望能同时给出「通过」与「未检查项」两类输出，不许只说通过。

3. 改 `optional/page/` 下的东西，在那里面自测：

   ```bash
   cd optional/page
   python scripts/check.py --data examples/sample.data.json
   python scripts/build.py --data examples/sample.data.json --out /tmp/sample.html
   python scripts/icons.py --check
   python scripts/vendor.py --check
   ```

4. 文档同步：`SKILL.md` 的四档表、`references/materials.md` 第 7 步、`references/visual-form.md` 三处口径要一致；README「结构」要反映真实目录。
5. 提交前 `git status --short`，确认没有 `__pycache__`、临时 HTML、个人绝对路径。

## 四、版本控制

- 分支 `main`，remote 为 `github.com/Dragonzhi/study-kit`。
- 提交信息用 `type: 摘要`，type 取 `feat|fix|docs|refactor|chore`，正文列要点。
- 一次提交只做一件事；结构迁移与内容修正分开。
- `.gitignore` 已忽略 `__pycache__/`、`*.py[cod]`、`.venv/`、`dist/`、`build/`、`_work/`、编辑器与系统文件；不要用 `git add -f` 绕过。
- 不提交：`~/.learn/`、任何 `session.json` / `config.json` / token、课程原始课件与讲义产物。

## 五、分发

- 整个目录可直接拷到 `~/.claude/skills/study-kit` 或 `~/.hanako/skills/study-kit`；`.git` 可留可删。
- 发版前确认：路由表与 references 一致、`verify_page.py` 能跑、README 结构与实际目录一致。
