# AI_3D_Talker

AI_3D_Talker 是一个面向 Windows、Web 和移动端的可扩展 AI 助手项目，并为后续实时
语音交互和 Unity 3D 数字人提供统一后端能力。

当前已完成 DeepSeek/Mock 双 Provider、Agent 编排、FastAPI 服务、PySide6 Windows
客户端、响应式 Web/PWA、流式对话、SQLite 历史记录和系统凭据库设置。Windows、网页
和手机浏览器复用同一个 Agent 与数据层，不重复实现核心业务逻辑。

![AI_3D_Talker Windows desktop preview](assets/screenshots/desktop-v0.1.png)

## 当前状态

- Python 版本：3.10.10
- 工程布局：`src` layout
- 已完成：Mock/DeepSeek、AgentFacade、FastAPI、PySide6、SQLite、安全设置和 Web/PWA
- 质量门禁：Python 29 项测试、80% 分支覆盖率，TypeScript、ESLint、生产构建和 SSR 测试
- 已交付：Windows x64 便携包、SHA-256 校验、跨栈 CI 与标签发布工作流
- 当前版本：V1.0.0，可本地体验 Windows、Web 和手机 PWA
- 下一步：公开 GitHub 仓库与在线演示认证层
- 项目进度：见 `docs/PROJECT_STATUS.md`

## 开发环境

在 Windows PowerShell 中运行：

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\setup.ps1
.\scripts\test.ps1
.\scripts\run.ps1
```

启动本地共享 API：

```powershell
.\scripts\run_api.ps1
```

启动后可访问 `http://127.0.0.1:8000/docs` 查看交互式 API 文档。服务默认只监听本机，
未加入身份认证前不得直接暴露到公网。

启动响应式网页（需要 Node.js 22.13+）：

```powershell
.\scripts\setup_web.ps1
.\scripts\run_api.ps1
# 另开一个 PowerShell
.\scripts\run_web.ps1
```

浏览器访问 `http://localhost:3000`。同一局域网手机调试方式见
`docs/USER_GUIDE.md`，仅限可信网络。

构建 Windows 便携版：

```powershell
.\scripts\setup_build.ps1
.\scripts\package_windows.ps1
```

产物位于 `release/AI_3D_Talker-v1.0.0-windows-x64.zip`，并附带 SHA-256 校验文件。
详细发布流程见 `docs/RELEASE.md`。

不得提交 `.env`、本地数据库、日志或模型权重。DeepSeek 配置请从 `.env.example` 创建
本地 `.env`，真实 API 测试默认不会运行。

## 文档

- 产品范围：`docs/product/PRD.md`
- 系统架构：`docs/architecture/ARCHITECTURE.md`
- 开发指南：`docs/DEVELOPMENT.md`
- 用户指南：`docs/USER_GUIDE.md`
- 项目状态：`docs/PROJECT_STATUS.md`
- 发布流程：`docs/RELEASE.md`
- V1 验收记录：`docs/V1_ACCEPTANCE.md`
- 简历与答辩素材：`docs/PORTFOLIO.md`

参与开发前请阅读 `CONTRIBUTING.md`；安全问题请按 `SECURITY.md` 私密报告。

## License

项目自身代码使用 MIT License。第三方模型、数据、素材和组件适用各自许可证。
