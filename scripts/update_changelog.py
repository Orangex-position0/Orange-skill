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

幂等：同一条目（基于 description 文本）不重复追加。
非阻塞：任何失败都打印警告后 exit 0，不影响 git commit。
"""
import re
import sys
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CHANGELOG = REPO_ROOT / "CHANGELOG.md"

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


def get_latest_subject():
    r = subprocess.run(
        ["git", "log", "-1", "--pretty=%s"],
        capture_output=True, text=True, cwd=REPO_ROOT,
    )
    return r.stdout.strip()


def main():
    subject = get_latest_subject()
    if not subject:
        print("[changelog] no commits")
        return 0

    # 防递归：跳过自动 changelog commit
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

    # 简单去重：entry 文本已存在则跳过
    if entry in lines:
        print(f"[changelog] skip duplicate: {entry}")
        return 0

    # 找 [Unreleased] 行
    try:
        unreleased_idx = next(
            i for i, l in enumerate(lines) if l.strip() == "## [Unreleased]"
        )
    except StopIteration:
        print("[changelog] no [Unreleased] section in CHANGELOG.md")
        return 0

    # 找 [Unreleased] 块结束（下一个 ## 或文件末）
    block_end = len(lines)
    for i in range(unreleased_idx + 1, len(lines)):
        if lines[i].startswith("## "):
            block_end = i
            break

    # 在块内找现有 section
    section_idx = None
    for i in range(unreleased_idx + 1, block_end):
        if lines[i].strip() == f"### {section}":
            section_idx = i
            break

    if section_idx is not None:
        # section 已存在：找 section 内最后一条 - 开头的行，在其后插入
        insert_at = section_idx + 1
        for i in range(section_idx + 1, block_end):
            if lines[i].startswith("### "):
                break
            if lines[i].startswith("- "):
                insert_at = i + 1
        lines.insert(insert_at, entry)
    else:
        # section 不存在：在 [Unreleased] 标题后插入新 section
        # 跳过紧跟的空行
        insert_at = unreleased_idx + 1
        while insert_at < block_end and lines[insert_at].strip() == "":
            insert_at += 1
        # 倒序 insert 实现"按顺序插入 section / entry / 空行"
        lines.insert(insert_at, "")
        lines.insert(insert_at, entry)
        lines.insert(insert_at, f"### {section}")

    CHANGELOG.write_text("\n".join(lines), encoding="utf-8")
    print(f"[changelog] added {entry} under ### {section}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
