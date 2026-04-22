import React, { createContext, useContext, useEffect, useMemo, useState } from 'react';
import {
  clearSession,
  completeMyOnboarding,
  getCurrentUser,
  getMyOnboarding,
  getMyProfile,
  loadSession,
  logoutUser,
} from '../services/auth.js';

const AuthContext = createContext(null);

function clearLegacyUserStorage() {
  localStorage.removeItem('usuario');
  localStorage.removeItem('usuarioNome');
}

export function AuthProvider({ children }) {
  const [currentUser, setCurrentUser] = useState(() => loadSession()?.user || null);
  const [onboarding, setOnboarding] = useState(null);
  const [loading, setLoading] = useState(() => Boolean(loadSession()));
  const [bootstrapError, setBootstrapError] = useState('');

  useEffect(() => {
    if (loadSession()) {
      hydrateAuthenticatedArea();
      return;
    }

    setLoading(false);
  }, []);

  async function hydrateAuthenticatedArea() {
    setBootstrapError('');
    setLoading(true);

    try {
      const [{ perfil }, { onboarding: onboardingState }] = await Promise.all([
        getMyProfile().catch(async () => {
          const me = await getCurrentUser();
          return { perfil: me.usuario };
        }),
        getMyOnboarding(),
      ]);

      setCurrentUser(perfil);
      setOnboarding(onboardingState);
      return { user: perfil, onboarding: onboardingState };
    } catch (err) {
      clearSession();
      clearLegacyUserStorage();
      setCurrentUser(null);
      setOnboarding(null);
      setBootstrapError(err.message || 'Nao foi possivel restaurar sua sessao.');
      throw err;
    } finally {
      setLoading(false);
    }
  }

  async function login() {
    return hydrateAuthenticatedArea();
  }

  async function logout() {
    const session = loadSession();

    try {
      if (session?.refreshToken) {
        await logoutUser(session.refreshToken);
      }
    } catch {
      // Logout local ainda deve acontecer mesmo se a API estiver indisponivel.
    }

    clearSession();
    clearLegacyUserStorage();
    setCurrentUser(null);
    setOnboarding(null);
  }

  async function completeOnboarding() {
    const data = await completeMyOnboarding({ versao: 'v1' });
    setOnboarding(data.onboarding);
    return data.onboarding;
  }

  function updateCurrentUser(perfil) {
    setCurrentUser(perfil);
    localStorage.setItem('usuarioNome', perfil?.nome || perfil?.email || '');
  }

  const value = useMemo(
    () => ({
      bootstrapError,
      completeOnboarding,
      currentUser,
      loading,
      login,
      logout,
      onboarding,
      refreshSession: hydrateAuthenticatedArea,
      updateCurrentUser,
    }),
    [bootstrapError, currentUser, loading, onboarding],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function AppProviders({ children }) {
  return <AuthProvider>{children}</AuthProvider>;
}

export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error('useAuth deve ser usado dentro de AuthProvider.');
  }

  return context;
}
