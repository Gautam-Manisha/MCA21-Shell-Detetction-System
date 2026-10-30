import React, { useState, useEffect, useCallback, useMemo } from "react";
import {
  ReactFlow,
  ReactFlowProvider,
  Background,
  MiniMap,
  useNodesState,
  useEdgesState,
  useReactFlow,
  Panel,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";

import {
  RotateCw,
  Maximize2,
  Minimize2,
  AlertTriangle,
  Info,
  Share2,
  LoaderCircle,
  ShieldAlert,
  ZoomIn,
  ZoomOut,
  Target,
  Filter,
} from "lucide-react";

import { getCompanyNetwork } from "../../services/api";
import { CompanyNode, DirectorNode, AddressNode } from "./CustomNodes";
import { NetworkDetailsPanel } from "./NetworkDetailsPanel";
import { NetworkLegend } from "./NetworkLegend";
import { calculateLayout, RELATIONSHIP_FILTERS } from "./layout";

// Custom node registration
const nodeTypes = {
  company: CompanyNode,
  director: DirectorNode,
  address: AddressNode,
};

/**
 * Inner canvas component with access to ReactFlow instance hooks
 */
function GraphCanvasInner({
  cin,
  networkData,
  activeFilter,
  selectedItem,
  setSelectedItem,
  onAnalyzeCin,
}) {
  const { fitView, zoomIn, zoomOut } = useReactFlow();

  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);

  const rawNodes = useMemo(() => networkData?.nodes || [], [networkData]);
  const rawEdges = useMemo(() => networkData?.edges || [], [networkData]);

  // Compute base layout based on active filter
  const { nodes: layoutNodes, edges: layoutEdges } = useMemo(() => {
    if (rawNodes.length === 0) {
      return { nodes: [], edges: [], visibleCount: 0 };
    }
    return calculateLayout(rawNodes, rawEdges, cin, activeFilter);
  }, [rawNodes, rawEdges, cin, activeFilter]);

  // Apply focus highlighting and dimming based on selection
  useEffect(() => {
    if (!selectedItem) {
      // Normal state: no dimming
      setNodes(
        layoutNodes.map((n) => ({
          ...n,
          data: { ...n.data, isDimmed: false, isHighlighted: false },
        }))
      );
      setEdges(
        layoutEdges.map((e) => ({
          ...e,
          style: {
            ...e.style,
            opacity: 1,
          },
        }))
      );
      return;
    }

    if (selectedItem.type === "node") {
      const selectedId = selectedItem.id;
      const connectedNodeIds = new Set([selectedId]);
      const connectedEdgeIds = new Set();

      layoutEdges.forEach((e) => {
        if (e.source === selectedId || e.target === selectedId) {
          connectedEdgeIds.add(e.id);
          connectedNodeIds.add(e.source);
          connectedNodeIds.add(e.target);
        }
      });

      setNodes(
        layoutNodes.map((n) => {
          const isConnected = connectedNodeIds.has(n.id);
          return {
            ...n,
            data: {
              ...n.data,
              isHighlighted: isConnected,
              isDimmed: !isConnected,
            },
          };
        })
      );

      setEdges(
        layoutEdges.map((e) => {
          const isConnected = connectedEdgeIds.has(e.id);
          return {
            ...e,
            style: {
              ...e.style,
              strokeWidth: isConnected ? 2.8 : 1.2,
              opacity: isConnected ? 1 : 0.12,
            },
          };
        })
      );
    } else if (selectedItem.type === "edge") {
      const edgeSource = selectedItem.source;
      const edgeTarget = selectedItem.target;
      const selectedEdgeId = selectedItem.id;

      setNodes(
        layoutNodes.map((n) => {
          const isEndpoint = n.id === edgeSource || n.id === edgeTarget;
          return {
            ...n,
            data: {
              ...n.data,
              isHighlighted: isEndpoint,
              isDimmed: !isEndpoint,
            },
          };
        })
      );

      setEdges(
        layoutEdges.map((e) => {
          const isSelected = e.id === selectedEdgeId;
          return {
            ...e,
            style: {
              ...e.style,
              strokeWidth: isSelected ? 3.2 : 1.2,
              opacity: isSelected ? 1 : 0.12,
            },
          };
        })
      );
    }
  }, [layoutNodes, layoutEdges, selectedItem, setNodes, setEdges]);

  // Fit view automatically on initial render or when relationship filter changes
  useEffect(() => {
    if (layoutNodes.length > 0) {
      const timer = setTimeout(() => {
        fitView({ padding: 0.22, duration: 400 });
      }, 50);
      return () => clearTimeout(timer);
    }
  }, [activeFilter, layoutNodes.length, fitView]);

  const onNodeClick = useCallback((event, node) => {
    setSelectedItem({
      type: "node",
      id: node.id,
      data: node.data,
      nodeType: node.type,
    });
  }, [setSelectedItem]);

  const onEdgeClick = useCallback((event, edge) => {
    setSelectedItem({
      type: "edge",
      id: edge.id,
      source: edge.source,
      target: edge.target,
      data: edge.data,
      relationship_type: edge.data?.relationship_type,
    });
  }, [setSelectedItem]);

  const onPaneClick = useCallback(() => {
    setSelectedItem(null);
  }, [setSelectedItem]);

  const handleResetView = useCallback(() => {
    setSelectedItem(null);
    fitView({ padding: 0.22, duration: 400 });
  }, [fitView, setSelectedItem]);

  return (
    <div className="flow-container">
      <ReactFlow
        nodes={nodes}
        edges={edges}
        nodeTypes={nodeTypes}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onNodeClick={onNodeClick}
        onEdgeClick={onEdgeClick}
        onPaneClick={onPaneClick}
        minZoom={0.15}
        maxZoom={2.0}
        defaultEdgeOptions={{ type: "smoothstep" }}
      >
        <Background color="#cbd5e1" gap={20} size={1} />

        {/* Custom Canvas Toolbar */}
        <Panel position="top-left" className="canvas-toolbar-panel">
          <div className="canvas-toolbar">
            <button
              className="toolbar-btn"
              onClick={() => zoomIn({ duration: 250 })}
              title="Zoom In"
              aria-label="Zoom In"
            >
              <ZoomIn size={15} />
            </button>
            <button
              className="toolbar-btn"
              onClick={() => zoomOut({ duration: 250 })}
              title="Zoom Out"
              aria-label="Zoom Out"
            >
              <ZoomOut size={15} />
            </button>
            <div className="toolbar-divider" />
            <button
              className="toolbar-btn"
              onClick={handleResetView}
              title="Fit Graph to Screen"
              aria-label="Fit Graph to Screen"
            >
              <Target size={15} />
              <span>Fit View</span>
            </button>
          </div>
        </Panel>

        {/* Legend Overlay (Top Right) */}
        <Panel position="top-right">
          <NetworkLegend />
        </Panel>

        {/* Minimap positioned at bottom-left */}
        <MiniMap
          nodeColor={(n) => {
            if (n.data?.isTarget) return "#183b56";
            if (n.type === "company") return "#3b82f6";
            if (n.type === "director") return "#f59e0b";
            if (n.type === "address") return "#8b5cf6";
            return "#94a3b8";
          }}
          className="flow-minimap-custom"
          position="bottom-left"
          zoomable
          pannable
        />
      </ReactFlow>

      {/* Selected Node / Edge Details Panel */}
      <NetworkDetailsPanel
        selectedItem={selectedItem}
        onClose={() => setSelectedItem(null)}
        allNodes={nodes}
        allEdges={edges}
        onAnalyzeCin={onAnalyzeCin}
      />
    </div>
  );
}

