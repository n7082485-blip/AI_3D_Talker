# 项目状态

更新时间：2026-07-24

## 当前版本

- 产品版本：0.1.0
- 当前里程碑：M3 Agent 与共享 API（已完成）

## 已完成

- 已确认实际桌面路径和全新项目目标目录。
- 已确认 CPython 3.10.10 64 位。
- 已创建独立 `.venv`。
- 已确定共享 Python 核心、FastAPI、PySide6 和 PWA 的多客户端策略。
- 已建立 `src` 工程布局、产品文档、架构文档和 ADR。
- 已配置依赖、测试、静态检查和 Windows 脚本。
- 已生成 `requirements.lock` 并在 `.venv` 安装全部 M1 依赖。
- 已通过 ruff、格式、mypy、2 个 pytest 测试和启动冒烟测试。
- 已找到现有 Git for Windows，并初始化 `main` 分支仓库。
- 已实现结构化聊天消息、请求、响应、流式分块和能力描述。
- 已实现可替换 `LLMProvider` 接口与离线 `MockLLMProvider`。
- 已实现类型化设置、Provider 配置验证和平台标准数据目录。
- 已实现滚动日志和 API Key 脱敏过滤器。
- 已建立稳定错误代码体系。
- M2 质量门禁通过：ruff、格式、mypy 和 8 个 pytest 测试。
- 已实现不可变 Conversation 聚合、线程安全内存仓库和 ConversationService。
- 已实现供桌面、API 和未来客户端共用的 AgentFacade。
- 已实现 DeepSeek OpenAI 兼容适配器、流式输出和错误映射。
- 已实现 `/api/v1` 健康、会话和聊天接口及 OpenAPI 文档。
- 已增加本地 API 运行脚本并完成真实进程 HTTP 冒烟测试。
- M3 质量门禁通过：ruff、格式、mypy 和 14 个 pytest 测试。

## 已知限制

- 当前已具备 Mock/DeepSeek 核心和 API，尚未实现桌面窗口或 Web/PWA 界面。
- 当前 Codex 进程未继承 Git PATH，工程操作暂时使用 Git 的绝对路径。
- 尚未创建远端 GitHub 仓库；在 V1 功能和 README 达到展示标准前不推送。

## 下一里程碑

M4：非阻塞 PySide6 桌面聊天窗口、流式显示、取消和错误状态。
