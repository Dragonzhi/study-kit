# -*- coding: utf-8 -*-
"""校验 study.data.json 的完整性与可渲染性（schema 2 兼容 v1）。

用法：python check.py --data 云计算/study.data.json
退出码：0 通过（可能有警告），2 有错误。
"""
import argparse
import json
import re
import sys
from pathlib import Path

BLOCK_TYPES = {"p", "ul", "ol", "table", "kv", "def", "quote", "trap", "exam", "svg", "img", "intuition", "map", "tree", "points", "flow", "state"}
SCREEN_TYPES = {"hook", "concept", "example", "check", "summary"}
TAGS = {"必背", "对比", "机制", "应用", "易错", "计算"}
WEIGHTS = {"高", "中", "低"}
MARK_SHAPES = {"circle", "box", "underline"}
TONES = {"brand", "ok", "hot", "danger"}
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_\-]*$")
ICON_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_ICON_CACHE = None


def _icon_names():
    global _ICON_CACHE
    if _ICON_CACHE is None:
        path = Path(__file__).resolve().parent.parent / "templates" / "icons.json"
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            _ICON_CACHE = set(data.get("icons") or [])
        except (OSError, ValueError):
            _ICON_CACHE = set()
    return _ICON_CACHE


def _text(v) -> bool:
    return isinstance(v, str) and bool(v.strip())


def _obj(v) -> bool:
    return isinstance(v, dict)


def _plain_markup(s: str) -> str:
    """把 md 行内标记去掉，得到渲染后的近似纯文本，用来核对圈画锚点。"""
    s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
    s = re.sub(r"\[\[([^\]]+)\]\]", r"\1", s)
    return s.replace("`", "")


def _label_width(s: str) -> float:
    """按 12px 估算连线标签宽度（px）：汉字 12，英文/数字/空格 6。"""
    return sum(12.0 if ord(ch) > 0x2E80 else 6.0 for ch in str(s))


def _block_text(b) -> str:
    """抽出一个块里会渲染成文字的部分。"""
    if not _obj(b):
        return ""
    parts = []
    for key in ("x", "term", "caption", "title"):
        if _text(b.get(key)):
            parts.append(b[key])
    for it in b.get("items") or []:
        if isinstance(it, str):
            parts.append(it)
        elif _obj(it):
            parts.extend(str(x) for x in (it.get("k"), it.get("v")) if _text(x))
    for n in b.get("nodes") or []:
        if _obj(n):
            parts.extend(str(x) for x in (n.get("label"), n.get("sub"), n.get("note")) if _text(x))
    for st in b.get("steps") or []:
        if _obj(st) and _text(st.get("caption")):
            parts.append(st["caption"])
    for md_item in b.get("modes") or []:
        if not _obj(md_item):
            continue
        for key in ("label", "badge", "caption"):
            if _text(md_item.get(key)):
                parts.append(md_item[key])
        for st in md_item.get("steps") or []:
            if _obj(st) and _text(st.get("caption")):
                parts.append(st["caption"])
        for it in md_item.get("items") or []:
            if _obj(it):
                parts.extend(str(x) for x in (it.get("title"), it.get("value"), it.get("sub")) if _text(x))
    if isinstance(b.get("head"), list):
        parts.extend(str(x) for x in b["head"] if _text(x))
    for row in b.get("rows") or []:
        if isinstance(row, list):
            parts.extend(str(x) for x in row if _text(x))
    return "".join(parts)


def _check_flow_steps(steps, where: str, node_ids: set, errors: list, warnings: list) -> None:
    if not isinstance(steps, list) or not steps:
        errors.append(f"{where}.steps 必须是非空数组")
        return
    for si, st in enumerate(steps):
        sp = f"{where}.steps[{si}]"
        if not _obj(st):
            errors.append(f"{sp} 必须是对象")
            continue
        cap = st.get("caption")
        if not _text(cap):
            errors.append(f"{sp}.caption 不能为空")
        elif len(str(cap).strip()) > 32:
            warnings.append(f"{sp}.caption 有 {len(str(cap).strip())} 字，单步字幕建议不超过 28 字")
        if "active" in st:
            act = st.get("active")
            if not isinstance(act, list):
                errors.append(f"{sp}.active 必须是数组")
            else:
                for nid in act:
                    if nid not in node_ids:
                        errors.append(f"{sp}.active 指向不存在的节点：{nid}")
        if "states" in st:
            sts = st.get("states")
            if not _obj(sts):
                errors.append(f"{sp}.states 必须是对象")
            else:
                for k, v in sts.items():
                    if k not in node_ids:
                        errors.append(f"{sp}.states 指向不存在的节点：{k}")
                    elif isinstance(v, str):
                        if not _text(v):
                            errors.append(f"{sp}.states[{k}] 不能为空")
                    elif _obj(v):
                        if not _text(v.get("text")):
                            errors.append(f"{sp}.states[{k}].text 不能为空")
                        if v.get("tone") is not None and v.get("tone") not in TONES:
                            errors.append(f"{sp}.states[{k}].tone 不支持：{v.get('tone')}（可选 {sorted(TONES)}）")
                    else:
                        errors.append(f"{sp}.states[{k}] 必须是字符串或 {{text, tone}} 对象")
        if "edges" in st:
            edges = st.get("edges")
            if not isinstance(edges, list):
                errors.append(f"{sp}.edges 必须是数组")
            else:
                for ei, e in enumerate(edges):
                    ep = f"{sp}.edges[{ei}]"
                    if not _obj(e):
                        errors.append(f"{ep} 必须是对象")
                        continue
                    if e.get("from") not in node_ids:
                        errors.append(f"{ep}.from 指向不存在的节点：{e.get('from')}")
                    if e.get("to") not in node_ids:
                        errors.append(f"{ep}.to 指向不存在的节点：{e.get('to')}")
                    if e.get("tone") is not None and e.get("tone") not in TONES:
                        errors.append(f"{ep}.tone 不支持：{e.get('tone')}（可选 {sorted(TONES)}）")
                    if "label" in e and not isinstance(e.get("label"), str):
                        errors.append(f"{ep}.label 必须是字符串")
                    elif _text(e.get("label")) and _label_width(e["label"]) > 38:
                        warnings.append(
                            f"{ep}.label 偏长（{e['label']}），连线标签建议 ≤3 个汉字；完整解释放 caption"
                        )


