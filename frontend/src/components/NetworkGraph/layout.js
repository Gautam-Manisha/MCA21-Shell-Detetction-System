import { MarkerType } from "@xyflow/react";

/**
 * Investigation-grade deterministic layout algorithm.
 * Groups entities into logical visual zones around the central analyzed company:
 * - Center: Target Company (prominently featured)
 * - North (Top): Directors
 * - West (Left): Shared Registered Office Cluster
 * - South (Bottom): Direct Subsidiaries (hierarchical ownership)
 * - North-North: Holding Parent Companies
 * - East (Right): Other Connected Entities (shared director/office)
 *
 * Prevents node collisions and minimizes line intersections.
 */

export const RELATIONSHIP_FILTERS = {
  ALL: "ALL",
  OWNERSHIP: "OWNERSHIP",
  DIRECTORS: "DIRECTORS",
  ADDRESS: "ADDRESS",
};

export function calculateLayout(rawNodes = [], rawEdges = [], targetCin = "", activeFilter = RELATIONSHIP_FILTERS.ALL) {
  const normalizedTargetCin = String(targetCin || "").trim().toUpperCase();
  const targetId = `company:${normalizedTargetCin}`;

  // 1. Filter edges according to active filter
  const filteredEdges = rawEdges.filter((edge) => {
    if (activeFilter === RELATIONSHIP_FILTERS.OWNERSHIP) {
      return edge.relationship_type === "OWNS";
    }
    if (activeFilter === RELATIONSHIP_FILTERS.DIRECTORS) {
      return edge.relationship_type === "HAS_DIRECTOR";
    }
    if (activeFilter === RELATIONSHIP_FILTERS.ADDRESS) {
      return edge.relationship_type === "REGISTERED_AT";
    }
    return true; // ALL
  });

  // 2. Identify visible nodes (target company is always visible, plus nodes connected by active edges)
  const connectedNodeIds = new Set([targetId]);
  filteredEdges.forEach((edge) => {
    connectedNodeIds.add(edge.source);
    connectedNodeIds.add(edge.target);
  });

  // If filter is ALL, include all raw nodes; otherwise keep only nodes with active relationships or target
  const visibleRawNodes = rawNodes.filter((node) => {
    if (activeFilter === RELATIONSHIP_FILTERS.ALL) return true;
    return connectedNodeIds.has(node.id);
  });

  // 3. Categorize visible nodes relative to Target Company
  const targetNode = visibleRawNodes.find((n) => n.id === targetId);
  const directorNodes = [];
  const addressNodes = [];
  const parentNodes = [];
  const subsidiaryNodes = [];
  const otherCompanyNodes = [];

  // Check direct ownership edges
  const ownershipMap = new Map(); // childId -> { parentId, pct }
  rawEdges.forEach((e) => {
    if (e.relationship_type === "OWNS") {
      ownershipMap.set(e.target, { parent: e.source, pct: e.ownership_pct });
    }
  });

  visibleRawNodes.forEach((node) => {
    if (node.id === targetId) return;

    if (node.type === "director") {
      directorNodes.push(node);
    } else if (node.type === "address") {
      addressNodes.push(node);
    } else if (node.type === "company") {
      // Check if target owns this company
      const isSub = rawEdges.some(
        (e) => e.relationship_type === "OWNS" && e.source === targetId && e.target === node.id
      );
      // Check if this company owns target
      const isParent = rawEdges.some(
        (e) => e.relationship_type === "OWNS" && e.source === node.id && e.target === targetId
      );

      if (isSub) {
        subsidiaryNodes.push(node);
      } else if (isParent) {
        parentNodes.push(node);
      } else {
        otherCompanyNodes.push(node);
      }
    }
  });

  // Sort nodes for deterministic layout order
  directorNodes.sort((a, b) => (a.name || a.id).localeCompare(b.name || b.id));
  subsidiaryNodes.sort((a, b) => (a.name || a.id).localeCompare(b.name || b.id));
  otherCompanyNodes.sort((a, b) => (a.name || a.id).localeCompare(b.name || b.id));

  // 4. Assign Grid Coordinates by Zone
  const positions = {};

  // Anchor Coordinates
  const TARGET_X = 640;
  const TARGET_Y = 380;
  const NODE_W = 220;
  const NODE_H = 80;
  const GAP_X = 50;
  const GAP_Y = 90;

  // Zone 1: Center Target Entity
  if (targetNode) {
    positions[targetNode.id] = { x: TARGET_X, y: TARGET_Y };
  }

  // Zone 2: Directors (North Zone: y = 140)
  if (directorNodes.length > 0) {
    const totalDirWidth = directorNodes.length * NODE_W + (directorNodes.length - 1) * GAP_X;
    const dirStartX = TARGET_X + NODE_W / 2 - totalDirWidth / 2;
    directorNodes.forEach((node, index) => {
      positions[node.id] = {
        x: Math.round(dirStartX + index * (NODE_W + GAP_X)),
        y: 130,
      };
    });
  }

  // Zone 3: Shared Registered Address (West Zone: x = 180, centered vertically)
  if (addressNodes.length > 0) {
    addressNodes.forEach((node, index) => {
      positions[node.id] = {
        x: 170,
        y: TARGET_Y + (index - (addressNodes.length - 1) / 2) * (NODE_H + GAP_Y),
      };
    });
  }

  // Zone 4: Parent Holding Entities (North-North Zone: y = 20)
  if (parentNodes.length > 0) {
    const parentStartX = TARGET_X - ((parentNodes.length - 1) * (NODE_W + GAP_X)) / 2;
    parentNodes.forEach((node, index) => {
      positions[node.id] = {
        x: Math.round(parentStartX + index * (NODE_W + GAP_X)),
        y: 10,
      };
    });
  }

  // Zone 5: Subsidiaries (South Zone: y = 620+)
  // Arrange in structured rows of up to 4 columns
  if (subsidiaryNodes.length > 0) {
    const cols = Math.min(subsidiaryNodes.length, 3);
    const subTotalWidth = cols * NODE_W + (cols - 1) * GAP_X;
    const subStartX = TARGET_X + NODE_W / 2 - subTotalWidth / 2;

    subsidiaryNodes.forEach((node, index) => {
      const row = Math.floor(index / cols);
      const col = index % cols;
      positions[node.id] = {
        x: Math.round(subStartX + col * (NODE_W + GAP_X)),
        y: 610 + row * (NODE_H + 45),
      };
    });
  }

  // Zone 6: Other Connected Companies (East Zone: x = 1060+)
  // Companies sharing directors or registered offices
  if (otherCompanyNodes.length > 0) {
    const cols = otherCompanyNodes.length > 6 ? 2 : 1;
    otherCompanyNodes.forEach((node, index) => {
      const col = index % cols;
      const row = Math.floor(index / cols);
      positions[node.id] = {
        x: 1080 + col * (NODE_W + 35),
        y: 130 + row * (NODE_H + 35),
      };
    });
  }

  // Fallback for any unpositioned nodes
  visibleRawNodes.forEach((node, index) => {
    if (!positions[node.id]) {
      positions[node.id] = {
        x: TARGET_X + (index % 4) * (NODE_W + GAP_X),
        y: TARGET_Y + Math.floor(index / 4) * (NODE_H + GAP_Y),
      };
    }
  });

  // 5. Build React Flow Nodes
  const formattedNodes = visibleRawNodes.map((node) => {
    const isTarget = node.id === targetId;
    return {
      id: node.id,
      type: node.type || "company",
      position: positions[node.id] || { x: TARGET_X, y: TARGET_Y },
      data: {
        ...node,
        isTarget,
      },
    };
  });

  // 6. Build React Flow Edges with Clear Visual Hierarchy
  const formattedEdges = filteredEdges.map((edge) => {
    const isOwnership = edge.relationship_type === "OWNS";
    const isDirector = edge.relationship_type === "HAS_DIRECTOR";
    const isAddress = edge.relationship_type === "REGISTERED_AT";

    let label = "";
    let strokeColor = "#94a3b8";
    let strokeWidth = 1.6;
    let strokeDasharray = undefined;
    let markerEnd = undefined;

    if (isOwnership) {
      label = edge.ownership_pct ? `${edge.ownership_pct}%` : "OWNS";
      strokeColor = "#2563eb"; // Corporate Royal Blue
      strokeWidth = 2.4;
      markerEnd = {
        type: MarkerType.ArrowClosed,
        width: 16,
        height: 16,
        color: "#2563eb",
      };
    } else if (isDirector) {
      strokeColor = "#d97706"; // Amber
      strokeWidth = 1.8;
      strokeDasharray = "6,4";
      // Label only if designation is distinct from generic 'Director'
      if (edge.designation && edge.designation.toLowerCase() !== "director") {
        label = edge.designation;
      }
    } else if (isAddress) {
      strokeColor = "#7c3aed"; // Violet / Purple
      strokeWidth = 1.5;
      strokeDasharray = "3,3";
    }

    return {
      id: edge.id,
      source: edge.source,
      target: edge.target,
      label: label || undefined,
      type: "smoothstep",
      animated: isOwnership,
      data: edge,
      markerEnd,
      style: {
        stroke: strokeColor,
        strokeWidth,
        strokeDasharray,
      },
      labelStyle: {
        fontSize: 10,
        fontWeight: 700,
        fill: isOwnership ? "#1d4ed8" : "#475569",
      },
      labelBgStyle: {
        fill: "#ffffff",
        fillOpacity: 0.96,
        rx: 4,
        ry: 4,
      },
      labelBgPadding: [6, 3],
    };
  });

  return { nodes: formattedNodes, edges: formattedEdges, visibleCount: visibleRawNodes.length };
}
