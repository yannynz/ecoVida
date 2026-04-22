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
  lixo_geral: 'Lixo Geral',
  garbage_bag: 'Lixo Geral',
  'garbage bag': 'Lixo Geral',
  trash_bag: 'Lixo Geral',
  'trash bag': 'Lixo Geral',
  unlabeled_litter: 'Lixo Geral',
  'unlabeled litter': 'Lixo Geral',
  food_waste: 'Lixo Geral',
  'food waste': 'Lixo Geral',
  cigarette: 'Lixo Geral',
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
    return 'Nao foi detectado nenhum lixo nesta imagem.';
  }

  return entries.map(([label, value]) => `${getDisplayLabel(label)} ${value}`).join(', ');
}

export function getResultSummaryState(counts, hasAnalysis = false) {
  const entries = getSortedCountEntries(counts);
  if (entries.length > 0) {
    return {
      status: 'detected',
      message: null,
      entries,
    };
  }

  if (hasAnalysis) {
    return {
      status: 'empty',
      message: 'Nao foi detectado nenhum lixo nesta imagem.',
      entries: [],
    };
  }

  return {
    status: 'idle',
    message: 'Envie uma imagem ou tire uma foto para ver o resultado da analise.',
    entries: [],
  };
}
