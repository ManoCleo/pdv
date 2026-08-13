from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import datetime, timedelta

# ================= BANCO DE DADOS =================
DB = "pdv.db"

app = Flask(__name__)

app.secret_key = "cstech-pdv"

app.permanent_session_lifetime = timedelta(days=30)

# ================= CONEXÃO =================
def conectar():

    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row

    return con


# ================= CRIAR TABELAS =================
def criar_tabelas():

    con = conectar()
    cur = con.cursor()

    # ================= USUÁRIOS =================
    cur.execute("""

        CREATE TABLE IF NOT EXISTS usuarios (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            usuario TEXT,
            senha TEXT

        )

    """)

    # ================= CLIENTES =================
    cur.execute("""

        CREATE TABLE IF NOT EXISTS clientes (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            nome TEXT,
            cpf TEXT,
            rg TEXT,
            telefone TEXT,

            cep TEXT,
            endereco TEXT,
            numero TEXT,
            bairro TEXT,
            cidade TEXT,
            estado TEXT

        )

    """)

    # ================= PRODUTOS =================
    cur.execute("""

        CREATE TABLE IF NOT EXISTS produtos (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            codigo TEXT,
            nome TEXT,

            valor_compra REAL,
            valor_venda REAL,

            estoque INTEGER

        )

    """)

    # ================= VENDAS =================
    cur.execute("""

        CREATE TABLE IF NOT EXISTS vendas (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            data TEXT,
            total REAL

        )

    """)

    # ================= ITENS VENDA =================
    cur.execute("""

        CREATE TABLE IF NOT EXISTS itens_venda (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            venda_id INTEGER,

            nome TEXT,
            qtd INTEGER,
            valor REAL

        )

    """)

    # ================= ORDENS DE SERVIÇO =================
    cur.execute("""

        CREATE TABLE IF NOT EXISTS os (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            cliente_id INTEGER,

            equipamento TEXT,
            marca TEXT,
            modelo TEXT,
            serie TEXT,

            defeito TEXT,
            observacao TEXT,
            laudo TEXT,
            interno TEXT,

            status TEXT,

            valor_servico REAL DEFAULT 0,
            valor_pecas REAL DEFAULT 0,
            valor_total REAL DEFAULT 0,
            valor_pago REAL DEFAULT 0,
            saldo_pendente REAL DEFAULT 0,

            data TEXT

        )

    """)

    # ================= PEÇAS DA O.S =================
    cur.execute("""

        CREATE TABLE IF NOT EXISTS os_pecas (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            os_id INTEGER,
            produto_id INTEGER,

            nome TEXT,
            qtd INTEGER,
            valor REAL

        )

    """)

    # ================= LOGIN PADRÃO =================
    cur.execute("SELECT * FROM usuarios")

    if not cur.fetchone():

        cur.execute("""

            INSERT INTO usuarios
            (usuario, senha)

            VALUES (?, ?)

        """, ("admin", "123"))

    # ================= FINANCEIRO =================
    cur.execute("""
        CREATE TABLE IF NOT EXISTS financeiro (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            data TEXT NOT NULL,

            tipo TEXT NOT NULL,

            categoria TEXT,

            descricao TEXT,

            forma_pagamento TEXT,

            valor REAL NOT NULL DEFAULT 0,

            observacao TEXT

        )
    """)

    con.commit()
    con.close()

# ================= PROTEÇÃO =================
def proteger():
    return "usuario" in session

# ================= LOGIN =================
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        usuario = request.form["usuario"]
        senha = request.form["senha"]

        con = conectar()

        user = con.execute("""

            SELECT * FROM usuarios

            WHERE usuario=? AND senha=?

        """, (

            usuario,
            senha

        )).fetchone()

        con.close()

        if user:

            session.permanent = True

            session["usuario"] = usuario

            return redirect("/")

        else:

            return render_template(
                "login.html",
                erro="Usuário ou senha inválidos"
            )

    return render_template("login.html")

# ================= LOGOUT =================
@app.route("/logout")
def logout():

    session.pop("usuario", None)

    return redirect("/login")


