import test from 'node:test';
import assert from 'node:assert/strict';

import {
  buildAuthorizationHeaders,
  clearSession,
  loadSession,
  normalizeSessionPayload,
  saveSession,
} from '../../../frontend/src/services/session.js';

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

test('normalizeSessionPayload converts backend auth response', () => {
  const normalized = normalizeSessionPayload({
    usuario: { id: 1, nome: 'Eco User', email: 'user@eco.local' },
    access_token: 'access-token',
    refresh_token: 'refresh-token',
    token_type: 'bearer',
    expires_in: 1800,
    refresh_expires_in: 604800,
  });

  assert.deepEqual(normalized, {
    user: { id: 1, nome: 'Eco User', email: 'user@eco.local' },
    accessToken: 'access-token',
    refreshToken: 'refresh-token',
    tokenType: 'bearer',
    expiresIn: 1800,
    refreshExpiresIn: 604800,
  });
});

test('saveSession and loadSession persist the normalized session', () => {
  const storage = createMemoryStorage();
  saveSession(
    {
      usuario: { id: 1, nome: 'Eco User', email: 'user@eco.local' },
      access_token: 'access-token',
      refresh_token: 'refresh-token',
    },
    storage,
  );

  assert.deepEqual(loadSession(storage), {
    user: { id: 1, nome: 'Eco User', email: 'user@eco.local' },
    accessToken: 'access-token',
    refreshToken: 'refresh-token',
    tokenType: 'bearer',
    expiresIn: 0,
    refreshExpiresIn: 0,
  });
});

test('buildAuthorizationHeaders and clearSession work with custom storage', () => {
  const storage = createMemoryStorage();
  saveSession(
    {
      usuario: { id: 1, nome: 'Eco User', email: 'user@eco.local' },
      access_token: 'access-token',
      refresh_token: 'refresh-token',
    },
    storage,
  );

  assert.deepEqual(buildAuthorizationHeaders(storage), {
    Authorization: 'Bearer access-token',
  });

  clearSession(storage);
  assert.equal(loadSession(storage), null);
});

