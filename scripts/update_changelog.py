#!/usr/bin/env python3
"""
Post-commit hook 调用：解析最新 commit subject，追加条目到
CHANGELOG.md [Unreleased] 的 `### English Changelog` 段。

CHANGELOG.md 每个版本下分两段：
  - `### English Changelog`：本脚本自动追加（按 commit type 加 Keep a Changelog
    类别前缀，如 `__Added__`、`__Fixed__`）。发版时可人工重写为更有意义的主题。
  - `### 中文更新日志`：由人工在发版前翻译补全。

type → Keep a Changelog 类别前缀:
  feat                       -> Added
  fix                        -> Fixed
  perf / refactor            -> Changed
  revert                     -> Removed
  docs / style / test / build
  / ci / chore               -> Changed

幂等：同一条目（基于完整文本）已在文件任何位置存在则跳过。
非阻塞：任何失败都打印警告后 exit 0，不影响 git commit。
"""
import re
import sys
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CHANGELOG = REPO_ROOT / "CHANGELOG.md"

TYPE_TO_CATEGORY = {
    "feat": "Added",
    "fix": "Fixed",
    "perf": "Changed",
    "refactor": "Changed",
    "revert": "Removed",
    "docs": "Changed",
    "style": "Changed",
    "test": "Changed",
    "build": "Changed",
    "ci": "Changed",
    "chore": "Changed",
}

SUBJECT_RE = re.compile(
    r"^(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)"
    r"(?:\([^)]+\))?"
    r"!?"
    r": (.+)$"
)

VERSION_HEADER_RE = re.compile(r"^##\s+\[\d+\.\d+\.\d+\]")


def get_latest_subject():
    r = subprocess.run(
        ["git", "log", "-1", "--pretty=%s"],
        capture_output=True, text=True, cwd=REPO_ROOT,
    )
    return r.stdout.strip()


def ensure_unreleased(lines):
    """
    找到 [Unreleased] 行；缺失时在第一个版本号 header 前插入。
    返回 [Unreleased] 行的 index，或 None（无法插入）。
    """
    for i, l in enumerate(lines):
        if l.strip() == "## [Unreleased]":
            return i
    for i, l in enumerate(lines):
        if VERSION_HEADER_RE.match(l):
            lines.insert(i, "")
            lines.insert(i, "## [Unreleased]")
            return i
    return None


def find_block_end(lines, unreleased_idx):
    """[Unreleased] 块结束 = 下一个 `## ` 行索引，或文件末尾。"""
    for i in range(unreleased_idx + 1, len(lines)):
        if lines[i].startswith("## "):
            return i
    return len(lines)


def find_or_create_english_section(lines, unreleased_idx, block_end):
    """
    在 [Unreleased] 块内查找 `### English Changelog` 段头；
    缺失时插入 `### English Changelog` + 空段 + `### 中文更新日志` 双语结构。
    返回 (english_start_idx, possibly_updated_block_end)。
    """
    for i in range(unreleased_idx + 1, block_end):
        if lines[i].strip() == "### English Changelog":
            return i, block_end

    scaffold = ["", "### English Changelog", "", "### 中文更新日志", ""]
    for offset, content in enumerate(scaffold):
        lines.insert(unreleased_idx + 1 + offset, content)
    return unreleased_idx + 2, block_end + len(scaffold)


def find_insert_position(lines, english_start, block_end):
    """
    在 `### English Changelog` 段内定位新条目的插入位置：
      - 若段内已有条目：返回最后一个 `- ` 行 + 1
      - 若段内无条目：返回段头 + 2（跳过空行）
    """
    last_entry = None
    for i in range(english_start + 1, block_end):
        if lines[i].startswith("### "):
            break
        if lines[i].startswith("- "):
            last_entry = i
    if last_entry is None:
        return english_start + 2
    return last_entry + 1


def main():
    subject = get_latest_subject()
    if not subject:
        print("[changelog] no commits")
        return 0

    if subject == "chore: update CHANGELOG [auto]":
        return 0

    m = SUBJECT_RE.match(subject)
    if not m:
        print(f"[changelog] skip non-conventional subject: {subject!r}")
        return 0

    type_, desc = m.group(1), m.group(2)
    category = TYPE_TO_CATEGORY.get(type_, "Changed")
    entry = f"- __{category}__: {desc}"

    if not CHANGELOG.exists():
        print(f"[changelog] CHANGELOG.md missing at {CHANGELOG}")
        return 0

    lines = CHANGELOG.read_text(encoding="utf-8").split("\n")

    if entry in lines:
        print(f"[changelog] skip duplicate: {entry}")
        return 0

    unreleased_idx = ensure_unreleased(lines)
    if unreleased_idx is None:
        print("[changelog] no [Unreleased] and no version header — skip")
        return 0

    block_end = find_block_end(lines, unreleased_idx)
    english_start, block_end = find_or_create_english_section(
        lines, unreleased_idx, block_end
    )
    insert_at = find_insert_position(lines, english_start, block_end)

    lines.insert(insert_at, entry)
    CHANGELOG.write_text("\n".join(lines), encoding="utf-8")
    print(f"[changelog] added {entry} under ### English Changelog")
    return 0


if __name__ == "__main__":
    sys.exit(main())