# ================= DASHBOARD =================
@app.route("/")
def dashboard():

    if not proteger():
        return redirect("/login")

    con = conectar()

    total_clientes = con.execute("""

        SELECT COUNT(*) as total
        FROM clientes

    """).fetchone()["total"]

    total_produtos = con.execute("""

        SELECT COUNT(*) as total
        FROM produtos

    """).fetchone()["total"]

    total_os = con.execute("""

        SELECT COUNT(*) as total
        FROM os

    """).fetchone()["total"]

    total_vendas = con.execute("""

        SELECT COUNT(*) as total
        FROM vendas

    """).fetchone()["total"]

    valor_vendas = con.execute("""

        SELECT SUM(total) as total
        FROM vendas

    """).fetchone()["total"] or 0

    # ================= STATUS O.S =================

    os_pronto = con.execute("""

        SELECT COUNT(*) as total

        FROM os

        WHERE status='PRONTO'

    """).fetchone()["total"]

    os_aprovado = con.execute("""

        SELECT COUNT(*) as total

        FROM os

        WHERE status='APROVADO'

    """).fetchone()["total"]

    os_reprovado = con.execute("""

        SELECT COUNT(*) as total

        FROM os

        WHERE status='REPROVADO'

    """).fetchone()["total"]

    os_aguardando = con.execute("""

        SELECT COUNT(*) as total

        FROM os

        WHERE status='AGUARDANDO APROVAÇÃO'

    """).fetchone()["total"]

    ultimas_vendas = con.execute("""

        SELECT *

        FROM vendas

        ORDER BY id DESC

        LIMIT 5

    """).fetchall()

    con.close()

    return render_template(

        "dashboard.html",

        total_clientes=total_clientes,
        total_produtos=total_produtos,
        total_os=total_os,
        total_vendas=total_vendas,
        valor_vendas=valor_vendas,

        os_pronto=os_pronto,
        os_aprovado=os_aprovado,
        os_reprovado=os_reprovado,
        os_aguardando=os_aguardando,

        ultimas_vendas=ultimas_vendas

    )
# ================= CLIENTES =================
@app.route("/clientes")
def clientes():

    if not proteger():
        return redirect("/login")

    busca = request.args.get("busca", "")

    con = conectar()

    if busca:

        lista = con.execute("""

            SELECT * FROM clientes

            WHERE nome LIKE ?

            ORDER BY nome

        """, (f"%{busca}%",)).fetchall()

    else:

        lista = con.execute("""

            SELECT * FROM clientes

            ORDER BY nome

        """).fetchall()

    con.close()

    return render_template(
        "clientes.html",
        clientes=lista,
        busca=busca
    )


# ================= NOVO CLIENTE =================
@app.route("/clientes/novo", methods=["GET", "POST"])
def novo_cliente():

    if not proteger():
        return redirect("/login")

    if request.method == "POST":

        nome = request.form["nome"].upper()
        cpf = request.form["cpf"]
        rg = request.form["rg"]
        telefone = request.form["telefone"]

        cep = request.form["cep"]

        endereco = request.form["endereco"].upper()
        numero = request.form["numero"]
        bairro = request.form["bairro"].upper()
        cidade = request.form["cidade"].upper()
        estado = request.form["estado"].upper()

        con = conectar()

        con.execute("""

            INSERT INTO clientes (

                nome,
                cpf,
                rg,
                telefone,

                cep,
                endereco,
                numero,
                bairro,
                cidade,
                estado

            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

        """, (

            nome,
            cpf,
            rg,
            telefone,

            cep,
            endereco,
            numero,
            bairro,
            cidade,
            estado

        ))

        con.commit()
        con.close()

        return redirect("/clientes")

    return render_template("clientes_form.html")


