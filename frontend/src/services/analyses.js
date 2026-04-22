import { apiFetch, API_BASE_URL, requestJson } from './http.js';
import { loadSession } from './session.js';

const ANALYSES_API_URL = `${API_BASE_URL}/analyses`;
const DETECT_API_URL = `${API_BASE_URL}/detect`;

export async function createAnalysis(fileOrBlob, sourceType = 'upload') {
  const formData = new FormData();
  formData.append('file', fileOrBlob, fileOrBlob.name || 'photo.jpg');
  formData.append('source_type', sourceType);

  const response = await apiFetch(ANALYSES_API_URL, {
    method: 'POST',
    body: formData,
  });

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.erro || data.error || data.detail || 'Falha ao criar a analise.');
  }

  return data.analise;
}

export async function listAnalyses() {
  const data = await requestJson(ANALYSES_API_URL, {
    method: 'GET',
  });

  return data.analises || [];
}

export async function getAnalysis(analysisId) {
  const data = await requestJson(`${ANALYSES_API_URL}/${analysisId}`, {
    method: 'GET',
  });

  return data.analise;
}

export async function detectWaste(fileOrBlob) {
  const formData = new FormData();
  formData.append('file', fileOrBlob, fileOrBlob.name || 'photo.jpg');

  const response = await apiFetch(DETECT_API_URL, {
    method: 'POST',
    authenticated: Boolean(loadSession()),
    body: formData,
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(data.erro || data.error || 'Falha ao analisar a imagem.');
  }

  return data;
}
