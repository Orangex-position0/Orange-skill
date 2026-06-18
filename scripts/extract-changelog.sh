#!/bin/bash
# 从 CHANGELOG.md 抽取指定版本的 release notes（English + 中文 双语段落）
# 用法：./scripts/extract-changelog.sh <version>
# 版本号可以是 `1.0.0` 或 `v1.0.0`
#
# 输出：从 `## [<version>]` 行之后到下一个 `## [` 行之前的全部内容，
# 去掉首尾空行。供 `gh release create --notes-file` 使用。

set -e

if [ -z "$1" ]; then
  echo "Usage: $0 <version>   (e.g. 1.0.0 or v1.0.0)" >&2
  exit 1
fi

cd "$(git rev-parse --show-toplevel)"

VERSION="${1#v}"

if [ ! -f "CHANGELOG.md" ]; then
  echo "Error: CHANGELOG.md not found at repo root" >&2
  exit 1
fi

awk -v ver="$VERSION" '
  $0 ~ "^## \\[" ver "\\]" { in_section = 1; next }
  /^## \[/ && in_section    { in_section = 0 }
  in_section {
    if (!started && NF == 0) next
    started = 1
    buf = buf $0 "\n"
  }
  END {
    sub(/\n+$/, "", buf)
    printf "%s", buf
  }
' CHANGELOG.md