# ================= EDITAR CLIENTE =================
@app.route("/clientes/editar/<int:id>", methods=["GET", "POST"])
def editar_cliente(id):

    if not proteger():
        return redirect("/login")

    con = conectar()

    if request.method == "POST":

        nome = request.form["nome"].upper()
        cpf = request.form["cpf"]
        rg = request.form["rg"]
        telefone = request.form["telefone"]

        cep = request.form["cep"]

        endereco = request.form["endereco"].upper()
        numero = request.form["numero"]
        bairro = request.form["bairro"].upper()
        cidade = request.form["cidade"].upper()
        estado = request.form["estado"].upper()

        con.execute("""

            UPDATE clientes SET

                nome=?,
                cpf=?,
                rg=?,
                telefone=?,

                cep=?,
                endereco=?,
                numero=?,
                bairro=?,
                cidade=?,
                estado=?

            WHERE id=?

        """, (

            nome,
            cpf,
            rg,
            telefone,

            cep,
            endereco,
            numero,
            bairro,
            cidade,
            estado,

            id

        ))

        con.commit()
        con.close()

        return redirect("/clientes")

    cliente = con.execute("""

        SELECT * FROM clientes

        WHERE id=?

    """, (id,)).fetchone()

    con.close()

    return render_template(
        "clientes_form.html",
        cliente=cliente
    )


# ================= EXCLUIR CLIENTE =================
@app.route("/clientes/excluir/<int:id>")
def excluir_cliente(id):

    if not proteger():
        return redirect("/login")

    con = conectar()

    con.execute("""

        DELETE FROM clientes

        WHERE id=?

    """, (id,))

    con.commit()
    con.close()

    return redirect("/clientes")

# ================= PRODUTOS =================
@app.route("/produtos")
def produtos():

    if not proteger():
        return redirect("/login")

    busca = request.args.get("busca", "")

    con = conectar()

    if busca:

        lista = con.execute("""

            SELECT * FROM produtos

            WHERE nome LIKE ?

            ORDER BY id DESC

        """, (f"%{busca}%",)).fetchall()

    else:

        lista = con.execute("""

            SELECT * FROM produtos

            ORDER BY id DESC

        """).fetchall()

    con.close()

    return render_template(
        "produtos.html",
        produtos=lista,
        busca=busca
    )


# ================= NOVO PRODUTO =================
@app.route("/produtos/novo", methods=["GET", "POST"])
def novo_produto():

    if not proteger():
        return redirect("/login")

    if request.method == "POST":

        codigo = request.form["codigo"]
        nome = request.form["nome"].upper()

        valor_compra = float(
            request.form["valor_compra"].replace(",", ".")
        )

        valor_venda = float(
            request.form["valor_venda"].replace(",", ".")
        )

        estoque = int(request.form["estoque"])

        con = conectar()

        con.execute("""

            INSERT INTO produtos (

                codigo,
                nome,
                valor_compra,
                valor_venda,
                estoque

            )

            VALUES (?, ?, ?, ?, ?)

        """, (

            codigo,
            nome,
            valor_compra,
            valor_venda,
            estoque

        ))

        con.commit()
        con.close()

        return redirect("/produtos")

    return render_template("produtos_form.html")


# ================= EDITAR PRODUTO =================
@app.route("/produtos/editar/<int:id>", methods=["GET", "POST"])
def editar_produto(id):

    if not proteger():
        return redirect("/login")

    con = conectar()

    if request.method == "POST":

        con.execute("""

            UPDATE produtos SET

                codigo=?,
                nome=?,
                valor_compra=?,
                valor_venda=?,
                estoque=?

            WHERE id=?

        """, (

            request.form["codigo"],

            request.form["nome"].upper(),

            float(
                request.form["valor_compra"]
                .replace(",", ".")
            ),

            float(
                request.form["valor_venda"]
                .replace(",", ".")
            ),

            int(request.form["estoque"]),

            id

        ))

        con.commit()
        con.close()

        return redirect("/produtos")

    produto = con.execute("""

        SELECT * FROM produtos

        WHERE id=?

    """, (id,)).fetchone()

    con.close()

    return render_template(
        "produtos_form.html",
        produto=produto
    )


# ================= EXCLUIR PRODUTO =================
@app.route("/produtos/excluir/<int:id>")
def excluir_produto(id):

    if not proteger():
        return redirect("/login")

    con = conectar()

    con.execute("""

        DELETE FROM produtos

        WHERE id=?

    """, (id,))

    con.commit()
    con.close()

    return redirect("/produtos")


