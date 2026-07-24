# 项目状态

更新时间：2026-07-24

## 当前版本

- 产品版本：0.1.0
- 当前里程碑：M2 配置、日志与 LLM 契约（已完成）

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

## 已知限制

- 当前只有工程引导入口，尚未实现 LLM 契约、API、桌面窗口或 Web/PWA 界面。
- 当前 Codex 进程未继承 Git PATH，工程操作暂时使用 Git 的绝对路径。
- 尚未创建远端 GitHub 仓库；在 V1 功能和 README 达到展示标准前不推送。

## 下一里程碑

M3：会话服务、AgentFacade、DeepSeek Provider 和 FastAPI 服务接口。
