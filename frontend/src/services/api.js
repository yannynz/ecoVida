import {
  buildAuthorizationHeaders,
  clearSession,
  loadSession,
  saveSession,
} from './session.js';

const API_BASE_URL = (import.meta.env?.VITE_API_BASE_URL || 'http://localhost:8000').replace(/\/$/, '');
const AUTH_API_URL = `${API_BASE_URL}/auth`;
const ANALYSES_API_URL = `${API_BASE_URL}/analyses`;
const DETECT_API_URL = `${API_BASE_URL}/detect`;

async function requestJson(url, options) {
  const response = await fetch(url, options);
  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(data.erro || data.error || data.detail || 'Nao foi possivel concluir a solicitacao.');
  }

  return data;
}

export function loginUser({ email, senha }) {
  return requestJson(`${AUTH_API_URL}/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, senha }),
  });
}

export function registerUser({ nome, email, senha }) {
  return requestJson(`${AUTH_API_URL}/register`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ nome, email, senha }),
  });
}

export function refreshAuthSession(refreshToken) {
  return requestJson(`${AUTH_API_URL}/refresh`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh_token: refreshToken }),
  });
}

export function logoutUser(refreshToken) {
  return requestJson(`${AUTH_API_URL}/logout`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh_token: refreshToken }),
  });
}

export function getCurrentUser() {
  return requestJson(`${AUTH_API_URL}/me`, {
    method: 'GET',
    headers: {
      ...buildAuthorizationHeaders(),
    },
  });
}

export function getMyProfile() {
  return requestJson(`${API_BASE_URL}/users/me/profile`, {
    method: 'GET',
    headers: {
      ...buildAuthorizationHeaders(),
    },
  });
}

export function updateMyProfile({ nome }) {
  return requestJson(`${API_BASE_URL}/users/me/profile`, {
    method: 'PATCH',
    headers: {
      'Content-Type': 'application/json',
      ...buildAuthorizationHeaders(),
    },
    body: JSON.stringify({ nome }),
  });
}

export function getMyOnboarding() {
  return requestJson(`${API_BASE_URL}/users/me/onboarding`, {
    method: 'GET',
    headers: {
      ...buildAuthorizationHeaders(),
    },
  });
}

export function completeMyOnboarding(payload = { versao: 'v1' }) {
  return requestJson(`${API_BASE_URL}/users/me/onboarding/complete`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      ...buildAuthorizationHeaders(),
    },
    body: JSON.stringify(payload),
  });
}

export async function createAnalysis(fileOrBlob, sourceType = 'upload') {
  const formData = new FormData();
  formData.append('file', fileOrBlob, fileOrBlob.name || 'photo.jpg');
  formData.append('source_type', sourceType);

  const response = await fetch(ANALYSES_API_URL, {
    method: 'POST',
    headers: {
      ...buildAuthorizationHeaders(),
    },
    body: formData,
  });

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.erro || data.error || data.detail || 'Falha ao criar a analise.');
  }

  return data.analise;
}

export async function listAnalyses() {
  const data = await requestJson(ANALYSES_API_URL, {
    method: 'GET',
    headers: {
      ...buildAuthorizationHeaders(),
    },
  });

  return data.analises || [];
}

export async function getAnalysis(analysisId) {
  const data = await requestJson(`${ANALYSES_API_URL}/${analysisId}`, {
    method: 'GET',
    headers: {
      ...buildAuthorizationHeaders(),
    },
  });

  return data.analise;
}

export async function detectWaste(fileOrBlob) {
  const formData = new FormData();
  formData.append('file', fileOrBlob, fileOrBlob.name || 'photo.jpg');
  const headers = buildAuthorizationHeaders();

  const response = await fetch(DETECT_API_URL, {
    method: 'POST',
    headers: Object.keys(headers).length ? headers : undefined,
    body: formData,
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(data.erro || data.error || 'Falha ao analisar a imagem.');
  }

  return data;
}

export { saveSession, loadSession, clearSession };
