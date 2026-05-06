# 🌿 KUVUNA – MVP v1

Plataforma agrícola para pequenos agricultores angolanos.
**Stack:** Python · Flask · SQLite/PostgreSQL · WhatsApp Bot

---

## 📁 Estrutura do Projecto

```
kuvuna/
├── app.py                  ← Entry point Flask (app factory)
├── config.py               ← Configurações e variáveis de ambiente
├── models.py               ← Modelos da base de dados (SQLAlchemy)
├── requirements.txt
├── .env.example            ← Template de variáveis de ambiente
│
├── routes/
│   ├── whatsapp.py         ← Webhook WhatsApp (Twilio / Meta Cloud)
│   └── admin.py            ← Dashboard admin + API de métricas
│
├── services/
│   ├── bot.py              ← Máquina de estados do bot WhatsApp
│   ├── advisory.py         ← Módulo 2: Aconselhamento agrícola
│   └── credit.py           ← Módulo 3: Simulação de crédito
│
└── templates/
    └── admin/
        └── dashboard.html  ← Dashboard visual de métricas
```

---

## 🚀 Instalação e Execução Local

```bash
# 1. Clonar / descompactar o projecto
cd kuvuna

# 2. Criar ambiente virtual (recomendado)
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows

# 3. Instalar dependências
pip install -r requirements.txt

# 4. Configurar variáveis de ambiente
cp .env.example .env
# Editar .env com as suas credenciais

# 5. Executar
python app.py
# → http://localhost:5000
```

---

## 🔗 Endpoints Disponíveis

| Rota | Método | Descrição |
|------|--------|-----------|
| `/` | GET | Info da API |
| `/health` | GET | Health check |
| `/whatsapp/webhook` | POST | Webhook do WhatsApp (Twilio) |
| `/whatsapp/test?telefone=+244x&msg=1` | GET | Testar bot sem WhatsApp |
| `/admin/?token=kuvuna-admin-2024` | GET | Dashboard admin |
| `/admin/api/metricas?token=...` | GET | Métricas JSON |
| `/admin/api/agricultores?token=...` | GET | Lista agricultores JSON |
| `/admin/api/produtos?token=...` | GET | Lista produtos JSON |

---

## 📱 Fluxo WhatsApp

O agricultor envia **"Olá"** e recebe o menu automático:

```
1 - Cadastro
2 - Aconselhamento
3 - Crédito
4 - Vender Produto
5 - Ver Mercado
```

- Enviar **"menu"** ou **"0"** a qualquer momento volta ao menu.
- Timeout de **2 minutos** de inactividade faz reset automático.

---

## 💰 Fórmula de Crédito

```
score   = (área_ha × 10) + peso_cultura
crédito = score × 1000 Kz

Pesos:  milho=20 | soja=25 | feijão=15

Exemplo: 3 ha milho → score=50 → 50.000 Kz
```

---

## 📊 Métricas de Validação (MVP)

O sistema regista automaticamente:
- Nº de agricultores cadastrados
- Nº que simulam crédito
- Nº que publicam produtos
- Utilizadores activos (últimos 7 dias)
- Taxa de conclusão do fluxo

**Critérios de sucesso:**
- ≥ 70% completam o fluxo
- ≥ 50% solicitam simulação de crédito
- ≥ 30% publicam produto

---

## ⚙️ Configurar WhatsApp (Twilio)

1. Criar conta em [twilio.com](https://www.twilio.com)
2. Activar sandbox WhatsApp
3. Definir webhook URL: `https://seu-dominio.com/whatsapp/webhook`
4. Preencher `.env` com `TWILIO_ACCOUNT_SID` e `TWILIO_AUTH_TOKEN`

---

## 🚢 Deploy (Render / Railway)

```bash
# Render: definir variável de ambiente
DATABASE_URL=postgresql://...

# Procfile (Render detecta automaticamente)
web: gunicorn app:app
```

---

## 🔒 Restrições do MVP

- ❌ Sem IA (lógica baseada em regras)
- ❌ Sem pagamento real integrado
- ❌ Sem USSD (Fase 2)
- ✅ WhatsApp-first
- ✅ Simples e testável em 14–21 dias

---

> *"Não estamos a construir um sistema completo.*
> *Estamos a construir uma máquina de validação.*
> *Se o agricultor usar, entender e quiser voltar — vencemos."*
