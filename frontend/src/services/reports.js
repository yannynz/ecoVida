import { buildAuthorizationHeaders } from './session.js';

const API_BASE_URL = (import.meta.env?.VITE_API_BASE_URL || 'http://localhost:8000').replace(/\/$/, '');

export async function fetchAnalysisReport(analysisId) {
  const response = await fetch(`${API_BASE_URL}/analyses/${analysisId}/report`, {
    method: 'GET',
    headers: {
      ...buildAuthorizationHeaders(),
    },
  });

  if (!response.ok) {
    let message = 'Nao foi possivel baixar o relatorio.';
    try {
      const data = await response.json();
      message = data.erro || data.error || data.detail || message;
    } catch {
      // noop
    }
    throw new Error(message);
  }

  return response.blob();
}

export async function downloadAnalysisReport(analysisId) {
  const blob = await fetchAnalysisReport(analysisId);

  if (typeof document === 'undefined' || typeof URL === 'undefined' || typeof URL.createObjectURL !== 'function') {
    return blob;
  }

  const objectUrl = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = objectUrl;
  link.download = `ecovida-analysis-${analysisId}.pdf`;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(objectUrl);
  return blob;
}
