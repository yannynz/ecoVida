import { API_BASE_URL, requestJson } from './http.js';
import { clearSession, loadSession, saveSession } from './session.js';

const AUTH_API_URL = `${API_BASE_URL}/auth`;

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

export { saveSession, loadSession, clearSession };
