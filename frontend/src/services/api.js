const AUTH_API_URL = 'http://localhost:8000';
const DETECT_API_URL = 'http://localhost:8000/detect';

async function requestJson(url, options) {
  const response = await fetch(url, options);
  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(data.erro || data.error || 'Nao foi possivel concluir a solicitacao.');
  }

  return data;
}

export function loginUser({ email, senha }) {
  return requestJson(`${AUTH_API_URL}/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, senha }),
  });
}

export function registerUser({ nome, email, senha }) {
  return requestJson(`${AUTH_API_URL}/cadastro`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ nome, email, senha }),
  });
}

export async function detectWaste(fileOrBlob) {
  const formData = new FormData();
  formData.append('file', fileOrBlob, fileOrBlob.name || 'photo.jpg');

  const response = await fetch(DETECT_API_URL, {
    method: 'POST',
    body: formData,
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(data.erro || data.error || 'Falha ao analisar a imagem.');
  }

  return data;
}
