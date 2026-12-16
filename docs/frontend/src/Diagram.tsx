import { useEffect, useState } from "react";
import {
  Background, BaseEdge, Controls, getBezierPath, Handle, MiniMap, Position, ReactFlow,
  useNodesInitialized, useReactFlow, useStore, type Edge, type EdgeProps, type Node, type NodeProps,
} from "@xyflow/react";
import ELK from "elkjs/lib/elk-api";
import workerUrl from "elkjs/lib/elk-worker.min.js?url";
import { Endpoint, endLabel } from "./Cardinality";
import { href, keyRole, type Connection, type Pages, type Schema, type Field } from "./schema";

// Only table diagrams need the layout worker.
let elk: InstanceType<typeof ELK> | undefined;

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
        {data.url ? <a className="nodrag" href={data.url}>{id}</a> : <strong>{id}</strong>}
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
      ...link, type: "relationship", data: { ...link.data, split },
      ariaLabel: `${link.sourceHandle} (${endLabel(sourceEnd)}) — ${link.targetHandle} (${endLabel(targetEnd)})`,
    };
  });
}

// Large hubs such as party have too many neighbors to fit legibly at once.
// Keep the selected table in view and leave the full overview to Fit view.
function InitialView({ selected }: { selected: string }) {
  const initialized = useNodesInitialized();
  const width = useStore(s => s.width);
  const height = useStore(s => s.height);
  const { getNodes, getNodesBounds, setCenter } = useReactFlow();
  useEffect(() => {
    if (!initialized || !width || !height) return;
    const all = getNodesBounds(getNodes());
    const current = getNodesBounds([selected]);
    const fit = Math.min((width - 48) / all.width, (height - 48) / all.height, 1.1);
    const box = fit < 0.8 ? current : all;
    const zoom = Math.min(Math.max(0.8, fit), (width - 24) / current.width, (height - 24) / current.height);
    setCenter(box.x + box.width / 2, box.y + box.height / 2, { zoom });
  }, [initialized, width, height, selected, getNodes, getNodesBounds, setCenter]);
  return null;
}

interface Props {
  schema: Schema;
  pages: Pages;
  selected: string;
  showAll: boolean;
  connections: Connection[];
}

export function Diagram({ schema, pages, selected, showAll, connections }: Props) {
  const [nodes, setNodes] = useState<TableNode[]>([]);
  const [failed, setFailed] = useState(false);
  const [edges] = useState(() => relationshipEdges(connections));

  useEffect(() => {
    const ids = new Set([selected, ...edges.flatMap((e) => [e.source, e.target])]);
    const linked = new Set(edges.flatMap((e) => [e.sourceHandle, e.targetHandle]));
    const children = Array.from(ids, (id) => {
      const table = schema.tables[id];
      const fields = table.fields.filter((f) => showAll || f.primary_key || linked.has(f.id));
      const width = Math.max(272, 30 + id.length * 9, ...fields.map(f => 64 + f.name.length * 7.5));
      return {
        id, width, height: 64 + fields.length * 28,
        data: {
          width,
          fields,
          domain: schema.domains[table.domain].name,
          active: id === selected,
          url: href(table, pages),
        },
      };
    });

    let canceled = false;
    elk ??= new ELK({ workerUrl });
    elk.layout({
      id: "diagram",
      layoutOptions: {
        "elk.algorithm": "layered",
        "elk.layered.spacing.nodeNodeBetweenLayers": "124",
        "elk.spacing.nodeNode": "36",
      },
      children,
      edges: edges.map((e) => ({ id: e.id, sources: [e.source], targets: [e.target] })),
    }).then((layout) => {
      if (!canceled) setNodes(layout.children!.map(({ id, data, x, y }) => ({
        id, data, type: "table", position: { x: x!, y: y! },
      })));
    }).catch(() => setFailed(true));
    return () => { canceled = true; };
  }, [schema, selected, pages, edges, showAll]);

  if (failed) return <p>Layout unavailable. Follow the field links to explore related tables.</p>;
  if (!nodes.length) return <p role="status">Loading diagram…</p>;
  return (
    <ReactFlow
      defaultNodes={nodes} defaultEdges={edges} nodeTypes={nodeTypes} edgeTypes={edgeTypes}
      nodesConnectable={false} edgesFocusable={false} elementsSelectable={false}
      zoomOnScroll={false} preventScrolling={false} minZoom={0.1}
    >
      <InitialView selected={selected} />
      <Background />
      <Controls showInteractive={false} />
      {nodes.length > 7 && <MiniMap pannable zoomable style={{ width: 120, height: 90 }}
        nodeColor={node => node.id === selected ? "var(--accent)" : "var(--pst-color-text-muted)"} />}
    </ReactFlow>
  );
}
