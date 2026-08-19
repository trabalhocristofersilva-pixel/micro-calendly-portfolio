# Guia passo a passo — Micro-Calendly

## 1. Preparar a pasta
1. Crie uma pasta `micro-calendly` na Área de Trabalho.
2. Extraia o ZIP dentro dela.
3. Abra `micro-calendly` no VS Code.

Estrutura esperada:
```
micro-calendly/
├── backend/
├── frontend/
├── .gitignore
├── README.md
└── GUIA_PASSO_A_PASSO.md
```

## 2. Backend
Abra Terminal > New Terminal no VS Code.

```powershell
cd backend
py --version
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Se o PowerShell bloquear a ativação, use um terminal CMD no VS Code e:
```cmd
.venv\Scripts\activate.bat
```

## 3. Arquivo de ambiente
Copie `backend/.env.example` para `backend/.env`.

A versão de portfólio não precisa de chave de API.

## 4. Rodar backend
Com `.venv` ativo:
```powershell
uvicorn app.main:app --reload
```
Teste:
`http://127.0.0.1:8000/api/health`

## 5. Rodar frontend
Abra outro terminal:
```powershell
cd frontend
npm install
npm run dev
```
Abra o endereço mostrado pelo Vite, normalmente `http://localhost:5173`.

## 6. Testar
1. Crie uma conta.
2. Entre no dashboard.
3. Copie o link público.
4. Abra o link em uma janela anônima.
5. Faça uma reserva.
6. Volte ao dashboard e confira a reserva.
7. Tente reservar o mesmo horário novamente: deve ser recusado.
8. Cancele a reserva no dashboard.

## 7. E-mail
Sem chave: o sistema usa uma confirmação de demonstração no dashboard.
Para e-mail real, configure `RESEND_API_KEY` e `EMAIL_FROM` no `.env`.

## 8. GitHub
Nunca publique `.env` ou `.venv`.
O `.gitignore` já inclui ambos.
