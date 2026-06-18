#!/bin/bash
# 基于 git tag + CHANGELOG.md 创建 GitHub Release
# 用法：./scripts/create-release.sh <version> [title]
#
# 参数：
#   version - 版本号，如 `1.0.0` 或 `v1.0.0`（必须已存在对应 tag）
#   title   - 可选，release 标题。默认 `v<x.y.z>`。
#             可传主题：`"1.0.0 Forge 🎯"`（推荐风格，参考 tw93/Waza）。
#
# release notes 从 CHANGELOG.md 对应版本段落抽取（双语）。
# 前置条件：已安装 `gh` CLI 并通过 `gh auth login` 登录。

set -e

cd "$(git rev-parse --show-toplevel)"

if [ -z "$1" ]; then
  echo "Usage: $0 <version> [title]" >&2
  echo "  e.g. $0 1.0.0 \"1.0.0 Forge 🎯\"" >&2
  exit 1
fi

VERSION_RAW="$1"
VERSION="${VERSION_RAW#v}"
TAG="v${VERSION}"
TITLE="${2:-${TAG}}"

# 校验 tag 存在
if ! git rev-parse -q --verify "refs/tags/${TAG}" >/dev/null; then
  echo "Error: tag ${TAG} does not exist." >&2
  echo "  create it first: git tag -a ${TAG} -m \"${TAG}: ...\"" >&2
  exit 1
fi

# 校验 CHANGELOG 存在
if [ ! -f "CHANGELOG.md" ]; then
  echo "Error: CHANGELOG.md not found at repo root" >&2
  exit 1
fi

# 抽取 release notes
NOTES="$(./scripts/extract-changelog.sh "${VERSION}")"
if [ -z "$NOTES" ]; then
  echo "Error: no entry for ${VERSION} in CHANGELOG.md" >&2
  exit 1
fi

# 校验 gh CLI 可用
if ! command -v gh >/dev/null 2>&1; then
  echo "Error: gh CLI not installed. Install from https://cli.github.com/" >&2
  exit 1
fi
if ! gh auth status >/dev/null 2>&1; then
  echo "Error: gh not authenticated. Run: gh auth login" >&2
  exit 1
fi

# 写入临时文件（避免丢失多行格式）
NOTES_FILE="$(mktemp)"
trap 'rm -f "$NOTES_FILE"' EXIT
printf '%s\n' "$NOTES" > "$NOTES_FILE"

cat <<EOF
Creating GitHub Release:
  tag:    ${TAG}
  title:  ${TITLE}
  notes:  ($(wc -l < "$NOTES_FILE") lines from CHANGELOG.md [${VERSION}])

EOF

gh release create "$TAG" \
  --title "$TITLE" \
  --notes-file "$NOTES_FILE"

echo "✓ Release ${TAG} created: $(gh release view "$TAG" --json url --jq .url)"
