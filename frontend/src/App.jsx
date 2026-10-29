
import { useState } from "react";
import {
  ShieldCheck,
  Plus,
  MessageSquare,
  Send,
  PanelLeftClose,
  PanelLeft,
  Building2,
  AlertTriangle,
  CheckCircle2,
  Info,
  LoaderCircle,
  FileSearch,
  Database,
} from "lucide-react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000/analyze";

// Safely format values returned by the backend.
function formatValue(value) {
  if (value === null || value === undefined || value === "") {
    return "Not available";
  }

  return String(value);
}

// Keep this component outside App to prevent chat remounts.
function Detail({ label, value }) {
  return (
    <div className="detail-item">
      <span>{label}</span>
      <strong>{formatValue(value)}</strong>
    </div>
  );
}

// Displays the analysis returned by the backend.
function ReportCard({ report }) {
  const company = report?.company || {};
  const indicators = report?.indicators || [];
  const evidence = report?.evidence || {};
  const missingData = report?.missing_data || [];
  const address = report?.address_analysis || {};

  const flagged = report?.status === "FLAGGED";
  const insufficient = report?.status === "INSUFFICIENT DATA";

  return (
    <div className="report">
      <div className="report-heading">
        <div className="report-icon">
          <Building2 size={22} />
        </div>

        <div className="report-title">
          <h2>{company.company_name || "Company Analysis"}</h2>
          <p>CIN: {report?.cin || "Not available"}</p>
        </div>
      </div>

      <div
        className={`status-card ${
          flagged ? "status-flagged" : ""
        } ${insufficient ? "status-insufficient" : ""}`}
      >
        {flagged ? (
          <AlertTriangle size={22} />
        ) : insufficient ? (
          <Info size={22} />
        ) : (
          <CheckCircle2 size={22} />
        )}

        <div>
          <span className="status-label">Screening result</span>
          <strong>{report?.status || "INSUFFICIENT DATA"}</strong>

          <p>
            {flagged
              ? "Potential indicators detected. Human review is recommended."
              : insufficient
              ? "Some required information is unavailable. The analysis is incomplete."
              : "No enabled risk indicators were triggered by the evaluated rules."}
          </p>
        </div>
      </div>

      <section className="report-section">
        <h3>
          <Building2 size={17} /> Company profile
        </h3>

        <div className="detail-grid">
          <Detail
            label="Company status"
            value={company.company_status}
          />
          <Detail
            label="Registration date"
            value={company.registration_date}
          />
          <Detail
            label="Authorized capital"
            value={company.authorized_capital}
          />
          <Detail
            label="Paid-up capital"
            value={company.paid_up_capital}
          />

          <div className="detail-item detail-full">
            <span>Registered address</span>
            <strong>
              {formatValue(company.registered_office_address)}
            </strong>
          </div>
        </div>
      </section>

      <section className="report-section">
        <h3>
          <FileSearch size={17} /> Risk indicators
        </h3>

        {indicators.length === 0 ? (
          <div className="empty-indicators">
            <CheckCircle2 size={18} />
            No indicators were triggered by the evaluated rules.
          </div>
        ) : (
          indicators.map((indicator) => {
            const item = evidence[indicator] || {};

            return (
              <div className="indicator-card" key={indicator}>
                <div className="indicator-top">
                  <AlertTriangle size={18} />
                  <strong>{indicator.replaceAll("_", " ")}</strong>
                </div>

                <p>
                  {item.reason ||
                    "Indicator triggered by the configured rule."}
                </p>

                <div className="evidence-row">
                  <span>Observed value</span>
                  <strong>{formatValue(item.value)}</strong>
                </div>

                <div className="evidence-row">
                  <span>Threshold</span>
                  <strong>{formatValue(item.threshold)}</strong>
                </div>
              </div>
            );
          })
        )}

        {Object.keys(address).length > 0 && (
          <div className="address-card">
            <strong>Address analysis</strong>

            <div className="evidence-row">
              <span>Exact address company count</span>
              <strong>{formatValue(address.shared_count)}</strong>
            </div>

            <div className="evidence-row">
              <span>Building company count</span>
              <strong>
                {formatValue(address.building_company_count)}
              </strong>
            </div>
          </div>
        )}
      </section>

      {missingData.length > 0 && (
        <section className="report-section">
          <h3>
            <Database size={17} /> Missing information
          </h3>

          <div className="missing-list">
            {missingData.map((field) => (
              <span key={field}>{field.replaceAll("_", " ")}</span>
            ))}
          </div>
        </section>
      )}

      {report?.message && (
        <p className="report-note">{report.message}</p>
      )}

      <div className="report-disclaimer">
        <Info size={17} />
        <p>
          {report?.disclaimer ||
            "This is a rule-based screening result, not proof of shell-company status or fraud."}
        </p>
      </div>
    </div>
  );
}

