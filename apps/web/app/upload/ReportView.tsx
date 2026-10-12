"use client";

import type { ReportPublic } from "../../lib/api";
import { RECOMMENDATION_LABELS, VARIABLE_LABELS, formatDisplayValue } from "../../lib/labels";

export default function ReportView({ report }: { report: ReportPublic }) {
  const measurementById = new Map(report.measurements.map((m) => [m.variable_id, m]));

  return (
    <div>
      <h2>Your recommendations</h2>
      <p className="muted">
        Every recommendation below is grounded in a specific measurement from your photo —
        expand &ldquo;Why?&rdquo; to see it.
      </p>
      {report.recommendations.map((rec) => {
        const output = rec.output;
        const mainValue =
          (output.beard_shape as string | undefined) ??
          (Array.isArray(output.recommended_frame_shapes)
            ? (output.recommended_frame_shapes as string[]).join(", ")
            : undefined) ??
          (output.routine as string | undefined) ??
          formatDisplayValue(output);

        return (
          <div className="recommendation" key={rec.recommendation_id}>
            <h3>{RECOMMENDATION_LABELS[rec.recommendation_id] ?? rec.recommendation_id}</h3>
            <p>{mainValue}</p>
            {typeof output.rationale === "string" && <p className="muted">{output.rationale}</p>}
            {Array.isArray(output.suggestions) && output.suggestions.length > 0 && (
              <ul>
                {(output.suggestions as string[]).map((suggestion, i) => (
                  <li key={i}>{suggestion}</li>
                ))}
              </ul>
            )}
            {Array.isArray(output.notes) && output.notes.length > 0 && (
              <ul>
                {(output.notes as string[]).map((note, i) => (
                  <li key={i}>{note}</li>
                ))}
              </ul>
            )}
            <details className="why">
              <summary>Why?</summary>
              {rec.input_measurement_ids.map((variableId) => {
                const measurement = measurementById.get(variableId);
                return (
                  <div className="measurement-row" key={variableId}>
                    <strong>{VARIABLE_LABELS[variableId] ?? variableId}:</strong>{" "}
                    {measurement
                      ? formatDisplayValue(measurement.display_value)
                      : "internal measurement (not displayed)"}
                  </div>
                );
              })}
            </details>
          </div>
        );
      })}
    </div>
  );
}
