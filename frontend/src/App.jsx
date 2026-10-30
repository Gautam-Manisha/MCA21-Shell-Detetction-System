import React, { useState, useRef, useEffect } from "react";
import {
  ShieldCheck,
  Plus,
  MessageSquare,
  Send,
  PanelLeftClose,
  PanelLeft,
  LoaderCircle,
  FileSearch,
  Database,
  AlertTriangle,
  Network,
} from "lucide-react";
import "./App.css";
import { analyzeCompany } from "./services/api";
import { ReportCard } from "./components/ReportCard";

function App() {
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [chats, setChats] = useState([]);
  const [activeChatId, setActiveChatId] = useState(null);
  const [error, setError] = useState("");
  const conversationEndRef = useRef(null);

  const activeChat = chats.find((chat) => chat.id === activeChatId);
  const messages = activeChat?.messages || [];

  function startNewChat() {
    setActiveChatId(null);
    setInput("");
    setError("");
  }

  // Smooth scroll to latest response
  useEffect(() => {
    if (messages.length > 0) {
      conversationEndRef.current?.scrollIntoView({ behavior: "smooth" });
    }
  }, [messages.length, loading]);

  async function handleSend(event, overrideCin = null) {
    if (event) event.preventDefault();

    const targetCin = (overrideCin || input).trim().toUpperCase();

    if (!targetCin || loading) return;

    setError("");
    setInput("");
    setLoading(true);

    // Reuse the selected conversation or generate new chat ID
    const chatId = activeChatId ?? Date.now();
    setActiveChatId(chatId);

    const userMessage = {
      id: `${Date.now()}-user`,
      role: "user",
      text: `Analyze CIN: ${targetCin}`,
      cin: targetCin,
    };

    // Add user message to conversation
    setChats((previous) => {
      const existingChat = previous.find((chat) => chat.id === chatId);

      if (existingChat) {
        return previous.map((chat) =>
          chat.id === chatId
            ? {
                ...chat,
                messages: [...chat.messages, userMessage],
              }
            : chat
        );
      }

      return [
        {
          id: chatId,
          title: `CIN: ${targetCin}`,
          messages: [userMessage],
        },
        ...previous,
      ];
    });

    try {
      const data = await analyzeCompany(targetCin);

      const assistantMessage = {
        id: `${Date.now()}-assistant`,
        role: "assistant",
        report: data,
        cin: targetCin,
      };

      // Append assistant report to current chat
      setChats((previous) =>
        previous.map((chat) =>
          chat.id === chatId
            ? {
                ...chat,
                messages: [...chat.messages, assistantMessage],
              }
            : chat
        )
      );

      setActiveChatId(chatId);
    } catch (err) {
      setError(err.message || "Analysis request failed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app-shell">
      {/* Sidebar */}
      {sidebarOpen && (
        <aside className="sidebar">
          <div className="sidebar-header">
            <div className="brand-mark">
              <ShieldCheck size={22} />
            </div>

            <div>
              <strong>MCA-21</strong>
              <span>Risk Intelligence & Network</span>
            </div>

            <button
              className="icon-button sidebar-close"
              onClick={() => setSidebarOpen(false)}
              aria-label="Close sidebar"
            >
              <PanelLeftClose size={18} />
            </button>
          </div>

          <button className="new-chat-button" onClick={startNewChat}>
            <Plus size={17} />
            <span>New Analysis</span>
          </button>

          <div className="sidebar-label">RECENT ANALYSES</div>

          <div className="chat-history">
            {chats.length === 0 ? (
              <div className="history-empty">No recent analyses</div>
            ) : (
              chats.map((chat) => (
                <button
                  key={chat.id}
                  className={`history-item ${
                    chat.id === activeChatId ? "history-active" : ""
                  }`}
                  onClick={() => {
                    setActiveChatId(chat.id);
                    setError("");
                  }}
                >
                  <MessageSquare size={15} />
                  <span>{chat.title}</span>
                </button>
              ))
            )}
          </div>

          <div className="sidebar-footer">
            <div className="connection-dot" />
            <div>
              <strong>Risk & Network Engine</strong>
              <span>Rule Screening + Graph API</span>
            </div>
          </div>
        </aside>
      )}

      {/* Main Panel */}
      <main className="main-panel">
        <header className="topbar">
          <div className="topbar-left">
            {!sidebarOpen && (
              <button
                className="icon-button"
                onClick={() => setSidebarOpen(true)}
                aria-label="Open sidebar"
              >
                <PanelLeft size={19} />
              </button>
            )}

            <span className="topbar-title">MCA-21 Shell Screening & Corporate Intelligence</span>
            <span className="mode-badge">v1.1.0</span>
          </div>

          <div className="topbar-right">
            <span className="online-dot" />
            <span>FastAPI Server Connected</span>
          </div>
        </header>

        {/* Conversation Area */}
        <div
          className={`conversation ${
            messages.length === 0 ? "conversation-empty" : ""
          }`}
        >
          {messages.length === 0 ? (
            <div className="welcome-screen">
              <div className="welcome-logo">
                <ShieldCheck size={32} />
              </div>

              <h1>Corporate intelligence & network detection.</h1>

              <p>
                Enter an MCA-21 Corporate Identification Number (CIN) to evaluate risk rules,
                uncover shared registered office clusters, and interact with the corporate
                network graph.
              </p>

              <div className="suggestion-grid">
                <button onClick={() => handleSend(null, "AAA-0034")}>
                  <Network size={20} className="text-primary" />
                  <span>
                    <strong>Screen Cluster Hub (AAA-0034)</strong>
                    <small>Shared address, directors & 9 subsidiary ties</small>
                  </span>
                </button>

                <button onClick={() => handleSend(null, "AAA-0583")}>
                  <FileSearch size={20} className="text-primary" />
                  <span>
                    <strong>Screen Company AAA-0583</strong>
                    <small>Capital anomaly & standalone profile</small>
                  </span>
                </button>

                <button onClick={() => handleSend(null, "FAKE-CIN-999999")}>
                  <Database size={20} className="text-muted" />
                  <span>
                    <strong>Test Unknown Entity</strong>
                    <small>Verify missing-record handling (404)</small>
                  </span>
                </button>
              </div>
            </div>
          ) : (
            <div className="message-list">
              {messages.map((message) => (
                <div
                  key={message.id}
                  className={`message-row message-${message.role}`}
                >
                  {message.role === "assistant" && (
                    <div className="assistant-avatar">
                      <ShieldCheck size={18} />
                    </div>
                  )}

                  <div className="message-content">
                    {message.role === "user" ? (
                      <div className="user-bubble">{message.text}</div>
                    ) : (
                      <ReportCard
                        report={message.report}
                        onAnalyzeCin={(newCin) => handleSend(null, newCin)}
                      />
                    )}
                  </div>
                </div>
              ))}

              {loading && (
                <div className="message-row message-assistant">
                  <div className="assistant-avatar">
                    <ShieldCheck size={18} />
                  </div>

                  <div className="loading-card">
                    <LoaderCircle className="spin" size={22} />
                    <div>
                      <strong>Analyzing company and building its network...</strong>
                      <span>Retrieving records, evaluating rules and generating relationship graph</span>
                    </div>
                  </div>
                </div>
              )}

              <div ref={conversationEndRef} />
            </div>
          )}
        </div>

        {/* Error Alert */}
        {error && (
          <div className="error-banner">
            <AlertTriangle size={18} />
            <span>{error}</span>
            <button onClick={() => setError("")}>Dismiss</button>
          </div>
        )}

        {/* Bottom Composer */}
        <footer className="composer-area">
          <form className="composer" onSubmit={handleSend}>
            <input
              value={input}
              onChange={(event) => setInput(event.target.value)}
              placeholder="Enter a company CIN (e.g. AAA-0034, AAA-0583)..."
              aria-label="Company CIN"
              disabled={loading}
            />

            <button
              className="send-button"
              type="submit"
              disabled={!input.trim() || loading}
              aria-label="Analyze company"
            >
              {loading ? (
                <LoaderCircle className="spin" size={18} />
              ) : (
                <Send size={18} />
              )}
            </button>
          </form>

          <p className="composer-hint">
            Automated compliance screening tool. A flagged status is rule-based and indicates risk anomalies requiring human audit, not legal proof of fraud.
          </p>
        </footer>
      </main>
    </div>
  );
}

export default App;
