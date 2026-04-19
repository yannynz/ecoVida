import React from 'react';
import CameraCapture from '../components/CameraCapture';

export default function CameraPage({ onBack }) {
  return (
    <main className="app-shell wide">
      <section className="page-heading">
        <button className="link-button back-link" type="button" onClick={onBack}>
          Voltar
        </button>
        <h1>Capturar pela camera</h1>
        <p>Ao tirar a foto, a imagem sera enviada automaticamente para analise.</p>
      </section>

      <CameraCapture />
    </main>
  );
}
