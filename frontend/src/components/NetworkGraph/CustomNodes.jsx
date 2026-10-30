import React, { memo } from "react";
import { Handle, Position } from "@xyflow/react";
import { Building2, User, MapPin } from "lucide-react";

/**
 * Custom node for Company entities.
 */
export const CompanyNode = memo(({ data, selected }) => {
  const isTarget = Boolean(data.isTarget);
  const status = data.company_status;
  const isSynthetic = Boolean(data.is_synthetic);
  const isDimmed = Boolean(data.isDimmed);
  const isHighlighted = Boolean(data.isHighlighted);

  return (
    <div
      className={`flow-node flow-node-company ${
        isTarget ? "flow-node-target" : ""
      } ${selected ? "flow-node-selected" : ""} ${
        isHighlighted ? "flow-node-highlighted" : ""
      } ${isDimmed ? "flow-node-dimmed" : ""}`}
      title={`${data.name || data.cin} (CIN: ${data.cin})`}
    >
      <Handle
        type="target"
        position={Position.Top}
        className="flow-handle"
      />
      <Handle
        type="target"
        position={Position.Left}
        id="left"
        className="flow-handle"
      />

      <div className="flow-node-header">
        <div className={`flow-icon-box ${isTarget ? "flow-icon-target" : "flow-icon-company"}`}>
          <Building2 size={13} />
        </div>
        <div className="flow-node-tags">
          {isTarget && <span className="node-badge badge-target">Investigated</span>}
          {status && (
            <span
              className={`node-badge ${
                status.toLowerCase() === "active" ? "badge-active" : "badge-neutral"
              }`}
            >
              {status}
            </span>
          )}
        </div>
      </div>

      <div className="flow-node-body">
        <strong className="flow-node-title">
          {data.name || data.cin}
        </strong>
        <span className="flow-node-subtitle">CIN: {data.cin}</span>
      </div>

      {isSynthetic && (
        <div className="flow-node-synthetic" title="Synthetic demonstration dataset record">
          Demo Record
        </div>
      )}

      <Handle
        type="source"
        position={Position.Right}
        id="right"
        className="flow-handle"
      />
      <Handle
        type="source"
        position={Position.Bottom}
        className="flow-handle"
      />
    </div>
  );
});

CompanyNode.displayName = "CompanyNode";

/**
 * Custom node for Director entities.
 */
export const DirectorNode = memo(({ data, selected }) => {
  const isDimmed = Boolean(data.isDimmed);
  const isHighlighted = Boolean(data.isHighlighted);

  return (
    <div
      className={`flow-node flow-node-director ${
        selected ? "flow-node-selected" : ""
      } ${isHighlighted ? "flow-node-highlighted" : ""} ${
        isDimmed ? "flow-node-dimmed" : ""
      }`}
      title={`${data.name || "Director"} (DIN: ${data.din || "N/A"})`}
    >
      <Handle
        type="target"
        position={Position.Top}
        className="flow-handle"
      />
      <Handle
        type="target"
        position={Position.Left}
        id="left"
        className="flow-handle"
      />

      <div className="flow-node-header">
        <div className="flow-icon-box flow-icon-director">
          <User size={13} />
        </div>
        <span className="node-badge badge-director">Director</span>
      </div>

      <div className="flow-node-body">
        <strong className="flow-node-title">
          {data.name || "Director"}
        </strong>
        <span className="flow-node-subtitle">DIN: {data.din || "N/A"}</span>
      </div>

      <Handle
        type="source"
        position={Position.Right}
        id="right"
        className="flow-handle"
      />
      <Handle
        type="source"
        position={Position.Bottom}
        className="flow-handle"
      />
    </div>
  );
});

DirectorNode.displayName = "DirectorNode";

/**
 * Custom node for Shared Address / Building entities.
 */
export const AddressNode = memo(({ data, selected }) => {
  const displayAddress =
    data.normalized_address || data.building_key || "Registered Office";
  const isDimmed = Boolean(data.isDimmed);
  const isHighlighted = Boolean(data.isHighlighted);

  return (
    <div
      className={`flow-node flow-node-address ${
        selected ? "flow-node-selected" : ""
      } ${isHighlighted ? "flow-node-highlighted" : ""} ${
        isDimmed ? "flow-node-dimmed" : ""
      }`}
      title={displayAddress}
    >
      <Handle
        type="target"
        position={Position.Top}
        className="flow-handle"
      />
      <Handle
        type="target"
        position={Position.Left}
        id="left"
        className="flow-handle"
      />

      <div className="flow-node-header">
        <div className="flow-icon-box flow-icon-address">
          <MapPin size={13} />
        </div>
        <span className="node-badge badge-address">Shared Office</span>
      </div>

      <div className="flow-node-body">
        <strong className="flow-node-title address-text">
          {displayAddress}
        </strong>
        <span className="flow-node-subtitle">Building Cluster</span>
      </div>

      <Handle
        type="source"
        position={Position.Right}
        id="right"
        className="flow-handle"
      />
      <Handle
        type="source"
        position={Position.Bottom}
        className="flow-handle"
      />
    </div>
  );
});

AddressNode.displayName = "AddressNode";
