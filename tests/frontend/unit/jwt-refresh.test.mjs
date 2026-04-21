import test from 'node:test';
import assert from 'node:assert/strict';

import { apiFetch } from '../../../frontend/src/services/http.js';
import { loadSession, saveSession } from '../../../frontend/src/services/session.js';

function createMemoryStorage() {
  const store = new Map();
  return {
    getItem(key) {
      return store.has(key) ? store.get(key) : null;
    },
    setItem(key, value) {
      store.set(key, value);
    },
    removeItem(key) {
      store.delete(key);
    },
  };
}

test('apiFetch refreshes JWT access token after unauthorized response', async () => {
  const originalFetch = global.fetch;
  const originalLocalStorage = global.localStorage;
  const storage = createMemoryStorage();
  global.localStorage = storage;

  saveSession({
    usuario: { id: 1, nome: 'Eco User', email: 'user@eco.local' },
    access_token: 'expired-access-token',
    refresh_token: 'valid-refresh-token',
  });

  const calls = [];
  global.fetch = async (url, options) => {
    calls.push({ url, options });

    if (calls.length === 1) {
      assert.equal(options.headers.Authorization, 'Bearer expired-access-token');
      return {
        ok: false,
        status: 401,
        async json() {
          return { detail: 'Token expirado.' };
        },
      };
    }

    if (calls.length === 2) {
      assert.equal(url, 'http://localhost:8000/auth/refresh');
      assert.equal(JSON.parse(options.body).refresh_token, 'valid-refresh-token');
      return {
        ok: true,
        status: 200,
        async json() {
          return {
            usuario: { id: 1, nome: 'Eco User', email: 'user@eco.local' },
            access_token: 'fresh-access-token',
            refresh_token: 'fresh-refresh-token',
          };
        },
      };
    }

    assert.equal(options.headers.Authorization, 'Bearer fresh-access-token');
    return {
      ok: true,
      status: 200,
      async json() {
        return { ok: true };
      },
    };
  };

  try {
    const response = await apiFetch('http://localhost:8000/auth/me', { method: 'GET' });
    assert.equal(response.ok, true);
    assert.equal(calls.length, 3);
    assert.equal(loadSession().accessToken, 'fresh-access-token');
    assert.equal(loadSession().refreshToken, 'fresh-refresh-token');
  } finally {
    global.fetch = originalFetch;
    global.localStorage = originalLocalStorage;
  }
});
