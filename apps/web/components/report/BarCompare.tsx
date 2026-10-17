/** Compares several real measured widths/lengths side by side -- used for
 * face shape, where the classification comes from comparing forehead,
 * cheekbone, and jaw width directly, not from a single gauge. Bar length
 * is proportional to the real value, longest value gets a full-width bar. */
export function BarCompare({ items }: { items: { label: string; value: number }[] }) {
  const maxValue = Math.max(...items.map((i) => i.value));
  return (
    <div className="bar-compare">
      {items.map((item) => (
        <div className="bar-compare-row" key={item.label}>
          <span className="bar-compare-label">{item.label}</span>
          <div className="bar-compare-track">
            <div
              className="bar-compare-fill"
              style={{ width: `${maxValue > 0 ? (item.value / maxValue) * 100 : 0}%` }}
            />
          </div>
          <span className="bar-compare-value">{item.value.toFixed(3)}</span>
        </div>
      ))}
    </div>
  );
}
