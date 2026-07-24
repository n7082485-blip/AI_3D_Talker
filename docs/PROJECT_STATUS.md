# 项目状态

更新时间：2026-07-24

## 当前版本

- 产品版本：1.0.0
- 当前里程碑：V1.0.0 本地正式版（已完成）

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
- 已实现 Windows 原生主窗口、会话侧栏、消息气泡和输入组件。
- 已通过 Qt worker-object 模式实现非阻塞流式回复。
- 已实现停止生成、请求错误状态、线程安全退出和 Enter/Shift+Enter 操作。
- 已完成真实 Windows 字体和布局视觉验收，并生成 README 产品截图。
- M4 质量门禁通过：ruff、格式、mypy 和 18 个 pytest 测试。
- 已实现带 schema version 的 SQLite 会话仓库和 WAL 模式。
- 已验证 Agent 重建后可以恢复历史会话。
- 已实现模型设置界面，API Key 进入 Windows Credential Manager。
- 已实现单会话删除、全部历史清除和二次确认。
- 已验证当前系统使用 Windows WinVaultKeyring 后端。
- 已清理由测试配置缺陷产生的唯一测试会话记录。
- M5 质量门禁通过：ruff、格式、mypy 和 25 个 pytest 测试。
- 已实现 React/TypeScript 响应式 Web/PWA，共用版本化 FastAPI API。
- 已实现浏览器 SSE 流式聊天、停止生成、会话创建/切换和连接状态。
- 已加入 PWA manifest、Service Worker 和 192/512 像素产品图标。
- API 已加入可配置 CORS、本机默认监听和显式局域网调试入口。
- 已完成真实进程联调：网页、健康检查、CORS 预检和中文 SSE 全部通过。
- 已完成 1440×900 桌面与 390×844 手机浏览器验收；手机端无横向溢出，侧栏可开合。
- 浏览器验收产生的测试会话已从持久化数据库删除。
- M6 质量门禁通过：ruff、格式、mypy、26 个 pytest、TypeScript、ESLint、生产构建和 SSR 测试。
- 已锁定独立 Windows 构建依赖并建立 PyInstaller onedir 配置。
- 已生成带产品图标、版本资源、README 和 License 的 Windows x64 便携包。
- 已完成打包程序隐藏启动冒烟测试，发布 ZIP 约 53 MB。
- 已生成并复核发布包 SHA-256 校验文件。
- GitHub Actions 已覆盖 Python、Web、Windows 打包及 `v*` 标签自动 Release。
- 覆盖率运行暴露并修复了 Qt worker/QThread 销毁竞态，取消回归测试连续通过。
- Python 测试增至 29 项，当前分支覆盖率 80.32%，CI 最低门禁为 78%。
- OpenAPI 契约和本地 Web CORS 已纳入自动化集成测试。
- 已补齐贡献规范、安全策略、PR/Issue 模板和 Dependabot 配置。
- 已整理可直接用于简历与面试答辩的项目量化素材。
- 已统一 Python、Web、Windows 资源和发布包版本为 1.0.0。
- V1.0.0 Windows 包已通过隐藏启动冒烟测试，EXE 版本资源和 SHA-256 已复核。

## 已知限制

- 当前提供免安装便携 ZIP，尚未提供代码签名或传统安装向导。
- 手机端目前是响应式 PWA，需要能访问 Python Agent API；尚未提供公网认证部署。
- 当前 Codex 进程未继承 Git PATH，工程操作暂时使用 Git 的绝对路径。
- 尚未创建远端 GitHub 仓库；用户已决定延后到下一次操作，不影响本地 V1 使用。

## 下一里程碑

M9：创建 GitHub 远端、推送主分支并验证远端 CI；按用户安排延后执行。