# ================= CAIXA =================
@app.route("/caixa", methods=["GET", "POST"])
def caixa():

    if not proteger():
        return redirect("/login")

    if "carrinho" not in session:
        session["carrinho"] = []

    if request.method == "POST":

        termo = request.form["busca"]

        con = conectar()

        produto = con.execute("""

            SELECT * FROM produtos

            WHERE nome LIKE ?
            OR codigo LIKE ?

        """, (

            f"%{termo}%",
            f"%{termo}%"

        )).fetchone()

        con.close()

        if produto:

            encontrado = False

            for item in session["carrinho"]:

                if item["id"] == produto["id"]:

                    item["qtd"] += 1
                    encontrado = True

                    break

            if not encontrado:

                session["carrinho"].append({

                    "id": produto["id"],
                    "codigo": produto["codigo"],
                    "nome": produto["nome"],
                    "valor": produto["valor_venda"],
                    "qtd": 1

                })

            session.modified = True

    total = sum(
        item["valor"] * item["qtd"]
        for item in session["carrinho"]
    )

    return render_template(
        "caixa.html",
        carrinho=session["carrinho"],
        total=total
    )

# ================= AUMENTAR QTD =================
@app.route("/caixa/aumentar/<int:id>")
def aumentar_qtd(id):

    if "carrinho" in session:

        for item in session["carrinho"]:

            if item["id"] == id:

                item["qtd"] += 1
                break

        session.modified = True

    return redirect("/caixa")


# ================= DIMINUIR QTD =================
@app.route("/caixa/diminuir/<int:id>")
def diminuir_qtd(id):

    if "carrinho" in session:

        for item in session["carrinho"]:

            if item["id"] == id:

                item["qtd"] -= 1

                if item["qtd"] <= 0:
                    session["carrinho"].remove(item)

                break

        session.modified = True

    return redirect("/caixa")


# ================= REMOVER ITEM =================
@app.route("/caixa/remover/<int:id>")
def remover_item(id):

    if "carrinho" in session:

        session["carrinho"] = [

            item for item in session["carrinho"]
            if item["id"] != id

        ]

        session.modified = True

    return redirect("/caixa")


# ================= CANCELAR VENDA =================
@app.route("/caixa/cancelar")
def cancelar_venda():

    session["carrinho"] = []

    return redirect("/caixa")


# ================= FINALIZAR VENDA =================
@app.route("/finalizar", methods=["POST"])
def finalizar():

    if not proteger():
        return redirect("/login")

    carrinho = session.get("carrinho", [])

    if not carrinho:
        return redirect("/caixa")

    total = sum(
        item["valor"] * item["qtd"]
        for item in carrinho
    )

    con = conectar()
    cur = con.cursor()

    # SALVA VENDA
    cur.execute("""

        INSERT INTO vendas
        (data, total)

        VALUES (?, ?)

    """, (

        datetime.now().strftime("%d/%m/%Y %H:%M"),
        total

    ))

    venda_id = cur.lastrowid

    # SALVA ITENS
    for item in carrinho:

        cur.execute("""

            INSERT INTO itens_venda
            (venda_id, nome, qtd, valor)

            VALUES (?, ?, ?, ?)

        """, (

            venda_id,
            item["nome"],
            item["qtd"],
            item["valor"]

        ))

        # BAIXA ESTOQUE
        cur.execute("""

            UPDATE produtos

            SET estoque = estoque - ?

            WHERE id=?

        """, (

            item["qtd"],
            item["id"]

        ))

    con.commit()
    con.close()

    session["carrinho"] = []

    return redirect("/caixa")


# ================= LISTA O.S =================
@app.route("/os")
def lista_os():

    if not proteger():
        return redirect("/login")

    busca = request.args.get("busca", "")

    con = conectar()

    if busca:

        lista = con.execute("""

            SELECT
                os.*,
                clientes.nome as cliente_nome,
                clientes.telefone as telefone

            FROM os

            LEFT JOIN clientes
            ON clientes.id = os.cliente_id

            WHERE clientes.nome LIKE ?

            ORDER BY os.id DESC

        """, (f"%{busca}%",)).fetchall()

    else:

        lista = con.execute("""

            SELECT
                os.*,
                clientes.nome as cliente_nome,
                clientes.telefone as telefone

            FROM os

            LEFT JOIN clientes
            ON clientes.id = os.cliente_id

            ORDER BY os.id DESC

        """).fetchall()

    con.close()

    return render_template(
        "os.html",
        lista=lista,
        busca=busca
    )

