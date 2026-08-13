# 🛒 Sistema de Ponto de Venda (PDV)

Este é um sistema robusto de Ponto de Venda (PDV) desenvolvido para gerenciamento eficiente de vendas, controle de estoque físico e fluxo de caixa de estabelecimentos comerciais. O projeto simula cenários reais de mercado, focando em persistência de dados segura e regras de negócio consolidadas.

## 🚀 Tecnologias Utilizadas

O ecossistema do projeto foi construído utilizando tecnologias modernas e amplamente demandadas pelo mercado de desenvolvimento de software:

* **Back-end:** Python (v3.x) com o micro-framework Flask.
* **Banco de Dados:** SQLite para armazenamento relacional leve e veloz.
* **Arquitetura:** Padrão MVC (Model-View-Controller) para separação clara de responsabilidades.
* **Segurança:** Sessões criptografadas no servidor utilizando `app.secret_key`.

## 🛠️ Funcionalidades do Sistema

* **Autenticação Segura:** Sistema de login para operadores do caixa e gerentes.
* **Controle de Estoque:** Cadastro, atualização e baixa automática de mercadorias no momento da venda.
* **Faturamento em Tempo Real:** Cálculo instantâneo do total da compra, troco e métodos de pagamento.
* **Histórico de Transações:** Registro definitivo de vendas para auditoria do fluxo de caixa.

## 📦 Como Executar o Projeto Localmente

Para rodar e testar este ambiente de Back-end na sua máquina, siga os passos abaixo:

1. **Clone o repositório:**
   ```bash
   git clone https://github.com
   ```

2. **Crie e ative um ambiente virtual (Opcional, mas recomendado):**
   ```bash
   python -m venv .venv
   # No Windows:
   .venv\Scripts\activate
   ```

3. **Instale as dependências necessárias:**
   ```bash
   pip install flask
   ```

4. **Inicie o servidor de desenvolvimento:**
   ```bash
   python app.py
   ```

5. **Acesse no seu navegador:**
   Abra o endereço `http://127.0.0`

## 👨‍💻 Autor

Desenvolvido por **Cleo Souza** (ManoCleo).  
Conecte-se comigo no [LinkedIn](https://linkedin.com) para oportunidades profissionais!
