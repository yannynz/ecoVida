import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { getAnalysis, listAnalyses } from '../services/api';
import { downloadAnalysisReport } from '../services/reports';
import { formatCountsSummary } from '../utils/labels';

export default function HistoryPage() {
  const navigate = useNavigate();
  const [items, setItems] = useState([]);
  const [selectedAnalysis, setSelectedAnalysis] = useState(null);
  const [loading, setLoading] = useState(true);
  const [detailsLoading, setDetailsLoading] = useState(false);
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

  async function handleSelect(analysisId) {
    setDetailsLoading(true);
    setError('');

    try {
      const analysis = await getAnalysis(analysisId);
      setSelectedAnalysis(analysis);
    } catch (err) {
      setError(err.message || 'Nao foi possivel carregar os detalhes da analise.');
    } finally {
      setDetailsLoading(false);
    }
  }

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
                  <button className="button muted compact" type="button" onClick={() => handleSelect(item.id)}>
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
        <h3>Detalhes da Analise</h3>

        {detailsLoading ? (
          <p className="description">Carregando detalhes da analise...</p>
        ) : !selectedAnalysis ? (
          <p className="description">Selecione uma analise para ver as deteccoes persistidas.</p>
        ) : (
          <>
            {selectedAnalysis.annotated_image_base64 && (
              <img
                className="captured-image"
                src={selectedAnalysis.annotated_image_base64}
                alt="Imagem anotada da analise"
              />
            )}
            <p>{formatCountsSummary(selectedAnalysis.counts)}</p>
            <button
              className="button"
              type="button"
              onClick={() => handleDownloadReport(selectedAnalysis.id)}
              disabled={downloadingId === selectedAnalysis.id}
            >
              {downloadingId === selectedAnalysis.id ? 'Baixando relatorio...' : 'Baixar relatorio PDF'}
            </button>
            <div className="detection-list">
              {selectedAnalysis.detections.length === 0 ? (
                <p className="description">Nenhuma deteccao registrada nesta analise.</p>
              ) : (
                selectedAnalysis.detections.map((item, index) => (
                  <p key={`${item.label}-${index}`}>
                    {item.label} - confianca {item.conf.toFixed(2)}
                  </p>
                ))
              )}
            </div>
          </>
        )}
      </section>
    </main>
  );
}
