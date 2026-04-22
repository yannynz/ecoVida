import React, { useState } from 'react';
import { loginUser, saveSession } from '../services/auth.js';

export default function LoginPage({ onLogin, onGoToRegister, errorMessage = '' }) {
  const [form, setForm] = useState({ email: '', senha: '' });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setLoading(true);
    setError('');

    try {
      const data = await loginUser(form);
      const session = saveSession(data);
      const nome = data.usuario?.nome || form.email;

      localStorage.setItem('usuario', data.usuario?.email || form.email);
      localStorage.setItem('usuarioNome', nome);
      await onLogin(session?.user || data.usuario || { nome, email: form.email });
    } catch (err) {
      setError(err.message || 'Email ou senha invalidos. Confira seus dados e tente novamente.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="auth-shell">
      <section className="auth-card">
        <h1>Login</h1>

        <form onSubmit={handleSubmit}>
          <label className="field">
            <span>Email</span>
            <input
              type="email"
              placeholder="Digite seu email"
              value={form.email}
              onChange={(event) => setForm({ ...form, email: event.target.value })}
              required
            />
          </label>

          <label className="field">
            <span>Senha</span>
            <input
              type="password"
              placeholder="Digite sua senha"
              value={form.senha}
              onChange={(event) => setForm({ ...form, senha: event.target.value })}
              required
            />
          </label>

          <button className="button full" type="submit" disabled={loading}>
            {loading ? 'Entrando...' : 'Entrar'}
          </button>
        </form>

        {(error || errorMessage) && <p className="message error">{error || errorMessage}</p>}

        <p className="footer-text">
          Nao tem conta?{' '}
          <button className="link-button" type="button" onClick={onGoToRegister}>
            Cadastrar
          </button>
        </p>
      </section>
    </main>
  );
}
