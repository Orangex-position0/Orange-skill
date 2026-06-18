#!/bin/bash
# 一次性启用项目级 git hooks
# 用法：./scripts/setup-hooks.sh

set -e
cd "$(git rev-parse --show-toplevel)"

git config core.hooksPath .githooks
chmod +x .githooks/commit-msg .githooks/post-commit 2>/dev/null || true

echo "✓ git hooks enabled (.githooks/)"
echo "  - commit-msg : 强制 Conventional Commits 格式"
echo "  - post-commit: 自动追加条目到 CHANGELOG.md [Unreleased]"
