# -*- coding: utf-8 -*-
"""把 study.data.json 注入单文件模板，产出可直接双击打开的复习页 HTML。

用法：
    python build.py --data 云计算/study.data.json --out 云计算/云计算_复习.html
参数：
    --data      数据文件路径（见 references/data-model.md）
    --out       输出 HTML 路径
    --template  可选，默认使用 ../templates/study.html
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import validate, stats  # noqa: E402


def build(data_path: Path, out_path: Path, template_path: Path) -> dict:
    data = json.loads(data_path.read_text(encoding="utf-8"))
    errors, warnings = validate(data)
    if errors:
        raise ValueError("数据校验失败：\n- " + "\n- ".join(errors))

    title = data.get("title") or (data.get("course", "学习") + " · 复习")
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    # 防止数据里出现 </script> 提前截断脚本
    payload = payload.replace("</", "<\\/")

    html = template_path.read_text(encoding="utf-8")
    if "__STUDY_DATA__" not in html:
        raise ValueError("模板缺少 __STUDY_DATA__ 占位符")
    for marker in ("<!-- vendor:start -->", "<!-- vendor:end -->"):
        if marker not in html:
            raise ValueError("模板缺少 vendor 区块（%s），先跑 python scripts/vendor.py --update" % marker)
    html = html.replace("__STUDY_DATA__", payload)
    html = html.replace("__STUDY_TITLE__", title.replace("<", "&lt;"))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8", newline="\n")
    result = stats(data)
    result["warnings"] = warnings
    result["out"] = str(out_path)
    result["size_kb"] = round(out_path.stat().st_size / 1024, 1)
    return result


def main() -> None:
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description="build study page from data json")
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--template", type=Path, default=here.parent / "templates" / "study.html")
    a = ap.parse_args()
    try:
        print(json.dumps(build(a.data, a.out, a.template), ensure_ascii=False, indent=2))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
