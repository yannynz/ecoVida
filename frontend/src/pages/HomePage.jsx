import React from 'react';

export default function HomePage({ userName, onNavigate, onLogout }) {
  return (
    <main className="app-shell">
      <section className="home-card">
        <div className="top-bar">
          <span>{userName}</span>
          <button className="link-button" type="button" onClick={onLogout}>
            Sair
          </button>
        </div>

        <h1 className="brand-title">Eco Vida</h1>

        <p className="description">
          Nosso site analisa imagens de residuos reciclaveis e gera resultados por categoria
          para apoiar a separacao correta do material.
        </p>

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
        </div>
      </section>
    </main>
  );
}
