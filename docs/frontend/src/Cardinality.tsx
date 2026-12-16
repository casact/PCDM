import type { Point } from "./conceptLayout";

const cardinalities = {
  one: "Exactly one",
  "optional-one": "Zero or one",
  many: "One or more",
  "optional-many": "Zero or more",
};

export type Cardinality = keyof typeof cardinalities;
export type End = Cardinality | "plain" | "subtype";

// The symbol nearest the card gives the maximum. The second gives the minimum.
// Draw both on a solid stem, even when the rest of the relationship is dashed.
export function Endpoint({ kind, at: [x, y], toward, shared = false }: {
  kind: End; at: Point; toward: Point; shared?: boolean;
}) {
  if (kind === "plain" || kind === "subtype") return null;
  const angle = Math.atan2(toward[1] - y, toward[0] - x) * 180 / Math.PI;
  const gap = Math.hypot(toward[0] - x, toward[1] - y);
  const scale = Math.max(0.45, Math.min(1, shared ? gap / 60 : (gap - 6) / 30));
  return (
    <g transform={`translate(${x} ${y}) rotate(${angle}) scale(${scale})`} data-end={kind}>
      <path d="M0 0 H30" />
      <path d={kind.endsWith("many") ? "M0 -9 L15 0 L0 9" : "M10 -9 V9"} />
      {kind.startsWith("optional")
        ? <circle cx="23" cy="0" r="5.5" />
        : <path d="M22 -9 V9" />}
    </g>
  );
}

export function CardinalityMark({ kind }: { kind: Cardinality }) {
  return (
    <svg width="46" height="24" aria-hidden="true" className="pcdm-mark">
      <path d="M2 12 H45" />
      <Endpoint kind={kind} at={[2, 12]} toward={[45, 12]} />
    </svg>
  );
}

export function CardinalityKey() {
  return (
    <div className="pcdm-cardinality-key">
      {Object.entries(cardinalities).map(([kind, label]) => (
        <span key={kind}>
          <CardinalityMark kind={kind as Cardinality} />
          {label}
        </span>
      ))}
    </div>
  );
}

export function endLabel(kind: End) {
  if (kind === "subtype") return "Supertype";
  if (kind === "plain") return "Subtype";
  return cardinalities[kind];
}
