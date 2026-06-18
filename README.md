# my-skills

我的个人 Claude Code skills 集合。

## 安装

```bash
npx skills@latest add <your-username>/skills -a claude-code -g -y
```

## 包含的 skills

| Skill                  | 用途                                   |
| ---------------------- | -------------------------------------- |
| api-query              | 任意语言/库的 API 学习工具             |
| changelog-generator    | Keep a Changelog 规范生成器            |
| codebase-learner       | 代码库渐进式学习材料生成               |
| code-interview         | 交互式代码面试模拟器                   |
| ppp-generator          | PPP（Progress-Plans-Problems）工作文档 |
| project-interview-prep | 项目面试题生成                         |
| repo-analyzer          | 仓库架构与技术栈分析                   |
| tech-blog-coach        | 费曼学习法技术博客教练                 |

## 更新

```bash
npx skills@latest update
```

## 开发

### 首次 clone 后启用 git hooks

```bash
./scripts/setup-hooks.sh
```

启用后：
- `commit-msg`：强制 commit message 符合 Conventional Commits（不合规会被拒）
- `post-commit`：自动追加条目到 `CHANGELOG.md` 的 `[Unreleased]`

### 发版流程

1. 在 Claude Code 里跑 `/changelog-generator` 整理 `[Unreleased]`
2. 改 `CHANGELOG.md`：`[Unreleased]` → `[1.x.y] - YYYY-MM-DD`，新建空 `[Unreleased]`
3. `git commit -m "chore: release v1.x.y"`
4. `git tag -a v1.x.y -m "v1.x.y: ..."`

## License

MIT
