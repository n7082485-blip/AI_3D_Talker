# 安全策略

## 支持范围

当前 `0.1.x` 为开发版本，只承诺修复 `main` 分支和最新 GitHub Release 中确认的安全问题。

## 报告漏洞

请优先使用 GitHub 仓库的 Private vulnerability reporting 提交安全问题，不要创建公开
Issue。报告应包含影响范围、复现条件、最小复现步骤和建议缓解措施，但不得包含真实 API
Key、聊天数据库或其他个人数据。

## 已知边界

- 本地 API 默认绑定 `127.0.0.1`，局域网模式不包含身份认证。
- Web 客户端不保存 DeepSeek Key；密钥由 Python 后端或 Windows 凭据库管理。
- Windows 便携包尚未进行 Authenticode 签名。
- 在认证、HTTPS、限流和审计完成前，不支持公网暴露 API。
