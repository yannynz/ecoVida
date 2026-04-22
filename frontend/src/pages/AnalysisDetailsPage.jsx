import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { getAnalysis } from '../services/analyses.js';
import { downloadAnalysisReport } from '../services/reports.js';
import { formatCountsSummary, getDisplayLabel } from '../utils/labels.js';

export default function AnalysisDetailsPage() {
  const navigate = useNavigate();
  const { analysisId } = useParams();
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(true);
  const [downloading, setDownloading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    let active = true;

    async function loadAnalysis() {
      setLoading(true);
      setError('');

      try {
        const payload = await getAnalysis(analysisId);
        if (active) {
          setAnalysis(payload);
        }
      } catch (err) {
        if (active) {
          setError(err.message || 'Nao foi possivel carregar os detalhes da analise.');
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    loadAnalysis();
    return () => {
      active = false;
    };
  }, [analysisId]);

  async function handleDownloadReport() {
    setDownloading(true);
    setError('');

    try {
      await downloadAnalysisReport(analysisId);
    } catch (err) {
      setError(err.message || 'Nao foi possivel baixar o relatorio.');
    } finally {
      setDownloading(false);
    }
  }

  return (
    <main className="app-shell wide">
      <section className="panel">
        <button className="link-button back-link" type="button" onClick={() => navigate('/history')}>
          Voltar ao historico
        </button>

        <h1>Detalhes da Analise</h1>

        {loading ? (
          <p className="description">Carregando analise...</p>
        ) : error ? (
          <p className="message error">{error}</p>
        ) : !analysis ? (
          <p className="description">Analise nao encontrada.</p>
        ) : (
          <>
            <div className="detail-meta">
              <p><strong>ID:</strong> {analysis.id}</p>
              <p><strong>Origem:</strong> {analysis.source_type === 'camera' ? 'Captura por camera' : 'Upload de imagem'}</p>
              <p><strong>Modelo:</strong> {analysis.model_version || 'n/d'}</p>
              <p><strong>Criada em:</strong> {new Date(analysis.created_at).toLocaleString('pt-BR')}</p>
            </div>

            {analysis.annotated_image_base64 && (
              <img
                className="captured-image"
                src={analysis.annotated_image_base64}
                alt="Imagem anotada da analise"
              />
            )}

            <div className="detail-actions">
              <button className="button" type="button" onClick={handleDownloadReport} disabled={downloading}>
                {downloading ? 'Baixando relatorio...' : 'Baixar relatorio PDF'}
              </button>
              <button className="button outline" type="button" onClick={() => navigate('/upload')}>
                Nova analise
              </button>
            </div>

            <p>{formatCountsSummary(analysis.counts)}</p>

            <div className="detection-list">
              <h3>Deteccoes</h3>
              {analysis.detections.length === 0 ? (
                <p className="description">Nenhuma deteccao registrada nesta analise.</p>
              ) : (
                analysis.detections.map((item, index) => (
                  <p key={`${item.label}-${index}`}>
                    {getDisplayLabel(item.label)} - confianca {item.conf.toFixed(2)}
                  </p>
                ))
              )}
            </div>
          </>
        )}
      </section>

      <section className="result-card">
        <h3>Resumo</h3>
        {analysis ? (
          <>
            <p>Esta pagina consolida o artefato persistido da analise autenticada.</p>
            <p>{formatCountsSummary(analysis.counts)}</p>
          </>
        ) : (
          <p className="description">Selecione uma analise valida para ver o resumo persistido.</p>
        )}
      </section>
    </main>
  );
}
