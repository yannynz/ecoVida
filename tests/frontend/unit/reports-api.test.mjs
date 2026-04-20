import test from 'node:test';
import assert from 'node:assert/strict';

import { fetchAnalysisReport } from '../../../frontend/src/services/reports.js';

test('fetchAnalysisReport requests the authenticated report endpoint and returns a blob', async () => {
  const originalFetch = global.fetch;
  global.fetch = async (url, options) => {
    assert.equal(url, 'http://localhost:8000/analyses/14/report');
    assert.equal(options.method, 'GET');
    return {
      ok: true,
      async blob() {
        return new Blob(['%PDF-sample'], { type: 'application/pdf' });
      },
    };
  };

  try {
    const blob = await fetchAnalysisReport(14);
    assert.equal(blob.type, 'application/pdf');
    assert.equal(await blob.text(), '%PDF-sample');
  } finally {
    global.fetch = originalFetch;
  }
});
