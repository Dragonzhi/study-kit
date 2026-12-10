# -*- coding: utf-8 -*-
"""生成/校验 study.html 里的内联图标 sprite。

UI 图标统一来自 Lucide，经 better-icons 检索与获取；禁止手绘 SVG 或 emoji。
sprite 由本脚本维护，模板里的 <!-- icons:start/end --> 之间不要手改。

用法：
    python scripts/icons.py --check
    python scripts/icons.py --update
    python scripts/icons.py --search "database"
    python scripts/icons.py --add cloud
    python scripts/icons.py --remove cloud
    python scripts/icons.py --list
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
MANIFEST = ROOT / "templates" / "icons.json"
TEMPLATE = ROOT / "templates" / "study.html"
SPRITE_START = "<!-- icons:start -->"
SPRITE_END = "<!-- icons:end -->"
COLLECTION = "lucide"
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SVG_RE = re.compile(r"<svg\b([^>]*)>(.*)</svg>", re.S)
VIEWBOX_RE = re.compile(r'viewBox="([^"]+)"')
SYMBOL_RE = re.compile(r'<symbol\s+id="i-([a-z0-9-]+)"\s+viewBox="0 0 24 24">(.*?)</symbol>', re.S)


def fail(msg: str) -> None:
    print("error: " + msg, file=sys.stderr)
    raise SystemExit(2)


def load_manifest() -> tuple[dict, list[str]]:
    if not MANIFEST.exists():
        fail(f"缺少 manifest：{MANIFEST}")
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if data.get("collection") != COLLECTION:
        fail(f"manifest.collection 必须是 {COLLECTION}")
    icons = data.get("icons")
    if not isinstance(icons, list) or not icons:
        fail("manifest.icons 必须是非空数组")
    dynamic = data.get("dynamic") or []
    if not isinstance(dynamic, list):
        fail("manifest.dynamic 必须是数组")
    for name in dynamic:
        if name not in icons:
            fail(f"manifest.dynamic 里的图标不在 icons 里：{name}")
    seen = set()
    for name in icons:
        if not isinstance(name, str) or not NAME_RE.match(name):
            fail(f"非法图标名：{name!r}")
        if name in seen:
            fail(f"图标重复：{name}")
        seen.add(name)
    return data, icons


def save_manifest(data: dict, icons: list[str]) -> None:
    data["collection"] = COLLECTION
    data["icons"] = sorted(set(icons))
    data["dynamic"] = [n for n in (data.get("dynamic") or []) if n in data["icons"]]
    MANIFEST.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def run_cli(args: list[str]) -> str:
    exe = shutil.which("better-icons")
    if exe:
        cmd = [exe] + args
    else:
        npx = shutil.which("npx")
        if not npx:
            fail("找不到 better-icons；请先 npm i -g better-icons，或保证 npx 可用")
        cmd = [npx, "-y", "better-icons"] + args
    try:
        if os.name == "nt":
            proc = subprocess.run(
                subprocess.list2cmdline(cmd), shell=True, capture_output=True,
                text=True, encoding="utf-8", errors="replace", timeout=90,
            )
        else:
            proc = subprocess.run(
                cmd, capture_output=True, text=True,
                encoding="utf-8", errors="replace", timeout=90,
            )
    except (OSError, subprocess.TimeoutExpired) as exc:
        fail(f"执行 better-icons 失败：{exc}")
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip()
        fail(f"better-icons {' '.join(args)} 失败：{detail}")
    return proc.stdout


def fetch_icon(name: str) -> str:
    raw = run_cli(["get", f"{COLLECTION}:{name}", "--json"]).strip()
    svg = raw
    try:
        obj = json.loads(raw)
    except json.JSONDecodeError:
        obj = None
    if isinstance(obj, dict):
        svg = obj.get("svg") or ""
    if not svg:
        fail(f"better-icons 没有返回 {name} 的 SVG")
    return sanitize(svg, name)


def sanitize(svg: str, name: str) -> str:
    match = SVG_RE.search(svg)
    if not match:
        fail(f"{name} 的返回不是 SVG")
    attrs, inner = match.group(1), match.group(2)
    viewbox = VIEWBOX_RE.search(attrs)
    if not viewbox or viewbox.group(1) != "0 0 24 24":
        fail(f"{name} 的 viewBox 不是 0 0 24 24")

    inner = re.sub(r"<script\b.*?</script>", "", inner, flags=re.S | re.I)
    inner = re.sub(r"<title\b.*?</title>", "", inner, flags=re.S | re.I)
    inner = re.sub(r"<desc\b.*?</desc>", "", inner, flags=re.S | re.I)
    inner = re.sub(r"\son[a-z]+\s*=\s*(['\"]).*?\1", "", inner, flags=re.I | re.S)
    # better-icons 会给部分多元素 lucide 图标加 fill="currentColor"，这里统一归零。
    inner = re.sub(r"\sfill=(['\"])currentColor\1", ' fill="none"', inner)
    inner = re.sub(
        r"\s(?:xlink:)?href\s*=\s*(['\"])(.*?)\1",
        lambda m: m.group(0) if m.group(2).startswith("#") else "",
        inner, flags=re.I | re.S,
    )
    if re.search(r"\sid\s*=", inner):
        fail(f"{name} 含内部 id，sprite 里会冲突，请换一个图标")
    inner = re.sub(r">\s+<", "><", inner).strip()
    if not inner:
        fail(f"{name} 的 SVG 内容为空")
    return inner


def build_block(icons: list[str]) -> str:
    lines = ['<svg class="icon-sprite" aria-hidden="true" focusable="false" width="0" height="0">']
    for name in icons:
        lines.append(f'  <symbol id="i-{name}" viewBox="0 0 24 24">{fetch_icon(name)}</symbol>')
    lines.append("</svg>")
    return SPRITE_START + "\n" + "\n".join(lines) + "\n" + SPRITE_END


def replace_sprite(text: str, block: str) -> str:
    if SPRITE_START not in text or SPRITE_END not in text:
        fail("模板缺少 <!-- icons:start --> / <!-- icons:end --> 标记")
    pattern = re.escape(SPRITE_START) + r".*?" + re.escape(SPRITE_END)
    new, count = re.subn(pattern, lambda _: block, text, count=1, flags=re.S)
    if count != 1:
        fail("模板图标标记不唯一")
    return new


def update() -> None:
    data, icons = load_manifest()
    block = build_block(icons)
    text = TEMPLATE.read_text(encoding="utf-8")
    TEMPLATE.write_text(replace_sprite(text, block), encoding="utf-8", newline="\n")
    print(f"updated {len(icons)} icons -> {TEMPLATE}")


def check() -> None:
    data, icons = load_manifest()
    text = TEMPLATE.read_text(encoding="utf-8")
    if SPRITE_START not in text or SPRITE_END not in text:
        fail("模板缺少图标标记")
    block = text.split(SPRITE_START, 1)[1].split(SPRITE_END, 1)[0]
    symbols = SYMBOL_RE.findall(block)
    ids = [name for name, _ in symbols]
    if len(ids) != len(set(ids)):
        fail("sprite 里有重复 symbol id")
    missing = sorted(set(icons) - set(ids))
    extra = sorted(set(ids) - set(icons))
    if missing:
        fail("manifest 有、sprite 没有：" + ", ".join(missing))
    if extra:
        fail("sprite 有、manifest 没有：" + ", ".join(extra))
    if "<script" in block.lower():
        fail("sprite 里出现了 script")
    if 'fill="currentColor"' in block:
        fail("sprite 里仍有 fill=currentColor，会变成实心图标")
    refs = set(re.findall(r"#i-([a-z0-9-]+)", text))
    for call in re.findall(r"iconHTML\((.*?)\)", text, flags=re.S):
        first_arg = call.split(",", 1)[0]
        refs.update(re.findall(r"['\"]([a-z0-9-]+)['\"]", first_arg))
    missing_refs = sorted(refs - set(ids))
    if missing_refs:
        fail("模板引用了不存在的图标：" + ", ".join(missing_refs))
    dynamic = set(data.get("dynamic") or [])
    unused = sorted(set(ids) - refs - dynamic)
    if unused:
        print("warning: sprite 里未被引用：" + ", ".join(unused), file=sys.stderr)
    print(f"ok: {len(ids)} icons, {len(refs)} referenced")


def _search_names(query: str, prefix: bool, limit: int) -> list[str]:
    args = ["search", query]
    if prefix:
        args += ["--prefix", COLLECTION]
    args += ["--limit", str(limit), "--json"]
    raw = run_cli(args)
    try:
        obj = json.loads(raw)
    except json.JSONDecodeError:
        fail("better-icons search 没有返回 JSON")
    ids = obj.get("icons") or []
    return [i.split(":", 1)[1] for i in ids if isinstance(i, str) and i.startswith(COLLECTION + ":")]


def do_search(query: str) -> None:
    names = _search_names(query, prefix=True, limit=24)
    if not names:
        names = _search_names(query, prefix=False, limit=40)
    if not names:
        print("no lucide result")
        return
    for name in names:
        print(name)


def do_add(name: str) -> None:
    if not NAME_RE.match(name):
        fail(f"非法图标名：{name}")
    fetch_icon(name)  # 先确认存在，再改 manifest
    data, icons = load_manifest()
    if name in icons:
        print(f"{name} 已在 manifest 里")
    else:
        icons.append(name)
        save_manifest(data, icons)
        print(f"added {name}")
    update()


def do_remove(name: str) -> None:
    data, icons = load_manifest()
    if name not in icons:
        fail(f"{name} 不在 manifest 里")
    text = TEMPLATE.read_text(encoding="utf-8")
    data["dynamic"] = [n for n in (data.get("dynamic") or []) if n != name]
    if re.search(r"#i-" + re.escape(name) + r"\b", text):
        fail(f"{name} 仍被模板引用，先改模板再删")
    icons.remove(name)
    save_manifest(data, icons)
    print(f"removed {name}")
    update()


def main() -> None:
    ap = argparse.ArgumentParser(description="study-kit icon sprite generator")
    ap.add_argument("--check", action="store_true", help="校验 manifest / sprite / 模板引用")
    ap.add_argument("--update", action="store_true", help="用 better-icons 重新生成 sprite")
    ap.add_argument("--search", metavar="QUERY", help="搜索 lucide 候选图标")
    ap.add_argument("--add", metavar="NAME", help="添加图标并重新生成")
    ap.add_argument("--remove", metavar="NAME", help="删除图标并重新生成")
    ap.add_argument("--list", action="store_true", help="列出 manifest 图标")
    args = ap.parse_args()

    if args.search:
        do_search(args.search)
    elif args.add:
        do_add(args.add)
    elif args.remove:
        do_remove(args.remove)
    elif args.list:
        _, icons = load_manifest()
        print("\n".join(icons))
    elif args.update:
        update()
    else:
        check()


if __name__ == "__main__":
    main()
