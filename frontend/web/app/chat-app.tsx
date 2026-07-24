"use client";

import { FormEvent, KeyboardEvent, useCallback, useEffect, useRef, useState } from "react";

type Message = {
  role: "system" | "user" | "assistant" | "tool";
  content: string;
  created_at: string;
};

type Conversation = {
  id: string;
  title: string;
  messages: Message[];
  created_at: string;
  updated_at: string;
};

type ConversationSummary = {
  id: string;
  title: string;
  message_count: number;
  updated_at: string;
};

type StreamEvent = {
  type: "start" | "chunk" | "done" | "error";
  conversation_id?: string;
  content?: string;
  code?: string;
  message?: string;
};

const DEFAULT_API_BASE =
  process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/$/, "") ?? "http://127.0.0.1:8000";

function initialApiBase() {
  if (typeof window === "undefined") return DEFAULT_API_BASE;
  return window.localStorage.getItem("ai3d-api-base") ?? DEFAULT_API_BASE;
}

function nowIso() {
  return new Date().toISOString();
}

async function readError(response: Response): Promise<string> {
  try {
    const payload = (await response.json()) as { message?: string; detail?: string };
    return payload.message ?? payload.detail ?? `请求失败（${response.status}）`;
  } catch {
    return `请求失败（${response.status}）`;
  }
}

