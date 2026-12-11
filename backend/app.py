import os
from contextlib import closing
from decimal import Decimal, InvalidOperation
import psycopg2
from flask import Flask, request, jsonify

app = Flask(__name__)

def conectar():
    return psycopg2.connect(
        host=os.environ["DB_HOST"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        connect_timeout=5
    )

@app.get("/api/produtos")
def listar():
    with closing(conectar()) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, nome, preco FROM produtos ORDER BY id")
            produtos = [
                {"id": r[0], "nome": r[1], "preco": str(r[2])}
                for r in cur.fetchall()
            ]
    return jsonify(produtos)

@app.post("/api/produtos")
def cadastrar():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return jsonify(erro="Envie um objeto JSON."), 400
    nome = dados.get("nome")
    if not isinstance(nome, str) or not 1 <= len(nome.strip()) <= 100:
        return jsonify(erro="Nome deve ter de 1 a 100 caracteres."), 400
    try:
        preco = Decimal(str(dados.get("preco")))
        if not preco.is_finite() or not 0 <= preco <= Decimal("99999999.99"):
            raise ValueError()
        preco = preco.quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError):
        return jsonify(erro="Informe um preço válido e não negativo."), 400
    with closing(conectar()) as conn:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO produtos (nome, preco) VALUES (%s, %s) "
                    "RETURNING id", (nome.strip(), preco)
                )
                novo_id = cur.fetchone()[0]
    return jsonify(id=novo_id, nome=nome.strip(), preco=str(preco)), 201

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
