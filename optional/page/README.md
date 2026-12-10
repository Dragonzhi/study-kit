# optional/page · 整页档参考实现

这里放着一套**历史实现**：`study.data.json` → `build.py` → 单文件 HTML 五视图（总览 / 讲义 / 卡片 / 微课 / 知识图），含 Lucide 图标 sprite、d3-hierarchy 径向导图、`check.py` 数据契约校验。

**它不是默认路径。** study-kit 的讲义默认是 markdown，页面只在下面这种情形才出现：

> 过程本身就是内容。算法每一步、web 布局随窗口变形、协议状态机在故障下怎么走。这类内容写出来不如做出来。

而且即便是这类内容，也没有规定必须用这一套。判断标准只有一条：读者能不能顺着现象走。讲布局的页面和讲进程调度的页面，骨架本来就该不一样。

## 什么时候值得拿它改

- 一门课整学期都要反复进，需要一个入口把讲义、卡片、真题装在一起
- 有明确的真题命中清单，需要「只看真题」这类筛选
- 需要闪卡自测与进度存档，而且不想跳去 Anki

## 什么时候别用

- 只是整理一周课件。markdown 更快，而且能改
- 科目标的是文字关系（定义、因果、对比）。页面壳会把注意力从内容挪到壳上
- 你只想让 agent 发挥。让 agent 从空文件写一个只讲这件事的页面，比把内容塞进别人定的骨架容易

## 用法（沿用旧约定）

```bash
cd optional/page
python scripts/check.py --data examples/sample.data.json
python scripts/build.py --data examples/sample.data.json --out /tmp/sample.html
python scripts/icons.py --check
python scripts/vendor.py --check
```

## 文件

| 文件 | 内容 |
|---|---|
| `data-model.md` | 数据契约（schema 2） |
| `design.md` | 视觉规范（版心/字号/色板/组件） |
| `style.md` | 交互与结构规范 |
| `icons.md` | 图标来源与 sprite 维护 |
| `graph-libs.md` | 图形库选型（布局内核 d3-hierarchy） |
| `templates/study.html` | 五视图单文件模板 |
| `scripts/` | build / check / icons / vendor |
| `examples/sample.data.json` | 最小可运行样例 |

`templates/vendor/` 里的 d3-hierarchy 与 Lucide 许可见仓库根目录 `NOTICE.md`。
