import React, { useState } from "react";
import { ReactFlow, Background, Controls, MiniMap } from "@xyflow/react";
import "@xyflow/react/dist/style.css";

function getNodeStyle(node, isSelected) {
  const shadow = isSelected ? "0 0 0 3px rgba(37, 99, 235, 0.35)" : "0 1px 3px rgba(0,0,0,0.08)";
  if (node.is_target) {
    return {
      background: "#1d4ed8",
      color: "#ffffff",
      border: "2px solid #1e3a8a",
      borderRadius: 10,
      padding: "9px 13px",
      fontSize: 12,
      fontWeight: 600,
      boxShadow: shadow,
      width: 170,
    };
  }
  if (node.type === "director") {
    return {
      background: "#fef3c7",
      color: "#92400e",
      border: "1.5px solid #f59e0b",
      borderRadius: 10,
      padding: "8px 12px",
      fontSize: 12,
      fontWeight: 500,
      boxShadow: shadow,
      width: 165,
    };
  }
  if (node.type === "address") {
    return {
      background: "#ede9fe",
      color: "#5b21b6",
      border: "1.5px solid #8b5cf6",
      borderRadius: 10,
      padding: "8px 12px",
      fontSize: 12,
      fontWeight: 500,
      boxShadow: shadow,
      width: 175,
    };
  }
  return {
    background: "#ffffff",
    color: "#1e293b",
    border: "1.5px solid #cbd5e1",
    borderRadius: 10,
    padding: "8px 12px",
    fontSize: 12,
    boxShadow: shadow,
    width: 165,
  };
}

export function NetworkGraph({ network, onSelectCin }) {
  const [selectedNode, setSelectedNode] = useState(null);

  if (!network || !network.nodes || network.nodes.length === 0) {
    return <p className="muted">No network relationships found for this company.</p>;
  }

  const centerX = 340;
  const centerY = 220;
  const radius = 210;

  const targetNode = network.nodes.find((n) => n.is_target);
  const otherNodes = network.nodes.filter((n) => !n.is_target);

  const flowNodes = [];
  if (targetNode) {
    flowNodes.push({
      id: targetNode.id,
      position: { x: centerX, y: centerY },
      data: { label: `${targetNode.label} (Target)`, raw: targetNode },
      style: getNodeStyle(targetNode, selectedNode?.id === targetNode.id),
    });
  }

  otherNodes.forEach((node, index) => {
    const angle = (2 * Math.PI * index) / Math.max(otherNodes.length, 1);
    const x = centerX + radius * Math.cos(angle);
    const y = centerY + radius * Math.sin(angle);
    const prefix =
      node.type === "director" ? "Director: " : node.type === "address" ? "Address: " : "";
    flowNodes.push({
      id: node.id,
      position: { x, y },
      data: { label: `${prefix}${node.label}`, raw: node },
      style: getNodeStyle(node, selectedNode?.id === node.id),
    });
  });

  const flowEdges = (network.edges || []).map((edge) => ({
    id: edge.id,
    source: edge.source,
    target: edge.target,
    label: edge.label,
    animated: edge.relationship === "OWNS",
    style: {
      stroke: edge.relationship === "OWNS" ? "#2563eb" : "#64748b",
      strokeWidth: edge.relationship === "OWNS" ? 2 : 1.3,
    },
    labelStyle: { fontSize: 10, fill: "#475569", fontWeight: 500 },
  }));

  return (
    <div>
      <div className="legend-row">
        <span className="legend-item target">Target Company</span>
        <span className="legend-item director">Director</span>
        <span className="legend-item address">Shared Address / Building</span>
        <span className="legend-item company">Connected Company</span>
      </div>

      <div className="graph-layout">
        <div className="graph-box">
          <ReactFlow
            nodes={flowNodes}
            edges={flowEdges}
            fitView
            onNodeClick={(_, node) => setSelectedNode(node.data?.raw || null)}
          >
            <Background gap={16} color="#e2e8f0" />
            <Controls />
            <MiniMap />
          </ReactFlow>
        </div>

        <div className="node-inspector">
          <h3 style={{ margin: "0 0 10px", fontSize: 14 }}>Node Inspector</h3>
          {!selectedNode ? (
            <p className="muted">Click any node in the graph to inspect its details.</p>
          ) : (
            <div>
              <p style={{ margin: "6px 0" }}>
                <strong>Type:</strong> {selectedNode.type.toUpperCase()}
              </p>
              <p style={{ margin: "6px 0" }}>
                <strong>Name:</strong> {selectedNode.label}
              </p>
              {selectedNode.cin && (
                <p style={{ margin: "6px 0" }}>
                  <strong>CIN:</strong> <code>{selectedNode.cin}</code>
                </p>
              )}
              {selectedNode.din && (
                <p style={{ margin: "6px 0" }}>
                  <strong>DIN:</strong> <code>{selectedNode.din}</code>
                </p>
              )}
              {selectedNode.status && (
                <p style={{ margin: "6px 0" }}>
                  <strong>Status:</strong> {selectedNode.status}
                </p>
              )}
              {selectedNode.type === "company" &&
                !selectedNode.is_target &&
                selectedNode.cin &&
                onSelectCin && (
                  <button
                    className="btn-primary"
                    style={{ marginTop: 10, width: "100%", justifyContent: "center" }}
                    onClick={() => onSelectCin(selectedNode.cin)}
                  >
                    Analyze This Company
                  </button>
                )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
