#!/usr/bin/env python3
"""从 data/works/<composer>.yaml 生成作品页（content/works/<composer>/*.md）。

数据文件是唯一来源；作品页是生成物，不要手工改，
改数据文件后重新跑本脚本：

    python3 scripts/generate-work-pages.py [brahms|dvorak|ravel]

不带参数时两边都生成。本脚本会删掉目标目录下所有 .md 后重新生成，
因此手工写在作品页里的内容会被覆盖——版本对照请先填进数据文件
（后续加 versions 字段）或写到 content/notes/ 的笔记里。
"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent

GENRE_ZH = {
    "Orchestral": "管弦乐",
    "Ballet": "芭蕾",
    "Opera": "歌剧",
    "Chamber": "室内乐",
    "Piano": "钢琴",
    "Vocal": "声乐",
    "Choral": "合唱",
}

COMPOSERS = {
    "brahms": {
        "data": ROOT / "data" / "works" / "brahms.yaml",
        "out": ROOT / "content" / "works" / "brahms",
        "composer": "Johannes Brahms (约翰内斯·勃拉姆斯)",
        "era": "Romantic",
        "index_url": "composers/brahms/",
        "index_label": "勃拉姆斯全集",
    },
    "dvorak": {
        "data": ROOT / "data" / "works" / "dvorak.yaml",
        "out": ROOT / "content" / "works" / "dvorak",
        "composer": "Antonín Dvořák (安东宁·德沃夏克)",
        "era": "Romantic",
        "index_url": "composers/dvorak/",
        "index_label": "德沃夏克全集",
    },
    "ravel": {
        "data": ROOT / "data" / "works" / "ravel.yaml",
        "out": ROOT / "content" / "works" / "ravel",
        "composer": "Maurice Ravel (莫里斯·拉威尔)",
        "era": "Impressionism",
        "index_url": "composers/ravel/",
        "index_label": "拉威尔全集",
    },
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


def catalog_str(w) -> str:
    """正文里的编号：勃拉姆斯用 Op. 号；德沃夏克用 B. 号为主、Op. 号为辅；拉威尔用 M. 号。"""
    opus = w["opus"]
    alt = w.get("opus_alt") or ""
    return f"{opus}（{alt}）" if alt else opus


def generate(name: str, cfg: dict) -> int:
    data = yaml.safe_load(cfg["data"].read_text(encoding="utf-8"))
    works = data["works"]
    out = cfg["out"]
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.md"):
        old.unlink()
    for w in works:
        lines = ["---"]
        lines.append(f'title: {yaml_scalar(w["title_zh"])}')
        lines.append(f'title_zh: {yaml_scalar(w["title_zh"])}')
        lines.append(f'title_original: {yaml_scalar(w.get("title_original", ""))}')
        lines.append(f'work_id: {yaml_scalar(w["id"])}')
        lines.append(f'catalog_no: {yaml_scalar(w["opus"])}')
        if w.get("opus_alt"):
            lines.append(f'catalog_alt: {yaml_scalar(w["opus_alt"])}')
        lines.append(f'composer_key: "{name}"')
        lines.append(f'composer_index_url: "{cfg["index_url"]}"')
        lines.append(f'composer_index_label: "{cfg["index_label"]}"')
        lines.append(f'composer: "{cfg["composer"]}"')
        lines.append(f'era: "{cfg["era"]}"')
        lines.append(f'year: {yaml_scalar(w.get("year", ""))}')
        lines.append(f'genre_zh: {yaml_scalar(GENRE_ZH.get(w.get("genre", ""), w.get("genre", "")))}')
        if w.get("movements") is not None:
            lines.append(f'movements: {w["movements"]}')
        if w.get("notes"):
            lines.append(f'notes: {yaml_scalar(w["notes"])}')
        if w.get("background"):
            lines.append(f'background: {yaml_scalar(w["background"])}')
        if w.get("background_source"):
            lines.append(f'background_source: {yaml_scalar(w["background_source"])}')
        lines.append("draft: false")
        lines.append("---")
        lines.append("")
        lines.append(f'{w["title_zh"]}（{w.get("title_original", "")}），{catalog_str(w)}。')
        lines.append("")
        (out / f"{slug(w['id'])}.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"generated {len(works)} work pages in {out}")
    return len(works)


def main(argv) -> int:
    names = argv[1:] or list(COMPOSERS)
    for name in names:
        if name not in COMPOSERS:
            print(f"unknown composer: {name} (use: {', '.join(COMPOSERS)})", file=sys.stderr)
            return 2
        generate(name, COMPOSERS[name])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
