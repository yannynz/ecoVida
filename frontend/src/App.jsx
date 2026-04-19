import React, { useState } from 'react';
import CameraPage from './pages/CameraPage';
import HistoryPage from './pages/HistoryPage';
import HomePage from './pages/HomePage';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import UploadPage from './pages/UploadPage';

export default function App() {
  const [userName, setUserName] = useState(() => localStorage.getItem('usuarioNome') || '');
  const [page, setPage] = useState(() => (localStorage.getItem('usuarioNome') ? 'home' : 'login'));

  function handleLogin(nome) {
    setUserName(nome);
    setPage('home');
  }

  function handleLogout() {
    localStorage.removeItem('usuario');
    localStorage.removeItem('usuarioNome');
    setUserName('');
    setPage('login');
  }

  if (page === 'register') {
    return <RegisterPage onGoToLogin={() => setPage('login')} />;
  }

  if (!userName || page === 'login') {
    return <LoginPage onLogin={handleLogin} onGoToRegister={() => setPage('register')} />;
  }

  if (page === 'upload') {
    return <UploadPage onBack={() => setPage('home')} />;
  }

  if (page === 'camera') {
    return <CameraPage onBack={() => setPage('home')} />;
  }

  if (page === 'history') {
    return <HistoryPage onBack={() => setPage('home')} />;
  }

  return <HomePage userName={userName} onNavigate={setPage} onLogout={handleLogout} />;
}
