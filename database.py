import sqlite3

# cria/conecta no banco
conn = sqlite3.connect("usuarios.db")
cursor = conn.cursor()

# cria tabela
cursor.execute("""
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    senha TEXT NOT NULL
)
""")

conn.commit()
conn.close()

print("Banco criado com sucesso!")