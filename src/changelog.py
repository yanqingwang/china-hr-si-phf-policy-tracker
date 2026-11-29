#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CHANGELOG：每次数据更新追加一条记录（最新在上），README 链接到此文件。"""
import datetime as dt
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PATH = REPO / "CHANGELOG.md"

HEADER = (
    "# 变更记录\n\n"
    "> 每次数据更新在此追加一条，最新在上；README 顶部「最近一次变化」是同一份摘要。\n"
    "> 周报见 [`reports/`](reports/)，政策总表见 [`reports/社保公积金政策.md`](reports/社保公积金政策.md)。\n\n"
)
MARKER = "<!-- CHANGELOG-ENTRY:{date} -->"
RE_ENTRY = re.compile(r"<!-- CHANGELOG-ENTRY:(.*?) -->\n(.*?)(?=\n<!-- CHANGELOG-ENTRY:|\Z)", re.S)


def render_entry(summary: dict, date: str) -> str:
    p = summary.get("policy") or {}
    i = summary.get("insurance") or {}
    lines = [f"## {date}", ""]
    if p.get("new_count"):
        lines.append(f"**政策条目**：新增 {p['new_count']} 条，涉及 {p.get('new_cities', 0)} 个城市/地区")
        types = p.get("top_types") or {}
        if types:
            lines.append("- 类型：" + "、".join(f"{k} {v} 条" for k, v in list(types.items())[:6]))
        cities = p.get("cities") or []
        if cities:
            lines.append("- 城市：" + "、".join(cities[:10]) + ("…" if len(cities) > 10 else ""))
    else:
        lines.append("**政策条目**：无新增")
    if i.get("changed") and i.get("cities"):
        lines.append(f"**五险一金**：{i['cities']} 个城市 / {i.get('fields', 0)} 个字段变化")
        for city, items in list((i.get("detail") or {}).items())[:5]:
            if isinstance(items, list):
                lines.append(f"- {city}：" + "；".join(str(x)[:80] for x in items[:3]))
    else:
        lines.append("**五险一金**：无变化")
    d = dt.date.fromisoformat(date)
    week = f"{d.isocalendar()[0]}-W{d.isocalendar()[1]:02d}"
    lines += ["", f"报告：[周报](reports/{week}.md) · [政策总表](reports/社保公积金政策.md)"]
    return MARKER.format(date=date) + "\n" + "\n".join(lines) + "\n"


def append(summary: dict, date: str) -> bool:
    """同一天重复运行只保留一条；历史条目原样保留。"""
    if not summary:
        return False
    entries = {}
    if PATH.exists():
        for m in RE_ENTRY.finditer(PATH.read_text(encoding="utf-8")):
            entries[m.group(1)] = m.group(0)
    entries[date] = render_entry(summary, date)
    body = "\n".join(entries[k].rstrip() for k in sorted(entries, reverse=True))
    PATH.write_text(HEADER + body + "\n", encoding="utf-8")
    return True
