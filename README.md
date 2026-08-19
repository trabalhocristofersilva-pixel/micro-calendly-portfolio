# 📅 Micro-Calendly

Plataforma full-stack de agendamento online criada para facilitar a reserva de horários de forma simples, rápida e segura.

O Micro-Calendly é um projeto de portfólio inspirado no conceito de plataformas como Calendly, permitindo que usuários criem uma agenda pública e compartilhem um link para que outras pessoas possam reservar horários disponíveis.

---

## 📸 Demonstração

### 🔑 Tela de Autenticação

![Tela de Login](docs/login.png)

Cadastro e autenticação de usuários.

---

### 📊 Painel de Controle

![Dashboard](docs/dashboard.png)

Dashboard para visualizar e gerenciar os agendamentos.

---

### 📆 Página Pública de Agendamento

![Página de Agendamento](docs/agendamento.png)

Página pública onde clientes podem escolher um horário disponível e realizar uma reserva sem precisar criar uma conta.

---

### ⚡ Documentação da API

![Swagger UI](docs/swagger.png)

Documentação interativa dos endpoints da API através do Swagger UI.

---

# 🛠️ Tecnologias Utilizadas

## Backend

- Python
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- Uvicorn
- Argon2

## Frontend

- React
- Vite
- JavaScript
- CSS

## API

- REST API
- Swagger UI
- Fetch API

## Segurança

- Hash de senhas com Argon2
- Cookies de sessão HttpOnly
- Proteção CSRF
- CORS configurado
- Rate Limiting
- Validação de dados
- Headers de segurança
- Controle de acesso
- Proteção contra conflitos de agendamento
- Variáveis de ambiente

## E-mail

- Resend — integração opcional
- Modo de demonstração sem necessidade de API Key

---

# ✨ Funcionalidades

- [x] Cadastro de usuários
- [x] Login
- [x] Logout
- [x] Sessão segura
- [x] Criação de link público
- [x] Página pública de agendamento
- [x] Criação de reservas
- [x] Visualização de agendamentos
- [x] Cancelamento de reservas
- [x] Prevenção de horários conflitantes
- [x] Validação de dados
- [x] Rate limiting
- [x] Proteção CSRF
- [x] CORS
- [x] Confirmação de agendamento
- [x] Documentação automática da API
- [x] Integração opcional com Resend

---

# 🏗️ Arquitetura

```text
                    ┌─────────────────────┐
                    │      Usuário        │
                    │     Navegador       │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │    React + Vite     │
                    │      Frontend       │
                    └──────────┬──────────┘
                               │
                            HTTP/API
                               │
                               ▼
                    ┌─────────────────────┐
                    │   FastAPI + Python  │
                    │       Backend       │
                    └──────────┬──────────┘
                               │
                     ┌─────────┴─────────┐
                     ▼                   ▼
              ┌─────────────┐     ┌─────────────┐
              │   SQLite    │     │   Resend    │
              │  Database   │     │  (opcional) │
              └─────────────┘     └─────────────┘
              # 📁 Estrutura do Projeto

```text
micro-calendly/
│
├── backend/
│   ├── app/
│   ├── .env.example
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   ├── .env.example
│   └── package.json
│
├── docs/
│   ├── login.png
│   ├── dashboard.png
│   ├── agendamento.png
│   ├── swagger.png
│   └── Design_System_Micro_Calendly.pdf
│
├── .gitignore
├── README.md
└── GUIA_PASSO_A_PASSO.md
git clone https://github.com/trabalhocristofersilva-pixel/micro-calendly.git
### 2. Configurar o Backend

```bash
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

### 3. Configurar o ambiente
Crie uma cópia de `.env.example` e renomeie para `.env`. Configure as variáveis necessárias.

> ⚠️ O arquivo `.env` não deve ser enviado para o GitHub.

### 4. Executar o Backend
Dentro de `backend`:
```bash
uvicorn app.main:app --reload