def _check_flow(defn, where: str, errors: list, warnings: list) -> None:
    if not _obj(defn):
        errors.append(f"{where} 必须是对象")
        return
    nodes = defn.get("nodes")
    if not isinstance(nodes, list) or len(nodes) < 2:
        errors.append(f"{where}.nodes 至少要有两个节点")
        return
    node_ids = set()
    for ni, n in enumerate(nodes):
        np_ = f"{where}.nodes[{ni}]"
        if not _obj(n):
            errors.append(f"{np_} 必须是对象")
            continue
        nid = n.get("id")
        if not _text(nid) or not ID_RE.match(str(nid)):
            errors.append(f"{np_}.id 必须是英文/数字 id")
        elif nid in node_ids:
            errors.append(f"{np_}.id 重复：{nid}")
        else:
            node_ids.add(nid)
        if not _text(n.get("label")):
            errors.append(f"{np_}.label 不能为空")
        elif len(str(n["label"]).strip()) > 12:
            warnings.append(f"{np_}.label 有 {len(str(n['label']).strip())} 字，flow 节点标签建议不超过 8 字")
        if "sub" in n and not isinstance(n.get("sub"), str):
            errors.append(f"{np_}.sub 必须是字符串")
        for axis in ("col", "row"):
            if axis in n and (not isinstance(n[axis], int) or isinstance(n[axis], bool) or n[axis] < 0):
                errors.append(f"{np_}.{axis} 必须是非负整数")

    cells = {}
    for ni, n in enumerate(nodes):
        if not _obj(n):
            continue
        col, row = n.get("col", ni), n.get("row", 0)
        if not isinstance(col, int) or not isinstance(row, int) or isinstance(col, bool) or isinstance(row, bool):
            continue
        key = (col, row)
        if key in cells:
            errors.append(
                f"{where}.nodes[{ni}] 与 nodes[{cells[key]}] 都在 (col={col}, row={row})，两个盒子会叠在一起"
            )
        else:
            cells[key] = ni

    modes = defn.get("modes")
    steps = defn.get("steps")
    if modes is not None:
        if not isinstance(modes, list) or not modes:
            errors.append(f"{where}.modes 必须是非空数组")
        else:
            seen_m = set()
            for mi, m in enumerate(modes):
                mp = f"{where}.modes[{mi}]"
                if not _obj(m):
                    errors.append(f"{mp} 必须是对象")
                    continue
                mid = m.get("id")
                if not _text(mid) or not ID_RE.match(str(mid)):
                    errors.append(f"{mp}.id 必须是英文/数字 id")
                elif mid in seen_m:
                    errors.append(f"{mp}.id 重复：{mid}")
                else:
                    seen_m.add(mid)
                if not _text(m.get("label")):
                    errors.append(f"{mp}.label 不能为空")
                _check_flow_steps(m.get("steps"), mp, node_ids, errors, warnings)
    elif steps is not None:
        _check_flow_steps(steps, where, node_ids, errors, warnings)
    else:
        errors.append(f"{where} 必须提供 modes 或 steps")


def _check_state(defn, where: str, errors: list, warnings: list) -> None:
    if not _obj(defn):
        errors.append(f"{where} 必须是对象")
        return
    modes = defn.get("modes")
    if not isinstance(modes, list) or len(modes) < 2:
        errors.append(f"{where}.modes 至少要有 2 个切换状态")
        return
    mode_ids = set()
    for mi, m in enumerate(modes):
        mp = f"{where}.modes[{mi}]"
        if not _obj(m):
            errors.append(f"{mp} 必须是对象")
            continue
        mid = m.get("id")
        if not _text(mid) or not ID_RE.match(str(mid)):
            errors.append(f"{mp}.id 必须是英文/数字 id")
        elif mid in mode_ids:
            errors.append(f"{mp}.id 重复：{mid}")
        else:
            mode_ids.add(mid)
        if not _text(m.get("label")):
            errors.append(f"{mp}.label 不能为空")
        cap = m.get("caption")
        if not _text(cap):
            errors.append(f"{mp}.caption 不能为空")
        elif len(str(cap).strip()) > 32:
            warnings.append(f"{mp}.caption 有 {len(str(cap).strip())} 字，状态字幕建议不超过 28 字")
        if m.get("tone") is not None and m.get("tone") not in TONES:
            errors.append(f"{mp}.tone 不支持：{m.get('tone')}（可选 {sorted(TONES)}）")

        items = m.get("items")
        if not isinstance(items, list) or not items:
            errors.append(f"{mp}.items 必须是非空数组")
            continue
        item_ids = set()
        has_links = isinstance(m.get("links"), list) and bool(m["links"])
        for ii, it in enumerate(items):
            ip = f"{mp}.items[{ii}]"
            if not _obj(it):
                errors.append(f"{ip} 必须是对象")
                continue
            iid = it.get("id")
            if iid is not None:
                if not _text(iid) or not ID_RE.match(str(iid)):
                    errors.append(f"{ip}.id 必须是英文/数字 id")
                elif iid in item_ids:
                    errors.append(f"{ip}.id 重复：{iid}")
                else:
                    item_ids.add(iid)
            elif has_links:
                errors.append(f"{ip}.id 缺失（存在 links 时每项必须有唯一 id）")
            if not _text(it.get("title")):
                errors.append(f"{ip}.title 不能为空")
            if not _text(it.get("value")):
                errors.append(f"{ip}.value 不能为空")
            if it.get("tone") is not None and it.get("tone") not in TONES:
                errors.append(f"{ip}.tone 不支持：{it.get('tone')}（可选 {sorted(TONES)}）")
        if "links" in m:
            links = m.get("links")
            if not isinstance(links, list):
                errors.append(f"{mp}.links 必须是数组")
            else:
                for li, lk in enumerate(links):
                    lp = f"{mp}.links[{li}]"
                    if not _obj(lk):
                        errors.append(f"{lp} 必须是对象")
                        continue
                    if lk.get("from") not in item_ids:
                        errors.append(f"{lp}.from 指向不存在的 item：{lk.get('from')}")
                    if lk.get("to") not in item_ids:
                        errors.append(f"{lp}.to 指向不存在的 item：{lk.get('to')}")
                    if lk.get("tone") is not None and lk.get("tone") not in TONES:
                        errors.append(f"{lp}.tone 不支持：{lk.get('tone')}（可选 {sorted(TONES)}）")
                    if "broken" in lk and not isinstance(lk.get("broken"), bool):
                        errors.append(f"{lp}.broken 必须是布尔值")
    if "defaultMode" in defn and defn.get("defaultMode") not in mode_ids:
        errors.append(f"{where}.defaultMode 指向不存在的 mode：{defn.get('defaultMode')}")


