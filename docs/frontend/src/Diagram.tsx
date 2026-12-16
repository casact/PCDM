import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  Background, BaseEdge, ControlButton, Controls, getBezierPath, Handle, MiniMap, Position, ReactFlow,
  useNodesInitialized, useNodesState, useReactFlow, useStore, type Edge, type EdgeProps, type Node, type NodeProps,
} from "@xyflow/react";
import ELK from "elkjs/lib/elk-api";
import workerUrl from "elkjs/lib/elk-worker.min.js?url";
import { Endpoint, endLabel } from "./Cardinality";
import { href, keyRole, neighbors, type subjectGraph, type Connection, type Pages, type Schema, type Field } from "./schema";

// Only table diagrams need the layout worker.
let elk: InstanceType<typeof ELK> | undefined;

function layoutEngine() {
  return elk ??= new ELK({ workerUrl });
}

type TableNode = Node<{
  domain: string;
  active: boolean;
  url?: string;
  fields: Field[];
  width: number;
}, "table">;

function TableCard({ id, data }: NodeProps<TableNode>) {
  return (
    <div className={data.active ? "pcdm-card active" : "pcdm-card"} style={{ width: data.width }}>
      <header>
        <small>{data.domain}</small>
        {data.url ? <a className="nodrag" aria-current={data.active || undefined} href={data.url}>{id}</a> : <strong>{id}</strong>}
      </header>
      {data.fields.map((field) => (
        <div className="pcdm-row" key={field.id}>
          <Handle id={field.id} type="target" position={Position.Left} />
          <b>{keyRole(field)}</b> {field.name}
          {field.references.length > 0 &&
            <Handle id={field.id} type="source" position={Position.Right} />}
        </div>
      ))}
    </div>
  );
}

const nodeTypes = { table: TableCard };

type RelationshipEdge = Edge<Connection["data"] & { split: boolean }, "relationship">;

function Relationship({ source, target, sourceX, sourceY, targetX, targetY, data }:
  EdgeProps<RelationshipEdge>) {
  // Leave a straight segment against each field so bends never cross the symbols.
  // A reverse or self-reference runs above the cards, including during a drag.
  const reverse = targetX < sourceX;
  const top = useStore(state => reverse ? Math.min(
    state.nodeLookup.get(source)!.internals.positionAbsolute.y,
    state.nodeLookup.get(target)!.internals.positionAbsolute.y,
  ) - 20 : 0);
  if (!data) return null;
  const { sourceEnd, targetEnd, split } = data;
  const gap = reverse ? 100 : targetX - sourceX;
  const stem = Math.max(14, Math.min(30, gap / 2));
  const x1 = sourceX + stem;
  const x2 = targetX - (split ? 19 : stem);
  const y2 = targetY + (split ? (targetEnd === "one" ? -7 : 7) : 0);
  const path = reverse
    ? `M ${x1} ${sourceY} h 8 V ${top} H ${x2 - 8} V ${y2} H ${x2}`
    : getBezierPath({
        sourceX: x1, sourceY, sourcePosition: Position.Right,
        targetX: x2, targetY: y2, targetPosition: Position.Left,
      })[0];
  return (
    <>
      <BaseEdge path={path} />
      <g className="pcdm-mark pcdm-endpoints">
        <Endpoint kind={sourceEnd} at={[sourceX, sourceY]} toward={[x1 + 6, sourceY]} />
        <Endpoint kind={targetEnd} at={[targetX, y2]} toward={[x2 - 6, y2]} />
      </g>
    </>
  );
}

const edgeTypes = { relationship: Relationship };

function relationshipEdges(links: Connection[]): RelationshipEdge[] {
  return links.map(link => {
    const { sourceEnd, targetEnd } = link.data;
    // Shared keys can be referenced by both required and nullable fields.
    // Separate their bars and circles on the same row (e.g. party.party_id).
    const split = links.some(other => other.targetHandle === link.targetHandle
      && other.data.targetEnd !== targetEnd);
    return {
      ...link, type: "relationship", selectable: true, ariaRole: "button", data: { ...link.data, split },
      ariaLabel: `${link.sourceHandle} (${endLabel(sourceEnd)}) — ${link.targetHandle} (${endLabel(targetEnd)})`,
    };
  });
}

