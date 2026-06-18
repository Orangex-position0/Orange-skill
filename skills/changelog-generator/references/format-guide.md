# Changelog 模板格式说明

## 分类说明

| 分类 | 用途 | 示例 |
|------|------|------|
| **Added** | 新功能 | 新实现的 RPC 序列化方案 |
| **Changed** | 已存在功能的变更 | 重构了 Tauri 状态管理逻辑 |
| **Deprecated** | 即将在后续版本删除的功能 | 标记旧版 API 为弃用 |
| **Removed** | 在当前版本已删除的功能 | 移除了遗留的兼容性代码 |
| **Fixed** | 修复的 Bug | 修复了边界条件下的内存泄漏 |
| **Security** | 修复的安全漏洞 | 更新了有漏洞的依赖库 |

## 版本规则

- 标题格式：`## [版本号] - YYYY-MM-DD`
- 版本号遵循 [Semantic Versioning](https://semver.org/spec/v2.0.0.html)：`MAJOR.MINOR.PATCH`
- 底部包含版本比较链接

## Unreleased 段落

- 所有未发布的改动先记录在 `## [Unreleased]` 下
- 发布时将 Unreleased 内容移至具体版本号段落，附上发布日期
- 每次 Unreleased 清空后，重建新的 Unreleased 段落

## 链接格式

底部维护版本比较链接：

```markdown
[unreleased]: https://github.com/[USER]/[PROJECT]/compare/v上一版本...HEAD
[版本号]: https://github.com/[USER]/[PROJECT]/releases/tag/v版本号
```

## 写作要点

- 每条变更以 `- ` 开头，简洁描述改动内容
- 从用户/开发者视角描述"做了什么"，而非"怎么做的"
- 空分类段落应省略，不要留空标题
- 同一版本下按 Added → Changed → Deprecated → Removed → Fixed → Security 顺序排列
