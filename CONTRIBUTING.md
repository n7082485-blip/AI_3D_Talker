# 贡献指南

感谢参与 AI_3D_Talker。项目采用小步、可测试、可回滚的迭代方式。

## 开发流程

1. 从 `main` 创建短生命周期分支。
2. 运行 `scripts/setup.ps1`；Web 开发再运行 `scripts/setup_web.ps1`。
3. 新功能先明确领域边界和公共契约，避免 GUI 直接依赖具体模型。
4. 为行为变化增加单元、集成或 UI 回归测试。
5. 提交前运行 `scripts/test_all.ps1`。
6. PR 说明问题、方案、验证结果、风险和截图（若涉及界面）。

## 架构规则

- `domain` 不依赖框架和基础设施。
- 外部模型实现 `LLMProvider`，外部存储实现 `ConversationRepository`。
- Windows、Web、未来移动端和 Unity 都通过 Agent/API 共享业务能力。
- 密钥不得进入源码、日志、截图、Issue 或测试夹具。
- 不提交模型权重、数据库、构建产物和本地配置。

## 提交信息

使用清晰的 Conventional Commits 风格，例如：

```text
feat: add provider routing policy
fix: wait for qt worker teardown
test: cover streaming api contract
docs: clarify local network security
```
