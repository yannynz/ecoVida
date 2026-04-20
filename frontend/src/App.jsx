import React, { useEffect, useState } from 'react';
import CameraPage from './pages/CameraPage';
import DashboardPage from './pages/DashboardPage';
import HistoryPage from './pages/HistoryPage';
import LoginPage from './pages/LoginPage';
import OnboardingPage from './pages/OnboardingPage';
import ProfilePage from './pages/ProfilePage';
import RegisterPage from './pages/RegisterPage';
import UploadPage from './pages/UploadPage';
import {
  clearSession,
  completeMyOnboarding,
  getCurrentUser,
  getMyOnboarding,
  getMyProfile,
  loadSession,
  logoutUser,
} from './services/api';

export default function App() {
  const [currentUser, setCurrentUser] = useState(() => loadSession()?.user || null);
  const [onboarding, setOnboarding] = useState(null);
  const [page, setPage] = useState(() => (loadSession() ? 'loading' : 'login'));
  const [bootstrapError, setBootstrapError] = useState('');

  useEffect(() => {
    if (loadSession()) {
      hydrateAuthenticatedArea();
    }
  }, []);

  async function hydrateAuthenticatedArea(nextPage) {
    setBootstrapError('');
    setPage('loading');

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
      setPage(nextPage || (onboardingState?.mostrar_tutorial ? 'onboarding' : 'dashboard'));
    } catch (err) {
      clearSession();
      localStorage.removeItem('usuario');
      localStorage.removeItem('usuarioNome');
      setCurrentUser(null);
      setOnboarding(null);
      setBootstrapError(err.message || 'Nao foi possivel restaurar sua sessao.');
      setPage('login');
    }
  }

  async function handleLogin(user) {
    setCurrentUser(user);
    await hydrateAuthenticatedArea();
  }

  async function handleLogout() {
    const session = loadSession();
    try {
      if (session?.refreshToken) {
        await logoutUser(session.refreshToken);
      }
    } catch {}

    clearSession();
    localStorage.removeItem('usuario');
    localStorage.removeItem('usuarioNome');
    setCurrentUser(null);
    setOnboarding(null);
    setPage('login');
  }

  if (page === 'register') {
    return <RegisterPage onGoToLogin={() => setPage('login')} />;
  }

  if (page === 'loading') {
    return (
      <main className="auth-shell">
        <section className="auth-card">
          <h1>Carregando</h1>
          <p className="description">Preparando sua area autenticada.</p>
        </section>
      </main>
    );
  }

  if (!currentUser || page === 'login') {
    return (
      <LoginPage
        onLogin={handleLogin}
        onGoToRegister={() => setPage('register')}
        errorMessage={bootstrapError}
      />
    );
  }

  if (page === 'onboarding') {
    return (
      <OnboardingPage
        userName={currentUser?.nome || currentUser?.email}
        onLogout={handleLogout}
        onComplete={async () => {
          const data = await completeMyOnboarding({ versao: 'v1' });
          setOnboarding(data.onboarding);
          setPage('dashboard');
        }}
      />
    );
  }

  if (page === 'upload') {
    return <UploadPage onBack={() => setPage('dashboard')} />;
  }

  if (page === 'camera') {
    return <CameraPage onBack={() => setPage('dashboard')} />;
  }

  if (page === 'history') {
    return <HistoryPage onBack={() => setPage('dashboard')} />;
  }

  if (page === 'profile') {
    return (
      <ProfilePage
        user={currentUser}
        onBack={() => setPage('dashboard')}
        onSaved={(perfil) => {
          setCurrentUser(perfil);
          localStorage.setItem('usuarioNome', perfil?.nome || perfil?.email || '');
        }}
      />
    );
  }

  return (
    <DashboardPage
      user={currentUser}
      onboarding={onboarding}
      onNavigate={setPage}
      onLogout={handleLogout}
    />
  );
}
