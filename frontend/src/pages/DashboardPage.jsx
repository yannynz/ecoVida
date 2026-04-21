import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../app/providers';

export default function DashboardPage() {
  const { currentUser: user, onboarding } = useAuth();
  const navigate = useNavigate();

  return (
    <main className="app-shell">
      <section className="home-card dashboard-card">
        <h1 className="brand-title">Eco Vida</h1>

        <p className="description">
          Analise imagens de residuos reciclaveis, acompanhe seu fluxo de uso e mantenha seu perfil atualizado.
        </p>

        <div className="status-banner">
          <strong>Onboarding</strong>
          <span>{onboarding?.concluido ? 'Concluido' : 'Pendente'}</span>
        </div>

        <div className="button-stack">
          <button className="button" type="button" onClick={() => navigate('/upload')}>
            Upload da imagem
          </button>
          <button className="button secondary" type="button" onClick={() => navigate('/camera')}>
            Tirar foto
          </button>
          <button className="button muted" type="button" onClick={() => navigate('/history')}>
            Historico de analises
          </button>
          <button className="button outline" type="button" onClick={() => navigate('/profile')}>
            Meu perfil
          </button>
        </div>
      </section>
    </main>
  );
}
