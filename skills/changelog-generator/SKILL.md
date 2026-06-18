---
name: changelog-generator
description: >
  生成和更新 CHANGELOG.md 文件，遵循 Keep a Changelog 格式规范。
  当用户要求"生成 changelog"、"更新 changelog"、"写变更日志"、"记录变更"时触发。
  支持基于 git commit 自动分析或用户提供的手动描述生成 changelog 条目。
---

# Changelog Generator

基于 [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) 格式规范生成或更新 CHANGELOG.md。

## 工作流程

### 第一步：确定生成依据

使用 AskUserQuestion 询问用户变更来源：

- **选项 A（默认）**：自动分析最新 git commit
- **选项 B**：用户手动描述变更内容
- **选项 C**：分析指定的 commit（推荐提供 commit hash 以确保精确定位，也支持范围如 `abc123..def456`）

### 第二步：收集变更信息

**自动模式**（选项 A / C）：
1. 运行 `git log --format="%H %s"` 获取 commit 信息
2. 对于选项 C，优先使用用户提供的 commit hash 执行 `git show <hash>` 和 `git diff <hash>~1 <hash>` 获取精确变更
3. 运行 `git show --stat <hash>` 查看具体文件变更
4. 根据 commit message 和 diff 内容，将变更分类到对应段落

**手动模式**（选项 B）：
1. 询问用户变更的具体内容
2. 根据用户描述进行分类

### 第三步：分类变更

将每条变更归入以下分类之一：

| 分类 | 用途 |
|------|------|
| Added | 新功能 |
| Changed | 已有功能的变更 |
| Deprecated | 即将弃用的功能 |
| Removed | 已删除的功能 |
| Fixed | Bug 修复 |
| Security | 安全相关修复 |

空分类不输出。每条以 `- ` 开头。

### 第四步：写入 CHANGELOG.md

**如果项目中已有 CHANGELOG.md：**
- 将新条目插入 `[Unreleased]` 段落下（在已有内容之前）
- 如无 `[Unreleased]` 段落，则在文件头之后创建

**如果项目中没有 CHANGELOG.md：**
- 使用下方模板创建新文件

### 第五步：更新版本链接

检查文件底部的链接区域：
- 确保 `[unreleased]` 链接指向最新版本的比较地址
- 格式：`[unreleased]: https://github.com/[USER]/[PROJECT]/compare/v上一版本...HEAD`
- 尝试从 `git remote get-url origin` 提取 GitHub 仓库地址

## 模板

```markdown
# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
-

### Changed
-

### Deprecated
-

### Removed
-

### Fixed
-

### Security
-

---

[unreleased]: https://github.com/[USER]/[PROJECT]/compare/v0.0.0...HEAD
```

## 详细格式说明

完整格式规范参见 [format-guide.md](references/format-guide.md)。
