# 项目简历与答辩素材

## 一句话介绍

AI_3D_Talker 是一个面向 Windows、Web 和手机 PWA 的多端 AI 助手平台，通过六边形架构
统一 Agent、LLM Provider、会话持久化和流式 API，并为后续 ASR、TTS 与 Unity 3D 数字人
保留稳定扩展边界。

## 简历描述（可直接调整）

- 独立设计并实现 Python 3.10 + PySide6 + FastAPI + React/TypeScript 多端 AI 助手，
  Windows、Web 与手机 PWA 复用统一 Agent 核心和 SSE 流式对话协议。
- 抽象可替换 `LLMProvider` 与 Repository 接口，接入 DeepSeek/Mock，使用 SQLite WAL、
  Windows Credential Manager 和分层配置实现会话持久化与密钥隔离。
- 建立 Ruff、Mypy、Pytest/Qt、TypeScript、ESLint、SSR、PyInstaller 和 GitHub Actions
  质量流水线，Python 分支覆盖率门禁不低于 78%，并生成可校验的 Windows x64 发布包。

## 可量化证据

- 3 类客户端形态：Windows、桌面 Web、手机 PWA。
- 2 个 LLM Provider：DeepSeek 与离线 Mock。
- 版本化 `/api/v1` API，支持 SSE 流式响应与 OpenAPI 契约。
- 29 项 Python 自动化测试，覆盖领域、应用、数据库、API、版本元数据和 Qt UI。
- 1440×900 与 390×844 真实浏览器响应式验收。
- Windows 便携包、SHA-256、PR CI 和标签自动 Release。

## 面试展开方向

- 为什么 AgentFacade 位于应用层，而 DeepSeek 位于基础设施层。
- 如何避免 PySide6 主线程阻塞，以及如何修复 QThread 销毁竞态。
- SSE 与 WebSocket 在当前单向 token 流式场景下的取舍。
- API Key 为什么不能进入浏览器，以及本机、局域网、公网三种信任边界。
- 如何在 V2 接入本地 Qwen、ASR/TTS，而不修改现有桌面和 Web 业务代码。
