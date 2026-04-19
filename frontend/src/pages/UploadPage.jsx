import React, { useState } from 'react';
import ResultSummary from '../components/ResultSummary';
import { detectWaste } from '../services/api';
import { saveHistoryItem } from '../services/history';

export default function UploadPage({ onBack }) {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [image, setImage] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  async function handleAnalyze() {
    if (!file) {
      setError('Selecione uma imagem antes de analisar.');
      return;
    }

    setLoading(true);
    setError('');

    try {
      const data = await detectWaste(file);
      const preview = data.annotated_image_base64 || URL.createObjectURL(file);

      setResult(data);
      setImage(preview);
      saveHistoryItem({ counts: data.counts, image: preview });
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="app-shell wide">
      <section className="panel">
        <button className="link-button back-link" type="button" onClick={onBack}>
          Voltar
        </button>

        <h1 className="brand-title small">Eco Vida</h1>
        <p className="description">
          Selecione uma foto nitida dos residuos para que nossa IA possa realizar a analise.
        </p>

        <label className="upload-area">
          <input
            type="file"
            accept="image/*"
            onChange={(event) => setFile(event.target.files?.[0] || null)}
          />
          <span className="upload-button">Selecionar arquivo</span>
          <strong>{file?.name || 'Nenhum arquivo selecionado'}</strong>
        </label>

        <button className="button full" type="button" onClick={handleAnalyze} disabled={loading}>
          {loading ? 'Analisando...' : 'Analisar agora'}
        </button>

        {error && <p className="message error">{error}</p>}
        {image && <img className="captured-image" src={image} alt="Resultado da analise" />}
      </section>

      <ResultSummary counts={result?.counts} />
    </main>
  );
}
