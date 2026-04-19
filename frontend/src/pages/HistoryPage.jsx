import React, { useState } from 'react';
import { loadHistory, removeHistoryItem } from '../services/history';

export default function HistoryPage({ onBack }) {
  const [items, setItems] = useState(() => loadHistory());

  function handleRemove(index) {
    setItems(removeHistoryItem(index));
  }

  return (
    <main className="app-shell wide">
      <section className="panel">
        <button className="link-button back-link" type="button" onClick={onBack}>
          Voltar
        </button>

        <h1>Historico de Analises</h1>

        {items.length === 0 ? (
          <p className="description">Ainda nao existem analises salvas neste navegador.</p>
        ) : (
          <div className="history-list">
            {items.map((item, index) => (
              <article className="history-item" key={`${item.ts}-${index}`}>
                {item.image && <img src={item.image} alt="Resultado salvo" />}

                <div>
                  <strong>{new Date(item.ts).toLocaleString('pt-BR')}</strong>
                  <p>
                    Papel {item.counts?.papel || 0}, Plastico {item.counts?.plastico || 0},
                    Vidro {item.counts?.vidro || 0}, Metal {item.counts?.metal || 0}
                  </p>
                  <button className="button muted compact" type="button" onClick={() => handleRemove(index)}>
                    Remover
                  </button>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>
    </main>
  );
}
