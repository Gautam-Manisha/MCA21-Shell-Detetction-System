import React, { useState } from "react";
import {
  Building2,
  AlertTriangle,
  CheckCircle2,
  Info,
  FileSearch,
  Database,
  Users,
  MapPin,
  Share2,
  ExternalLink,
  ChevronDown,
  ChevronUp,
} from "lucide-react";
import { NetworkGraph } from "./NetworkGraph/NetworkGraph";

// Safely format values returned by the backend.
function formatValue(value) {
  if (value === null || value === undefined || value === "") {
    return "Not available";
  }
  return String(value);
}

function Detail({ label, value, fullWidth = false }) {
  return (
    <div className={`detail-item ${fullWidth ? "detail-full" : ""}`}>
      <span>{label}</span>
      <strong>{formatValue(value)}</strong>
    </div>
  );
}

export function ReportCard({ report, onAnalyzeCin }) {
  const [showAllDirectors, setShowAllDirectors] = useState(false);
  const [showAllSubsidiaries, setShowAllSubsidiaries] = useState(false);

  const company = report?.company || {};
  const cin = report?.cin || "";
  const indicators = report?.indicators || [];
  const evidence = report?.evidence || {};
  const missingData = report?.missing_data || [];
  const address = report?.address_analysis || {};
  const directors = report?.director_information || {};
  const ownership = report?.ownership_analysis || {};

  const flagged = report?.status === "FLAGGED";
  const insufficient = report?.status === "INSUFFICIENT DATA";

  const parentCompanies = ownership?.parent_companies || [];
  const subsidiaryCompanies = ownership?.subsidiary_companies || [];
  const directorKeys = Object.keys(directors);

  return (
    <div className="report">
      {/* Header */}
      <div className="report-heading">
        <div className="report-icon">
          <Building2 size={24} />
        </div>
        <div className="report-title">
          <h2>{company.company_name || "Company Analysis"}</h2>
          <div className="cin-meta-row">
            <span className="cin-tag">CIN: {cin || "Not available"}</span>
            {company.company_status && (
              <span
                className={`status-chip ${
                  company.company_status.toLowerCase() === "active"
                    ? "status-chip-active"
                    : "status-chip-neutral"
                }`}
              >
                {company.company_status}
              </span>
            )}
          </div>
        </div>
      </div>

      {/* Status Card */}
      <div
        className={`status-card ${
          flagged ? "status-flagged" : ""
        } ${insufficient ? "status-insufficient" : ""}`}
      >
        {flagged ? (
          <AlertTriangle size={24} />
        ) : insufficient ? (
          <Info size={24} />
        ) : (
          <CheckCircle2 size={24} />
        )}

        <div>
          <span className="status-label">Rule-Based Screening Status</span>
          <strong>{report?.status || "INSUFFICIENT DATA"}</strong>

          <p>
            {flagged
              ? "Configured screening rules triggered potential risk anomalies. Human regulatory review is recommended. (Note: Screening flags do not prove fraudulent or shell company status)."
              : insufficient
              ? "Some required registry parameters were unavailable in the database. The screening is incomplete."
              : "No enabled risk indicators were triggered by the evaluated screening rules."}
          </p>
        </div>
      </div>

      {/* 1. Company Profile Section */}
      <section className="report-section">
        <h3>
          <Building2 size={17} /> Company profile
        </h3>

        <div className="detail-grid">
          <Detail label="Company status" value={company.company_status} />
          <Detail label="Registration date" value={company.registration_date} />
          <Detail label="Authorized capital" value={company.authorized_capital} />
          <Detail label="Paid-up capital" value={company.paid_up_capital} />

          <Detail
            label="Registered address"
            value={company.registered_office_address}
            fullWidth
          />
        </div>
      </section>

      {/* 2. Risk Indicators Section */}
      <section className="report-section">
        <h3>
          <FileSearch size={17} /> Screening Indicators & Evidence
        </h3>

        {indicators.length === 0 ? (
          <div className="empty-indicators">
            <CheckCircle2 size={18} />
            <span>No indicators were triggered by the evaluated rules.</span>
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

                <p>{item.reason || "Indicator triggered by the configured rule."}</p>

                <div className="evidence-row">
                  <span>Observed value</span>
                  <strong>{formatValue(item.value)}</strong>
                </div>

                <div className="evidence-row">
                  <span>Evaluation threshold</span>
                  <strong>{formatValue(item.threshold)}</strong>
                </div>
              </div>
            );
          })
        )}
      </section>

      {/* 3. Director Intelligence Section */}
      {directorKeys.length > 0 && (
        <section className="report-section">
          <h3>
            <Users size={17} /> Director Intelligence & Network Exposure
          </h3>

          <div className="director-grid">
            {directorKeys
              .slice(0, showAllDirectors ? directorKeys.length : 4)
              .map((din) => {
                const dir = directors[din];
                const otherCount = dir.other_company_count ?? 0;
                const connected = dir.connected_companies || [];

                return (
                  <div className="director-card" key={din}>
                    <div className="director-header">
                      <div className="director-icon">
                        <Users size={15} />
                      </div>
                      <div>
                        <strong>{dir.name || "Director"}</strong>
                        <span>DIN: {din}</span>
                      </div>
                    </div>

                    <div className="director-stats">
                      <div className="stat-box">
                        <span>Total Companies</span>
                        <strong>{dir.total_company_count ?? 1}</strong>
                      </div>
                      <div className="stat-box">
                        <span>Other Companies</span>
                        <strong className={otherCount > 5 ? "text-warning" : ""}>
                          {otherCount}
                        </strong>
                      </div>
                    </div>

                    {connected.length > 0 && (
                      <div className="connected-companies-preview">
                        <span className="connected-label">Connected Entities:</span>
                        <div className="connected-tags">
                          {connected.slice(0, 3).map((comp) => (
                            <button
                              key={comp.cin}
                              className="comp-link-chip"
                              onClick={() => onAnalyzeCin && onAnalyzeCin(comp.cin)}
                              title={`Click to analyze ${comp.cin}`}
                            >
                              <span>{comp.company_name || comp.cin}</span>
                              <ExternalLink size={10} />
                            </button>
                          ))}
                          {connected.length > 3 && (
                            <span className="more-comp-count">
                              +{connected.length - 3} more
                            </span>
                          )}
                        </div>
                      </div>
                    )}
                  </div>
                );
              })}
          </div>

          {directorKeys.length > 4 && (
            <button
              className="toggle-more-btn"
              onClick={() => setShowAllDirectors(!showAllDirectors)}
            >
              {showAllDirectors ? (
                <>
                  <ChevronUp size={14} /> Show fewer directors
                </>
              ) : (
                <>
                  <ChevronDown size={14} /> Show all {directorKeys.length} directors
                </>
              )}
            </button>
          )}
        </section>
      )}

      {/* 4. Address & Cluster Analysis Section */}
      {address && Object.keys(address).length > 0 && address.evaluated && (
        <section className="report-section">
          <h3>
            <MapPin size={17} /> Registered Office & Cluster Exposure
          </h3>

          <div className="address-card">
            <div className="address-header">
              <MapPin size={16} />
              <strong>{address.building_key || "Address Cluster"}</strong>
            </div>

            <div className="evidence-row">
              <span>Normalized Address Key</span>
              <strong>{formatValue(address.normalized_address)}</strong>
            </div>

            <div className="evidence-row">
              <span>Exact Address Shared Count</span>
              <strong className={(address.shared_count || 0) > 10 ? "text-danger" : ""}>
                {formatValue(address.shared_count)} companies
              </strong>
            </div>

            <div className="evidence-row">
              <span>Building Cluster Company Count</span>
              <strong className={(address.building_company_count || 0) > 10 ? "text-danger" : ""}>
                {formatValue(address.building_company_count)} companies
              </strong>
            </div>
          </div>
        </section>
      )}

      {/* 5. Ownership Intelligence Section */}
      {ownership && ownership.evaluated && (
        <section className="report-section">
          <h3>
            <Share2 size={17} /> Corporate Ownership Intelligence
          </h3>

          {parentCompanies.length === 0 && subsidiaryCompanies.length === 0 ? (
            <div className="empty-indicators">
              <Info size={18} />
              <span>No direct parent or subsidiary ownership links recorded.</span>
            </div>
          ) : (
            <div className="ownership-container">
              {parentCompanies.length > 0 && (
                <div className="ownership-group">
                  <span className="ownership-group-title">Parent Companies (Holding Entities)</span>
                  <div className="ownership-list">
                    {parentCompanies.map((parent) => (
                      <div className="ownership-item" key={parent.parent_cin}>
                        <div>
                          <strong>{parent.parent_cin}</strong>
                          <span className="ownership-type">
                            {parent.relationship_type?.replaceAll("_", " ") || "Parent Entity"}
                          </span>
                        </div>
                        <div className="ownership-stake">
                          <span className="stake-val">{parent.ownership_pct}%</span>
                          {onAnalyzeCin && (
                            <button
                              className="mini-screen-btn"
                              onClick={() => onAnalyzeCin(parent.parent_cin)}
                              title={`Analyze ${parent.parent_cin}`}
                            >
                              Screen
                            </button>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {subsidiaryCompanies.length > 0 && (
                <div className="ownership-group">
                  <span className="ownership-group-title">
                    Subsidiaries & Downstream Entities ({subsidiaryCompanies.length})
                  </span>
                  <div className="ownership-list">
                    {subsidiaryCompanies
                      .slice(0, showAllSubsidiaries ? subsidiaryCompanies.length : 4)
                      .map((sub) => (
                        <div className="ownership-item" key={sub.child_cin}>
                          <div>
                            <strong>{sub.child_cin}</strong>
                            <span className="ownership-type">
                              {sub.relationship_type?.replaceAll("_", " ") || "Subsidiary"}
                            </span>
                          </div>
                          <div className="ownership-stake">
                            <span className="stake-val">{sub.ownership_pct}%</span>
                            {onAnalyzeCin && (
                              <button
                                className="mini-screen-btn"
                                onClick={() => onAnalyzeCin(sub.child_cin)}
                                title={`Analyze ${sub.child_cin}`}
                              >
                                Screen
                              </button>
                            )}
                          </div>
                        </div>
                      ))}
                  </div>

                  {subsidiaryCompanies.length > 4 && (
                    <button
                      className="toggle-more-btn"
                      onClick={() => setShowAllSubsidiaries(!showAllSubsidiaries)}
                    >
                      {showAllSubsidiaries ? (
                        <>
                          <ChevronUp size={14} /> Show fewer subsidiaries
                        </>
                      ) : (
                        <>
                          <ChevronDown size={14} /> Show all {subsidiaryCompanies.length} subsidiaries
                        </>
                      )}
                    </button>
                  )}
                </div>
              )}
            </div>
          )}
        </section>
      )}

      {/* 6. Corporate Network Intelligence Graph */}
      {cin && (
        <section className="report-section network-graph-section">
          <NetworkGraph cin={cin} onAnalyzeCin={onAnalyzeCin} />
        </section>
      )}

      {/* 7. Missing Information Section */}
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

      {report?.message && <p className="report-note">{report.message}</p>}

      {/* 8. Regulatory Disclaimer */}
      <div className="report-disclaimer">
        <Info size={17} />
        <div>
          <strong>Regulatory Screening Disclaimer:</strong>
          <p>
            {report?.disclaimer ||
              "This is an automated rule-based screening result, not legal proof of shell-company status, wrongdoing, or fraud. All findings must be corroborated by authorized regulatory authorities."}
          </p>
        </div>
      </div>
    </div>
  );
}