def _check_map(defn, where: str, errors: list, warnings: list, sec_ids: set) -> None:
    if not _obj(defn):
        errors.append(f"{where} 必须是对象")
        return
    if not _text(defn.get("root")):
        errors.append(f"{where}.root 不能为空")
    nodes = defn.get("nodes")
    if not isinstance(nodes, list) or len(nodes) < 2:
        errors.append(f"{where}.nodes 至少要有两个节点")
        return
    ids, rows = set(), []
    for ni, n in enumerate(nodes):
        np_ = f"{where}.nodes[{ni}]"
        if not _obj(n):
            errors.append(f"{np_} 必须是对象")
            continue
        nid = n.get("id")
        if nid == "__root":
            errors.append(f"{np_}.id 不能用保留字 __root")
        elif not _text(nid) or not ID_RE.match(str(nid)):
            errors.append(f"{np_}.id 必须是英文/数字 id")
        elif nid in ids:
            errors.append(f"{np_}.id 重复：{nid}")
        else:
            ids.add(nid)
        if not _text(n.get("label")):
            errors.append(f"{np_}.label 不能为空")
        elif len(n["label"]) > 24:
            warnings.append(f"{np_}.label 有 {len(n['label'])} 字，导图节点建议不超过 12 字")
        if n.get("sec") and n["sec"] not in sec_ids:
            errors.append(f"{np_}.sec 指向不存在的小节：{n['sec']}（点节点会跳空）")
        rows.append((nid, n.get("p")))
    for nid, par in rows:
        if par is not None and par != "__root" and par not in ids:
            errors.append(f"{where}.nodes[{nid}].p 指向不存在的节点：{par}")
    parent = {nid: par for nid, par in rows if _text(nid)}
    for nid in parent:
        seen, cur, depth = set(), nid, 0
        while cur in parent and parent.get(cur) not in (None, "__root"):
            if cur in seen:
                errors.append(f"{where} 的父指针成环：{nid}")
                break
            seen.add(cur)
            cur = parent[cur]
            depth += 1
            if depth > 8:
                errors.append(f"{where} 层级过深（>8），导图会挤成一团")
                break
    if defn.get("caption") and len(str(defn["caption"])) > 60:
        warnings.append(f"{where}.caption 偏长，导图说明建议一句话")


def _check_tree(defn, where: str, errors: list, warnings: list, sec_ids: set) -> None:
    """节级竖树：结构同 map，但更短、更浅、节点更少。"""
    _check_map(defn, where, errors, warnings, sec_ids)
    if not _obj(defn):
        return
    nodes = defn.get("nodes")
    if not isinstance(nodes, list):
        return
    if not 5 <= len(nodes) <= 20:
        warnings.append(f"{where} 有 {len(nodes)} 个节点，节级树建议 5–20 个")
    parent = {}
    for n in nodes:
        if not _obj(n) or not _text(n.get("id")):
            continue
        parent[n["id"]] = n.get("p")
        if _text(n.get("label")) and _label_width(n["label"]) > 120:
            warnings.append(f"{where}.nodes[{n['id']}].label 偏长（{n['label']}），树节点建议不超过 10 个汉字")
        if _text(n.get("note")) and _label_width(n["note"]) > 168:
            warnings.append(f"{where}.nodes[{n['id']}].note 偏长（{n['note']}），注释建议不超过 14 个汉字")
    deepest = 1
    for nid in parent:
        cur, d, seen = nid, 1, set()
        while cur in parent and parent.get(cur) not in (None, "__root"):
            if cur in seen:
                break
            seen.add(cur)
            cur = parent[cur]
            d += 1
        deepest = max(deepest, d)
    if deepest > 4:
        warnings.append(f"{where} 有 {deepest} 层，树建议不超过 4 层（再深改用表格或拆节）")


def _check_points(b, where: str, errors: list, warnings: list) -> None:
    items = b.get("items")
    if not isinstance(items, list) or not items or any(not _text(x) for x in items):
        errors.append(f"{where}.items 必须是非空字符串数组")
        return
    if not 3 <= len(items) <= 5:
        warnings.append(f"{where} 有 {len(items)} 条要点，首屏建议 3–5 条")
    for i, x in enumerate(items):
        if len(x) > 28:
            warnings.append(f"{where}.items[{i}] 有 {len(x)} 字，要点建议不超过 20 字")


def _check_marks(marks, where: str, text: str, errors: list, warnings: list) -> None:
    if not isinstance(marks, list) or not marks:
        errors.append(f"{where}.marks 必须是非空数组")
        return
    if len(marks) > 3:
        warnings.append(f"{where} 有 {len(marks)} 处圈画，超过 3 处会把重点淹掉")
    plain = _plain_markup(text)
    for mi, m in enumerate(marks):
        mp = f"{where}.marks[{mi}]"
        if not _obj(m):
            errors.append(f"{mp} 必须是对象")
            continue
        find = m.get("find")
        if not _text(find):
            errors.append(f"{mp}.find 不能为空（要锚在正文里真实出现的一句话）")
        elif find not in plain:
            errors.append(f"{mp}.find 在正文里找不到：{find}（渲染后会按第一个匹配处圈画）")
        shape = m.get("shape", "circle")
        if shape not in MARK_SHAPES:
            errors.append(f"{mp}.shape 不支持：{shape}（可选 {sorted(MARK_SHAPES)}）")
        if "note" in m:
            if not _text(m["note"]):
                warnings.append(f"{mp}.note 为空")
            elif len(m["note"]) > 40:
                warnings.append(f"{mp}.note 有 {len(m['note'])} 字，便签建议不超过 20 字")


