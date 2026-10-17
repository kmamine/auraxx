import { EXAMPLE_PHOTO_SRC, EXAMPLE_POINTS } from "../../lib/exampleReportPoints";

/** A small, focused illustration of exactly the real landmark points a
 * single measurement was computed from, reusing the same photo and the
 * same real extracted coordinates as the full overlay at the top of the
 * report, just filtered down to the 2-4 points relevant to one
 * variable instead of all of them at once. This is the per-point
 * traceability the earlier version of this report was missing: every
 * section gets its own, not one shared overlay for everything. */
export function FaceMini({
  points,
  lines = [],
  accentPoints = [],
}: {
  points: string[];
  lines?: [string, string][];
  accentPoints?: string[];
}) {
  return (
    <div className="face-mini">
      <img src={EXAMPLE_PHOTO_SRC} alt="" />
      <svg className="face-mini-lines" viewBox="0 0 100 100" preserveAspectRatio="none">
        {lines.map(([a, b]) => {
          const pa = EXAMPLE_POINTS[a];
          const pb = EXAMPLE_POINTS[b];
          if (!pa || !pb) return null;
          return (
            <line
              key={`${a}-${b}`}
              x1={pa.x}
              y1={pa.y}
              x2={pb.x}
              y2={pb.y}
              vectorEffect="non-scaling-stroke"
            />
          );
        })}
      </svg>
      {points.map((name) => {
        const p = EXAMPLE_POINTS[name];
        if (!p) return null;
        const isAccent = accentPoints.includes(name);
        return (
          <div
            key={name}
            className={`face-mini-dot${isAccent ? " accent" : ""}`}
            style={{ left: `${p.x}%`, top: `${p.y}%` }}
          />
        );
      })}
    </div>
  );
}
