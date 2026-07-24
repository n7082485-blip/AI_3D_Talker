# V1.0.0 验收记录

验收日期：2026-07-24

## 产品范围

- Windows PySide6 桌面聊天客户端。
- React/TypeScript 响应式 Web/PWA 与手机浏览器界面。
- AgentFacade 统一控制 Mock 和 DeepSeek Provider。
- FastAPI `/api/v1`、OpenAPI 与 SSE 流式回复。
- SQLite 会话持久化和 Windows Credential Manager 密钥保存。
- Windows x64 便携发布包。

## 自动化结果

- Ruff 检查与格式检查：通过。
- Mypy strict：通过。
- Pytest：29 项通过。
- Python 分支覆盖率：80.32%，最低门禁 78%。
- TypeScript 类型检查与 ESLint：通过。
- Web 生产构建与 SSR 测试：通过。

## 人工与进程验收

- Windows GUI 字体、布局、流式回复、停止生成：通过。
- 1440×900 桌面 Web：通过。
- 390×844 手机视口：无横向溢出，侧栏开合通过。
- Web 局域网入口：显式绑定 `0.0.0.0`，可供同一可信网络中的手机访问。
- FastAPI 健康检查、CORS、中文 SSE：通过。
- PyInstaller EXE 隐藏启动 3 秒：通过。
- EXE FileVersion/ProductVersion：1.0.0。
- ZIP SHA-256：生成并复核一致。

## V1 已知边界

- DeepSeek 真实调用需要用户自行提供有效 API Key，自动化测试不会调用付费接口。
- Windows 包未使用商业 Authenticode 证书签名。
- 手机端当前为 PWA，需要连接可访问的 Python API。
- 公网部署尚未加入认证、HTTPS、限流和审计，因此只支持本机或可信局域网。
- ASR、TTS、Qwen 本地模型和 Unity 3D 数字人属于后续版本。
