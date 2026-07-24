# 发布指南

## 本地候选包

```powershell
.\scripts\test_all.ps1
.\scripts\setup_build.ps1
.\scripts\package_windows.ps1
```

预期产物：

```text
release/AI_3D_Talker-v0.1.0-windows-x64.zip
release/AI_3D_Talker-v0.1.0-windows-x64.zip.sha256
```

便携包解压后运行 `AI_3D_Talker.exe`。不要只复制单个 EXE；`_internal` 目录包含运行所需
的 Python、Qt 和第三方库。

## 自动发布

1. 更新 `pyproject.toml`、`src/ai_3d_talker/__init__.py` 和 Windows 版本资源。
2. 运行完整测试与本地打包。
3. 提交版本变更并创建形如 `v0.1.0` 的 Git 标签。
4. 推送标签后，GitHub Actions 会重建便携包并创建 GitHub Release。

普通 push/PR 的 `quality` 工作流会分别执行 Python、Web 和 Windows 打包任务。发布工作流
只接受已经存在的 Git 标签，并将 ZIP 与 SHA-256 文件共同上传。

## 当前发布边界

- 便携包尚未进行 Authenticode 代码签名，Windows SmartScreen 可能显示未知发布者。
- GitHub Actions 生成的包运行于 Windows x64。
- API 默认只监听本机；不要把开发模式服务作为公网后端。
- 正式公网版本必须先具备认证、HTTPS、限流、审计和生产 CORS 白名单。
