// api.js – funções comuns (chamada ao backend, histórico, etc.)

// Ajuste o endpoint do backend:
const API_URL = "http://localhost:8000/detect";

// Chama o /detect com um File/Blob
async function apiDetect(fileOrBlob) {
  try {
    const fd = new FormData();
    fd.append('file', fileOrBlob);
    const resp = await fetch(API_URL, { method: 'POST', body: fd });
    if (!resp.ok) {
      const txt = await resp.text();
      return { ok:false, error:`${resp.status} - ${txt}` };
    }
    const json = await resp.json();
    return { ok:true, json };
  } catch (e) {
    return { ok:false, error: e.message };
  }
}

// ===== Histórico no LocalStorage =====
const KEY = 'eco-vida-history';

function loadHistory(){
  try{
    const raw = localStorage.getItem(KEY);
    return raw ? JSON.parse(raw) : [];
  }catch(_){ return []; }
}

function saveHistory(counts, annotated_image_base64){
  const arr = loadHistory();
  arr.unshift({
    ts: Date.now(),
    counts: counts || {},
    image: annotated_image_base64 || ""
  });
  localStorage.setItem(KEY, JSON.stringify(arr));
}

function saveHistoryArray(arr){
  localStorage.setItem(KEY, JSON.stringify(arr || []));
}
