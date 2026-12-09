#!/usr/bin/env python3
"""从 data/works/brahms.yaml 生成勃拉姆斯作品页（content/works/brahms/*.md）。

数据唯一来源是 data/works/brahms.yaml；作品页是生成物，不要手工改，
改数据文件后重新跑本脚本：

    python3 scripts/generate-work-pages.py

本脚本会删掉 content/works/brahms/ 下所有 .md 后重新生成，
因此手工写在作品页里的内容会被覆盖——版本对照请先填进数据文件
（后续加 versions 字段）或写到 content/notes/ 的笔记里。
"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "works" / "brahms.yaml"
OUT = ROOT / "content" / "works" / "brahms"


GENRE_ZH = {
    "Orchestral": "管弦乐",
    "Chamber": "室内乐",
    "Piano": "钢琴",
    "Vocal": "声乐",
    "Choral": "合唱",
}


def slug(entry_id: str) -> str:
    return entry_id.lower()


def yaml_scalar(value):
    """Render a small YAML scalar, quoting when needed."""
    if value is None:
        return '""'
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    text = str(value)
    if text == "" or re.search(r'[:#\n"\']', text) or text != text.strip():
        return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return text


def main() -> int:
    data = yaml.safe_load(DATA.read_text(encoding="utf-8"))
    works = data["works"]
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.md"):
        old.unlink()
    for w in works:
        name = slug(w["id"])
        lines = ["---"]
        lines.append(f'title: {yaml_scalar(w["title_zh"])}')
        lines.append(f'title_zh: {yaml_scalar(w["title_zh"])}')
        lines.append(f'title_original: {yaml_scalar(w.get("title_original", ""))}')
        lines.append(f'work_id: {yaml_scalar(w["id"])}')
        lines.append(f'catalog_no: {yaml_scalar(w["opus"])}')
        lines.append(f'composer: "Johannes Brahms (约翰内斯·勃拉姆斯)"')
        lines.append('era: "Romantic"')
        lines.append(f'year: {yaml_scalar(w.get("year", ""))}')
        lines.append(f'genre_zh: {yaml_scalar(GENRE_ZH.get(w.get("genre", ""), w.get("genre", "")))}')
        if w.get("movements") is not None:
            lines.append(f'movements: {w["movements"]}')
        if w.get("notes"):
            lines.append(f'notes: {yaml_scalar(w["notes"])}')
        lines.append("draft: false")
        lines.append("---")
        lines.append("")
        lines.append(f'{w["title_zh"]}（{w.get("title_original", "")}），{w["opus"]}。')
        lines.append("")
        lines.append("版本对照见本页“名盘演绎版本横向对比”一节；相关笔记见页底。")
        lines.append("")
        (OUT / f"{name}.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"generated {len(works)} work pages in {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
