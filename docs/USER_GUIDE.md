# AI_3D_Talker V1 用户指南

## 启动 Windows 客户端

```powershell
cd C:\Users\Lenovo\Desktop\AI_3D_Talker
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\run.ps1
```

首次启动默认使用 Mock 模式，不需要网络或 API Key，可用于确认界面和本地环境正常。

## 配置 DeepSeek

1. 打开左侧“模型设置”。
2. 选择“DeepSeek API”。
3. 按 DeepSeek 当前官方文档填写模型名称。
4. 输入 API 地址和 API Key。
5. 保存并重启应用。

API Key 通过系统凭据库保存，不会写入项目、`settings.json` 或聊天数据库。系统环境变量
和项目 `.env` 的优先级高于界面设置，适合开发和自动化部署。

## 会话历史

- 对话会自动保存到用户应用数据目录中的 SQLite 数据库。
- 左侧会话列表可以切换历史对话。
- “删除当前”只删除选中的会话。
- “清空记录”会永久删除全部本地会话，操作前会二次确认。

默认数据目录：

```text
%LOCALAPPDATA%\AI_3D_Talker\AI_3D_Talker
```

## 网页版

首次使用先安装网页依赖：

```powershell
.\scripts\setup_web.ps1
```

分别打开两个 PowerShell 窗口：

```powershell
.\scripts\run_api.ps1
```

```powershell
.\scripts\run_web.ps1
```

访问 `http://localhost:3000`。网页左下角的 Agent 地址默认是
`http://127.0.0.1:8000`。网页不会读取或保存 DeepSeek API Key。

## 手机浏览器（同一局域网）

1. 电脑和手机连接同一个可信 Wi-Fi。
2. 电脑运行 `.\scripts\run_api_lan.ps1` 和 `.\scripts\run_web.ps1`。
3. 查询电脑局域网 IPv4 地址，例如 `192.168.1.20`。
4. 手机访问 `http://电脑IP:3000`。
5. 在网页侧栏将 Agent 地址改为 `http://电脑IP:8000` 并连接。

若 Windows 防火墙询问是否允许 Node/Python 访问专用网络，只允许“专用网络”。不要把
当前开发服务映射到公网；正式部署需先加入认证、HTTPS 和限流。

## 本地 API

```powershell
.\scripts\run_api.ps1
```

- API 文档：`http://127.0.0.1:8000/docs`
- 健康检查：`http://127.0.0.1:8000/api/v1/health`

API 默认仅供本机开发。`run_api_lan.ps1` 会显式监听局域网并显示安全警告。

## 常见状态

- `AI3D_CONFIG`：配置缺失或数值无效。
- `AI3D_AUTH`：API Key 无效或无权限。
- `AI3D_RATE_LIMIT`：服务限流。
- `AI3D_NETWORK`：网络连接或超时。
- `AI3D_PERSISTENCE`：本地数据库读写失败。

详细错误会写入用户数据目录下的滚动日志，日志默认不记录聊天正文和 API Key。
