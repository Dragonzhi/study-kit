# -*- coding: utf-8 -*-
"""检查一个单文件页面能不能用（可用性底线，不管长什么样）。

用法：
    python verify_page.py 路径/到/页面.html

只做静态能判死的部分。首屏可见与横向溢出需要真的渲染，本脚本判不了，
别把「没有报错」说成「已经验过」。
"""
import argparse
import re
import sys
from pathlib import Path

EXT_RE = re.compile(r"""(?:src|href)\s*=\s*["'](\s*(?:https?:)?//[^"']+)["']""", re.I)
IMPORT_RE = re.compile(r"""@import\s+(?:url\()?["']?\s*(?:https?:)?//""", re.I)
DATA_IMG_RE = re.compile(r"""data:image/(?:png|jpe?g|gif|webp);base64,""", re.I)
MAX_MB = 2.0


def check(path: Path):
    errors, warnings = [], []
    if not path.is_file():
        return [f"文件不存在：{path}"], warnings

    raw = path.read_bytes()
    size_mb = len(raw) / 1024 / 1024
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return ["不是 UTF-8 编码，浏览器可能乱码（加 <meta charset=\"utf-8\">）"], warnings

    low = text.lower()
    if "<html" not in low:
        errors.append("没有 <html> 根节点，不是完整的页面文档")
    if "charset" not in low:
        errors.append("缺 <meta charset>")
    if "name=\"viewport\"" not in low and "name='viewport'" not in low:
        errors.append("缺 viewport meta，手机上会按桌面宽渲染再缩，等于不能读")
    if not re.search(r"<html[^>]*\slang=", text, re.I):
        warnings.append("缺 lang 属性（<html lang=\"zh-CN\">），影响读屏与断词")

    ext = EXT_RE.findall(text) + IMPORT_RE.findall(text)
    if ext:
        for u in ext[:8]:
            errors.append(f"外链资源：{u.strip()[:80]}（断网就废，必须内联）")
        if len(ext) > 8:
            errors.append(f"外链资源共 {len(ext)} 处，见上")

    big = DATA_IMG_RE.findall(text)
    if len(big) >= 3:
        warnings.append(f"内联 base64 位图 {len(big)} 张，考虑改 SVG 或裁到必要区域")
    if size_mb > MAX_MB:
        errors.append(f"文件 {size_mb:.1f}MB 超过 {MAX_MB}MB，基本是塞了位图资源")

    if "<script" in low and "console.erro" in low:
        warnings.append("正文里有 console.error 字样，确认不是遗留调试代码")

    return errors, warnings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("page")
    args = ap.parse_args()
    path = Path(args.page).resolve()
    errors, warnings = check(path)

    for w in warnings:
        print(f"[warn] {w}")
    for e in errors:
        print(f"[error] {e}")

    if errors:
        print(f"\n不通过：{len(errors)} 处错误，{len(warnings)} 处提醒")
        print("未检查：首屏可见性、横向溢出、console 运行时报错。这三项要打开页面自己看。")
        return 2

    print(f"\n静态检查通过（{len(warnings)} 处提醒）")
    print("未检查：首屏可见性、横向溢出、console 运行时报错。这三项要打开页面自己看。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
