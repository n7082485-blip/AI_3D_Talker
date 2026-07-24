# 系统架构

## 架构目标

系统采用共享核心、多适配器、多客户端架构。领域和应用层保持 Python 框架无关，外部
模型、数据库、桌面 GUI 和 HTTP API 均作为适配器接入。

```text
Windows/PySide6 ─┐
Web/PWA ─────────┼─> FastAPI / Desktop Controller ─> AgentFacade
Mobile/PWA ──────┘                                  │
                                                    v
                                            ConversationService
                                              │             │
                                              v             v
                                         LLMProvider   ConversationRepository
                                         │      │       │              │
                                      Mock  DeepSeek  Memory         SQLite
```

## 代码依赖方向

```text
presentation -> application -> domain
infrastructure --------implements------> domain ports
```

- `domain` 不导入 FastAPI、PySide6、OpenAI SDK 或 SQLite 适配器。
- `application` 负责编排用例，不读取环境变量，也不操作 UI 控件。
- `infrastructure` 封装 DeepSeek、配置、日志和数据库。
- `presentation` 提供 PySide6 和 FastAPI 两种入口。
- `main.py` 是对象组装入口，不容纳业务规则。

## 跨端策略

- Windows：PySide6 原生客户端，直接使用应用层或连接本地 API。
- Web：React/TypeScript PWA，通过版本化 FastAPI API 使用共享核心。
- 手机：优先交付响应式 PWA；当离线能力、推送或原生音频需求成立时再评估原生壳。
- Unity：V3 作为独立客户端/进程，通过版本化实时事件协议连接 Python 编排服务。

## 运行数据

用户配置、日志和 SQLite 数据库放入系统应用数据目录，不写入源码目录。模型权重在开发
环境可放入 `models/`，但必须保持 Git 忽略。

## 当前实现边界

M6 已形成可运行的共享 Agent 核心、Mock/DeepSeek Provider、SQLite、FastAPI、PySide6
客户端和响应式 PWA。浏览器通过 SSE 接收流式结果，所有客户端都通过 AgentFacade 进入
业务层。下一阶段聚焦可复现发布和 CI，不在 V1 中提前引入 ASR、TTS 或 Unity 依赖。

## 安全边界

- DeepSeek API Key 仅存在 Python 进程的环境变量或 Windows Credential Manager。
- Web 客户端只保存 Agent 服务地址，不保存模型密钥。
- API 默认绑定 `127.0.0.1`；局域网模式只用于可信网络调试。
- 公网发布前必须增加身份认证、HTTPS、限流和明确的生产 CORS 白名单。
