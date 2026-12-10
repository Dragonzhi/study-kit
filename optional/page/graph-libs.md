# 知识图的图形库选型

> 2026-12 结论：知识图的**布局内核用 d3-hierarchy 的 `tree()`**，其余（数据派生、渲染、交互、草稿编辑）仍是本 skill 自己的。写这份文档是为了不再重复调研，也不再把"手写布局算法"当成默认选项。

## 一句话结论

没有一个开源库同时满足「径向 + 跨节点关联线 + 单文件离线 + 中文排版」，但**布局这一块确实不该自己写**——d3 的 `tree()` 就是标准实现，14.8 KB，内联之后页面依旧零外链。

## 逐家判断

### d3-hierarchy（采用，只作布局内核）

- <https://d3js.org/d3-hierarchy>，ISC，v3.1.2，`dist/d3-hierarchy.min.js` 14,828 字节（gzip 约 5.6 KB），零依赖。
- 给的是：`hierarchy()` 建树 + `tree()` 做 tidy tree 布局，`separation(a, b)` 可以按**节点宽度**返回最小间距。同层相邻节点不重叠是它的契约。
- 不给的是：渲染（它只算坐标）、跨节点弧线、折叠展开、编辑、中文换行——这些本来就是产品逻辑，换任何库都得自己接。
- 用它的直接收益：原来"按叶子数切扇区 + 事后 4 轮矩形碰撞松弛"这套组合被整体删掉。旧做法不看节点宽度，宽节点必然挤在一起，靠 `relax()` 硬推，所以旧版默认视图**始终有 8 对节点重叠**。

### simple-mind-map / 思绪思维导图（不采用）

- <https://github.com/wanglin2/mind-map>，MIT，v0.14.0，`dist/simpleMindMap.esm.min.js` 1.6 MB（umd 打包 6.8 MB）。
- 有原生**关联线**（AssociativeLine 插件）和完整编辑器（拖动排序、键盘导航、小地图、导出 md/png），这是它最强的地方。
- 但它 `src/layouts/` 里只有 `LogicalStructure / MindMap / OrganizationStructure / CatalogOrganization / Timeline / VerticalTimeline / Fishbone` 六种布局，**没有径向**。套用它等于放弃径向，而径向是本 skill 明确选的形态。
- 另外：页面体积 661 KB → 约 2.3 MB；配色排版要交给它的主题系统，与 `design.md` 的纸面、无阴影、无渐变冲突；它的数据是 `{data:{text},children}`，还要写一层 chapters→树 的适配，并把"草稿 → 导出 JSON → 贴回 `study.data.json`"改成它的格式。

### ECharts（不采用）

- <https://echarts.apache.org>，Apache-2.0，v5.5.1，`echarts.min.js` 1.03 MB（自定义构建要引 bundler，本仓库脚本保持纯 Python）。
- `series.tree` 支持 `layout: 'radial'`，折叠展开、`roam` 平移缩放、`draggable` 都有，是全表里唯一"开箱即径向"的。
- 但它是 canvas：跨节点关联线只能靠 `convertToPixel` 叠一层 custom 系列，缩放平移时还要跟着重算；没有节点编辑；现有 CSS/图标/lucide sprite 全部用不上，`design.md` 那套字号层级要重做。为了径向付 1 MB 和一套新渲染栈，不划算。

### jsMind / mind-elixir / markmap（不采用）

- 都只做直角树：jsMind 是 `full`/`mind`，mind-elixir 是 `right/left/side/standard`，markmap 是 markmap-lib 解析 markdown 后左右展开。
- 都没有径向，也没有跨节点关联线；引入它们只是把自研布局换成另一种非径向布局，收益为负。

### 自研旧内核（已删）

- 存在的理由只是"当时没查"。删掉的部分是 24 行碰撞松弛 + 约 40 行扇区切分；留下的 `_x/_y` 消费方（渲染、拖拽、编辑、草稿）本来就和算法无关。

## 决策表

| 方案 | 许可 | 体积 | 径向 | 关联线 | 编辑 | 结论 |
|---|---|---|---|---|---|---|
| d3-hierarchy 3.1.2 | ISC | 14.8 KB | ✅ `tree()` + 极坐标 | 自写 | 自写 | **采用：只换布局内核** |
| simple-mind-map 0.14 | MIT | 1.6 MB | ❌ | ✅ 原生 | ✅ 全套 | 放弃径向才考虑 |
| ECharts 5.5.1 | Apache-2.0 | 1.03 MB | ✅ | 需叠 custom | ❌ | 不划算 |
| jsMind / mind-elixir / markmap | BSD / MIT | 60–200 KB | ❌ | ❌ | 部分 | 不采用 |

## 采用方式

- 文件放 `templates/vendor/`，按上游原样落盘，**不裁剪、不改写**；`manifest.json` 记 `version/license/bytes/sha256`。
- 内联由 `scripts/vendor.py --update` 写入模板的 `<!-- vendor:start --> … <!-- vendor:end -->` 之间；`--check` 校验哈希、体积与内联结果一致。**不要手改那段标记区。**
- `scripts/build.py` 会检查标记存在，缺了直接报错。
- 升级步骤：换 `templates/vendor/` 下的文件 → 改 `manifest.json` 的 `version/bytes/sha256` → `python scripts/vendor.py --update` → `--check` → 重建三份数据并截图比对。
- 页面运行时不发任何外部请求（`performance.getEntriesByType('resource')` 只剩浏览器自带的 favicon 请求）。

## 判断纪律

1. **图形能力先查库**：布局、力导向、树、图算法，先确认有没有现成实现，再决定要不要写。
2. **只换内核，不换整栈**：库能给的就用库，产品语义（数据派生、草稿、导出、中文排版）不外包。
3. **不引运行时外链**：任何第三方代码都必须内联，页面离线可用。
4. **不引工具链**：仓库脚本保持纯 Python；需要构建产物的库（bundler 才能产出小包）不作为第一选择。
