import React, { useState } from 'react';

export default function OnboardingPage({ userName, onComplete, onLogout }) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  async function handleComplete() {
    setLoading(true);
    setError('');

    try {
      await onComplete();
    } catch (err) {
      setError(err.message || 'Nao foi possivel concluir o onboarding.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="app-shell">
      <section className="home-card onboarding-card">
        <div className="top-bar">
          <span>{userName}</span>
          <button className="link-button" type="button" onClick={onLogout}>
            Sair
          </button>
        </div>

        <h1 className="brand-title">Primeiro acesso</h1>
        <p className="description">
          Antes de usar a plataforma, passe por este tutorial rapido para entender o fluxo principal.
        </p>

        <div className="onboarding-steps">
          <article className="onboarding-step">
            <strong>1. Envie ou capture uma imagem</strong>
            <p>Use upload ou camera para registrar os residuos que deseja analisar.</p>
          </article>

          <article className="onboarding-step">
            <strong>2. Confira o resultado por material</strong>
            <p>A plataforma consolida a imagem anotada e as contagens de papel, plastico, vidro, metal e lixo_geral.</p>
          </article>

          <article className="onboarding-step">
            <strong>3. Consulte seu historico</strong>
            <p>As analises ficam acessiveis para revisao rapida durante o uso da plataforma.</p>
          </article>
        </div>

        <button className="button full" type="button" onClick={handleComplete} disabled={loading}>
          {loading ? 'Finalizando...' : 'Concluir tutorial'}
        </button>

        {error && <p className="message error">{error}</p>}
      </section>
    </main>
  );
}