def _block_focus(b) -> bool:
    """首屏结构焦点：tree / map / flow / state / lead 表。fold:true 的不算。"""
    if not _obj(b) or b.get("fold") is True:
        return False
    return b.get("t") in ("tree", "map", "flow", "state") or (
        b.get("t") == "table" and b.get("lead") is True
    )


def _first_screen_text(s) -> str:
    """首屏正文预算：summary + 首屏可见的文字块；图/表/舞台内文字不计。"""
    blocks = s.get("blocks") or []
    folds = any(_block_focus(b) for b in blocks)
    parts = [s.get("summary") or ""]
    for b in blocks:
        if not _obj(b):
            continue
        t = b.get("t")
        if t in ("tree", "map", "flow", "state", "table", "svg", "img"):
            continue
        if b.get("fold") is True:
            continue
        if folds and not (t in ("intuition", "points") or b.get("lead") is True):
            continue
        parts.append(_block_text(b))
    return _plain_markup("".join(parts))


def _prose_text(blocks) -> str:
    """只算讲道理的正文块，用来判断「这一节是不是文字墙」。"""
    parts = []
    for b in blocks:
        if not _obj(b):
            continue
        if b.get("t") in ("p", "ul", "ol", "kv", "def", "quote", "trap", "exam", "intuition"):
            parts.append(_block_text(b))
    return _plain_markup("".join(parts))


def _ink_visible_text(blocks) -> str:
    """圈画只能锚在首屏一直可见的正文上。

    有结构焦点的小节，其余块会被折叠进「考场完整口径与细节」；
    flow/state/tree/map 内部的步骤与节点是切换或图形，不能当锚点。
    """
    folds = any(_block_focus(b) for b in blocks)
    safe = []
    for b in blocks:
        if not _obj(b) or b.get("t") in ("flow", "state", "map", "tree"):
            continue
        if b.get("fold") is True:
            continue
        if folds and b.get("lead") is not True and b.get("t") not in ("intuition", "points"):
            continue
        safe.append(b)
    return "".join(_block_text(b) for b in safe)


def _check_marks_visible(marks, where: str, all_text: str, visible_text: str, errors: list) -> None:
    if not isinstance(marks, list):
        return
    whole = _plain_markup(all_text)
    shown = _plain_markup(visible_text)
    for mi, m in enumerate(marks):
        if not _obj(m) or not _text(m.get("find")):
            continue
        find = m["find"]
        if find in whole and find not in shown:
            errors.append(
                f"{where}.marks[{mi}].find 锚在会折叠或会切换的内容里，圈画会画到看不见的地方：{find}"
                "（改锚到首屏正文，或删掉这处）"
            )


