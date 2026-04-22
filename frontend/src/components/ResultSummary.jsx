import React from 'react';
import { getResultSummaryState, getDisplayLabel } from '../utils/labels';

export default function ResultSummary({ counts, hasAnalysis = false }) {
  const summary = getResultSummaryState(counts, hasAnalysis);
  const hasDetections = summary.status === 'detected';

  return (
    <div className="result-card">
      <h3>Totais detectados</h3>
      {!hasDetections ? (
        <p className="description">{summary.message}</p>
      ) : (
        <ul className="result-list">
          {summary.entries.map(([key, value]) => (
            <li key={key}>
              <span>{getDisplayLabel(key)}</span>
              <strong>{value}</strong>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