# ================= PAGAMENTOS O.S =================
@app.route("/os/pagamento/<int:id>", methods=["GET", "POST"])
def pagamento_os(id):

    if not proteger():
        return redirect("/login")

    con = conectar()

    ordem = con.execute("""

        SELECT * FROM os
        WHERE id=?

    """, (id,)).fetchone()

    if request.method == "POST":

        valor = float(
            request.form["valor"]
            .replace(",", ".")
        )

        novo_pago = ordem["valor_pago"] + valor

        saldo = ordem["valor_total"] - novo_pago

        con.execute("""

            UPDATE os SET

                valor_pago=?,
                saldo_pendente=?

            WHERE id=?

        """, (

            novo_pago,
            saldo,
            id

        ))

        con.commit()
        con.close()

        return redirect(f"/os/editar/{id}")

    con.close()

    return render_template(
        "pagamento_os.html",
        os=ordem
    )
# ================= NOVA O.S =================
@app.route("/os/nova/<int:cliente_id>", methods=["GET", "POST"])
def nova_os(cliente_id):

    if not proteger():
        return redirect("/login")

    con = conectar()

    cliente = con.execute("""

        SELECT * FROM clientes
        WHERE id=?

    """, (cliente_id,)).fetchone()

    if not cliente:

        con.close()
        return redirect("/clientes")

    if request.method == "POST":

        equipamento = request.form["equipamento"].upper()
        marca = request.form["marca"].upper()
        modelo = request.form["modelo"].upper()
        serie = request.form["serie"].upper()

        defeito = request.form["defeito"].upper()
        observacao = request.form["observacao"].upper()
        laudo = request.form.get(
            "laudo",
            ""
        ).upper()
        interno = request.form.get(
            "interno",
            ""
        ).upper()

        status = request.form["status"]

        valor_servico = float(
            request.form["valor_servico"]
            .replace(",", ".")
        )

        valor_pago = float(
            request.form.get(
                "valor_pago",
                "0"
            ).replace(",", ".")
        )

        valor_total = valor_servico

        saldo_pendente = valor_total - valor_pago

        con.execute("""

            INSERT INTO os (

                cliente_id,

                equipamento,
                marca,
                modelo,
                serie,

                defeito,
                observacao,
                laudo,
                interno,

                status,

                valor_servico,
                valor_total,
                valor_pago,
                saldo_pendente,

                data

            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

        """, (

            cliente_id,

            equipamento,
            marca,
            modelo,
            serie,

            defeito,
            observacao,
            laudo,
            interno,

            status,

            valor_servico,
            valor_total,
            valor_pago,
            saldo_pendente,

            datetime.now().strftime("%d/%m/%Y %H:%M")

        ))

        con.commit()
        con.close()

        return redirect("/os")

    con.close()

    return render_template(
        "os_form.html",
        cliente=cliente
    )
@app.route("/os/editar/<int:id>", methods=["GET", "POST"])
def editar_os(id):
    if not proteger():
        return redirect("/login")

    con = conectar()

    ordem = con.execute("""
        SELECT * FROM os
        WHERE id=?
    """, (id,)).fetchone()

    if not ordem:
        con.close()
        return redirect("/os")

    cliente = con.execute("""
        SELECT * FROM clientes
        WHERE id=?
    """, (ordem["cliente_id"],)).fetchone()

    if request.method == "POST":
        valor_servico = float(
            request.form.get("valor_servico", "0").replace(",", ".")
        )

        valor_pago = float(
            request.form.get("valor_pago", "0").replace(",", ".")
        )

        valor_pecas = ordem["valor_pecas"] or 0

        valor_total = valor_servico + valor_pecas
        saldo_pendente = valor_total - valor_pago

        con.execute("""
            UPDATE os SET
                equipamento=?,
                marca=?,
                modelo=?,
                serie=?,
                defeito=?,
                observacao=?,
                laudo=?,
                interno=?,
                status=?,
                valor_servico=?,
                valor_total=?,
                valor_pago=?,
                saldo_pendente=?
            WHERE id=?
        """, (
            request.form.get("equipamento", "").upper(),
            request.form.get("marca", "").upper(),
            request.form.get("modelo", "").upper(),
            request.form.get("serie", "").upper(),
            request.form.get("defeito", "").upper(),
            request.form.get("observacao", "").upper(),
            request.form.get("laudo", "").upper(),
            request.form.get("interno", "").upper(),
            request.form.get("status", "ORÇAMENTO"),
            valor_servico,
            valor_total,
            valor_pago,
            saldo_pendente,
            id
        ))

        con.commit()
        con.close()
        return redirect("/os")

    con.close()

    return render_template(
        "os_form.html",
        os=ordem,
        cliente=cliente
    )