/**
 * Main NetworkGraph Component
 */
export function NetworkGraph({ cin, onAnalyzeCin }) {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [networkData, setNetworkData] = useState(null);
  const [isExpanded, setIsExpanded] = useState(false);
  const [activeFilter, setActiveFilter] = useState(RELATIONSHIP_FILTERS.ALL);
  const [selectedItem, setSelectedItem] = useState(null);

  // Fetch corporate network from backend API
  const fetchNetwork = useCallback(async () => {
    if (!cin) return;

    setLoading(true);
    setError(null);
    setSelectedItem(null);

    try {
      const data = await getCompanyNetwork(cin);
      setNetworkData(data);
    } catch (err) {
      setError(err.message || "Failed to load corporate network.");
      setNetworkData(null);
    } finally {
      setLoading(false);
    }
  }, [cin]);

  useEffect(() => {
    let ignore = false;

    async function loadData() {
      if (!cin) return;
      setLoading(true);
      setError(null);
      setSelectedItem(null);

      try {
        const data = await getCompanyNetwork(cin);
        if (!ignore) {
          setNetworkData(data);
        }
      } catch (err) {
        if (!ignore) {
          setError(err.message || "Failed to load corporate network.");
          setNetworkData(null);
        }
      } finally {
        if (!ignore) {
          setLoading(false);
        }
      }
    }

    loadData();

    return () => {
      ignore = true;
    };
  }, [cin]);

  const summary = networkData?.summary || {};
  const isSyntheticDemo =
    networkData?.data_mode === "synthetic_demo" ||
    networkData?.nodes?.some((n) => n.is_synthetic);

  const rawEdges = networkData?.edges || [];
  const ownershipCount = rawEdges.filter((e) => e.relationship_type === "OWNS").length;
  const directorCount = rawEdges.filter((e) => e.relationship_type === "HAS_DIRECTOR").length;
  const addressCount = rawEdges.filter((e) => e.relationship_type === "REGISTERED_AT").length;

  return (
    <div className={`corporate-network-card ${isExpanded ? "network-expanded-view" : ""}`}>
      {/* Header Bar */}
      <div className="network-card-header">
        <div className="network-header-title">
          <div className="network-icon-badge">
            <Share2 size={16} />
          </div>
          <div>
            <h4>Corporate Network Intelligence</h4>
            <span className="network-subtitle">
              Visualizing corporate ownership, director exposure & registered clusters
            </span>
          </div>
        </div>

        <div className="network-header-actions">
          <button
            className="network-action-btn"
            onClick={fetchNetwork}
            disabled={loading}
            title="Reload network data"
            aria-label="Refresh network graph"
          >
            <RotateCw size={13} className={loading ? "spin" : ""} />
            <span>Reload</span>
          </button>

          <button
            className="network-action-btn"
            onClick={() => setIsExpanded(!isExpanded)}
            title={isExpanded ? "Collapse graph view" : "Expand to Fullscreen"}
            aria-label={isExpanded ? "Collapse graph view" : "Expand to Fullscreen"}
          >
            {isExpanded ? <Minimize2 size={13} /> : <Maximize2 size={13} />}
            <span>{isExpanded ? "Collapse" : "Expand"}</span>
          </button>
        </div>
      </div>

      {/* Synthetic Data Provenance Banner (Required) */}
      {isSyntheticDemo && (
        <div className="synthetic-provenance-banner">
          <ShieldAlert size={15} />
          <div>
            <strong>SYNTHETIC DEMO DATA</strong>
            <p>
              Relationships shown here are generated for demonstration and are not verified
              real-world company relationships.
            </p>
          </div>
        </div>
      )}

      {/* Relationship Filters Ribbon */}
      {!loading && !error && networkData?.nodes?.length > 0 && (
        <div className="network-filter-ribbon">
          <div className="filter-group-label">
            <Filter size={13} />
            <span>View Filter:</span>
          </div>

          <div className="filter-buttons">
            <button
              className={`filter-btn ${activeFilter === RELATIONSHIP_FILTERS.ALL ? "filter-active" : ""}`}
              onClick={() => {
                setActiveFilter(RELATIONSHIP_FILTERS.ALL);
                setSelectedItem(null);
              }}
            >
              All Ties ({rawEdges.length})
            </button>

            <button
              className={`filter-btn ${activeFilter === RELATIONSHIP_FILTERS.OWNERSHIP ? "filter-active" : ""}`}
              onClick={() => {
                setActiveFilter(RELATIONSHIP_FILTERS.OWNERSHIP);
                setSelectedItem(null);
              }}
            >
              Corporate Ownership ({ownershipCount})
            </button>

            <button
              className={`filter-btn ${activeFilter === RELATIONSHIP_FILTERS.DIRECTORS ? "filter-active" : ""}`}
              onClick={() => {
                setActiveFilter(RELATIONSHIP_FILTERS.DIRECTORS);
                setSelectedItem(null);
              }}
            >
              Director Network ({directorCount})
            </button>

            <button
              className={`filter-btn ${activeFilter === RELATIONSHIP_FILTERS.ADDRESS ? "filter-active" : ""}`}
              onClick={() => {
                setActiveFilter(RELATIONSHIP_FILTERS.ADDRESS);
                setSelectedItem(null);
              }}
            >
              Shared Office Cluster ({addressCount})
            </button>
          </div>

          <div className="filter-count-badge">
            <span>
              {summary.companies || 0} Companies • {summary.directors || 0} Directors • {summary.addresses || 0} Office
            </span>
          </div>
        </div>
      )}

      {/* Main Canvas Area */}
      <div className="network-canvas-wrapper">
        {loading && (
          <div className="network-state-overlay">
            <LoaderCircle size={28} className="spin text-primary" />
            <strong>Analyzing company and constructing relationship graph...</strong>
            <span>Mapping corporate ownership, common directorships and office clusters</span>
          </div>
        )}

        {!loading && error && (
          <div className="network-state-overlay error-state">
            <AlertTriangle size={28} className="text-danger" />
            <strong>Unable to Load Corporate Network</strong>
            <p>{error}</p>
            <button className="network-retry-btn" onClick={fetchNetwork}>
              <RotateCw size={14} />
              <span>Retry Request</span>
            </button>
          </div>
        )}

        {!loading && !error && networkData?.nodes?.length === 0 && (
          <div className="network-state-overlay empty-state">
            <Info size={28} className="text-muted" />
            <strong>No Network Connections Found</strong>
            <span>
              This entity has no recorded directorships, registered clusters, or ownership ties.
            </span>
          </div>
        )}

        {!loading && !error && networkData?.nodes?.length > 0 && (
          <ReactFlowProvider>
            <GraphCanvasInner
              cin={cin}
              networkData={networkData}
              activeFilter={activeFilter}
              selectedItem={selectedItem}
              setSelectedItem={setSelectedItem}
              onAnalyzeCin={onAnalyzeCin}
            />
          </ReactFlowProvider>
        )}
      </div>

      {/* Footer Disclaimer */}
      <div className="network-card-footer">
        <Info size={13} />
        <span>
          Click any entity or relationship line to isolate its network and inspect regulatory evidence.
          Screening flags indicate structural anomalies requiring investigation, not proof of fraud.
        </span>
      </div>
    </div>
  );
}
