import React from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useAuth } from '../app/providers';

export default function AppShell() {
  const { currentUser, logout } = useAuth();
  const navigate = useNavigate();

  async function handleLogout() {
    await logout();
    navigate('/login', { replace: true });
  }

  return (
    <div className="app-frame">
      <header className="app-header">
        <div>
          <strong>Eco Vida</strong>
          <span>{currentUser?.nome || currentUser?.email || 'Usuario'}</span>
        </div>

        <nav className="app-nav" aria-label="Navegacao principal">
          <NavLink to="/dashboard">Inicio</NavLink>
          <NavLink to="/upload">Upload</NavLink>
          <NavLink to="/camera">Camera</NavLink>
          <NavLink to="/history">Historico</NavLink>
          <NavLink to="/profile">Perfil</NavLink>
        </nav>

        <button className="link-button" type="button" onClick={handleLogout}>
          Sair
        </button>
      </header>

      <Outlet />
    </div>
  );
}
