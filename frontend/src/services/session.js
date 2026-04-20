const SESSION_KEY = 'ecovidaSession';

function resolveStorage(customStorage) {
  if (customStorage) {
    return customStorage;
  }

  if (typeof localStorage !== 'undefined') {
    return localStorage;
  }

  return null;
}

export function normalizeSessionPayload(data) {
  if (!data || !data.access_token || !data.refresh_token || !data.usuario) {
    return null;
  }

  return {
    user: data.usuario,
    accessToken: data.access_token,
    refreshToken: data.refresh_token,
    tokenType: data.token_type || 'bearer',
    expiresIn: data.expires_in || 0,
    refreshExpiresIn: data.refresh_expires_in || 0,
  };
}

export function saveSession(data, customStorage) {
  const session = data?.accessToken ? data : normalizeSessionPayload(data);
  const storage = resolveStorage(customStorage);

  if (!session || !storage) {
    return session;
  }

  storage.setItem(SESSION_KEY, JSON.stringify(session));
  return session;
}

export function loadSession(customStorage) {
  const storage = resolveStorage(customStorage);
  if (!storage) {
    return null;
  }

  try {
    const raw = storage.getItem(SESSION_KEY);
    if (!raw) {
      return null;
    }

    const session = JSON.parse(raw);
    if (!session?.accessToken || !session?.refreshToken || !session?.user) {
      return null;
    }

    return session;
  } catch {
    return null;
  }
}

export function clearSession(customStorage) {
  const storage = resolveStorage(customStorage);
  if (!storage) {
    return;
  }

  storage.removeItem(SESSION_KEY);
}

export function buildAuthorizationHeaders(customStorage) {
  const session = loadSession(customStorage);
  if (!session?.accessToken) {
    return {};
  }

  return { Authorization: `Bearer ${session.accessToken}` };
}
