import React, { useState } from "react";
import { ChevronDown, ChevronUp, Info, Building2, User, MapPin } from "lucide-react";

export function NetworkLegend() {
  const [collapsed, setCollapsed] = useState(false);

  return (
    <div className={`network-legend ${collapsed ? "legend-collapsed" : ""}`}>
      <div className="legend-header" onClick={() => setCollapsed(!collapsed)}>
        <div className="legend-title">
          <Info size={13} />
          <span>Investigation Legend</span>
        </div>
        <button
          className="legend-toggle"
          aria-label={collapsed ? "Expand legend" : "Collapse legend"}
        >
          {collapsed ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
        </button>
      </div>

      {!collapsed && (
        <div className="legend-content">
          <div className="legend-section">
            <span className="legend-section-title">Entities</span>
            <div className="legend-item">
              <div className="legend-symbol symbol-target">
                <Building2 size={11} />
              </div>
              <span><strong>Investigated Entity</strong> (Center)</span>
            </div>
            <div className="legend-item">
              <div className="legend-symbol symbol-company">
                <Building2 size={11} />
              </div>
              <span>Connected Company</span>
            </div>
            <div className="legend-item">
              <div className="legend-symbol symbol-director">
                <User size={11} />
              </div>
              <span>Director (DIN)</span>
            </div>
            <div className="legend-item">
              <div className="legend-symbol symbol-address">
                <MapPin size={11} />
              </div>
              <span>Shared Office (Cluster)</span>
            </div>
          </div>

          <div className="legend-section">
            <span className="legend-section-title">Relationships</span>
            <div className="legend-item">
              <span className="legend-line line-owns" />
              <span><strong>OWNS</strong> (Directional Arrow & %)</span>
            </div>
            <div className="legend-item">
              <span className="legend-line line-director" />
              <span><strong>HAS_DIRECTOR</strong> (Dashed)</span>
            </div>
            <div className="legend-item">
              <span className="legend-line line-address" />
              <span><strong>REGISTERED_AT</strong> (Dotted)</span>
            </div>
          </div>

          <div className="legend-hint">
            Tip: Click any node to highlight its network and dim others.
          </div>
        </div>
      )}
    </div>
  );
}
