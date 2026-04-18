from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3

app = Flask(__name__)
CORS(app)

def conectar():
    return sqlite3.connect("usuarios.db")

# cadastro
@app.route("/cadastro", methods=["POST"])
def cadastro():
    dados = request.json
    nome = dados["nome"]
    email = dados["email"]
    senha = dados["senha"]

    conn = conectar()
    cursor = conn.cursor()

    try:
        cursor.execute("INSERT INTO usuarios (nome, email, senha) VALUES (?, ?, ?)", (nome, email, senha))
        conn.commit()
        return jsonify({"mensagem": "Usuário cadastrado com sucesso"})
    except:
        return jsonify({"erro": "Email já cadastrado"}), 400
    finally:
        conn.close()

# login
@app.route("/login", methods=["POST"])
def login():
    dados = request.json
    email = dados["email"]
    senha = dados["senha"]

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM usuarios WHERE email=? AND senha=?", (email, senha))
    usuario = cursor.fetchone()

    conn.close()

    if usuario:
        return jsonify({"mensagem": "Login OK"})
    else:
        return jsonify({"erro": "Credenciais inválidas"}), 401

if __name__ == "__main__":
    app.run(debug=True)

    