function App() {
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [chats, setChats] = useState([]);
  const [activeChatId, setActiveChatId] = useState(null);
  const [error, setError] = useState("");

  const activeChat = chats.find(
    (chat) => chat.id === activeChatId
  );

  const messages = activeChat?.messages || [];

  function startNewChat() {
    setActiveChatId(null);
    setInput("");
    setError("");
  }

  async function handleSend(event) {
    event?.preventDefault();

    const cin = input.trim().toUpperCase();

    if (!cin || loading) return;

    setError("");
    setInput("");
    setLoading(true);

    // Reuse the selected conversation, or create one for the first CIN.
    const chatId = activeChatId ?? Date.now();

    setActiveChatId(chatId);

    const userMessage = {
      id: `${Date.now()}-user`,
      role: "user",
      text: `Analyse this CIN: ${cin}`,
    };

    // Add the CIN request to the selected conversation immediately.
    setChats((previous) => {
      const existingChat = previous.find(
        (chat) => chat.id === chatId
      );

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
          title: `Analyse this CIN: ${cin}`,
          messages: [userMessage],
        },
        ...previous,
      ];
    });

    try {
      const response = await fetch(API_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ cin }),
      });

      let data;

      try {
        data = await response.json();
      } catch {
        throw new Error("Backend returned an invalid response.");
      }

      if (!response.ok) {
        throw new Error(
          typeof data?.detail === "string"
            ? data.detail
            : "Analysis request failed."
        );
      }

      const assistantMessage = {
        id: `${Date.now()}-assistant`,
        role: "assistant",
        report: data,
      };

      // Append the report to the SAME conversation.
      setChats((previous) =>
        previous.map((chat) =>
          chat.id === chatId
            ? {
                ...chat,
                messages: [
                  ...chat.messages,
                  assistantMessage,
                ],
              }
            : chat
        )
      );

      // Keep the current conversation visible.
      setActiveChatId(chatId);
    } catch (err) {
      setError(
        err.message === "Failed to fetch"
          ? "Cannot connect to the backend. Make sure FastAPI is running at http://127.0.0.1:8000."
          : err.message
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app-shell">
      {sidebarOpen && (
        <aside className="sidebar">
          <div className="sidebar-header">
            <div className="brand-mark">
              <ShieldCheck size={23} />
            </div>

            <div>
              <strong>MCA-21</strong>
              <span>Risk Intelligence</span>
            </div>

            <button
              className="icon-button sidebar-close"
              onClick={() => setSidebarOpen(false)}
              aria-label="Close sidebar"
            >
              <PanelLeftClose size={19} />
            </button>
          </div>

          <button
            className="new-chat-button"
            onClick={startNewChat}
          >
            <Plus size={18} />
            New analysis
          </button>

          <div className="sidebar-label">RECENT ANALYSES</div>

          <div className="chat-history">
            {chats.map((chat) => (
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
                <MessageSquare size={17} />
                <span>{chat.title}</span>
              </button>
            ))}
          </div>

          <div className="sidebar-footer">
            <div className="connection-dot" />
            <div>
              <strong>Risk engine</strong>
              <span>Rule-based screening</span>
            </div>
          </div>
        </aside>
      )}

      <main className="main-panel">
        <header className="topbar">
          <div className="topbar-left">
            {!sidebarOpen && (
              <button
                className="icon-button"
                onClick={() => setSidebarOpen(true)}
                aria-label="Open sidebar"
              >
                <PanelLeft size={20} />
              </button>
            )}

            <span className="topbar-title">Company screening</span>
            <span className="mode-badge">MCA-21</span>
          </div>

          <div className="topbar-right">
            <span className="online-dot" />
            <span>Local API</span>
          </div>
        </header>

        <div
          className={`conversation ${
            messages.length === 0 ? "conversation-empty" : ""
          }`}
        >
          {messages.length === 0 ? (
            <div className="welcome-screen">
              <div className="welcome-logo">
                <ShieldCheck size={31} />
              </div>

              <h1>Company intelligence, simplified.</h1>

              <p>
                Enter a company CIN to analyse available records and
                identify indicators that may require human review.
              </p>

              <div className="suggestion-grid">
                <button onClick={() => setInput("AAA-0583")}>
                  <FileSearch size={19} />
                  <span>
                    <strong>Analyse a company</strong>
                    <small>Try CIN AAA-0583</small>
                  </span>
                </button>

                <button
                  onClick={() => setInput("FAKE-CIN-123456")}
                >
                  <Database size={19} />
                  <span>
                    <strong>Test unknown CIN</strong>
                    <small>Check missing-record handling</small>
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
                      <div className="user-bubble">
                        {message.text}
                      </div>
                    ) : (
                      <ReportCard report={message.report} />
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
                    <LoaderCircle className="spin" size={20} />
                    <div>
                      <strong>Analysing company...</strong>
                      <span>
                        Retrieving records and evaluating rules
                      </span>
                    </div>
                  </div>
                </div>
              )}

              <div />
            </div>
          )}
        </div>

        {error && (
          <div className="error-banner">
            <AlertTriangle size={17} />
            <span>{error}</span>
            <button onClick={() => setError("")}>Dismiss</button>
          </div>
        )}

        <footer className="composer-area">
          <form className="composer" onSubmit={handleSend}>
            <input
              value={input}
              onChange={(event) => setInput(event.target.value)}
              placeholder="Enter a CIN, e.g. AAA-0583..."
              aria-label="Company CIN"
              disabled={loading}
            />

            <button
              className="send-button"
              type="submit"
              disabled={!input.trim() || loading}
              aria-label="Analyse company"
            >
              {loading ? (
                <LoaderCircle className="spin" size={20} />
              ) : (
                <Send size={19} />
              )}
            </button>
          </form>

          <p className="composer-hint">
            Results are based on stored company data and configured
            screening rules. A flagged result is not proof of fraud.
          </p>
        </footer>
      </main>
    </div>
  );
}

export default App;
