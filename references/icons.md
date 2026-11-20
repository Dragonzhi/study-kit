# 图标规范（v3）

UI 图标是路标，不是装饰。复习页的图标统一来自 **Lucide**，经 **better-icons** 检索；生成后内联进模板，页面仍然是无外部依赖的单文件。

## 1. 来源与禁令

- UI 图标只用 `lucide` 集合：`better-icons search ... --prefix lucide`、`better-icons get lucide:<name>`。
- **禁止**手绘 UI SVG、emoji、Unicode 字符图标（`→` `←` `×` `▾` 等）。键盘提示用 `<kbd>`，不要用图标。
- **品牌 Logo** 可放宽到其他集合（如 `simple-icons`），但必须作为独立资源处理；不要混进 UI sprite，也不要为了 Logo 引入多套风格。
- **内容示意图**（`svg` 块，720 基准的分层/流程/寻址图）不是 UI 图标，继续手写；进度环是图表，保留。
- 一个动作一个图标；同一语义全站统一（搜索、关闭、翻页、打印、更多）。

## 2. 技术形态

- sprite 在 `templates/study.html` 的 `<!-- icons:start -->` / `<!-- icons:end -->` 之间，由 `scripts/icons.py` 生成。
- 每个图标是一个 `<symbol id="i-name" viewBox="0 0 24 24">`；页面里用：

  ```html
  <svg class="icon" aria-hidden="true" focusable="false"><use href="#i-search"></use></svg>
  ```

- 清单在 `templates/icons.json`：`icons` 是全量，`dynamic` 是 `chapters[].icon` 数据引用的图标。
- 不引 CDN、icon font、外链 SVG；生成后的页面离线可用。
- 生成脚本会把 better-icons 输出的 `fill="currentColor"` 归一化为 `fill="none"`；**不要绕过脚本直接贴 CLI 输出**，否则部分多元素图标会变成实心块。

## 3. 尺寸、描边与颜色

| 场景 | 尺寸 | 说明 |
|---|---|---|
| 视图 tab | 16px（移动端 15px） | 文字前，gap 6px |
| 工具按钮 | 14–15px | 搜索 15px，菜单/重置 14px |
| 行内链接 / 按钮 | 12–13px | 「问 AI」12px，微课底部 13px |
| 章图标 | 17px（侧栏 14px） | 与章标题同色系 |
| 品牌 mark | 18–20px | 只在品牌场景 |

- `stroke-width:2`、`stroke-linecap:round`、`stroke-linejoin:round`、`fill:none`。
- 颜色一律 `currentColor`：默认 `--muted/--faint`，hover `--ink`，选中 `--brand`。不要给图标单独上彩色。
- 图标与文字间距 4–8px；图标不参与文字基线时用 flex 居中，不要用 `vertical-align` 硬调。

## 4. 放哪里

**放**：视图 tab、全局搜索、打印、更多菜单、重置、上一章/下一章、关闭、闪卡显示答案/评分、微课前后屏、章图标、首页右栏标题、考试条。

**不放**：正文段落、每个节标题、每个 tag、每条出处、表格表头、每个正文链接。图标是路标，不是花纹；一屏可见图标控制在 20 个左右。

章节图标用 `chapters[].icon`（Lucide 名，如 `cloud` / `database`），6 章各一枚；缺省 `book-open`，未知名称运行时回退 `book-open`，`check.py` 会给 warning。

## 5. 可访问性与打印

- 装饰图标：`aria-hidden="true"` + `focusable="false"`。
- 纯图标按钮：必须 `aria-label` + `title`；不要用图标替代主标签（导航 tab 保留中文）。
- 不要只靠颜色传达状态：自测正确/错误同时给图标 + 文字；掌握状态仍用颜色 + 文案。
- 打印隐藏 `.icon`；打印区不渲染交互按钮。
- 图标不进入 tab 顺序；focus ring 落在按钮/链接上。

## 6. 维护

```powershell
python scripts\icons.py --search "database"               # 找候选 lucide 名
python scripts\icons.py --add cloud                      # 写入清单并重新生成
python scripts\icons.py --update                         # 重新拉取全部图标
python scripts\icons.py --check                          # 不联网校验清单/sprite/引用
```

- 改清单后必须跑 `--update`；sprite 与清单不一致时 `--check` 退出 2。
- 不要手改 sprite；不要提交散装下载的 SVG。
- 许可：Lucide 为 ISC，见 `NOTICE.md`。
