import React from 'react';
import {
  Navigate,
  Outlet,
  Route,
  BrowserRouter as Router,
  Routes,
  useNavigate,
} from 'react-router-dom';
import AppShell from '../components/AppShell';
import AnalysisDetailsPage from '../pages/AnalysisDetailsPage';
import CameraPage from '../pages/CameraPage';
import DashboardPage from '../pages/DashboardPage';
import HistoryPage from '../pages/HistoryPage';
import LoginPage from '../pages/LoginPage';
import OnboardingPage from '../pages/OnboardingPage';
import ProfilePage from '../pages/ProfilePage';
import RegisterPage from '../pages/RegisterPage';
import UploadPage from '../pages/UploadPage';
import { useAuth } from './providers';

function LoadingPage() {
  return (
    <main className="auth-shell">
      <section className="auth-card">
        <h1>Carregando</h1>
        <p className="description">Preparando sua area autenticada.</p>
      </section>
    </main>
  );
}

function LoginRoute() {
  const { bootstrapError, login } = useAuth();
  const navigate = useNavigate();

  async function handleLogin() {
    const { onboarding } = await login();
    navigate(onboarding?.mostrar_tutorial ? '/onboarding' : '/dashboard', { replace: true });
  }

  return (
    <LoginPage
      errorMessage={bootstrapError}
      onGoToRegister={() => navigate('/register')}
      onLogin={handleLogin}
    />
  );
}

function RegisterRoute() {
  const navigate = useNavigate();
  return <RegisterPage onGoToLogin={() => navigate('/login')} />;
}

function OnboardingRoute() {
  const { completeOnboarding, currentUser, logout } = useAuth();
  const navigate = useNavigate();

  async function handleComplete() {
    await completeOnboarding();
    navigate('/dashboard', { replace: true });
  }

  async function handleLogout() {
    await logout();
    navigate('/login', { replace: true });
  }

  return (
    <OnboardingPage
      onComplete={handleComplete}
      onLogout={handleLogout}
      userName={currentUser?.nome || currentUser?.email}
    />
  );
}

function EntryRoute() {
  const { currentUser, loading, onboarding } = useAuth();

  if (loading) {
    return <LoadingPage />;
  }

  if (!currentUser) {
    return <Navigate to="/login" replace />;
  }

  return <Navigate to={onboarding?.mostrar_tutorial ? '/onboarding' : '/dashboard'} replace />;
}

function PublicOnlyRoute() {
  const { currentUser, loading, onboarding } = useAuth();

  if (loading) {
    return <LoadingPage />;
  }

  if (currentUser) {
    return <Navigate to={onboarding?.mostrar_tutorial ? '/onboarding' : '/dashboard'} replace />;
  }

  return <Outlet />;
}

function RequireAuthRoute() {
  const { currentUser, loading } = useAuth();

  if (loading) {
    return <LoadingPage />;
  }

  if (!currentUser) {
    return <Navigate to="/login" replace />;
  }

  return <Outlet />;
}

function RequireFinishedOnboardingRoute() {
  const { onboarding } = useAuth();

  if (onboarding?.mostrar_tutorial) {
    return <Navigate to="/onboarding" replace />;
  }

  return <Outlet />;
}

export function AppRouter() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<EntryRoute />} />

        <Route element={<PublicOnlyRoute />}>
          <Route path="/login" element={<LoginRoute />} />
          <Route path="/register" element={<RegisterRoute />} />
        </Route>

        <Route element={<RequireAuthRoute />}>
          <Route path="/onboarding" element={<OnboardingRoute />} />

          <Route element={<RequireFinishedOnboardingRoute />}>
            <Route element={<AppShell />}>
              <Route path="/dashboard" element={<DashboardPage />} />
              <Route path="/upload" element={<UploadPage />} />
              <Route path="/camera" element={<CameraPage />} />
              <Route path="/history" element={<HistoryPage />} />
              <Route path="/history/:analysisId" element={<AnalysisDetailsPage />} />
              <Route path="/profile" element={<ProfilePage />} />
            </Route>
          </Route>
        </Route>

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Router>
  );
}
