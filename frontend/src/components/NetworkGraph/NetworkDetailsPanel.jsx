import React from "react";
import {
  X,
  Building2,
  User,
  MapPin,
  Link as LinkIcon,
  Search,
  Share2,
} from "lucide-react";

/**
 * Investigation-grade inspection panel for selected node or edge in the Corporate Network Graph.
 */
export function NetworkDetailsPanel({
  selectedItem,
  onClose,
  allNodes = [],
  allEdges = [],
  onAnalyzeCin,
}) {
  if (!selectedItem) return null;

  const { type: itemKind, data } = selectedItem; // "node" or "edge"

  if (itemKind === "edge") {
    const edgeData = data || {};
    const sourceNode = allNodes.find((n) => n.id === selectedItem.source);
    const targetNode = allNodes.find((n) => n.id === selectedItem.target);

    return (
      <aside className="network-details-panel" aria-label="Edge Details">
        <div className="panel-header">
          <div className="panel-title-group">
            <LinkIcon size={16} className="panel-icon-edge" />
            <div>
              <h4>Relationship Link</h4>
              <span className="panel-badge-type">{edgeData.relationship_type || "CONNECTED"}</span>
            </div>
          </div>
          <button className="panel-close-btn" onClick={onClose} aria-label="Close details">
            <X size={16} />
          </button>
        </div>

        <div className="panel-body">
          <div className="panel-row">
            <span>Relationship Type</span>
            <strong className="text-primary">{edgeData.relationship_type || "N/A"}</strong>
          </div>

          <div className="panel-row">
            <span>Source Entity</span>
            <strong>{sourceNode?.data?.name || sourceNode?.data?.cin || selectedItem.source}</strong>
          </div>

          <div className="panel-row">
            <span>Target Entity</span>
            <strong>{targetNode?.data?.name || targetNode?.data?.cin || targetNode?.data?.din || selectedItem.target}</strong>
          </div>

          {edgeData.ownership_pct !== undefined && edgeData.ownership_pct !== null && (
            <div className="panel-row highlight-row">
              <span>Ownership Stake</span>
              <strong className="text-primary" style={{ fontSize: "14px" }}>{edgeData.ownership_pct}%</strong>
            </div>
          )}

          {edgeData.ownership_relationship_type && (
            <div className="panel-row">
              <span>Ownership Subtype</span>
              <strong>{edgeData.ownership_relationship_type.replaceAll("_", " ")}</strong>
            </div>
          )}

          {edgeData.designation && (
            <div className="panel-row">
              <span>Director Designation</span>
              <strong>{edgeData.designation}</strong>
            </div>
          )}

          {edgeData.active !== undefined && (
            <div className="panel-row">
              <span>Active Status</span>
              <strong>{edgeData.active ? "Yes (Active)" : "No (Inactive)"}</strong>
            </div>
          )}

          {edgeData.source_table && (
            <div className="panel-row">
              <span>Source Table</span>
              <code>{edgeData.source_table}</code>
            </div>
          )}

          {edgeData.is_synthetic !== undefined && (
            <div className="panel-row">
              <span>Data Provenance</span>
              <span className="synthetic-chip">
                {edgeData.is_synthetic ? "Synthetic Demo Record" : "Verified Record"}
              </span>
            </div>
          )}
        </div>
      </aside>
    );
  }

  // Node Details
  const nodeData = data || {};
  const nodeType = selectedItem.type || nodeData.type;

  // Find all direct edges connected to this node
  const connectedEdges = allEdges.filter(
    (e) => e.source === selectedItem.id || e.target === selectedItem.id
  );

  // Group direct connections for Company Nodes
  const directorships = [];
  const ownerships = [];
  const addressLinks = [];

  connectedEdges.forEach((e) => {
    const isSource = e.source === selectedItem.id;
    const otherId = isSource ? e.target : e.source;
    const otherNode = allNodes.find((n) => n.id === otherId);
    const rel = e.data?.relationship_type || e.relationship_type;

    if (rel === "HAS_DIRECTOR") {
      directorships.push({ edge: e, node: otherNode });
    } else if (rel === "OWNS") {
      ownerships.push({ edge: e, node: otherNode, isParent: !isSource });
    } else if (rel === "REGISTERED_AT") {
      addressLinks.push({ edge: e, node: otherNode });
    }
  });

  return (
    <aside className="network-details-panel" aria-label="Entity Details">
      <div className="panel-header">
        <div className="panel-title-group">
          {nodeType === "company" && <Building2 size={18} className="panel-icon-company" />}
          {nodeType === "director" && <User size={18} className="panel-icon-director" />}
          {nodeType === "address" && <MapPin size={18} className="panel-icon-address" />}
          <div>
            <h4>
              {nodeType === "company"
                ? "Company Entity"
                : nodeType === "director"
                ? "Director Entity"
                : "Registered Office"}
            </h4>
            {nodeData.isTarget && <span className="target-indicator">Analyzed Target Entity</span>}
          </div>
        </div>
        <button className="panel-close-btn" onClick={onClose} aria-label="Close details">
          <X size={16} />
        </button>
      </div>

      <div className="panel-body">
        {/* Company Node Info */}
        {nodeType === "company" && (
          <>
            <div className="panel-section-title">
              <h3>{nodeData.name || "Company Record"}</h3>
              <span className="panel-cin-tag">CIN: {nodeData.cin}</span>
            </div>

            {nodeData.company_status && (
              <div className="panel-row">
                <span>Official Registry Status</span>
                <strong className={nodeData.company_status.toLowerCase() === "active" ? "text-success" : ""}>
                  {nodeData.company_status}
                </strong>
              </div>
            )}

            {nodeData.is_synthetic && (
              <div className="panel-row">
                <span>Record Provenance</span>
                <span className="synthetic-chip">Synthetic Demo Record</span>
              </div>
            )}

            {/* Pivot Investigation Action: only for companies */}
            {onAnalyzeCin && (
              <button
                className="panel-action-btn"
                onClick={() => onAnalyzeCin(nodeData.cin)}
                title={`Run full screening on ${nodeData.cin}`}
              >
                <Search size={14} />
                <span>Screen Company ({nodeData.cin})</span>
              </button>
            )}

            {/* Categorized Relationships */}
            {directorships.length > 0 && (
              <div className="panel-connections-section">
                <h5>
                  <User size={12} /> Connected Directors ({directorships.length})
                </h5>
                <ul className="connections-list">
                  {directorships.map(({ edge, node }) => (
                    <li key={edge.id} className="connection-item">
                      <div>
                        <strong className="conn-target">{node?.data?.name || "Director"}</strong>
                        <small>DIN: {node?.data?.din || "N/A"}</small>
                      </div>
                      {edge.data?.designation && (
                        <span className="conn-type">{edge.data.designation}</span>
                      )}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {ownerships.length > 0 && (
              <div className="panel-connections-section">
                <h5>
                  <Share2 size={12} /> Ownership Connections ({ownerships.length})
                </h5>
                <ul className="connections-list">
                  {ownerships.map(({ edge, node, isParent }) => {
                    const compCin = node?.data?.cin;
                    return (
                      <li key={edge.id} className="connection-item company-conn-item">
                        <div>
                          <strong className="conn-target">{node?.data?.name || compCin || "Company"}</strong>
                          <small>
                            {isParent ? "Parent Holding Entity" : "Subsidiary Entity"} • {edge.data?.ownership_pct ? `${edge.data.ownership_pct}% stake` : "Equity Link"}
                          </small>
                        </div>
                        {compCin && onAnalyzeCin && (
                          <button
                            className="mini-screen-btn"
                            onClick={() => onAnalyzeCin(compCin)}
                            title={`Screen ${compCin}`}
                          >
                            Screen
                          </button>
                        )}
                      </li>
                    );
                  })}
                </ul>
              </div>
            )}

            {addressLinks.length > 0 && (
              <div className="panel-connections-section">
                <h5>
                  <MapPin size={12} /> Registered Address
                </h5>
                <ul className="connections-list">
                  {addressLinks.map(({ edge, node }) => (
                    <li key={edge.id} className="connection-item">
                      <strong className="conn-target text-wrap">
                        {node?.data?.normalized_address || node?.data?.building_key || "Registered Office"}
                      </strong>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </>
        )}

        {/* Director Node Info */}
        {nodeType === "director" && (
          <>
            <div className="panel-section-title">
              <h3>{nodeData.name || "Director"}</h3>
              <span className="panel-cin-tag">DIN: {nodeData.din || "N/A"}</span>
            </div>

            {nodeData.is_synthetic && (
              <div className="panel-row">
                <span>Record Provenance</span>
                <span className="synthetic-chip">Synthetic Demo Record</span>
              </div>
            )}

            <div className="panel-connections-section">
              <h5>
                <Building2 size={12} /> Connected Entities in Graph ({connectedEdges.length})
              </h5>
              <ul className="connections-list">
                {connectedEdges.map((e) => {
                  const companyId = e.source.startsWith("company:") ? e.source : e.target;
                  const compNode = allNodes.find((n) => n.id === companyId);
                  const compName = compNode?.data?.name || compNode?.data?.cin || companyId;
                  const compCin = compNode?.data?.cin;

                  return (
                    <li key={e.id} className="connection-item company-conn-item">
                      <div>
                        <strong className="conn-target">{compName}</strong>
                        {compCin && <small>CIN: {compCin}</small>}
                      </div>
                      {compCin && onAnalyzeCin && (
                        <button
                          className="mini-screen-btn"
                          onClick={() => onAnalyzeCin(compCin)}
                          title={`Analyze ${compCin}`}
                        >
                          Screen
                        </button>
                      )}
                    </li>
                  );
                })}
              </ul>
            </div>
          </>
        )}

        {/* Address Node Info */}
        {nodeType === "address" && (
          <>
            <div className="panel-section-title">
              <h3>Shared Office Cluster</h3>
              <span className="panel-cin-tag">{nodeData.building_key || "Cluster Key"}</span>
            </div>

            <div className="panel-row">
              <span>Normalized Address</span>
              <strong className="text-wrap">{nodeData.normalized_address || nodeData.building_key || "N/A"}</strong>
            </div>

            <div className="panel-row highlight-row">
              <span>Entities at this Cluster</span>
              <strong className="text-primary">{connectedEdges.length} Companies</strong>
            </div>

            <div className="panel-connections-section">
              <h5>
                <Building2 size={12} /> Registered Companies ({connectedEdges.length})
              </h5>
              <ul className="connections-list">
                {connectedEdges.map((e) => {
                  const companyId = e.source.startsWith("company:") ? e.source : e.target;
                  const compNode = allNodes.find((n) => n.id === companyId);
                  const compName = compNode?.data?.name || compNode?.data?.cin || companyId;
                  const compCin = compNode?.data?.cin;

                  return (
                    <li key={e.id} className="connection-item company-conn-item">
                      <div>
                        <strong className="conn-target">{compName}</strong>
                        {compCin && <small>CIN: {compCin}</small>}
                      </div>
                      {compCin && onAnalyzeCin && (
                        <button
                          className="mini-screen-btn"
                          onClick={() => onAnalyzeCin(compCin)}
                          title={`Analyze ${compCin}`}
                        >
                          Screen
                        </button>
                      )}
                    </li>
                  );
                })}
              </ul>
            </div>
          </>
        )}
      </div>
    </aside>
  );
}
