import React from 'react';

const categories = [
  ['papel', 'Papel'],
  ['plastico', 'Plastico'],
  ['vidro', 'Vidro'],
  ['metal', 'Metal'],
];

export default function ResultSummary({ counts }) {
  return (
    <div className="result-card">
      <h3>Totais detectados</h3>
      <ul className="result-list">
        {categories.map(([key, label]) => (
          <li key={key}>
            <span>{label}</span>
            <strong>{counts?.[key] ?? 0}</strong>
          </li>
        ))}
      </ul>
    </div>
  );
}
