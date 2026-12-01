# AGENTS.md — study-kit 维护指南

> 这是 study-kit skill 的**独立本地 git 仓库**（分支 `main`，无 remote）。
> 工作区根目录 `云课堂总结/` 不是 git 仓库。
> 使用这个 skill（教学、测验、做复习页）读 [SKILL.md](SKILL.md)；修改这个 skill 读本文。

## 一、职责边界

| 路径 | 职责 | 改动注意 |
|---|---|---|
| `SKILL.md` | 路由、硬规则、复习页规格摘要 | 改路由/硬规则时同步 README 与 references |
| `references/` | 每条路的细节规范 | 与 SKILL.md 的硬规则保持一致 |
| `scripts/check.py` | schema 1/2 校验 | 改校验规则先补样例，再改实现 |
| `scripts/build.py` | 注入数据，产出单文件 HTML | 保持 `__STUDY_DATA__` / `__STUDY_TITLE__` 契约 |
| `templates/study.html` | 五视图页面模板（v3，含 sprite） | 改视觉先看 `references/design.md` |
| `templates/icons.json` | UI 图标清单（Lucide） | 改完跑 `scripts/icons.py --update` |
| `scripts/icons.py` | 生成/校验图标 sprite | 不要手改 `<!-- icons:start/end -->` |
| `templates/vendor/` | 第三方库原样落盘（`manifest.json` + 许可 + js） | 不裁剪不改写；取用理由见 `references/graph-libs.md` |
| `scripts/vendor.py` | 生成/校验第三方库内联区块 | 不要手改 `<!-- vendor:start/end -->` |
| `examples/sample.data.json` | 最小可运行样例 | 改 schema 必须让它继续 0 error |

- 仓库只放**通用能力**：不放某门课的 `study.data.json`、复习页 HTML、课件、`~/.learn` 学习记录。
- 课程产物留在 `{课程}/复习资料/{课程}/`，用本仓库的脚本处理。

## 二、改动流程

1. 先读 `references/data-model.md` 和相关 reference。数据契约变更要同时改 `check.py`、`data-model.md`、`examples/sample.data.json`。
2. 改模板/脚本后，跑样例校验与构建：

   ```powershell
   python scripts\check.py --data examples\sample.data.json
   python scripts\icons.py --check
   python scripts\vendor.py --check
   python scripts\build.py --data examples\sample.data.json --out "$env:TEMP\study-sample.html"
   ```

   期望 `check.py` 退出码 0、无 error；build 能产出 HTML 且体积正常。
3. 有课程页受影响时，再跑对应课程数据（路径按实际课程调整）：

   ```powershell
   python scripts\check.py --data ..\..\..\云计算\复习资料\云计算\study.data.json
   ```

4. 文档同步：SKILL.md「复习页规格」与 `references/data-model.md`、`design.md`、`style.md`、`icons.md` 五处口径要一致；图形库的取舍写进 `references/graph-libs.md`；README「结构」要反映真实目录。
5. 提交前 `git status --short`，确认没有 `__pycache__`、临时 HTML、个人绝对路径。

## 三、版本控制

- 只做本地提交，**不添加 remote、不 push**；默认不公开。
- 分支 `main`；提交信息用 `type: 摘要`，type 取 `feat|fix|docs|refactor|chore`，正文列要点。
- 一次提交只做一件事；模板改版与内容修正分开。
- 图标改动必须同时提交 `templates/icons.json` 与 `study.html` 的 sprite；不要只改一处。
- `.gitignore` 已忽略 `__pycache__/`、`*.py[cod]`、`.venv/`、`dist/`、`build/`、`_work/`、编辑器与系统文件；不要用 `git add -f` 绕过。
- 不提交：`~/.learn/`、任何 `session.json` / `config.json` / token、课程原始课件与复习页产物。

## 四、分发

- 整个目录可直接拷到 `~/.claude/skills/study-kit` 或 `~/.hanako/skills/study-kit`；`.git` 可留可删。
- 发版前确认：样例 0 error、模板能构建、README/SKILL.md 的视图描述是 v3 五视图。
