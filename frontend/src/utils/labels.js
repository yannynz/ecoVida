const DISPLAY_LABELS = {
  papel: 'Papel',
  paper: 'Papel',
  cardboard: 'Papel',
  carton: 'Papel',
  papelao: 'Papel',
  plastico: 'Plastico',
  plastic: 'Plastico',
  vidro: 'Vidro',
  glass: 'Vidro',
  metal: 'Metal',
};

export function normalizeLabelKey(value) {
  return value
    .toString()
    .trim()
    .toLowerCase()
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '');
}

export function getDisplayLabel(label) {
  const normalized = normalizeLabelKey(label);
  if (DISPLAY_LABELS[normalized]) {
    return DISPLAY_LABELS[normalized];
  }

  return normalized
    .replace(/[_-]+/g, ' ')
    .replace(/\b\w/g, (match) => match.toUpperCase());
}

export function getSortedCountEntries(counts) {
  return Object.entries(counts || {}).sort((left, right) =>
    getDisplayLabel(left[0]).localeCompare(getDisplayLabel(right[0]), 'pt-BR'),
  );
}

export function formatCountsSummary(counts) {
  const entries = getSortedCountEntries(counts);
  if (entries.length === 0) {
    return 'Nenhuma deteccao registrada.';
  }

  return entries.map(([label, value]) => `${getDisplayLabel(label)} ${value}`).join(', ');
}
