import React, { useEffect, useRef, useState } from "react";
import {
  Sparkles,
  Plus,
  Send,
  Paperclip,
  MessageSquare,
  BarChart3,
  GitMerge,
  Database,
} from "lucide-react";
import {
  analyzeCompany,
  fetchCompanies,
  fetchCompanyNetwork,
  fetchEntityResolution,
  fetchEvaluation,
  saveCaseDecision,
  searchLegalClauses,
  uploadFilingPdf,
} from "./services/api";
import { AnalysisCard } from "./components/AnalysisCard";
import "./App.css";

function formatMoney(val) {
  if (val === null || val === undefined) return "Not available";
  return `₹${Number(val).toLocaleString("en-IN")}`;
}

function extractCinFromPrompt(text, companiesList) {
  const upper = text.toUpperCase();
  const fullCin = upper.match(/\b[UL]\d{5}[A-Z]{2}\d{4}[A-Z]{3}\d{6}\b/);
  if (fullCin) return fullCin[0];

  const demoCin = upper.match(/\b(?:SYN-DEMO-\d+|[A-Z]{2,5}-\d{3,6})\b/);
  if (demoCin) return demoCin[0];

  const lower = text.toLowerCase();
  const byName = companiesList.find(
    (c) => c.company_name && lower.includes(c.company_name.toLowerCase())
  );
  if (byName) return byName.cin;

  const words = upper.trim().split(/\s+/);
  if (words.length === 1 && words[0].length >= 4) return words[0];
  return null;
}

