"use client";

import { Mark } from "../../components/Mark";
import type { ReportPublic } from "../../lib/api";
import { COLOR_NAME_HEX } from "../../lib/colorNames";
import { RECOMMENDATION_LABELS, VARIABLE_LABELS, formatDisplayValue } from "../../lib/labels";

export default function ReportView({ report }: { report: ReportPublic }) {
  const measurementById = new Map(report.measurements.map((m) => [m.variable_id, m]));

  // Some public measurements (e.g. 1.8_nose_profile, 6.1b_expression_coaching)
  // aren't consumed as an input by any recommendation -- either because no
  // recommendation for their SPEC mapping exists yet, or because their own
  // display_value already *is* the actionable output (no separate
  // recommendation needed). Without this, they'd be computed and present in
  // the report's JSON but never shown anywhere.
  const referencedIds = new Set(report.recommendations.flatMap((rec) => rec.input_measurement_ids));
  const unreferencedMeasurements = report.measurements.filter((m) => !referencedIds.has(m.variable_id));

  return (
    <div>
      <h2>Your recommendations</h2>
      <p className="muted">
        Every recommendation below is grounded in a specific measurement from your photo. Expand &ldquo;Why?&rdquo;
        to see it.
      </p>
      {report.recommendations.map((rec) => {
        const output = rec.output;
        const exampleColors = Array.isArray(output.example_colors)
          ? (output.example_colors as string[]).filter((name) => name in COLOR_NAME_HEX)
          : [];
        const mainValue =
          (output.beard_shape as string | undefined) ??
          (Array.isArray(output.recommended_frame_shapes)
            ? (output.recommended_frame_shapes as string[]).join(", ")
            : undefined) ??
          (output.routine as string | undefined) ??
          (typeof output.palette === "string"
            ? Array.isArray(output.example_colors) && output.example_colors.length > 0
              ? `${output.palette}: ${(output.example_colors as string[]).join(", ")}`
              : output.palette
            : undefined) ??
          (output.current_presentation as string | undefined) ??
          (typeof output.status === "string" ? output.status.replace(/_/g, " ") : undefined) ??
          formatDisplayValue(output);

        return (
          <div className="recommendation" key={rec.recommendation_id}>
            <h3>{RECOMMENDATION_LABELS[rec.recommendation_id] ?? rec.recommendation_id}</h3>
            <p>{mainValue}</p>
            {exampleColors.length > 0 && (
              <div className="palette-swatches">
                {exampleColors.map((name) => (
                  <div
                    key={name}
                    className="sw"
                    style={{ background: COLOR_NAME_HEX[name] }}
                    title={name}
                  />
                ))}
              </div>
            )}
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
              <summary>
                <Mark size={13} className="mark-icon" />
                Why?
              </summary>
              {rec.input_measurement_ids.map((variableId) => {
                const measurement = measurementById.get(variableId);
                return (
                  <div className="measurement-row" key={variableId}>
                    <span className="label">{VARIABLE_LABELS[variableId] ?? variableId}</span>
                    <span className="value measurement">
                      {measurement
                        ? formatDisplayValue(measurement.display_value)
                        : "internal measurement (not displayed)"}
                    </span>
                  </div>
                );
              })}
            </details>
          </div>
        );
      })}

      {unreferencedMeasurements.length > 0 && (
        <div className="recommendation">
          <h3>Other findings</h3>
          <p className="muted">Not tied to a specific recommendation above, but still from your photo.</p>
          {unreferencedMeasurements.map((m) => (
            <div className="measurement-row" key={m.variable_id}>
              <span className="label">{VARIABLE_LABELS[m.variable_id] ?? m.variable_id}</span>
              <span className="value measurement">{formatDisplayValue(m.display_value)}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