export function ChatApp() {
  const [apiBase, setApiBase] = useState(initialApiBase);
  const [apiInput, setApiInput] = useState(initialApiBase);
  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [currentId, setCurrentId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [status, setStatus] = useState("正在连接本地 Agent…");
  const [provider, setProvider] = useState("OFFLINE");
  const [isStreaming, setIsStreaming] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const abortRef = useRef<AbortController | null>(null);
  const transcriptRef = useRef<HTMLDivElement | null>(null);

  const request = useCallback(
    async (path: string, init?: RequestInit) => {
      return fetch(`${apiBase}${path}`, {
        ...init,
        headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
      });
    },
    [apiBase],
  );

  const refreshConversations = useCallback(async () => {
    const response = await request("/api/v1/conversations");
    if (!response.ok) throw new Error(await readError(response));
    const items = (await response.json()) as ConversationSummary[];
    setConversations(items);
    return items;
  }, [request]);

  const openConversation = useCallback(
    async (conversationId: string) => {
      const response = await request(`/api/v1/conversations/${conversationId}`);
      if (!response.ok) throw new Error(await readError(response));
      const conversation = (await response.json()) as Conversation;
      setCurrentId(conversation.id);
      setMessages(conversation.messages);
      setSidebarOpen(false);
    },
    [request],
  );

  const createConversation = useCallback(async () => {
    const response = await request("/api/v1/conversations", {
      method: "POST",
      body: JSON.stringify({ title: "新对话" }),
    });
    if (!response.ok) throw new Error(await readError(response));
    const conversation = (await response.json()) as Conversation;
    setCurrentId(conversation.id);
    setMessages([]);
    setSidebarOpen(false);
    await refreshConversations();
    return conversation.id;
  }, [refreshConversations, request]);

  const connect = useCallback(async () => {
    try {
      const healthResponse = await request("/api/v1/health");
      if (!healthResponse.ok) throw new Error(await readError(healthResponse));
      const health = (await healthResponse.json()) as {
        provider: string;
        provider_ready: boolean;
      };
      setProvider(health.provider.toUpperCase());
      setStatus(health.provider_ready ? "Agent 已连接" : "模型配置未就绪");
      const items = await refreshConversations();
      if (items.length > 0) await openConversation(items[0].id);
      else await createConversation();
    } catch (error) {
      setProvider("OFFLINE");
      setStatus(error instanceof Error ? error.message : "无法连接 Agent 服务");
    }
  }, [createConversation, openConversation, refreshConversations, request]);

  useEffect(() => {
    if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(() => undefined);
  }, []);

  useEffect(() => {
    const timer = window.setTimeout(() => void connect(), 0);
    return () => window.clearTimeout(timer);
  }, [connect]);

  useEffect(() => {
    transcriptRef.current?.scrollTo({ top: transcriptRef.current.scrollHeight, behavior: "smooth" });
  }, [messages]);

  function saveApiBase() {
    const normalized = apiInput.trim().replace(/\/$/, "");
    if (!/^https?:\/\//.test(normalized)) {
      setStatus("服务地址必须以 http:// 或 https:// 开头");
      return;
    }
    window.localStorage.setItem("ai3d-api-base", normalized);
    setApiBase(normalized);
    setStatus("正在连接新的 Agent 地址…");
  }

  async function handleSend(event?: FormEvent) {
    event?.preventDefault();
    const text = input.trim();
    if (!text || isStreaming) return;

    let conversationId = currentId;
    try {
      if (!conversationId) conversationId = await createConversation();
      const userMessage: Message = { role: "user", content: text, created_at: nowIso() };
      const assistantMessage: Message = { role: "assistant", content: "", created_at: nowIso() };
      setMessages((previous) => [...previous, userMessage, assistantMessage]);
      setInput("");
      setIsStreaming(true);
      setStatus("AI 正在生成回复…");

      const controller = new AbortController();
      abortRef.current = controller;
      const response = await request("/api/v1/chat/stream", {
        method: "POST",
        body: JSON.stringify({ message: text, conversation_id: conversationId }),
        signal: controller.signal,
      });
      if (!response.ok || !response.body) throw new Error(await readError(response));

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";
      while (true) {
        const { done, value } = await reader.read();
        buffer += decoder.decode(value ?? new Uint8Array(), { stream: !done });
        const records = buffer.split("\n\n");
        buffer = records.pop() ?? "";
        for (const record of records) {
          const dataLine = record.split("\n").find((line) => line.startsWith("data:"));
          if (!dataLine) continue;
          const streamEvent = JSON.parse(dataLine.slice(5).trim()) as StreamEvent;
          if (streamEvent.type === "chunk" && streamEvent.content) {
            setMessages((previous) => {
              const updated = [...previous];
              const last = updated.at(-1);
              if (last?.role === "assistant") {
                updated[updated.length - 1] = { ...last, content: last.content + streamEvent.content };
              }
              return updated;
            });
          }
          if (streamEvent.type === "error") {
            throw new Error(streamEvent.message ?? streamEvent.code ?? "生成失败");
          }
        }
        if (done) break;
      }
      setStatus("生成完成");
      await refreshConversations();
    } catch (error) {
      const aborted = error instanceof DOMException && error.name === "AbortError";
      setStatus(aborted ? "已停止生成" : error instanceof Error ? error.message : "生成失败");
      if (!aborted) {
        setMessages((previous) => {
          const updated = [...previous];
          const last = updated.at(-1);
          if (last?.role === "assistant" && !last.content) {
            updated[updated.length - 1] = { ...last, content: "请求失败，请检查服务状态后重试。" };
          }
          return updated;
        });
      }
    } finally {
      abortRef.current = null;
      setIsStreaming(false);
    }
  }

  function handleInputKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      void handleSend();
    }
  }

  return (
    <main className="app-shell">
      <button
        className="mobile-menu"
        type="button"
        aria-label="打开会话列表"
        onClick={() => setSidebarOpen(true)}
      >
        ☰
      </button>
      {sidebarOpen && <button className="sidebar-backdrop" aria-label="关闭会话列表" onClick={() => setSidebarOpen(false)} />}
      <aside className={`sidebar ${sidebarOpen ? "sidebar-open" : ""}`}>
        <div className="brand-block">
          <span className="brand-mark">AI</span>
          <div>
            <strong>AI_3D_Talker</strong>
            <p>多端 AI 数字人基础平台</p>
          </div>
        </div>
        <button className="new-chat" type="button" onClick={() => void createConversation()} disabled={isStreaming}>
          ＋ 新建对话
        </button>
        <nav className="conversation-list" aria-label="历史会话">
          {conversations.map((conversation) => (
            <button
              key={conversation.id}
              type="button"
              className={conversation.id === currentId ? "conversation active" : "conversation"}
              onClick={() => void openConversation(conversation.id)}
              disabled={isStreaming}
            >
              <span>{conversation.title}</span>
              <small>{conversation.message_count} 条</small>
            </button>
          ))}
        </nav>
        <div className="connection-settings">
          <label htmlFor="api-base">Agent 服务地址</label>
          <div className="connection-row">
            <input id="api-base" value={apiInput} onChange={(event) => setApiInput(event.target.value)} />
            <button type="button" onClick={saveApiBase}>连接</button>
          </div>
          <p>API Key 只保存在 Python 后端，不进入浏览器。</p>
        </div>
      </aside>

      <section className="chat-panel">
        <header className="chat-header">
          <div>
            <span className="eyebrow">REAL-TIME AGENT</span>
            <h1>AI 助手</h1>
          </div>
          <span className={`provider-badge ${provider === "OFFLINE" ? "offline" : ""}`}>● {provider}</span>
        </header>

        <div className="transcript" ref={transcriptRef} aria-live="polite">
          {messages.length === 0 ? (
            <div className="empty-state">
              <span className="empty-icon">AI</span>
              <h2>开始一段新对话</h2>
              <p>同一套 Agent 能力，可以在 Windows、网页和手机端访问。</p>
            </div>
          ) : (
            messages.map((message, index) => (
              <article className={`message-row ${message.role}`} key={`${message.created_at}-${index}`}>
                <div className="message-bubble">
                  <strong>{message.role === "user" ? "你" : "AI 助手"}</strong>
                  <p>{message.content || "正在思考…"}</p>
                </div>
              </article>
            ))
          )}
        </div>

        <form className="composer" onSubmit={(event) => void handleSend(event)}>
          <textarea
            value={input}
            onChange={(event) => setInput(event.target.value)}
            onKeyDown={handleInputKeyDown}
            placeholder="输入消息… Enter 发送，Shift+Enter 换行"
            disabled={isStreaming}
            aria-label="聊天消息"
          />
          <div className="composer-actions">
            <button className="send-button" type="submit" disabled={!input.trim() || isStreaming}>发送</button>
            <button className="stop-button" type="button" disabled={!isStreaming} onClick={() => abortRef.current?.abort()}>停止</button>
          </div>
        </form>
        <footer className="status-line"><span>{status}</span><span>响应内容由 AI 生成</span></footer>
      </section>
    </main>
  );
}
