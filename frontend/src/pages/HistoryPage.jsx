import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { listAnalyses } from '../services/analyses.js';
import { downloadAnalysisReport } from '../services/reports';
import { formatCountsSummary } from '../utils/labels';

export default function HistoryPage() {
  const navigate = useNavigate();
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [downloadingId, setDownloadingId] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    let active = true;

    async function loadItems() {
      try {
        const analyses = await listAnalyses();
        if (active) {
          setItems(analyses);
        }
      } catch (err) {
        if (active) {
          setError(err.message || 'Nao foi possivel carregar o historico.');
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    loadItems();
    return () => {
      active = false;
    };
  }, []);

  async function handleDownloadReport(analysisId) {
    setDownloadingId(analysisId);
    setError('');

    try {
      await downloadAnalysisReport(analysisId);
    } catch (err) {
      setError(err.message || 'Nao foi possivel baixar o relatorio.');
    } finally {
      setDownloadingId(null);
    }
  }

  return (
    <main className="app-shell wide">
      <section className="panel">
        <button className="link-button back-link" type="button" onClick={() => navigate('/dashboard')}>
          Voltar
        </button>

        <h1>Historico de Analises</h1>

        {loading ? (
          <p className="description">Carregando analises persistidas...</p>
        ) : items.length === 0 ? (
          <p className="description">Ainda nao existem analises persistidas para este usuario.</p>
        ) : (
          <div className="history-list">
            {items.map((item) => (
              <article className="history-item" key={item.id}>
                {item.annotated_image_base64 && <img src={item.annotated_image_base64} alt="Resultado salvo" />}

                <div>
                  <strong>{new Date(item.created_at).toLocaleString('pt-BR')}</strong>
                  <p>{item.source_type === 'camera' ? 'Captura por camera' : 'Upload de imagem'}</p>
                  <p>{formatCountsSummary(item.counts)}</p>
                  <button
                    className="button muted compact"
                    type="button"
                    onClick={() => navigate(`/history/${item.id}`)}
                  >
                    Ver detalhes
                  </button>
                  <button
                    className="button compact"
                    type="button"
                    onClick={() => handleDownloadReport(item.id)}
                    disabled={downloadingId === item.id}
                  >
                    {downloadingId === item.id ? 'Baixando...' : 'Baixar PDF'}
                  </button>
                </div>
              </article>
            ))}
          </div>
        )}

        {error && <p className="message error">{error}</p>}
      </section>

      <section className="result-card">
        <h3>Detalhe da Analise</h3>
        <p className="description">
          O detalhe agora possui rota propria. Abra uma analise para ver deteccoes, artefato anotado e download do PDF.
        </p>
      </section>
    </main>
  );
}
