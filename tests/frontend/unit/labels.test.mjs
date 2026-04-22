import test from 'node:test';
import assert from 'node:assert/strict';

import {
  formatCountsSummary,
  getDisplayLabel,
  getResultSummaryState,
  getSortedCountEntries,
  normalizeLabelKey,
} from '../../../frontend/src/utils/labels.js';

test('normalizeLabelKey removes accents and trims', () => {
  assert.equal(normalizeLabelKey('  Plástico '), 'plastico');
});

test('getDisplayLabel maps known aliases to product labels', () => {
  assert.equal(getDisplayLabel('carton'), 'Papel');
  assert.equal(getDisplayLabel('glass'), 'Vidro');
});

test('getSortedCountEntries sorts by display label', () => {
  assert.deepEqual(getSortedCountEntries({ vidro: 1, papel: 2, metal: 3 }), [
    ['metal', 3],
    ['papel', 2],
    ['vidro', 1],
  ]);
});

test('formatCountsSummary formats dynamic count summaries', () => {
  assert.equal(formatCountsSummary({ plastic: 3, metal: 1 }), 'Metal 1, Plastico 3');
  assert.equal(formatCountsSummary({}), 'Nao foi detectado nenhum lixo nesta imagem.');
});

test('getResultSummaryState separates idle from empty-result state', () => {
  assert.deepEqual(getResultSummaryState(undefined, false), {
    status: 'idle',
    message: 'Envie uma imagem ou tire uma foto para ver o resultado da analise.',
    entries: [],
  });

  assert.deepEqual(getResultSummaryState({}, true), {
    status: 'empty',
    message: 'Nao foi detectado nenhum lixo nesta imagem.',
    entries: [],
  });
});
