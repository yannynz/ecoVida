import React from 'react';

export default function DashboardPage({ user, onboarding, onNavigate, onLogout }) {
  return (
    <main className="app-shell">
      <section className="home-card dashboard-card">
        <div className="top-bar">
          <span>{user?.nome || user?.email || 'Usuario'}</span>
          <button className="link-button" type="button" onClick={onLogout}>
            Sair
          </button>
        </div>

        <h1 className="brand-title">Eco Vida</h1>

        <p className="description">
          Analise imagens de residuos reciclaveis, acompanhe seu fluxo de uso e mantenha seu perfil atualizado.
        </p>

        <div className="status-banner">
          <strong>Onboarding</strong>
          <span>{onboarding?.concluido ? 'Concluido' : 'Pendente'}</span>
        </div>

        <div className="button-stack">
          <button className="button" type="button" onClick={() => onNavigate('upload')}>
            Upload da imagem
          </button>
          <button className="button secondary" type="button" onClick={() => onNavigate('camera')}>
            Tirar foto
          </button>
          <button className="button muted" type="button" onClick={() => onNavigate('history')}>
            Historico de analises
          </button>
          <button className="button outline" type="button" onClick={() => onNavigate('profile')}>
            Meu perfil
          </button>
        </div>
      </section>
    </main>
  );
}
