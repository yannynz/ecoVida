const HISTORY_KEY = 'eco-vida-history';

export function loadHistory() {
  try {
    const saved = localStorage.getItem(HISTORY_KEY);
    return saved ? JSON.parse(saved) : [];
  } catch {
    return [];
  }
}

export function saveHistoryItem({ counts, image }) {
  const nextHistory = [
    {
      ts: Date.now(),
      counts: counts || {},
      image: image || '',
    },
    ...loadHistory(),
  ];

  localStorage.setItem(HISTORY_KEY, JSON.stringify(nextHistory));
  return nextHistory;
}

export function removeHistoryItem(index) {
  const nextHistory = loadHistory().filter((_, itemIndex) => itemIndex !== index);
  localStorage.setItem(HISTORY_KEY, JSON.stringify(nextHistory));
  return nextHistory;
}

export function clearHistory() {
  localStorage.removeItem(HISTORY_KEY);
}
