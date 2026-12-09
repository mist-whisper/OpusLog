# 作品索引数据

本目录是索引的数据唯一来源。模板（`layouts/`）只负责渲染，不在这里之外的
地方再维护一份作品清单。

- `brahms.yaml`：勃拉姆斯全集，Op. 1–122 按套计 125 首 + WoO 14 首，共 139 首。
  - 字段：`id`（如 `BRA-Op83`）、`opus`、`title_zh`、`title_original`、
    `title_en`、`title_source`、`title_source_note`、`year`、`genre`、
    `movements`、`version_count`，可选 `key`、`notes`。
  - `title_source` 只能是 `authoritative` 或 `self-translated`：
    - `authoritative`：Apple 古典乐或其他权威中文来源已有译名，`title_source_note`
      写明具体来源（如“Apple Music Classical”“中文维基百科”）。
    - `self-translated`：权威来源没有，由我们按通俗口径自译，
      `title_source_note` 写“自译：调性 + 体裁 + 序号”之类的依据。
    - 没核实过的译名不要标 `authoritative`。
- `dvorak.yaml` / `ravel.yaml`：尚未整理，本次不建空文件占位。
- 作品页由 `scripts/generate-work-pages.py` 从本目录生成，
  改数据后跑一遍脚本再提交；不要手工改 `content/works/` 下的生成文件。
