/** A labeled band gauge: shows exactly where a real measured value falls
 * within its real calibrated bands (see brand/identity.md's "earn color"
 * rule and CLAUDE.md's calibration notes -- these thresholds are copied
 * directly from each measurement module's real code, not invented for
 * this chart). The marker position is computed from the actual value,
 * not placed by hand. */
export interface Band {
  label: string;
  min: number;
  max: number;
}

export function GaugeBar({
  value,
  bands,
  unit,
  min,
  max,
}: {
  value: number;
  bands: Band[];
  unit?: string;
  min: number;
  max: number;
}) {
  const span = max - min;
  const pct = span > 0 ? Math.min(100, Math.max(0, ((value - min) / span) * 100)) : 50;

  return (
    <div className="gauge">
      <div className="gauge-track">
        {bands.map((b) => {
          const left = span > 0 ? ((b.min - min) / span) * 100 : 0;
          const width = span > 0 ? ((b.max - b.min) / span) * 100 : 100 / bands.length;
          return (
            <div
              key={b.label}
              className="gauge-band"
              style={{ left: `${Math.max(0, left)}%`, width: `${Math.max(0, width)}%` }}
            >
              <span>{b.label}</span>
            </div>
          );
        })}
        <div className="gauge-marker" style={{ left: `${pct}%` }} />
      </div>
      <div className="gauge-value">
        {value.toFixed(3)}
        {unit ?? ""}
      </div>
    </div>
  );
}
