#!/usr/bin/env python3
"""
Post-commit hook 调用：解析最新 commit subject，按 type 追加条目到
CHANGELOG.md 的 [Unreleased] section。

type -> Keep a Changelog section 映射:
  feat                       -> Added
  fix                        -> Fixed
  perf / refactor            -> Changed
  revert                     -> Removed
  docs / style / test / build
  / ci / chore               -> Changed (default)

保持 Keep a Changelog 推荐的 section 顺序：
  Added → Changed → Deprecated → Removed → Fixed → Security

幂等：同一条目（基于 description 文本）已在文件中则跳过。
非阻塞：任何失败都打印警告后 exit 0，不影响 git commit。
"""
import re
import sys
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CHANGELOG = REPO_ROOT / "CHANGELOG.md"

SECTION_ORDER = ["Added", "Changed", "Deprecated", "Removed", "Fixed", "Security"]

TYPE_TO_SECTION = {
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


def section_priority(name):
    """Sort priority for a section name. Unknown sections go last."""
    try:
        return SECTION_ORDER.index(name)
    except ValueError:
        return len(SECTION_ORDER)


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


def parse_unreleased_block(lines, unreleased_idx):
    """
    解析 [Unreleased] 块内的 sections。
    返回 (block_end_idx, sections_dict)。
    """
    block_end = len(lines)
    for i in range(unreleased_idx + 1, len(lines)):
        if lines[i].startswith("## "):
            block_end = i
            break

    sections = {}
    current = None
    for i in range(unreleased_idx + 1, block_end):
        line = lines[i]
        m = re.match(r"^###\s+(.+?)\s*$", line)
        if m:
            current = m.group(1).strip()
            sections.setdefault(current, [])
        elif current is not None and line.startswith("- "):
            sections[current].append(line)
    return block_end, sections


def rebuild_block(sections):
    """按 Keep a Changelog 推荐顺序重建 [Unreleased] 块内容。"""
    out = [""]
    for name in sorted(sections.keys(), key=section_priority):
        entries = sections[name]
        if not entries:
            continue
        out.append(f"### {name}")
        out.extend(entries)
        out.append("")
    return out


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
    section = TYPE_TO_SECTION.get(type_, "Changed")
    entry = f"- {desc}"

    if not CHANGELOG.exists():
        print(f"[changelog] CHANGELOG.md missing at {CHANGELOG}")
        return 0

    lines = CHANGELOG.read_text(encoding="utf-8").split("\n")

    # 全局去重：条目已存在于文件任何位置则跳过
    if entry in lines:
        print(f"[changelog] skip duplicate: {entry}")
        return 0

    unreleased_idx = ensure_unreleased(lines)
    if unreleased_idx is None:
        print("[changelog] no [Unreleased] and no version header — skip")
        return 0

    block_end, sections = parse_unreleased_block(lines, unreleased_idx)
    sections.setdefault(section, []).append(entry)

    new_block = rebuild_block(sections)
    new_lines = lines[:unreleased_idx + 1] + new_block + lines[block_end:]

    CHANGELOG.write_text("\n".join(new_lines), encoding="utf-8")
    print(f"[changelog] added {entry} under ### {section}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