def validate(data: dict) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    if not isinstance(data, dict):
        return ["根节点必须是对象"], warnings

    if not _text(data.get("course")):
        errors.append("course 不能为空")
    chapters = data.get("chapters")
    if not isinstance(chapters, list) or not chapters:
        return errors + ["chapters 必须是非空数组"], warnings

    meta = data.get("meta")
    if meta is not None and not _obj(meta):
        errors.append("meta 必须是对象")
    if _obj(meta) and "mode" in meta and meta.get("mode") not in ("cram", "deep"):
        errors.append("meta.mode 只能是 cram 或 deep")
    exam = (meta or {}).get("exam") if _obj(meta) else None
    if exam is not None:
        if not _obj(exam):
            errors.append("meta.exam 必须是对象")
        else:
            for key in ("date", "dateLabel", "dateNote", "format", "types", "scope", "excluded", "grading", "advice"):
                if key in exam and not _text(exam[key]):
                    warnings.append(f"meta.exam.{key} 为空")
            if exam.get("date") and not re.match(r"^\d{4}-\d{2}-\d{2}$", str(exam.get("date"))):
                warnings.append("meta.exam.date 建议用 YYYY-MM-DD")

    seen_ch, seen_sec, seen_card = set(), set(), set()
    sec_map = {}
    for ci, ch in enumerate(chapters):
        if not _obj(ch):
            errors.append(f"chapters[{ci}] 必须是对象")
            continue
        for s in ch.get("sections", []) or []:
            if _obj(s) and _text(s.get("id")):
                sec_map[s["id"]] = (ch, s)

    for ci, ch in enumerate(chapters):
        p = f"chapters[{ci}]"
        if not _obj(ch):
            errors.append(f"{p} 必须是对象")
            continue
        cid = ch.get("id")
        if not _text(cid) or not ID_RE.match(cid):
            errors.append(f"{p}.id 必须是以字母开头的英文 id")
        elif cid in seen_ch:
            errors.append(f"{p}.id 重复：{cid}")
        else:
            seen_ch.add(cid)
        if not _text(ch.get("title")):
            errors.append(f"{p}.title 不能为空")
        if not isinstance(ch.get("num"), int):
            errors.append(f"{p}.num 必须是整数")
        if not _text(ch.get("lead")):
            warnings.append(f"{p} 缺少 lead：讲义章节顶部不会出现“这章考什么”的导语")
        if "weight" in ch and ch.get("weight") not in WEIGHTS:
            warnings.append(f"{p}.weight 建议为 高/中/低：{ch.get('weight')}")
        icon = ch.get("icon")
        if icon is not None:
            if not _text(icon) or not ICON_RE.match(str(icon)):
                errors.append(f"{p}.icon 必须是小写连字符 id，如 cloud")
            else:
                names = _icon_names()
                if names and icon not in names:
                    warnings.append(f"{p}.icon 不在图标清单：{icon}（页面会回退 book-open）")

        secs = ch.get("sections", [])
        if not isinstance(secs, list):
            errors.append(f"{p}.sections 必须是数组")
            secs = []
        if not secs:
            warnings.append(f"{p} 没有讲义小节（sections），讲义视图该章会只剩导语")
        if "map" in ch:
            _check_map(ch["map"], f"{p}.map", errors, warnings, set(sec_map.keys()))
        for si, s in enumerate(secs):
            sp = f"{p}.sections[{si}]"
            if not _obj(s):
                errors.append(f"{sp} 必须是对象")
                continue
            sid = s.get("id")
            if not _text(sid) or not ID_RE.match(sid):
                errors.append(f"{sp}.id 必须是以字母开头的英文 id")
            elif sid in seen_sec:
                errors.append(f"{sp}.id 重复：{sid}")
            else:
                seen_sec.add(sid)
            if not _text(s.get("title")):
                errors.append(f"{sp}.title 不能为空")
            for key in ("summary", "src"):
                if key in s and not _text(s.get(key)):
                    warnings.append(f"{sp}.{key} 为空")
            if "summary" not in s:
                warnings.append(f"{sp} 缺少 summary：节首不会出现一句话结论")
            if "src" not in s:
                warnings.append(f"{sp} 缺少 src：节末不会显示出处")
            card_ids = s.get("cardIds")
            if card_ids is not None:
                if not isinstance(card_ids, list) or any(not _text(x) for x in card_ids):
                    errors.append(f"{sp}.cardIds 必须是文本数组")
                else:
                    for kid in card_ids:
                        if not ID_RE.match(kid):
                            errors.append(f"{sp}.cardIds 非法 id：{kid}")
            blocks = s.get("blocks")
            if not isinstance(blocks, list) or not blocks:
                errors.append(f"{sp}.blocks 必须是非空数组")
                continue
            stage_cnt = 0
            for bi, b in enumerate(blocks):
                bp = f"{sp}.blocks[{bi}]"
                if not _obj(b):
                    errors.append(f"{bp} 必须是对象")
                    continue
                t = b.get("t")
                if t not in BLOCK_TYPES:
                    errors.append(f"{bp}.t 不支持：{t}（可选 {sorted(BLOCK_TYPES)}）")
                    continue
                if t in ("p", "def", "quote", "trap", "exam", "svg") and not _text(b.get("x")):
                    errors.append(f"{bp}.x 不能为空")
                if t == "p" and _text(b.get("x")) and len(_plain_markup(b["x"])) > 140:
                    warnings.append(f"{bp} 单段超过 140 字，建议拆短或改用 flow/state 展示")
                if t == "img":
                    if not _text(b.get("src")):
                        errors.append(f"{bp}.src 不能为空（相对路径）")
                    elif b["src"].startswith(("http://", "https://")):
                        errors.append(f"{bp}.src 不允许外链")
                if t == "svg":
                    raw = b.get("x") or ""
                    if "<script" in raw.lower() or re.search(r"\son\w+\s*=", raw, re.I):
                        errors.append(f"{bp}.svg 含脚本或事件属性")
                if t == "exam" and b.get("tag") not in TAGS:
                    warnings.append(f"{bp}.tag 不是标准标签：{b.get('tag')}")
                if t in ("ul", "ol") and not (isinstance(b.get("items"), list) and b["items"]):
                    errors.append(f"{bp}.items 必须是非空数组")
                if t == "kv":
                    items = b.get("items")
                    if not isinstance(items, list) or not items or any(
                        not (isinstance(x, dict) and _text(x.get("k")) and _text(x.get("v"))) for x in items
                    ):
                        errors.append(f"{bp}.items 必须是非空 {{k,v}} 数组")
                if t == "table":
                    head, rows = b.get("head"), b.get("rows")
                    if not isinstance(head, list) or not head:
                        errors.append(f"{bp}.head 必须是非空数组")
                    if not isinstance(rows, list) or not rows:
                        errors.append(f"{bp}.rows 必须是非空数组")
                    elif isinstance(head, list):
                        for ri, row in enumerate(rows):
                            if not isinstance(row, list) or len(row) != len(head):
                                errors.append(f"{bp}.rows[{ri}] 列数与 head 不一致")
                if t == "map":
                    _check_map(b, bp, errors, warnings, set(sec_map.keys()))
                if t == "tree":
                    _check_tree(b, bp, errors, warnings, set(sec_map.keys()))
                if t == "points":
                    _check_points(b, bp, errors, warnings)
                if t == "flow":
                    stage_cnt += 1
                    _check_flow(b, bp, errors, warnings)
                if t == "state":
                    stage_cnt += 1
                    _check_state(b, bp, errors, warnings)
                    modes = b.get("modes")
                    n_modes = len(modes) if isinstance(modes, list) else 0
                    title = b.get("title") or ""
                    blob = " ".join(
                        [str(title)]
                        + [str(m.get("label") or "") for m in modes if _obj(m)]
                        + [str(m.get("caption") or "") for m in modes if _obj(m)]
                    )
                    compare2 = bool(re.search(r"(?<![A-Za-z])vs(?![A-Za-z])|对比|比较|区别|异同", blob, re.I))
                    compare3 = bool(re.search(r"(?<![A-Za-z])vs(?![A-Za-z])|对比|比较", str(title), re.I))
                    if n_modes >= 4 or (n_modes >= 3 and compare3):
                        warnings.append(
                            f"{bp} 是 {n_modes} 个并列对象的横向对比，改用 table 一屏看全"
                            "（state 只留给同一对象的状态/条件切换）"
                        )
                    elif n_modes == 2 and compare2:
                        warnings.append(
                            f"{bp} 是 2 个并列对象的对比，改用 table 两列对照"
                            "（state 只留给同一对象的状态/条件切换）"
                        )
            if stage_cnt > 1:
                warnings.append(f"{sp} 有 {stage_cnt} 个交互舞台（flow/state），建议一节最多 1 个以免应接不暇")
            if _text(s.get("summary")) and len(_plain_markup(s["summary"])) > 60:
                warnings.append(f"{sp}.summary 有 {len(_plain_markup(s['summary']))} 字，一句话结论建议不超过 48 字")
            first_len = len(_first_screen_text(s))
            if first_len > 260:
                warnings.append(
                    f"{sp} 首屏正文约 {first_len} 字，超过 260 字预算：只留结论 + 结构 + 3–5 条要点，其余收进折叠区"
                )
            if len(_prose_text(blocks)) > 300 and not any(_block_focus(b) for b in blocks):
                warnings.append(
                    f"{sp} 正文较长但没有结构焦点：补 tree / map / flow / state 或 lead 表，别让首屏直接铺长文"
                )
            if "marks" in s:
                sec_text = "".join(_block_text(b) for b in blocks if _obj(b))
                _check_marks(s["marks"], sp, sec_text, errors, warnings)
                _check_marks_visible(s["marks"], sp, sec_text, _ink_visible_text(blocks), errors)

        cards = ch.get("cards", [])
        if not isinstance(cards, list):
            errors.append(f"{p}.cards 必须是数组")
            cards = []
        if not cards:
            warnings.append(f"{p} 没有考点卡片，卡片视图该章为空")
        for ki, k in enumerate(cards):
            kp = f"{p}.cards[{ki}]"
            if not _obj(k):
                errors.append(f"{kp} 必须是对象")
                continue
            kid = k.get("id")
            if not _text(kid) or not ID_RE.match(kid):
                errors.append(f"{kp}.id 必须是英文/数字 id，如 1-01")
            elif kid in seen_card:
                errors.append(f"{kp}.id 重复：{kid}")
            else:
                seen_card.add(kid)
            if not _text(k.get("q")):
                errors.append(f"{kp}.q 不能为空")
            if not (isinstance(k.get("a"), list) and k["a"] and all(_text(x) for x in k["a"])):
                errors.append(f"{kp}.a 必须是非空文本数组")
            if k.get("tag") not in TAGS:
                errors.append(f"{kp}.tag 必须是 {sorted(TAGS)} 之一")
            if not _text(k.get("src")):
                errors.append(f"{kp}.src 不能为空（出处）")
            if not isinstance(k.get("hot"), bool):
                warnings.append(f"{kp}.hot 建议显式写 true/false")
            if "optional" in k and not isinstance(k.get("optional"), bool):
                warnings.append(f"{kp}.optional 建议 true/false")
            if "level" in k and k.get("level") not in ("A", "B", "C"):
                errors.append(f"{kp}.level 只能是 A/B/C")
            if k.get("level") in ("A", "B") and not _text(k.get("why")):
                errors.append(f"{kp}.level={k.get('level')} 时必须写 why（题号或页码依据）")
            if "why" in k and not isinstance(k.get("why"), str):
                errors.append(f"{kp}.why 必须是字符串")
            if "secId" in k:
                sid = k.get("secId")
                if not _text(sid) or not ID_RE.match(sid):
                    errors.append(f"{kp}.secId 非法：{sid}")
                elif sid not in sec_map:
                    errors.append(f"{kp}.secId 指向不存在的小节：{sid}")
                else:
                    sch, s = sec_map[sid]
                    if sch.get("id") != cid:
                        warnings.append(f"{kp}.secId 指向其他章的小节：{sid}")
                    card_ids = s.get("cardIds")
                    if isinstance(card_ids, list) and k["id"] not in card_ids:
                        warnings.append(f"{kp}.secId={sid} 但该节 cardIds 未包含 {k['id']}")
            if "table" in k:
                tb = k["table"]
                if not isinstance(tb, dict) or not isinstance(tb.get("head"), list) or not tb["head"]:
                    errors.append(f"{kp}.table.head 必须是非空数组")
                elif not isinstance(tb.get("rows"), list) or not tb["rows"]:
                    errors.append(f"{kp}.table.rows 必须是非空数组")
                else:
                    for ri, row in enumerate(tb["rows"]):
                        if not isinstance(row, list) or len(row) != len(tb["head"]):
                            errors.append(f"{kp}.table.rows[{ri}] 列数与 head 不一致")

        lessons = ch.get("lessons", [])
        if not isinstance(lessons, list):
            errors.append(f"{p}.lessons 必须是数组")
            lessons = []
        for li, l in enumerate(lessons):
            lp = f"{p}.lessons[{li}]"
            if not _obj(l):
                errors.append(f"{lp} 必须是对象")
                continue
            if not _text(l.get("id")) or not ID_RE.match(l["id"]):
                errors.append(f"{lp}.id 必须是以字母开头的英文 id")
            if not _text(l.get("title")):
                errors.append(f"{lp}.title 不能为空")
            if "secId" in l:
                sid = l.get("secId")
                if not _text(sid) or sid not in sec_map:
                    warnings.append(f"{lp}.secId 指向不存在的小节：{sid}")
            screens = l.get("screens")
            if not isinstance(screens, list) or not screens:
                errors.append(f"{lp}.screens 必须是非空数组")
                continue
            plain_run, warned_plain = 0, False
            for si, s in enumerate(screens):
                sp = f"{lp}.screens[{si}]"
                if not _obj(s):
                    errors.append(f"{sp} 必须是对象")
                    continue
                if s.get("type") not in SCREEN_TYPES:
                    errors.append(f"{sp}.type 不支持：{s.get('type')}（可选 {sorted(SCREEN_TYPES)}）")
                if not _text(s.get("title")):
                    errors.append(f"{sp}.title 不能为空")
                has_quiz = isinstance(s.get("quiz"), dict) and s["quiz"].get("questions")
                has_visual = any(s.get(k) for k in ("flow", "state", "map"))
                if not has_quiz and not has_visual and not (isinstance(s.get("body"), list) and s["body"]):
                    errors.append(f"{sp}.body 必须是非空文本数组（或提供 flow/state/map/quiz）")
                if not has_visual and not has_quiz and not s.get("marks"):
                    plain_run += 1
                    if plain_run >= 3 and not warned_plain:
                        warnings.append(f"{lp} 连续 {plain_run} 屏纯文字，建议穿插 flow/state/map 或自测")
                        warned_plain = True
                else:
                    plain_run = 0
                if "quiz" in s:
                    quiz = s["quiz"]
                    qs = quiz.get("questions") if isinstance(quiz, dict) else None
                    if not isinstance(qs, list) or not qs:
                        errors.append(f"{sp}.quiz.questions 必须是非空数组")
                    else:
                        for qi, q in enumerate(qs):
                            qp = f"{sp}.quiz.questions[{qi}]"
                            if not _text(q.get("q")):
                                errors.append(f"{qp}.q 不能为空")
                            opts = q.get("options")
                            if not isinstance(opts, list) or len(opts) < 2:
                                errors.append(f"{qp}.options 至少两项")
                            ans = q.get("answer")
                            if not isinstance(ans, int) or not (0 <= ans < len(opts or [])):
                                errors.append(f"{qp}.answer 必须是有效选项下标")
                if "map" in s:
                    _check_map(s["map"], f"{sp}.map", errors, warnings, set(sec_map.keys()))
                if "flow" in s:
                    _check_flow(s["flow"], f"{sp}.flow", errors, warnings)
                if "state" in s:
                    _check_state(s["state"], f"{sp}.state", errors, warnings)
                if "marks" in s:
                    screen_text = (s.get("title") or "") + "".join(str(x) for x in (s.get("body") or []))
                    _check_marks(s["marks"], sp, screen_text, errors, warnings)

    # 卡片与小节双向一致性
    all_cards = {k.get("id") for ch in chapters for k in (ch.get("cards") or []) if _obj(k)}
    for ch in chapters:
        for s in ch.get("sections", []) or []:
            for kid in (s.get("cardIds") or []):
                if kid not in all_cards:
                    errors.append(f"{s.get('id')}.cardIds 指向不存在的卡片：{kid}")

    # 真题演练（可选）
    papers = data.get("papers")
    if papers is not None:
        if not isinstance(papers, list):
            errors.append("papers 必须是数组")
        else:
            for pi, p in enumerate(papers):
                pp = f"papers[{pi}]"
                if not _obj(p):
                    errors.append(f"{pp} 必须是对象")
                    continue
                for key in ("id", "title"):
                    if not _text(p.get(key)):
                        errors.append(f"{pp}.{key} 不能为空")
                groups = p.get("groups")
                if not isinstance(groups, list) or not groups:
                    errors.append(f"{pp}.groups 必须是非空数组")
                    continue
                for gi, g in enumerate(groups):
                    gp = f"{pp}.groups[{gi}]"
                    if g.get("kind") not in ("short", "judge", "essay", "choice"):
                        errors.append(f"{gp}.kind 必须是 short/judge/essay/choice")
                    if not _text(g.get("title")):
                        errors.append(f"{gp}.title 不能为空")
                    items = g.get("items")
                    if not isinstance(items, list) or not items:
                        errors.append(f"{gp}.items 必须是非空数组")
                        continue
                    for ii, it in enumerate(items):
                        ip = f"{gp}.items[{ii}]"
                        if not _text(it.get("q")):
                            errors.append(f"{ip}.q 不能为空")
                        if g.get("kind") == "judge":
                            if not isinstance(it.get("wrong"), bool):
                                errors.append(f"{ip}.wrong 必须是布尔值")
                            if it.get("wrong") and not _text(it.get("fix")):
                                warnings.append(f"{ip} 错项缺少 fix 改正文本")
                        elif g.get("kind") == "choice":
                            opts = it.get("options")
                            if not isinstance(opts, list) or len(opts) < 2:
                                errors.append(f"{ip}.options 至少要有 2 个选项")
                            elif not all(_text(o) for o in opts):
                                errors.append(f"{ip}.options 每个选项都要有文字")
                            ans = it.get("answer")
                            if not isinstance(ans, int) or isinstance(ans, bool):
                                errors.append(f"{ip}.answer 必须是正确选项的下标（整数）")
                            elif isinstance(opts, list) and not (0 <= ans < len(opts)):
                                errors.append(f"{ip}.answer 下标越界：{ans}")
                        else:
                            if not isinstance(it.get("a"), list) or not it["a"]:
                                errors.append(f"{ip}.a 必须是非空数组")
                        for cid in (it.get("cards") or []):
                            if cid not in all_cards:
                                errors.append(f"{ip}.cards 指向不存在的卡片：{cid}")

    for ci, c in enumerate(data.get("conflicts", []) or []):
        cp = f"conflicts[{ci}]"
        for key in ("topic", "slides", "notes", "conclusion"):
            if not _text(c.get(key)):
                errors.append(f"{cp}.{key} 不能为空")
        if c.get("chId") and c["chId"] not in seen_ch:
            errors.append(f"{cp}.chId 指向不存在的章节：{c['chId']}")
        if not c.get("chId"):
            warnings.append(f"{cp} 未指定 chId，讲义里不会出现这条口径提醒")

    # 知识图（可选）：派生节点 + 手工节点，这里校验两边的契约与关联
    graph = data.get("graph")
    if graph is not None:
        if not _obj(graph):
            errors.append("graph 必须是对象")
        else:
            if graph.get("root") is not None and not _text(graph.get("root")):
                errors.append("graph.root 不能为空字符串")
            if graph.get("depth") is not None:
                dep = graph.get("depth")
                if not isinstance(dep, int) or isinstance(dep, bool) or not (2 <= dep <= 6):
                    errors.append("graph.depth 只能是 2–6 的整数（默认展开层数）")
            if graph.get("showCards") is not None and not isinstance(graph.get("showCards"), bool):
                errors.append("graph.showCards 必须是布尔值")
            if graph.get("caption") is not None and len(str(graph.get("caption"))) > 60:
                warnings.append("graph.caption 偏长，图注建议一句话")

            derived = set(seen_ch)
            for c in chapters:
                if not _obj(c):
                    continue
                for s in c.get("sections") or []:
                    if _obj(s) and _text(s.get("id")):
                        derived.add(s["id"])
                        for kid in s.get("cardIds") or []:
                            derived.add(kid)

            manual_nodes = graph.get("nodes")
            manual_ids = set()
            if manual_nodes is not None:
                if not isinstance(manual_nodes, list):
                    errors.append("graph.nodes 必须是数组")
                else:
                    for ni, n in enumerate(manual_nodes):
                        np_ = f"graph.nodes[{ni}]"
                        if not _obj(n):
                            errors.append(f"{np_} 必须是对象")
                            continue
                        nid = n.get("id")
                        if not _text(nid):
                            errors.append(f"{np_}.id 不能为空")
                            continue
                        if str(nid).startswith("__"):
                            errors.append(f"{np_}.id 不能用 __ 开头（保留给根节点）")
                        elif nid in derived:
                            errors.append(f"{np_}.id 与自动派生的章/节/卡重名：{nid}")
                        elif nid in manual_ids:
                            errors.append(f"{np_}.id 重复：{nid}")
                        else:
                            manual_ids.add(str(nid))
                        if not _text(n.get("label")):
                            errors.append(f"{np_}.label 不能为空")
                        elif len(n["label"]) > 16:
                            warnings.append(f"{np_}.label 偏长（{n['label']}），节点建议 ≤ 8 字")
                        if _text(n.get("note")) and len(n["note"]) > 16:
                            warnings.append(f"{np_}.note 偏长（{n['note']}），副标题建议 ≤ 12 字")
                        if n.get("sec") and n["sec"] not in sec_map:
                            errors.append(f"{np_}.sec 指向不存在的小节：{n['sec']}")

                    all_ids = derived | manual_ids
                    parents = {}
                    for ni, n in enumerate(manual_nodes):
                        if not _obj(n) or not _text(n.get("id")):
                            continue
                        nid = str(n["id"])
                        pid = n.get("p")
                        if pid is None or pid == "":
                            pid = "__root"
                        if pid != "__root" and pid not in all_ids:
                            errors.append(f"graph.nodes[{ni}].p 指向不存在的节点：{pid}")
                        parents[nid] = str(pid)

                    for nid in parents:
                        seen, cur, depth = set(), nid, 1
                        while cur in parents:
                            if cur in seen:
                                errors.append(f"graph.nodes[{nid}] 的父指针成环")
                                break
                            seen.add(cur)
                            cur = parents[cur]
                            depth += 1
                            if depth > 9:
                                errors.append(f"graph.nodes[{nid}] 层级过深（>9）")
                                break

            labels = graph.get("labels")
            if labels is not None:
                if not _obj(labels):
                    errors.append("graph.labels 必须是对象")
                else:
                    for key in labels:
                        if key not in (derived | manual_ids):
                            errors.append(f"graph.labels.{key} 不是已知节点（章/节/卡/手工节点）")

            hide = graph.get("hide")
            if hide is not None:
                if not isinstance(hide, list):
                    errors.append("graph.hide 必须是数组")
                else:
                    for hid in hide:
                        if str(hid) not in (derived | manual_ids):
                            errors.append(f"graph.hide 里的 {hid} 不是已知节点")
                        if str(hid) in seen_ch:
                            warnings.append(f"graph.hide 里藏了整个第 {hid} 章")

            links = graph.get("links")
            if links is not None:
                if not isinstance(links, list):
                    errors.append("graph.links 必须是数组")
                else:
                    known = derived | manual_ids
                    seen_pairs = set()
                    for li, l in enumerate(links):
                        lp = f"graph.links[{li}]"
                        if not _obj(l):
                            errors.append(f"{lp} 必须是对象")
                            continue
                        for key in ("from", "to"):
                            v = l.get(key)
                            if not _text(v):
                                errors.append(f"{lp}.{key} 不能为空")
                            elif v not in known:
                                errors.append(f"{lp}.{key} 指向不存在的章/节/卡/手工节点：{v}")
                        a, b = l.get("from"), l.get("to")
                        if _text(a) and _text(b):
                            if a == b:
                                errors.append(f"{lp} 两端相同，不能自连")
                            pair = tuple(sorted([str(a), str(b)]))
                            if pair in seen_pairs:
                                warnings.append(f"{lp} 与前面的关联重复：{a} ↔ {b}")
                            seen_pairs.add(pair)
                        if _text(l.get("label")) and len(l["label"]) > 10:
                            warnings.append(f"{lp}.label 偏长（{l['label']}），弧上标签建议 ≤ 8 字")

    return errors, warnings


