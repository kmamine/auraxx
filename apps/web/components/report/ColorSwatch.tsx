export function ColorSwatch({ hex, label }: { hex: string; label: string }) {
  return (
    <div className="color-swatch-row">
      <div className="color-swatch-block" style={{ background: hex }} />
      <span>{label}</span>
    </div>
  );
}