// Frame the immediate connections, keeping a readable scale for large hubs.
function InitialView({ selected, focus, onReady }: { selected: string; focus: Set<string>; onReady: () => void }) {
  const initialized = useNodesInitialized();
  const width = useStore(s => s.width);
  const height = useStore(s => s.height);
  const { getNodes, getEdges, getNodesBounds, setCenter } = useReactFlow();
  const last = useRef(selected);
  useEffect(() => {
    if (!initialized || !width || !height) return;
    const group = getNodesBounds([...focus]);
    const current = getNodesBounds([selected]);
    const all = getNodesBounds(getNodes());
    const available = width - 64;
    const fit = (box: typeof group) => Math.min(available / box.width, (height - 64) / box.height);
    const zoom = Math.min(1, fit(current), Math.max(0.81, fit(all)));
    // Include another column of connected tables if it will fit at this scale.
    const columns = new Set(focus);
    for (const { source, target } of getEdges()) {
      if (!focus.has(source) && !focus.has(target)) continue;
      const id = focus.has(source) ? target : source;
      if (columns.has(id)) continue;
      const bounds = getNodesBounds([...columns, id]);
      if (bounds.width * zoom <= available) columns.add(id);
    }
    const horizontal = getNodesBounds([...columns]);
    // For each axis, show the direct neighbors if they fit. Use any spare
    // space for more of the diagram when the focus is near an outer edge.
    function center(axis: "x" | "y", size: "width" | "height", available: number) {
      const radius = available / (2 * zoom);
      if (all[size] <= radius * 2) return all[axis] + all[size] / 2;
      const bounds = axis === "x" ? horizontal : group;
      const box = bounds[size] <= radius * 2 ? bounds : current;
      const middle = box[axis] + box[size] / 2;
      const inset = Math.min(radius, box[size] / 2 + radius / 3);
      return Math.max(all[axis] + inset, Math.min(middle, all[axis] + all[size] - inset));
    }
    // Reserve space on the left for the zoom controls.
    let canceled = false;
    setCenter(center("x", "width", available) - 18 / zoom, center("y", "height", height - 64), {
      zoom,
      duration: last.current === selected || matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : 260,
    }).then(() => { if (!canceled) onReady(); });
    last.current = selected;
    return () => { canceled = true; };
  }, [initialized, width, height, selected, focus, getNodes, getEdges, getNodesBounds, setCenter, onReady]);
  return <Controls showInteractive={false}>
    <CenterTable bounds={() => getNodesBounds([selected])} />
  </Controls>;
}

function CenterTable({ bounds }: { bounds: () => { x: number; y: number; width: number; height: number } }) {
  const { setCenter } = useReactFlow();
  const width = useStore(s => s.width);
  const height = useStore(s => s.height);
  return <ControlButton title="Center selected table" aria-label="Center selected table" onClick={() => {
    const box = bounds();
    setCenter(box.x + box.width / 2, box.y + box.height / 2, {
      zoom: Math.min(1.1, (width - 24) / box.width, (height - 24) / box.height),
      duration: matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : 250,
    });
  }}>
    <i className="fa-solid fa-crosshairs" aria-hidden="true" />
  </ControlButton>;
}

interface Props {
  schema: Schema;
  pages: Pages;
  selected: string;
  showAll: boolean;
  graph: ReturnType<typeof subjectGraph>;
  navigate: (path: string) => void;
  selectedEdge?: string;
  onSelectEdge: (id: string | undefined) => void;
}

// Keep the outgoing diagram visible until the new layout is framed.
export function Diagram(props: Props) {
  const [visible, setVisible] = useState(props);
  const domain = (layer: Props) => layer.schema.tables[layer.selected].domain;
  const switching = domain(visible) !== domain(props);
  const [readyGraph, setReadyGraph] = useState(props.graph);
  const incoming = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (switching && readyGraph !== props.graph) return;
    if (!incoming.current || matchMedia("(prefers-reduced-motion: reduce)").matches) {
      setVisible(props);
      return;
    }
    const fade = incoming.current.animate({ opacity: [0, 1] }, { duration: 220, fill: "forwards" });
    fade.onfinish = () => setVisible(props);
    return () => fade.cancel();
  }, [readyGraph, props.graph, props.selected, switching]);
  return (switching ? [visible, props] : [props]).map(layer => {
    const pending = layer === props && switching;
    return <div className="pcdm-layer" key={domain(layer)} inert={layer !== props}
      ref={pending ? incoming : undefined} style={{ opacity: pending ? 0 : 1 }}>
      <DiagramLayer {...layer} setReadyGraph={setReadyGraph} />
    </div>;
  });
}

