from flask import Blueprint, jsonify, request
from app.database import get_connection

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.get("/servicos")
def listar_servicos():
    categoria = request.args.get("categoria", "").strip()
    sql = "SELECT id, nome, categoria, preco_base, ativo FROM servicos WHERE ativo = 1"
    params = []

    if categoria:
        sql += " AND LOWER(categoria) = LOWER(?)"
        params.append(categoria)

    sql += " ORDER BY id DESC"

    with get_connection() as conn:
        rows = conn.execute(sql, params).fetchall()

    return jsonify([dict(r) for r in rows]), 200


@api_bp.post("/servicos")
def criar_servico():
    dados = request.get_json(silent=True) or {}
    nome = str(dados.get("nome", "")).strip()
    categoria = str(dados.get("categoria", "")).strip()
    preco_base = dados.get("preco_base")

    if not nome or not categoria:
        return jsonify({"erro": "Campos 'nome' e 'categoria' são obrigatórios."}), 400

    try:
        preco_valor = float(preco_base)
        if preco_valor < 0:
            raise ValueError()
    except (TypeError, ValueError):
        return jsonify({"erro": "'preco_base' deve ser um número igual ou maior que 0."}), 400

    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO servicos (nome, categoria, preco_base) VALUES (?, ?, ?)",
            (nome, categoria, preco_valor),
        )
        conn.commit()
        servico_id = cursor.lastrowid
        row = conn.execute(
            "SELECT id, nome, categoria, preco_base, ativo FROM servicos WHERE id = ?",
            (servico_id,),
        ).fetchone()

    return jsonify(dict(row)), 201


@api_bp.post("/orcamentos")
def criar_orcamento():
    dados = request.get_json(silent=True) or {}
    servico_id = dados.get("servico_id")
    cliente_nome = str(dados.get("cliente_nome", "")).strip()
    cliente_contato = str(dados.get("cliente_contato", "")).strip()
    observacoes = str(dados.get("observacoes", "")).strip()

    try:
        quantidade = int(dados.get("quantidade", 0))
        servico_id_int = int(servico_id)
    except (TypeError, ValueError):
        return jsonify({"erro": "'servico_id' e 'quantidade' devem ser inteiros válidos."}), 400

    if not cliente_nome or not cliente_contato or quantidade <= 0:
        return jsonify({"erro": "Informe 'cliente_nome', 'cliente_contato' e 'quantidade' > 0."}), 400

    with get_connection() as conn:
        servico = conn.execute(
            "SELECT id, preco_base FROM servicos WHERE id = ? AND ativo = 1",
            (servico_id_int,),
        ).fetchone()

        if not servico:
            return jsonify({"erro": "Serviço não encontrado ou inativo."}), 404

        cursor = conn.execute(
            """
            INSERT INTO orcamentos (servico_id, cliente_nome, cliente_contato, quantidade, observacoes)
            VALUES (?, ?, ?, ?, ?)
            """,
            (servico_id_int, cliente_nome, cliente_contato, quantidade, observacoes),
        )
        conn.commit()
        orc_id = cursor.lastrowid
        estimativa_total = round(float(servico["preco_base"]) * quantidade, 2)

    return jsonify({
        "id": orc_id,
        "servico_id": servico_id_int,
        "quantidade": quantidade,
        "estimativa_total": estimativa_total,
        "status": "pendente",
    }), 201


@api_bp.get("/orcamentos")
def listar_orcamentos():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT o.id, o.servico_id, s.nome AS servico_nome, o.cliente_nome,
                   o.cliente_contato, o.quantidade, o.status, o.criado_em,
                   ROUND(s.preco_base * o.quantidade, 2) AS estimativa_total
            FROM orcamentos o
            JOIN servicos s ON s.id = o.servico_id
            ORDER BY o.id DESC
        """).fetchall()

    return jsonify([dict(r) for r in rows]), 200