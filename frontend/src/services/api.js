import { apiFetch, API_BASE_URL, requestJson } from './http.js';
import { clearSession, loadSession, saveSession } from './session.js';

const AUTH_API_URL = `${API_BASE_URL}/auth`;
const ANALYSES_API_URL = `${API_BASE_URL}/analyses`;
const DETECT_API_URL = `${API_BASE_URL}/detect`;

export function loginUser({ email, senha }) {
  return requestJson(`${AUTH_API_URL}/login`, {
    method: 'POST',
    authenticated: false,
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, senha }),
  });
}

export function registerUser({ nome, email, senha }) {
  return requestJson(`${AUTH_API_URL}/register`, {
    method: 'POST',
    authenticated: false,
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ nome, email, senha }),
  });
}

export function refreshAuthSession(refreshToken) {
  return requestJson(`${AUTH_API_URL}/refresh`, {
    method: 'POST',
    authenticated: false,
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh_token: refreshToken }),
  });
}

export function logoutUser(refreshToken) {
  return requestJson(`${AUTH_API_URL}/logout`, {
    method: 'POST',
    authenticated: false,
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh_token: refreshToken }),
  });
}

export function getCurrentUser() {
  return requestJson(`${AUTH_API_URL}/me`, {
    method: 'GET',
  });
}

export function getMyProfile() {
  return requestJson(`${API_BASE_URL}/users/me/profile`, {
    method: 'GET',
  });
}

export function updateMyProfile({ nome }) {
  return requestJson(`${API_BASE_URL}/users/me/profile`, {
    method: 'PATCH',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ nome }),
  });
}

export function getMyOnboarding() {
  return requestJson(`${API_BASE_URL}/users/me/onboarding`, {
    method: 'GET',
  });
}

export function completeMyOnboarding(payload = { versao: 'v1' }) {
  return requestJson(`${API_BASE_URL}/users/me/onboarding/complete`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  });
}

export async function createAnalysis(fileOrBlob, sourceType = 'upload') {
  const formData = new FormData();
  formData.append('file', fileOrBlob, fileOrBlob.name || 'photo.jpg');
  formData.append('source_type', sourceType);

  const response = await apiFetch(ANALYSES_API_URL, {
    method: 'POST',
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
  });

  return data.analises || [];
}

export async function getAnalysis(analysisId) {
  const data = await requestJson(`${ANALYSES_API_URL}/${analysisId}`, {
    method: 'GET',
  });

  return data.analise;
}

export async function detectWaste(fileOrBlob) {
  const formData = new FormData();
  formData.append('file', fileOrBlob, fileOrBlob.name || 'photo.jpg');

  const response = await apiFetch(DETECT_API_URL, {
    method: 'POST',
    authenticated: Boolean(loadSession()),
    body: formData,
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(data.erro || data.error || 'Falha ao analisar a imagem.');
  }

  return data;
}

export { saveSession, loadSession, clearSession };