function App() {
  const [chats, setChats] = useState([]);
  const [activeChatId, setActiveChatId] = useState(null);
  const [input, setInput] = useState("");
  const [companies, setCompanies] = useState([]);
  const [loading, setLoading] = useState(false);
  const [notes, setNotes] = useState({});
  const chatEndRef = useRef(null);

  const activeChat = chats.find((c) => c.id === activeChatId) || null;
  const messages = activeChat ? activeChat.messages : [];

  useEffect(() => {
    fetchCompanies(100)
      .then((d) => setCompanies(d.companies || []))
      .catch(() => {});
  }, []);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages.length, loading]);

  function appendMessage(chatId, title, msg) {
    setChats((prev) => {
      const exists = prev.find((c) => c.id === chatId);
      if (exists) {
        return prev.map((c) =>
          c.id === chatId ? { ...c, messages: [...c.messages, msg] } : c
        );
      }
      return [{ id: chatId, title, messages: [msg] }, ...prev];
    });
  }

  async function handlePromptSubmit(customText = null) {
    const promptText = (customText ?? input).trim();
    if (!promptText || loading) return;

    if (!customText) setInput("");
    const chatId = activeChatId || Date.now();
    if (!activeChatId) setActiveChatId(chatId);

    const shortTitle =
      promptText.length > 28 ? `${promptText.slice(0, 28)}...` : promptText;

    appendMessage(chatId, shortTitle, {
      id: `${Date.now()}-u`,
      role: "user",
      text: promptText,
    });

    setLoading(true);
    try {
      const lower = promptText.toLowerCase();

      if (lower.includes("evaluat") || lower.includes("precision") || lower.includes("recall")) {
        const evalData = await fetchEvaluation();
        appendMessage(chatId, shortTitle, {
          id: `${Date.now()}-a`,
          role: "assistant",
          kind: "evaluation",
          data: evalData,
        });
        return;
      }

      if (lower.includes("entity") || lower.includes("duplicate") || lower.includes("fuzzy")) {
        const erData = await fetchEntityResolution(82);
        appendMessage(chatId, shortTitle, {
          id: `${Date.now()}-a`,
          role: "assistant",
          kind: "entity_resolution",
          data: erData,
        });
        return;
      }

      if (lower.includes("list") || lower.includes("sample") || lower === "companies") {
        const listData = await fetchCompanies(15);
        appendMessage(chatId, shortTitle, {
          id: `${Date.now()}-a`,
          role: "assistant",
          kind: "company_list",
          data: listData.companies || [],
        });
        return;
      }

      if (
        lower.includes("section") ||
        lower.includes("sbo") ||
        lower.includes("legal") ||
        lower.includes("companies act")
      ) {
        const legalData = await searchLegalClauses(promptText);
        appendMessage(chatId, shortTitle, {
          id: `${Date.now()}-a`,
          role: "assistant",
          kind: "legal_search",
          data: legalData,
        });
        return;
      }

      const cin = extractCinFromPrompt(promptText, companies);
      if (!cin) {
        appendMessage(chatId, shortTitle, {
          id: `${Date.now()}-a`,
          role: "assistant",
          kind: "text",
          text: 'Please include a valid CIN (for example: "Analyze company AAA-0896") or ask to "list sample companies", "run evaluation", or "run entity resolution".',
        });
        return;
      }

      const [analysis, network] = await Promise.all([
        analyzeCompany(cin),
        fetchCompanyNetwork(cin),
      ]);

      appendMessage(chatId, `${cin} Analysis`, {
        id: `${Date.now()}-a`,
        role: "assistant",
        kind: "analysis",
        analysis,
        network,
      });
    } catch (err) {
      appendMessage(chatId, shortTitle, {
        id: `${Date.now()}-e`,
        role: "assistant",
        kind: "error",
        text: err.message || "Something went wrong.",
      });
    } finally {
      setLoading(false);
    }
  }

  async function handlePdfUpload(event) {
    const file = event.target.files?.[0];
    if (!file || loading) return;
    event.target.value = "";

    const chatId = activeChatId || Date.now();
    if (!activeChatId) setActiveChatId(chatId);

    appendMessage(chatId, `PDF: ${file.name}`, {
      id: `${Date.now()}-u`,
      role: "user",
      text: `Uploaded filing PDF: ${file.name}`,
    });

    setLoading(true);
    try {
      const docData = await uploadFilingPdf(file);
      appendMessage(chatId, `PDF: ${file.name}`, {
        id: `${Date.now()}-a`,
        role: "assistant",
        kind: "pdf_extract",
        data: docData,
      });
    } catch (err) {
      appendMessage(chatId, `PDF: ${file.name}`, {
        id: `${Date.now()}-e`,
        role: "assistant",
        kind: "error",
        text: err.message,
      });
    } finally {
      setLoading(false);
    }
  }

  async function handleDecision(msgId, cin, decision) {
    const note = notes[cin] || "";
    try {
      const updated = await saveCaseDecision(cin, decision, note);
      setChats((prev) =>
        prev.map((chat) => ({
          ...chat,
          messages: chat.messages.map((m) =>
            m.id === msgId
              ? {
                  ...m,
                  analysis: {
                    ...m.analysis,
                    reviewer_decision: updated.reviewer_decision,
                    reviewer_note: updated.note,
                  },
                }
              : m
          ),
        }))
      );
    } catch (err) {
      alert(err.message);
    }
  }

  return (
    <div className="gemini-shell">
      <aside className="gemini-sidebar">
        <div className="sidebar-brand">
          <div className="brand-badge">
            <Sparkles size={17} />
          </div>
          <div>
            <div className="brand-name">MCA-21 Copilot</div>
            <div className="brand-tag">Shell Risk Investigator</div>
          </div>
        </div>

        <button
          className="new-chat-btn"
          onClick={() => {
            setActiveChatId(null);
            setInput("");
          }}
        >
          <Plus size={16} /> New Investigation
        </button>

        <div className="sidebar-label">Recent Investigations</div>
        <div className="history-list">
          {chats.length === 0 ? (
            <div className="muted" style={{ padding: "6px 10px" }}>
              No investigations yet
            </div>
          ) : (
            chats.map((chat) => (
              <button
                key={chat.id}
                className={`history-item ${chat.id === activeChatId ? "active" : ""}`}
                onClick={() => setActiveChatId(chat.id)}
              >
                <MessageSquare size={14} />
                <span>{chat.title}</span>
              </button>
            ))
          )}
        </div>

        <div className="sidebar-tools">
          <div className="sidebar-label">System Tools</div>
          <button
            className="tool-btn"
            onClick={() => handlePromptSubmit("List sample companies")}
            disabled={loading}
          >
            <Database size={15} /> Sample Companies ({companies.length})
          </button>
          <button
            className="tool-btn"
            onClick={() => handlePromptSubmit("Run entity resolution scan")}
            disabled={loading}
          >
            <GitMerge size={15} /> Entity Resolution Scan
          </button>
          <button
            className="tool-btn"
            onClick={() => handlePromptSubmit("Run dataset evaluation")}
            disabled={loading}
          >
            <BarChart3 size={15} /> Strike-Off Evaluation
          </button>
        </div>
      </aside>

      <main className="chat-main">
        <header className="chat-topbar">
          <span>MCA-21 Shell Company &amp; Beneficial Ownership Detector</span>
          <span>PostgreSQL + Rule Engine + Gemini</span>
        </header>

        <div className="chat-scroll">
          <div className="chat-inner">
            {messages.length === 0 ? (
              <div className="welcome-box">
                <h1 className="welcome-title">What company should we investigate?</h1>
                <p className="welcome-sub">
                  Type a prompt like <strong>&ldquo;Analyze company with CIN AAA-0896&rdquo;</strong>,
                  upload a filing PDF, or pick a quick action below to see everything in one place.
                </p>

                <div className="prompt-chips">
                  <button
                    className="prompt-chip"
                    onClick={() => handlePromptSubmit("Analyze company with CIN AAA-0896")}
                  >
                    <div className="chip-title">Analyze AAA-0896 (Flagged Demo)</div>
                    <div className="chip-desc">
                      Run rules, Gemini explanation, director exposure &amp; network graph
                    </div>
                  </button>
                  <button
                    className="prompt-chip"
                    onClick={() => handlePromptSubmit("Analyze company with CIN AAA-0148")}
                  >
                    <div className="chip-title">Analyze AAA-0148</div>
                    <div className="chip-desc">
                      Inspect directors, address clustering &amp; capital ratio
                    </div>
                  </button>
                  <button
                    className="prompt-chip"
                    onClick={() => handlePromptSubmit("List sample companies")}
                  >
                    <div className="chip-title">Browse Sample Companies</div>
                    <div className="chip-desc">
                      View companies stored in PostgreSQL and pick one to screen
                    </div>
                  </button>
                  <button
                    className="prompt-chip"
                    onClick={() => handlePromptSubmit("Run dataset evaluation")}
                  >
                    <div className="chip-title">Run Precision &amp; Recall</div>
                    <div className="chip-desc">
                      Evaluate structural rules against Strike-Off ground truth
                    </div>
                  </button>
                </div>
              </div>
            ) : (
              messages.map((msg) => {
                if (msg.role === "user") {
                  return (
                    <div key={msg.id} className="msg-row user">
                      <div className="user-bubble">{msg.text}</div>
                    </div>
                  );
                }

                return (
                  <div key={msg.id} className="msg-row">
                    <div className="ai-avatar">
                      <Sparkles size={15} />
                    </div>
                    <div className="ai-content">
                      {msg.kind === "text" && <div className="report-card">{msg.text}</div>}

                      {msg.kind === "error" && (
                        <div className="report-card" style={{ borderColor: "#fecaca", color: "#b91c1c" }}>
                          {msg.text}
                        </div>
                      )}

                      {msg.kind === "analysis" && (
                        <AnalysisCard
                          analysis={msg.analysis}
                          network={msg.network}
                          noteValue={notes[msg.analysis.cin] ?? msg.analysis.reviewer_note ?? ""}
                          onNoteChange={(val) =>
                            setNotes((prev) => ({ ...prev, [msg.analysis.cin]: val }))
                          }
                          onDecision={(decision) =>
                            handleDecision(msg.id, msg.analysis.cin, decision)
                          }
                          onAnalyzeCin={(nextCin) =>
                            handlePromptSubmit(`Analyze company with CIN ${nextCin}`)
                          }
                        />
                      )}

                      {msg.kind === "evaluation" && (
                        <div className="report-card">
                          <div className="report-header">
                            <h2 className="report-title">Strike-Off Evaluation Metrics</h2>
                            <span className="badge neutral">{msg.data.total_companies} Companies</span>
                          </div>
                          <div className="meta-grid">
                            <div className="meta-item">
                              <div className="meta-label">Precision</div>
                              <div className="meta-value">{(msg.data.precision * 100).toFixed(2)}%</div>
                            </div>
                            <div className="meta-item">
                              <div className="meta-label">Recall</div>
                              <div className="meta-value">{(msg.data.recall * 100).toFixed(2)}%</div>
                            </div>
                            <div className="meta-item">
                              <div className="meta-label">F1 Score</div>
                              <div className="meta-value">{(msg.data.f1_score * 100).toFixed(2)}%</div>
                            </div>
                            <div className="meta-item">
                              <div className="meta-label">TP / FP / FN / TN</div>
                              <div className="meta-value">
                                {msg.data.true_positives} / {msg.data.false_positives} /{" "}
                                {msg.data.false_negatives} / {msg.data.true_negatives}
                              </div>
                            </div>
                          </div>
                          {(msg.data.ablation_study || []).length > 0 && (
                            <div style={{ marginTop: 14 }}>
                              <div className="section-heading">
                                Ablation Study (Rule-Only vs ML-Only vs Hybrid)
                              </div>
                              <table className="data-table">
                                <thead>
                                  <tr>
                                    <th>Model Variant</th>
                                    <th>Precision</th>
                                    <th>Recall</th>
                                    <th>F1 Score</th>
                                  </tr>
                                </thead>
                                <tbody>
                                  {msg.data.ablation_study.map((row, idx) => (
                                    <tr key={idx}>
                                      <td style={{ fontWeight: 600 }}>{row.model}</td>
                                      <td>{(row.precision * 100).toFixed(1)}%</td>
                                      <td>{(row.recall * 100).toFixed(1)}%</td>
                                      <td>{(row.f1_score * 100).toFixed(1)}%</td>
                                    </tr>
                                  ))}
                                </tbody>
                              </table>
                            </div>
                          )}
                        </div>
                      )}

                      {msg.kind === "entity_resolution" && (
                        <div className="report-card">
                          <div className="report-header">
                            <h2 className="report-title">
                              Entity Resolution Scan (Threshold {msg.data.threshold}%)
                            </h2>
                            <span className="badge neutral">
                              {msg.data.director_clusters.length} Director Clusters ·{" "}
                              {msg.data.address_clusters.length} Address Clusters
                            </span>
                          </div>
                          <p className="muted">
                            Scanned {msg.data.directors_scanned} unique directors and{" "}
                            {msg.data.addresses_scanned} registered addresses in PostgreSQL.
                          </p>
                          {msg.data.director_clusters.length > 0 && (
                            <table className="data-table">
                              <thead>
                                <tr>
                                  <th>Canonical Name (DIN)</th>
                                  <th>Matched Variants</th>
                                </tr>
                              </thead>
                              <tbody>
                                {msg.data.director_clusters.slice(0, 8).map((cl, i) => (
                                  <tr key={i}>
                                    <td>
                                      {cl.canonical_value} (<code>{cl.canonical_id}</code>)
                                    </td>
                                    <td>
                                      {cl.variants
                                        .map((v) => `${v.raw_value} (${v.similarity}%)`)
                                        .join("; ")}
                                    </td>
                                  </tr>
                                ))}
                              </tbody>
                            </table>
                          )}
                        </div>
                      )}

                      {msg.kind === "company_list" && (
                        <div className="report-card">
                          <div className="report-header">
                            <h2 className="report-title">Sample Companies in PostgreSQL</h2>
                          </div>
                          <table className="data-table">
                            <thead>
                              <tr>
                                <th>CIN</th>
                                <th>Company Name</th>
                                <th>Status</th>
                                <th>Action</th>
                              </tr>
                            </thead>
                            <tbody>
                              {msg.data.map((c) => (
                                <tr key={c.cin}>
                                  <td><code>{c.cin}</code></td>
                                  <td>{c.company_name}</td>
                                  <td>{c.company_status}</td>
                                  <td>
                                    <button
                                      className="btn-sm"
                                      onClick={() =>
                                        handlePromptSubmit(`Analyze company with CIN ${c.cin}`)
                                      }
                                    >
                                      Analyze
                                    </button>
                                  </td>
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                      )}

                      {msg.kind === "legal_search" && (
                        <div className="report-card">
                          <div className="report-header">
                            <h2 className="report-title">Companies Act, 2013 — Legal RAG Results</h2>
                            <span className="badge neutral">{msg.data.clauses?.length || 0} Clauses</span>
                          </div>
                          {(msg.data.clauses || []).length === 0 ? (
                            <p className="muted">No matching clauses found for this query.</p>
                          ) : (
                            <div className="rule-grid">
                              {msg.data.clauses.map((cl, i) => (
                                <div key={i} className="rule-card" style={{ borderLeft: "4px solid #2563eb" }}>
                                  <div className="rule-top">
                                    <span>{cl.section}</span>
                                    <span className="badge neutral">
                                      Match {(cl.relevance_score * 100).toFixed(0)}%
                                    </span>
                                  </div>
                                  <div style={{ fontWeight: 600, marginBottom: 4 }}>{cl.title}</div>
                                  <div className="muted">{cl.summary}</div>
                                </div>
                              ))}
                            </div>
                          )}
                        </div>
                      )}

                      {msg.kind === "pdf_extract" && (
                        <div className="report-card">
                          <div className="report-header">
                            <h2 className="report-title">Extracted Filing: {msg.data.filename}</h2>
                            <span className="badge neutral">{msg.data.extraction_method}</span>
                          </div>
                          <div className="meta-grid">
                            <div className="meta-item">
                              <div className="meta-label">CINs Found</div>
                              <div className="meta-value">
                                {msg.data.fields?.cins_found?.join(", ") || "None"}
                              </div>
                            </div>
                            <div className="meta-item">
                              <div className="meta-label">DINs Found</div>
                              <div className="meta-value">
                                {msg.data.fields?.dins_found?.join(", ") || "None"}
                              </div>
                            </div>
                            <div className="meta-item">
                              <div className="meta-label">Authorized Capital</div>
                              <div className="meta-value">
                                {formatMoney(msg.data.fields?.authorized_capital)}
                              </div>
                            </div>
                            <div className="meta-item">
                              <div className="meta-label">Paid-Up Capital</div>
                              <div className="meta-value">
                                {formatMoney(msg.data.fields?.paid_up_capital)}
                              </div>
                            </div>
                          </div>
                          {msg.data.fields?.cins_found?.length > 0 && (
                            <div style={{ marginTop: 12 }}>
                              <button
                                className="btn-sm"
                                onClick={() =>
                                  handlePromptSubmit(
                                    `Analyze company with CIN ${msg.data.fields.cins_found[0]}`
                                  )
                                }
                              >
                                Analyze {msg.data.fields.cins_found[0]} Now
                              </button>
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  </div>
                );
              })
            )}

            {loading && (
              <div className="msg-row">
                <div className="ai-avatar">
                  <Sparkles size={15} />
                </div>
                <div className="ai-content">
                  <div className="report-card muted">
                    Running PostgreSQL rules, network graph &amp; AI explanation...
                  </div>
                </div>
              </div>
            )}
            <div ref={chatEndRef} />
          </div>
        </div>

        <div className="prompt-dock">
          <form
            className="prompt-box"
            onSubmit={(e) => {
              e.preventDefault();
              handlePromptSubmit();
            }}
          >
            <label className="attach-label" title="Upload Filing PDF (AOC-4 / MGT-7)">
              <Paperclip size={18} />
              <input
                type="file"
                accept=".pdf"
                style={{ display: "none" }}
                onChange={handlePdfUpload}
                disabled={loading}
              />
            </label>
            <input
              type="text"
              placeholder='Ask anything, e.g. "Analyze company with CIN AAA-0896" or "Run dataset evaluation"...'
              value={input}
              onChange={(e) => setInput(e.target.value)}
              disabled={loading}
            />
            <button className="send-btn" type="submit" disabled={loading || !input.trim()}>
              <Send size={16} />
            </button>
          </form>
          <div className="prompt-hint">
            Preliminary screening only — final fraud determination remains with the human
            investigator.
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;
