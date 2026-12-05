import React, { useState } from "react";
import { CheckCircle2, Download, Network, XCircle } from "lucide-react";
import { NetworkGraph } from "./NetworkGraph";
import { getReportDownloadUrl } from "../services/api";

function statusBadgeClass(status) {
  if (status === "FLAGGED") return "badge flagged";
  if (status === "NOT FLAGGED") return "badge clean";
  if (status === "INSUFFICIENT DATA") return "badge insufficient";
  return "badge neutral";
}

function formatMoney(val) {
  if (val === null || val === undefined) return "Not available";
  return `₹${Number(val).toLocaleString("en-IN")}`;
}

export function AnalysisCard({
  analysis,
  network,
  noteValue,
  onNoteChange,
  onDecision,
  onAnalyzeCin,
}) {
  const [showGraph, setShowGraph] = useState(true);
  const [showTrace, setShowTrace] = useState(false);

  return (
    <div className="report-card">
      <div className="report-header">
        <div>
          <h2 className="report-title">
            {analysis.company?.company_name || analysis.cin}
          </h2>
          <div className="report-sub">
            CIN: <code>{analysis.cin}</code> · Registry Status:{" "}
            {analysis.company?.company_status || "-"} · Decision:{" "}
            <strong>{analysis.reviewer_decision}</strong>
          </div>
        </div>
        <span className={statusBadgeClass(analysis.status)}>
          {analysis.status} (Score: {analysis.risk_score} / 6.0)
        </span>
      </div>

      <div className="summary-box">
        <strong>AI Summary ({analysis.explanation_source}):</strong>{" "}
        {analysis.explanation}
      </div>

      <div className="section-heading">Corporate Profile</div>
      <div className="meta-grid">
        <div className="meta-item">
          <div className="meta-label">ROC / State</div>
          <div className="meta-value">
            {analysis.company?.roc || "-"} · {analysis.company?.state || "-"}
          </div>
        </div>
        <div className="meta-item">
          <div className="meta-label">Authorized Capital</div>
          <div className="meta-value">
            {formatMoney(analysis.company?.authorized_capital)}
          </div>
        </div>
        <div className="meta-item">
          <div className="meta-label">Paid-Up Capital</div>
          <div className="meta-value">
            {formatMoney(analysis.company?.paid_up_capital)}
          </div>
        </div>
        <div className="meta-item">
          <div className="meta-label">Shared Address Count</div>
          <div className="meta-value">
            {analysis.company?.address_company_count ?? "-"} entities
          </div>
        </div>
        {analysis.ml_result && (
          <div className="meta-item">
            <div className="meta-label">ML Risk Probability (RandomForest)</div>
            <div className="meta-value">{analysis.ml_result.ml_probability}%</div>
          </div>
        )}
        {analysis.verification && (
          <div className="meta-item">
            <div className="meta-label">Verification Confidence</div>
            <div className="meta-value">
              {analysis.verification.confidence_score}% ({analysis.verification.signal_agreement})
            </div>
          </div>
        )}
      </div>

      <div className="section-heading">Rule-by-Rule Evidence</div>
      <div className="rule-grid">
        <div
          className={`rule-card ${
            analysis.reasons.includes("SHARED_DIRECTOR") ? "triggered" : "clear"
          }`}
        >
          <div className="rule-top">
            <span>Shared Director (&gt;5)</span>
            <span>
              {analysis.reasons.includes("SHARED_DIRECTOR") ? "+2.0" : "Clear"}
            </span>
          </div>
          <div className="muted">
            {analysis.evidence?.SHARED_DIRECTOR
              ? `${analysis.evidence.SHARED_DIRECTOR[0]?.name} (${analysis.evidence.SHARED_DIRECTOR[0]?.company_count} cos)`
              : "No director exceeds 5 companies."}
          </div>
        </div>

        <div
          className={`rule-card ${
            analysis.reasons.includes("SHARED_ADDRESS") ? "triggered" : "clear"
          }`}
        >
          <div className="rule-top">
            <span>Shared Address (&gt;10)</span>
            <span>
              {analysis.reasons.includes("SHARED_ADDRESS") ? "+1.5" : "Clear"}
            </span>
          </div>
          <div className="muted">
            {analysis.evidence?.SHARED_ADDRESS
              ? `Shared by ${
                  analysis.evidence.SHARED_ADDRESS.address_company_count ??
                  analysis.evidence.SHARED_ADDRESS.building_company_count
                } entities`
              : "Within normal threshold."}
          </div>
        </div>

        <div
          className={`rule-card ${
            analysis.reasons.includes("CAPITAL_MISMATCH") ? "triggered" : "clear"
          }`}
        >
          <div className="rule-top">
            <span>Capital Mismatch (&ge;10x)</span>
            <span>
              {analysis.reasons.includes("CAPITAL_MISMATCH") ? "+1.0" : "Clear"}
            </span>
          </div>
          <div className="muted">
            {analysis.evidence?.CAPITAL_MISMATCH
              ? `Ratio: ${analysis.evidence.CAPITAL_MISMATCH.capital_ratio}x`
              : "Capital ratio is balanced."}
          </div>
        </div>

        <div
          className={`rule-card ${
            analysis.reasons.includes("STRUCK_OFF_STATUS") ? "triggered" : "clear"
          }`}
        >
          <div className="rule-top">
            <span>Registry Status</span>
            <span>
              {analysis.reasons.includes("STRUCK_OFF_STATUS") ? "+1.5" : "Clear"}
            </span>
          </div>
          <div className="muted">
            {analysis.company?.company_status || "Unknown"}
          </div>
        </div>
      </div>

      {(analysis.legal_citations || []).length > 0 && (
        <div>
          <div className="section-heading">Cited Legal Clauses (Companies Act RAG)</div>
          <div className="rule-grid">
            {analysis.legal_citations.map((clause, idx) => (
              <div key={idx} className="rule-card" style={{ borderLeft: "4px solid #2563eb" }}>
                <div className="rule-top">
                  <span>{clause.section}</span>
                  <span className="badge neutral">
                    Match {(clause.relevance_score * 100).toFixed(0)}%
                  </span>
                </div>
                <div style={{ fontWeight: 600, marginBottom: 4 }}>{clause.title}</div>
                <div className="muted">{clause.summary}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="section-heading">
        <span>
          Directors ({analysis.directors?.length || 0}) &amp; Relationship Network
        </span>
        <button className="btn-sm" onClick={() => setShowGraph(!showGraph)}>
          <Network size={12} style={{ marginRight: 4 }} />
          {showGraph ? "Hide Graph" : "Show Graph"}
        </button>
      </div>

      {analysis.graph_analytics && (
        <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 10 }}>
          <span className="badge neutral">
            Cluster: {analysis.graph_analytics.company_count_in_cluster} connected companies
          </span>
          {(analysis.graph_analytics.top_hubs || []).slice(0, 2).map((hub) => (
            <span key={hub.id} className="badge neutral">
              Hub ({hub.type}): {hub.label} ({hub.degree} links)
            </span>
          ))}
          {analysis.graph_analytics.has_circular_ownership && (
            <span className="badge flagged">
              Circular Ownership Cycle: {analysis.graph_analytics.circular_cycles[0].join(" -> ")}
            </span>
          )}
        </div>
      )}

      {(analysis.directors || []).length > 0 && (
        <table className="data-table" style={{ marginBottom: 10 }}>
          <thead>
            <tr>
              <th>DIN</th>
              <th>Name</th>
              <th>Linked Companies</th>
            </tr>
          </thead>
          <tbody>
            {analysis.directors.map((d) => (
              <tr key={d.din}>
                <td><code>{d.din}</code></td>
                <td>{d.name || "-"}</td>
                <td>{d.company_count}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {showGraph && (
        <NetworkGraph network={network} onSelectCin={onAnalyzeCin} />
      )}

      {(analysis.agent_trace || []).length > 0 && (
        <div style={{ marginTop: 14 }}>
          <div className="section-heading">
            <span>LangGraph 9-Agent Execution Trace</span>
            <button className="btn-sm" onClick={() => setShowTrace(!showTrace)}>
              {showTrace ? "Hide Trace" : `Show Trace (${analysis.agent_trace.length} Agents)`}
            </button>
          </div>
          {showTrace && (
            <table className="data-table">
              <thead>
                <tr>
                  <th>Agent</th>
                  <th>Status</th>
                  <th>Time</th>
                  <th>Output Detail</th>
                </tr>
              </thead>
              <tbody>
                {analysis.agent_trace.map((step, idx) => (
                  <tr key={idx}>
                    <td style={{ fontWeight: 500 }}>{step.agent}</td>
                    <td>
                      <span
                        className={
                          step.status === "Done"
                            ? "badge clean"
                            : step.status === "Skipped"
                            ? "badge neutral"
                            : "badge insufficient"
                        }
                      >
                        {step.status}
                      </span>
                    </td>
                    <td>{step.duration_ms} ms</td>
                    <td className="muted">{step.detail}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}

      <div className="decision-bar">
        <input
          type="text"
          placeholder="Investigator note (optional)..."
          value={noteValue}
          onChange={(e) => onNoteChange(e.target.value)}
        />
        <button className="btn-approve" onClick={() => onDecision("APPROVED")}>
          <CheckCircle2 size={14} style={{ marginRight: 4 }} /> Approve Flag
        </button>
        <button className="btn-dismiss" onClick={() => onDecision("DISMISSED")}>
          <XCircle size={14} style={{ marginRight: 4 }} /> Dismiss
        </button>
        <a
          className="btn-sm"
          href={getReportDownloadUrl(analysis.cin)}
          target="_blank"
          rel="noreferrer"
          style={{
            display: "inline-flex",
            alignItems: "center",
            gap: 5,
            textDecoration: "none",
            padding: "8px 12px",
          }}
        >
          <Download size={14} /> Download Investigation Report (PDF)
        </a>
      </div>
    </div>
  );
}