# ================= ADICIONAR PEÇA =================
@app.route("/os/peca/<int:id>", methods=["GET", "POST"])
def adicionar_peca(id):

    if not proteger():
        return redirect("/login")

    con = conectar()

    ordem = con.execute("""

        SELECT * FROM os
        WHERE id=?

    """, (id,)).fetchone()

    produtos = con.execute("""

        SELECT *
        FROM produtos
        ORDER BY nome

    """).fetchall()

    if request.method == "POST":

        produto_id = request.form["produto_id"]

        qtd = int(request.form["qtd"])

        produto = con.execute("""

            SELECT * FROM produtos
            WHERE id=?

        """, (produto_id,)).fetchone()

        valor = produto["valor_venda"]

        con.execute("""

            INSERT INTO os_pecas (

                os_id,
                produto_id,
                nome,
                qtd,
                valor

            )

            VALUES (?, ?, ?, ?, ?)

        """, (

            id,
            produto_id,
            produto["nome"],
            qtd,
            valor

        ))

        # BAIXA ESTOQUE
        con.execute("""

            UPDATE produtos

            SET estoque = estoque - ?

            WHERE id=?

        """, (

            qtd,
            produto_id

        ))

        total_pecas = con.execute("""

            SELECT SUM(valor * qtd) as total

            FROM os_pecas

            WHERE os_id=?

        """, (id,)).fetchone()["total"] or 0

        novo_total = ordem["valor_servico"] + total_pecas

        saldo = novo_total - ordem["valor_pago"]

        con.execute("""

            UPDATE os SET

                valor_pecas=?,
                valor_total=?,
                saldo_pendente=?

            WHERE id=?

        """, (

            total_pecas,
            novo_total,
            saldo,
            id

        ))

        con.commit()
        con.close()

        return redirect(f"/os/editar/{id}")

    pecas = con.execute("""

        SELECT *
        FROM os_pecas

        WHERE os_id=?

    """, (id,)).fetchall()

    con.close()

    return render_template(

        "os_pecas.html",

        os=ordem,
        produtos=produtos,
        pecas=pecas

    )

