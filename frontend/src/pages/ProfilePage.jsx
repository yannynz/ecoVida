import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../app/providers';
import { updateMyProfile } from '../services/auth.js';

export default function ProfilePage() {
  const { currentUser: user, updateCurrentUser } = useAuth();
  const navigate = useNavigate();
  const [name, setName] = useState(user?.nome || '');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  async function handleSubmit(event) {
    event.preventDefault();
    setLoading(true);
    setError('');
    setSuccess('');

    try {
      const data = await updateMyProfile({ nome: name });
      setSuccess('Perfil atualizado com sucesso.');
      updateCurrentUser(data.perfil);
    } catch (err) {
      setError(err.message || 'Nao foi possivel atualizar o perfil.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="app-shell">
      <section className="auth-card profile-card">
        <button className="link-button back-link" type="button" onClick={() => navigate('/dashboard')}>
          Voltar
        </button>

        <h1>Meu Perfil</h1>

        <form onSubmit={handleSubmit}>
          <label className="field">
            <span>Nome</span>
            <input
              type="text"
              value={name}
              onChange={(event) => setName(event.target.value)}
              placeholder="Como voce quer ser identificado"
              required
            />
          </label>

          <label className="field">
            <span>Email</span>
            <input type="email" value={user?.email || ''} disabled />
          </label>

          <button className="button full" type="submit" disabled={loading}>
            {loading ? 'Salvando...' : 'Salvar perfil'}
          </button>
        </form>

        {error && <p className="message error">{error}</p>}
        {success && <p className="message success">{success}</p>}
      </section>
    </main>
  );
}
