import React from 'react';
import { useNavigate } from 'react-router-dom';
import CameraCapture from '../components/CameraCapture';

export default function CameraPage() {
  const navigate = useNavigate();

  return (
    <main className="app-shell wide">
      <section className="page-heading">
        <button className="link-button back-link" type="button" onClick={() => navigate('/dashboard')}>
          Voltar
        </button>
        <h1>Capturar pela camera</h1>
        <p>Ao tirar a foto, a imagem sera enviada automaticamente para analise.</p>
      </section>

      <CameraCapture />
    </main>
  );
}
