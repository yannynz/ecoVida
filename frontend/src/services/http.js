import { buildAuthorizationHeaders, clearSession, loadSession, saveSession } from './session.js';

export const API_BASE_URL = (import.meta.env?.VITE_API_BASE_URL || 'http://localhost:8000').replace(/\/$/, '');

let refreshSessionPromise = null;

function mergeHeaders(baseHeaders = {}, authHeaders = {}) {
  return {
    ...baseHeaders,
    ...authHeaders,
  };
}

async function parseErrorMessage(response, fallbackMessage) {
  const data = await response.json().catch(() => ({}));
  return data.erro || data.error || data.detail || fallbackMessage;
}

async function refreshAccessToken() {
  const session = loadSession();

  if (!session?.refreshToken) {
    clearSession();
    throw new Error('Sessao expirada. Faca login novamente.');
  }

  if (!refreshSessionPromise) {
    refreshSessionPromise = fetch(`${API_BASE_URL}/auth/refresh`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh_token: session.refreshToken }),
    })
      .then(async (response) => {
        if (!response.ok) {
          const message = await parseErrorMessage(response, 'Sessao expirada. Faca login novamente.');
          clearSession();
          throw new Error(message);
        }

        const data = await response.json();
        return saveSession(data);
      })
      .finally(() => {
        refreshSessionPromise = null;
      });
  }

  return refreshSessionPromise;
}

export async function apiFetch(url, options = {}) {
  const { authenticated = true, retryOnUnauthorized = true, headers, ...fetchOptions } = options;
  const requestHeaders = authenticated ? mergeHeaders(headers, buildAuthorizationHeaders()) : headers;

  const response = await fetch(url, {
    ...fetchOptions,
    headers: requestHeaders,
  });

  if (response.status !== 401 || !authenticated || !retryOnUnauthorized) {
    return response;
  }

  await refreshAccessToken();

  return fetch(url, {
    ...fetchOptions,
    headers: mergeHeaders(headers, buildAuthorizationHeaders()),
  });
}

export async function requestJson(url, options = {}) {
  const response = await apiFetch(url, options);
  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(data.erro || data.error || data.detail || 'Nao foi possivel concluir a solicitacao.');
  }

  return data;
}
