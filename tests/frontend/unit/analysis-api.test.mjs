import test from 'node:test';
import assert from 'node:assert/strict';

import { createAnalysis, getAnalysis, listAnalyses } from '../../../frontend/src/services/api.js';

test('listAnalyses unwraps the backend contract', async () => {
  const originalFetch = global.fetch;
  global.fetch = async (url, options) => {
    assert.equal(url, 'http://localhost:8000/analyses');
    assert.equal(options.method, 'GET');
    return {
      ok: true,
      async json() {
        return { analises: [{ id: 1, counts: { metal: 1 } }] };
      },
    };
  };

  try {
    const payload = await listAnalyses();
    assert.deepEqual(payload, [{ id: 1, counts: { metal: 1 } }]);
  } finally {
    global.fetch = originalFetch;
  }
});

test('getAnalysis and createAnalysis unwrap the analysis payload', async () => {
  const originalFetch = global.fetch;
  let calls = 0;
  global.fetch = async (url, options) => {
    calls += 1;

    if (calls === 1) {
      assert.equal(url, 'http://localhost:8000/analyses/8');
      assert.equal(options.method, 'GET');
      return {
        ok: true,
        async json() {
          return { analise: { id: 8, counts: { plastico: 2 } } };
        },
      };
    }

    assert.equal(url, 'http://localhost:8000/analyses');
    assert.equal(options.method, 'POST');
    assert.ok(options.body instanceof FormData);
    return {
      ok: true,
      async json() {
        return { analise: { id: 9, counts: { papel: 1 } } };
      },
    };
  };

  try {
    const detail = await getAnalysis(8);
    const created = await createAnalysis(new Blob(['abc'], { type: 'image/png' }), 'upload');
    assert.deepEqual(detail, { id: 8, counts: { plastico: 2 } });
    assert.deepEqual(created, { id: 9, counts: { papel: 1 } });
  } finally {
    global.fetch = originalFetch;
  }
});
