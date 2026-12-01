# -*- coding: utf-8 -*-
"""把 templates/vendor/ 里的第三方库原样内联进 study.html，并校验没被改坏。

页面仍然是无外部依赖的单文件：库在构建前就内联好，运行时零请求。
本目录里的 js 与许可证文件原样来自上游压缩包，不要手改；升级 = 换文件 + 改
manifest.json 的 version/bytes/sha256 + 跑 --update。

用法：
    python scripts/vendor.py --list
    python scripts/vendor.py --check
    python scripts/vendor.py --update
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
VENDOR = ROOT / "templates" / "vendor"
MANIFEST = VENDOR / "manifest.json"
TEMPLATE = ROOT / "templates" / "study.html"

START = "<!-- vendor:start -->"
END = "<!-- vendor:end -->"
GEN_NOTE = "<!-- 由 scripts/vendor.py 生成，不要手改 -->"


class VendorError(Exception):
    pass


def load_manifest() -> dict:
    if not MANIFEST.exists():
        raise VendorError("缺少 templates/vendor/manifest.json")
    try:
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise VendorError("manifest.json 不是合法 JSON：%s" % exc)
    pkgs = data.get("packages")
    if not isinstance(pkgs, dict) or not pkgs:
        raise VendorError("manifest.json 里没有 packages")
    for key, p in pkgs.items():
        for field in ("version", "license", "licenseFile", "file", "bytes", "sha256"):
            if field not in p:
                raise VendorError("%s 缺少字段 %s" % (key, field))
    return pkgs


def digest(path: Path) -> tuple[int, str]:
    raw = path.read_bytes()
    return len(raw), hashlib.sha256(raw).hexdigest()


def render_region(pkgs: dict) -> str:
    """按 manifest 的声明顺序生成整段 vendor 区块（含首尾标记）。"""
    parts = [START, GEN_NOTE]
    for key in pkgs:
        p = pkgs[key]
        src = VENDOR / p["file"]
        if not src.exists():
            raise VendorError("缺少 %s（%s）" % (p["file"], key))
        text = src.read_text(encoding="utf-8").rstrip("\n")
        if "</script" in text.lower():
            raise VendorError("%s 里出现 </script，内联会截断页面" % p["file"])
        parts.append("<script>")
        parts.append(text)
        parts.append("</script>")
    parts.append(END)
    return "\n".join(parts)


def splice(text: str, region: str) -> str:
    """把 vendor 区块换掉；模板里还没有就插到第一个 <script> 之前。"""
    i = text.find(START)
    if i < 0:
        anchor = text.find("<script>")
        if anchor < 0:
            raise VendorError("模板里既没有 vendor 标记，也找不到 <script>")
        return text[:anchor] + region + "\n" + text[anchor:]
    j = text.find(END, i)
    if j < 0:
        raise VendorError("vendor:start 没有对应的 vendor:end")
    return text[:i] + region + text[j + len(END):]


def check() -> list[str]:
    problems: list[str] = []
    try:
        pkgs = load_manifest()
    except VendorError as exc:
        return [str(exc)]

    for key, p in pkgs.items():
        src = VENDOR / p["file"]
        if not src.exists():
            problems.append("%s：文件 %s 不存在" % (key, p["file"]))
            continue
        size, sha = digest(src)
        if size != p["bytes"]:
            problems.append("%s：字节数 %d，manifest 写的是 %d" % (key, size, p["bytes"]))
        if sha != p["sha256"]:
            problems.append("%s：sha256 与 manifest 不一致，文件被改过" % key)
        if not (VENDOR / p["licenseFile"]).exists():
            problems.append("%s：缺少许可证文件 %s" % (key, p["licenseFile"]))

    text = TEMPLATE.read_text(encoding="utf-8")
    for marker in (START, END):
        n = text.count(marker)
        if n != 1:
            problems.append("模板里 %s 出现 %d 次，应恰好 1 次" % (marker, n))
    if START in text and END in text and text.find(START) > text.find(END):
        problems.append("vendor 标记顺序反了")
    if not problems:
        try:
            expected = splice(text, render_region(pkgs))
        except VendorError as exc:
            return [str(exc)]
        if expected != text:
            problems.append("模板里的 vendor 区块与 vendor/ 下的文件不一致，跑 --update 重新内联")

    if re.search(r"<script[^>]+\bsrc=", text, re.I):
        problems.append("模板出现了外链 <script src=...>，页面必须离线可用")
    return problems


def update() -> dict:
    pkgs = load_manifest()
    region = render_region(pkgs)
    text = TEMPLATE.read_text(encoding="utf-8")
    new = splice(text, region)
    if new != text:
        TEMPLATE.write_text(new, encoding="utf-8", newline="\n")
    total = sum(p["bytes"] for p in pkgs.values())
    return {"packages": len(pkgs), "inlined_bytes": total, "changed": new != text}


def main() -> None:
    ap = argparse.ArgumentParser(description="inline vendored js into the template")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--list", action="store_true", help="列出已 vendor 的库")
    g.add_argument("--check", action="store_true", help="校验文件、哈希与内联区块")
    g.add_argument("--update", action="store_true", help="按 vendor/ 下的文件重新内联")
    a = ap.parse_args()

    try:
        if a.list:
            pkgs = load_manifest()
            for key, p in pkgs.items():
                print("%-14s %-8s %-6s %7d B  %s" % (key, p["version"], p["license"], p["bytes"], p["usedFor"]))
        elif a.check:
            problems = check()
            if problems:
                for line in problems:
                    print("error: " + line, file=sys.stderr)
                sys.exit(1)
            pkgs = load_manifest()
            print("ok: %d 个库，%d 字节内联，哈希一致" % (len(pkgs), sum(p["bytes"] for p in pkgs.values())))
        else:
            r = update()
            print(json.dumps(r, ensure_ascii=False))
    except VendorError as exc:
        print("error: " + str(exc), file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
