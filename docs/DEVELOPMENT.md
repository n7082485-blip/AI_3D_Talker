# 开发指南

## 前置条件

- Windows 10/11 x64
- CPython 3.10.10
- Git for Windows
- Node.js 22.13+（仅 Web/PWA 开发需要）

当前机器的 Git 位于 `C:\Program Files\Git\cmd\git.exe`。若新终端无法直接识别 `git`，
重启终端让 PATH 刷新，或使用该绝对路径。

## 环境初始化

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\setup.ps1
```

脚本只创建项目内 `.venv`，不会修改系统 Python 或全局 pip 配置。

若 Python 3.10.10 自带的旧版 pip 无法使用系统 TLS，初始化脚本会通过 Windows HTTPS
读取官方 PyPI 元数据、校验下载 wheel 的 SHA256 后升级项目虚拟环境中的 pip。下载的
引导文件保存在被 Git 忽略的 `work/` 目录中。

## 质量检查

```powershell
.\scripts\test.ps1
```

等价的显式命令：

```powershell
.\.venv\Scripts\python.exe -m ruff check src tests
.\.venv\Scripts\python.exe -m mypy src tests
.\.venv\Scripts\python.exe -m pytest
```

## 启动

```powershell
.\scripts\run.ps1
```

该命令启动当前 PySide6 Windows 客户端。

## 本地 API

```powershell
.\scripts\run_api.ps1
```

- 健康检查：`GET http://127.0.0.1:8000/api/v1/health`
- API 文档：`http://127.0.0.1:8000/docs`
- 当前只监听 `127.0.0.1`，公网部署必须先完成认证、限流、CORS 和 HTTPS。

## 依赖管理

直接依赖在 `pyproject.toml` 中维护，经过解析的完整版本写入 `requirements.lock`。修改
依赖后必须重新生成锁文件并运行完整质量检查。

真实 DeepSeek API 测试必须使用 `live_api` 标记，默认测试流程排除该类测试。

## Web/PWA

```powershell
.\scripts\setup_web.ps1
.\scripts\test_all.ps1
.\scripts\run_web.ps1
```

网页源码位于 `frontend/web`，使用 React、TypeScript 和 vinext。`test_all.ps1` 会依次执行
Python 质量门禁、TypeScript 类型检查、ESLint、生产构建和服务端渲染测试。

## 启动说明

`run.ps1` 启动 PySide6 Windows 客户端；`run_api.ps1` 启动仅本机可访问的共享 API；
`run_api_lan.ps1` 和 `run_web_lan.ps1` 只用于同一可信局域网中的手机测试。

## Windows 发布构建

```powershell
.\scripts\setup_build.ps1
.\scripts\package_windows.ps1
```

构建脚本只清理项目内的 `release/` 和 `work/pyinstaller/`，随后生成 onedir 便携包、执行
三秒启动冒烟测试、压缩 ZIP 并生成 SHA-256。CI 环境可用 `-SkipSmokeTest` 跳过 GUI
启动，但本地发布前必须执行完整冒烟测试。
