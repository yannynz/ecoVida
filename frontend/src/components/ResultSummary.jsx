import React from 'react';
import { getSortedCountEntries, getDisplayLabel } from '../utils/labels';

export default function ResultSummary({ counts }) {
  const entries = getSortedCountEntries(counts);

  return (
    <div className="result-card">
      <h3>Totais detectados</h3>
      <ul className="result-list">
        {entries.map(([key, value]) => (
          <li key={key}>
            <span>{getDisplayLabel(key)}</span>
            <strong>{value}</strong>
          </li>
        ))}
      </ul>
    </div>
  );
}