# ================= FINANCEIRO =================
@app.route("/financeiro", methods=["GET", "POST"])
def financeiro():

    if not proteger():
        return redirect("/login")

    con = conectar()

    # =========================================================
    # CADASTRAR ENTRADA OU SAÍDA
    # =========================================================
    if request.method == "POST":

        data = request.form.get("data", "").strip()

        tipo = request.form.get("tipo", "").strip().upper()

        categoria = request.form.get(
            "categoria",
            ""
        ).strip().upper()

        descricao = request.form.get(
            "descricao",
            ""
        ).strip().upper()

        forma_pagamento = request.form.get(
            "forma_pagamento",
            ""
        ).strip().upper()

        observacao = request.form.get(
            "observacao",
            ""
        ).strip().upper()

        valor_texto = request.form.get(
            "valor",
            "0"
        ).strip()

        try:

            valor = float(
                valor_texto.replace(".", "").replace(",", ".")
            )

        except ValueError:

            valor = 0

        # Se não informou data, usa a data atual
        if not data:

            data = datetime.now().strftime("%Y-%m-%d")

        # Segurança
        if tipo not in ["ENTRADA", "SAIDA"]:

            con.close()

            return redirect("/financeiro")

        if valor <= 0:

            con.close()

            return redirect("/financeiro")

        # =====================================================
        # SALVAR LANÇAMENTO
        # =====================================================
        con.execute("""
            INSERT INTO financeiro (

                data,
                tipo,
                categoria,
                descricao,
                forma_pagamento,
                valor,
                observacao

            )

            VALUES (?, ?, ?, ?, ?, ?, ?)

        """, (

            data,
            tipo,
            categoria,
            descricao,
            forma_pagamento,
            valor,
            observacao

        ))

        con.commit()

        con.close()

        return redirect("/financeiro")


    # =========================================================
    # FILTROS
    # =========================================================

    periodo = request.args.get(
        "periodo",
        "mes"
    )

    data_inicio = request.args.get(
        "data_inicio",
        ""
    )

    data_fim = request.args.get(
        "data_fim",
        ""
    )

    categoria_filtro = request.args.get(
        "categoria",
        ""
    )

    tipo_filtro = request.args.get(
        "tipo",
        ""
    )


    # =========================================================
    # PERÍODO ATUAL
    # =========================================================

    hoje = datetime.now()

    if periodo == "hoje":

        data_inicio = hoje.strftime("%Y-%m-%d")

        data_fim = hoje.strftime("%Y-%m-%d")


    elif periodo == "semana":

        inicio_semana = hoje - timedelta(
            days=hoje.weekday()
        )

        fim_semana = inicio_semana + timedelta(
            days=6
        )

        data_inicio = inicio_semana.strftime(
            "%Y-%m-%d"
        )

        data_fim = fim_semana.strftime(
            "%Y-%m-%d"
        )


    elif periodo == "mes":

        data_inicio = hoje.replace(
            day=1
        ).strftime("%Y-%m-%d")

        if hoje.month == 12:

            proximo_mes = hoje.replace(
                year=hoje.year + 1,
                month=1,
                day=1
            )

        else:

            proximo_mes = hoje.replace(
                month=hoje.month + 1,
                day=1
            )

        ultimo_dia = proximo_mes - timedelta(
            days=1
        )

        data_fim = ultimo_dia.strftime(
            "%Y-%m-%d"
        )


    elif periodo == "ano":

        data_inicio = f"{hoje.year}-01-01"

        data_fim = f"{hoje.year}-12-31"


    # =========================================================
    # CONSULTA PRINCIPAL
    # =========================================================

    filtros = []

    parametros = []


    if data_inicio:

        filtros.append(
            "data >= ?"
        )

        parametros.append(
            data_inicio
        )


    if data_fim:

        filtros.append(
            "data <= ?"
        )

        parametros.append(
            data_fim
        )


    if categoria_filtro:

        filtros.append(
            "categoria = ?"
        )

        parametros.append(
            categoria_filtro
        )


    if tipo_filtro in ["ENTRADA", "SAIDA"]:

        filtros.append(
            "tipo = ?"
        )

        parametros.append(
            tipo_filtro
        )


    where = ""

    if filtros:

        where = "WHERE " + " AND ".join(
            filtros
        )


    # =========================================================
    # LANÇAMENTOS
    # =========================================================

    lancamentos = con.execute(f"""
        SELECT *

        FROM financeiro

        {where}

        ORDER BY data DESC, id DESC

    """, parametros).fetchall()


    # =========================================================
    # TOTAL DE ENTRADAS
    # =========================================================

    entrada_resultado = con.execute(f"""

        SELECT COALESCE(
            SUM(valor),
            0
        ) AS total

        FROM financeiro

        {where}

        AND tipo = 'ENTRADA'

    """ if where else """

        SELECT COALESCE(
            SUM(valor),
            0
        ) AS total

        FROM financeiro

        WHERE tipo = 'ENTRADA'

    """, parametros).fetchone()


    total_entradas = entrada_resultado["total"] or 0


    # =========================================================
    # TOTAL DE SAÍDAS
    # =========================================================

    saida_resultado = con.execute(f"""

        SELECT COALESCE(
            SUM(valor),
            0
        ) AS total

        FROM financeiro

        {where}

        AND tipo = 'SAIDA'

    """ if where else """

        SELECT COALESCE(
            SUM(valor),
            0
        ) AS total

        FROM financeiro

        WHERE tipo = 'SAIDA'

    """, parametros).fetchone()


    total_saidas = saida_resultado["total"] or 0


    # =========================================================
    # SALDO
    # =========================================================

    saldo = total_entradas - total_saidas


    # =========================================================
    # CATEGORIAS
    # =========================================================

    categorias = con.execute("""
        SELECT DISTINCT categoria

        FROM financeiro

        WHERE categoria IS NOT NULL

        AND categoria != ''

        ORDER BY categoria

    """).fetchall()


    # =========================================================
    # RESUMO POR CATEGORIA
    # =========================================================

    resumo_categorias = con.execute(f"""

        SELECT

            categoria,

            tipo,

            SUM(valor) AS total

        FROM financeiro

        {where}

        GROUP BY categoria, tipo

        ORDER BY total DESC

    """, parametros).fetchall()


    # =========================================================
    # RESUMO POR FORMA DE PAGAMENTO
    # =========================================================

    resumo_pagamentos = con.execute(f"""

        SELECT

            forma_pagamento,

            tipo,

            SUM(valor) AS total

        FROM financeiro

        {where}

        GROUP BY forma_pagamento, tipo

        ORDER BY total DESC

    """, parametros).fetchall()


    # =========================================================
    # ÚLTIMOS LANÇAMENTOS
    # =========================================================

    ultimos = con.execute("""
        SELECT *

        FROM financeiro

        ORDER BY id DESC

        LIMIT 10

    """).fetchall()


    con.close()


    # =========================================================
    # RENDERIZAÇÃO
    # =========================================================

    return render_template(

        "financeiro.html",

        lancamentos=lancamentos,

        ultimos=ultimos,

        total_entradas=total_entradas,

        total_saidas=total_saidas,

        saldo=saldo,

        categorias=categorias,

        resumo_categorias=resumo_categorias,

        resumo_pagamentos=resumo_pagamentos,

        periodo=periodo,

        data_inicio=data_inicio,

        data_fim=data_fim,

        categoria_filtro=categoria_filtro,

        tipo_filtro=tipo_filtro

    )


