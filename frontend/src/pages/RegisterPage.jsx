import React, { useState } from 'react';
import { registerUser } from '../services/auth.js';

export default function RegisterPage({ onGoToLogin }) {
  const [form, setForm] = useState({
    nome: '',
    email: '',
    senha: '',
    confirmarSenha: '',
  });
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');
    setSuccess('');

    if (form.senha !== form.confirmarSenha) {
      setError('As senhas nao coincidem.');
      return;
    }

    setLoading(true);

    try {
      await registerUser({
        nome: form.nome,
        email: form.email,
        senha: form.senha,
      });

      setSuccess('Conta criada com sucesso. Voce ja pode fazer login.');
      setForm({ nome: '', email: '', senha: '', confirmarSenha: '' });
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function updateField(field, value) {
    setForm((current) => ({ ...current, [field]: value }));
  }

  return (
    <main className="auth-shell">
      <section className="auth-card">
        <h1>Criar Conta</h1>

        <form onSubmit={handleSubmit}>
          <label className="field">
            <span>Nome</span>
            <input
              type="text"
              placeholder="Digite seu nome"
              value={form.nome}
              onChange={(event) => updateField('nome', event.target.value)}
              required
            />
          </label>

          <label className="field">
            <span>Email</span>
            <input
              type="email"
              placeholder="Digite seu email"
              value={form.email}
              onChange={(event) => updateField('email', event.target.value)}
              required
            />
          </label>

          <label className="field">
            <span>Senha</span>
            <input
              type="password"
              placeholder="Crie uma senha"
              value={form.senha}
              onChange={(event) => updateField('senha', event.target.value)}
              required
            />
          </label>

          <label className="field">
            <span>Confirmar Senha</span>
            <input
              type="password"
              placeholder="Confirme sua senha"
              value={form.confirmarSenha}
              onChange={(event) => updateField('confirmarSenha', event.target.value)}
              required
            />
          </label>

          <button className="button full" type="submit" disabled={loading}>
            {loading ? 'Cadastrando...' : 'Cadastrar'}
          </button>
        </form>

        {error && <p className="message error">{error}</p>}
        {success && <p className="message success">{success}</p>}

        <p className="footer-text">
          Ja tem conta?{' '}
          <button className="link-button" type="button" onClick={onGoToLogin}>
            Fazer login
          </button>
        </p>
      </section>
    </main>
  );
}