function DiagramLayer({ schema, pages, selected, showAll, graph, selectedEdge, onSelectEdge, navigate, setReadyGraph }:
  Props & { setReadyGraph: (graph: Props["graph"]) => void }) {
  // Resizing an outgoing layer must not restart an in-progress fade.
  const framed = useRef(false);
  const onReady = useCallback(() => {
    if (!framed.current) setReadyGraph(graph);
    framed.current = true;
  }, [graph, setReadyGraph]);
  const [nodes, setNodes, onNodesChange] = useNodesState<TableNode>([]);
  const [failed, setFailed] = useState(false);
  const edges = useMemo(() => relationshipEdges(graph.links), [graph]);
  const focus = useMemo(() => new Set([selected, ...neighbors(graph.links, selected)]), [graph, selected]);
  const relationship = edges.find(e => e.id === selectedEdge);

  useEffect(() => {
    const linked = new Set(edges.flatMap((e) => [e.sourceHandle, e.targetHandle]));
    const children = Array.from(graph.ids, (id) => {
      const table = schema.tables[id];
      const fields = table.fields.filter((f) => showAll || f.primary_key || linked.has(f.id));
      const width = Math.max(272, 30 + id.length * 9, ...fields.map(f => 64 + f.name.length * 7.5));
      return {
        id, width, height: 64 + fields.length * 28,
        data: {
          width,
          fields,
          domain: schema.domains[table.domain].name,
          active: false,
          url: href(table, pages),
        },
      };
    });

    let canceled = false;
    layoutEngine().layout({
      id: "diagram",
      layoutOptions: {
        "elk.algorithm": "layered",
        "elk.layered.spacing.nodeNodeBetweenLayers": "124",
        "elk.spacing.nodeNode": "36",
      },
      children,
      edges: edges.map(e => ({ id: e.id, sources: [e.source], targets: [e.target] })),
    }).then((layout) => {
      if (!canceled) setNodes(layout.children!.map(({ id, data, x, y }) => ({
        id, data, type: "table", position: { x: x!, y: y! },
      })));
    }).catch(() => setFailed(true));
    return () => { canceled = true; };
  }, [schema, pages, graph, edges, showAll, setNodes]);

  useEffect(() => { if (failed) onReady(); }, [failed, onReady]);
  if (failed) return <p>Layout unavailable. Follow the field links to explore related tables.</p>;
  if (!nodes.length) return <p role="status">Loading diagram…</p>;
  return (
    <ReactFlow<TableNode, RelationshipEdge>
      nodes={nodes.map(node => ({
        ...node, data: { ...node.data, active: node.id === selected },
        className: focus.has(node.id) || node.id === relationship?.source || node.id === relationship?.target
          ? undefined : "pcdm-distant",
      }))}
      onNodesChange={onNodesChange}
      edges={edges.map(edge => ({
        ...edge, selected: edge.id === selectedEdge,
        className: edge.source === selected || edge.target === selected ? undefined : "pcdm-distant",
      }))}
      nodeTypes={nodeTypes} edgeTypes={edgeTypes}
      nodesConnectable={false} elementsSelectable={false} deleteKeyCode={null} multiSelectionKeyCode={null}
      onEdgesChange={changes => {
        const selection = changes.filter(change => change.type === "select");
        if (selection.length) onSelectEdge(selection.find(change => change.selected)?.id);
      }}
      nodeClickDistance={4} nodeDragThreshold={4}
      onNodeClick={(event, node) => {
        onSelectEdge(undefined);
        // Let the table name keep native link behavior, including opening a new tab.
        if (event.target instanceof Element && event.target.closest("a")) return;
        if (node.data.url && node.id !== selected) navigate(node.data.url);
      }}
      zoomOnScroll={false} preventScrolling={false} minZoom={0.1}
    >
      <InitialView selected={selected} focus={focus} onReady={onReady} />
      <Background />
      {nodes.length > 7 && <MiniMap pannable zoomable position="top-right"
        style={{ width: 120, height: 90 }}
        nodeColor={node => node.id === selected ? "var(--accent)" : focus.has(node.id) ? "var(--pst-color-text-muted)" : "var(--line)"} />}
    </ReactFlow>
  );
}