# ============================================================
# EDITAR LANÇAMENTO FINANCEIRO
# ============================================================

@app.route(
    "/financeiro/editar/<int:id>",
    methods=["GET", "POST"]
)
def editar_financeiro(id):

    if not proteger():
        return redirect("/login")

    con = conectar()

    lancamento = con.execute("""
        SELECT *

        FROM financeiro

        WHERE id=?

    """, (id,)).fetchone()


    if not lancamento:

        con.close()

        return redirect("/financeiro")


    if request.method == "POST":

        data = request.form.get(
            "data",
            ""
        )

        tipo = request.form.get(
            "tipo",
            ""
        ).upper()

        categoria = request.form.get(
            "categoria",
            ""
        ).upper()

        descricao = request.form.get(
            "descricao",
            ""
        ).upper()

        forma_pagamento = request.form.get(
            "forma_pagamento",
            ""
        ).upper()

        observacao = request.form.get(
            "observacao",
            ""
        ).upper()


        try:

            valor = float(
                request.form.get(
                    "valor",
                    "0"
                ).replace(
                    ".",
                    ""
                ).replace(
                    ",",
                    "."
                )
            )

        except ValueError:

            valor = 0


        con.execute("""
            UPDATE financeiro

            SET

                data=?,

                tipo=?,

                categoria=?,

                descricao=?,

                forma_pagamento=?,

                valor=?,

                observacao=?

            WHERE id=?

        """, (

            data,

            tipo,

            categoria,

            descricao,

            forma_pagamento,

            valor,

            observacao,

            id

        ))


        con.commit()

        con.close()

        return redirect("/financeiro")


    con.close()


    return render_template(

        "financeiro_editar.html",

        lancamento=lancamento

    )

# ============================================================
# EXCLUIR LANÇAMENTO FINANCEIRO
# ============================================================

@app.route(
    "/financeiro/excluir/<int:id>"
)
def excluir_financeiro(id):

    if not proteger():
        return redirect("/login")


    con = conectar()


    con.execute("""
        DELETE FROM financeiro

        WHERE id=?

    """, (id,))


    con.commit()

    con.close()


    return redirect("/financeiro")
# ================= START =================

if __name__ == "__main__":

    criar_tabelas()

    app.run(
        debug=True,
        host="0.0.0.0",
        port=5000
    )







