from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import os
from datetime import datetime

def gerar_cupom(carrinho, total, pagamento):
    nome_arquivo = f"cupom_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
    caminho = os.path.join("../static", "cupons", nome_arquivo)

    c = canvas.Canvas(caminho, pagesize=A4)
    largura, altura = A4

    y = altura - 50
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(largura / 2, y, "CS TECH PDV")

    y -= 30
    c.setFont("Helvetica", 10)

    for item in carrinho:
        texto = f"{item['nome']}  x{item['qtd']}  R$ {item['valor'] * item['qtd']:.2f}"
        c.drawString(50, y, texto)
        y -= 15

    y -= 20
    c.drawString(50, y, f"TOTAL: R$ {total:.2f}")
    y -= 15
    c.drawString(50, y, f"Pagamento: {pagamento}")

    c.save()
    return caminho
