import React, { useState } from 'react';
import { loginUser } from '../services/api';

export default function LoginPage({ onLogin, onGoToRegister }) {
  const [form, setForm] = useState({ email: '', senha: '' });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setLoading(true);
    setError('');

    try {
      const data = await loginUser(form);
      const nome = data.usuario?.nome || form.email;

      localStorage.setItem('usuario', form.email);
      localStorage.setItem('usuarioNome', nome);
      onLogin(nome);
    } catch {
      setError('Email ou senha invalidos. Confira seus dados e tente novamente.');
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

        {error && <p className="message error">{error}</p>}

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
