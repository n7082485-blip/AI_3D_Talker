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

M1 只建立可导入包、工具链和文档。LLM 契约、Mock、DeepSeek、Agent、FastAPI 和 GUI
按后续里程碑逐步形成，避免一次创建大量未经验证的抽象。