def stats(data: dict) -> dict:
    chs = data.get("chapters", [])
    cards = [k for c in chs for k in c.get("cards", [])]
    return {
        "chapters": len(chs),
        "sections": sum(len(c.get("sections", [])) for c in chs),
        "cards": len(cards),
        "hot": sum(1 for k in cards if k.get("hot")),
        "level_a": sum(1 for k in cards if k.get("level") == "A"),
        "level_b": sum(1 for k in cards if k.get("level") == "B"),
        "optional": sum(1 for k in cards if k.get("optional")),
        "intuitions": sum(1 for c in chs for s in c.get("sections", []) for b in s.get("blocks", []) if b.get("t") == "intuition"),
        "maps": sum(1 for c in chs for s in c.get("sections", []) for b in s.get("blocks", []) if b.get("t") == "map")
        + sum(1 for c in chs for l in c.get("lessons", []) for s in l.get("screens", []) if s.get("map"))
        + sum(1 for c in chs if c.get("map")),
        "trees": sum(1 for c in chs for s in c.get("sections", []) for b in s.get("blocks", []) if b.get("t") == "tree"),
        "points": sum(1 for c in chs for s in c.get("sections", []) for b in s.get("blocks", []) if b.get("t") == "points"),
        "flows": sum(1 for c in chs for s in c.get("sections", []) for b in s.get("blocks", []) if b.get("t") == "flow")
        + sum(1 for c in chs for l in c.get("lessons", []) for s in l.get("screens", []) if s.get("flow")),
        "states": sum(1 for c in chs for s in c.get("sections", []) for b in s.get("blocks", []) if b.get("t") == "state")
        + sum(1 for c in chs for l in c.get("lessons", []) for s in l.get("screens", []) if s.get("state")),
        "marks": sum(len(s.get("marks") or []) for c in chs for s in c.get("sections", []))
        + sum(len(s.get("marks") or []) for c in chs for l in c.get("lessons", []) for s in l.get("screens", [])),
        "summaries": sum(1 for c in chs for s in c.get("sections", []) if s.get("summary")),
        "svgs": sum(1 for c in chs for s in c.get("sections", []) for b in s.get("blocks", []) if b.get("t") == "svg"),
        "imgs": sum(1 for c in chs for s in c.get("sections", []) for b in s.get("blocks", []) if b.get("t") == "img"),
        "lessons": sum(len(c.get("lessons", [])) for c in chs),
        "screens": sum(len(l.get("screens", [])) for c in chs for l in c.get("lessons", [])),
        "conflicts": len(data.get("conflicts", []) or []),
        "papers": len(data.get("papers") or []),
        "paper_items": sum(len(g.get("items") or []) for p in (data.get("papers") or []) for g in (p.get("groups") or [])),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="validate study data json")
    ap.add_argument("--data", type=Path, required=True)
    a = ap.parse_args()
    try:
        data = json.loads(a.data.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"读取失败：{exc}", file=sys.stderr)
        sys.exit(2)
    errors, warnings = validate(data)
    for w in warnings:
        print("警告：" + w)
    for e in errors:
        print("错误：" + e)
    if errors:
        sys.exit(2)
    print(json.dumps(stats(data), ensure_ascii=False, indent=2))
    print("校验通过")


if __name__ == "__main__":
    main()
