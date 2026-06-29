# chatbot_v2 — Full-Stack Chatbot with Agent Orchestration

```
frontend (React/TS)  →  backend (FastAPI)  →  Ollama (phi3)
                                           →  SQLite demo DB
                                           →  Telegram bot (optional)
```

---

## Quick start

### 1 · Backend

```powershell
cd backend
pip install -r requirements.txt

# Optional: set Telegram credentials
$env:TELEGRAM_TOKEN   = "your_bot_token"
$env:TELEGRAM_CHAT_ID = "your_chat_id"

uvicorn api.server:app --reload --port 8000
```

Make sure Ollama is running first:

```powershell
irm https://ollama.com/install.ps1 | iex
ollama serve
```

### 2 · Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

---

## Agent graph

```
User message
     │
     ▼
IntentClassifierNode  (phi3 → GENERAL / RETRIEVE / ESCALATE)
     │
     ├─ GENERAL  → GeneralAnswerNode       (answers from store FAQ in system prompt)
     │
     ├─ RETRIEVE → ReasoningNode           (breaks question into data plan)
     │               └─ TextToSQLNode      (phi3 generates SQLite query)
     │                    └─ SQLExecutorNode  (runs query on demo.db)
     │                         └─ SynthesisNode  (phi3 writes human answer)
     │
     └─ ESCALATE → escalate.run()          (fixed handoff message)
                         │
                         ▼
                  TelegramNode             (sends user msg + reply to Telegram)
```

---

## Telegram setup

1. Message @BotFather on Telegram → `/newbot` → copy the token
2. Send any message to your new bot
3. Open `https://api.telegram.org/bot<TOKEN>/getUpdates` → find `chat.id`
4. Set env vars before starting the backend:

```powershell
$env:TELEGRAM_TOKEN   = "123456:ABC-DEF..."
$env:TELEGRAM_CHAT_ID = "987654321"
```

---

## Adding more tasks / nodes

Create a file in `backend/tasks/my_task.py`:

```python
from nodes.base import Context

def run(ctx: Context) -> Context:
    # do something with ctx
    ctx["my_result"] = "done"
    return ctx
```

Then wire it in `orchestrator.py` just like `TelegramNode`.

---

## Demo DB tables

```sql
products(id, name, category, price, stock, description)
orders(id, product_id, customer, status, created_at)
```

Pre-loaded with 5 products and 3 orders. Edit `retrieval_pipeline.py → init_demo_db()` to change the schema.

---

## Sample questions to try

| Question                             | Expected route |
| ------------------------------------ | -------------- |
| What are your store hours?           | GENERAL        |
| Do you have any headphones in stock? | RETRIEVE       |
| Show me products under $30           | RETRIEVE       |
| I want a refund and I'm very upset   | ESCALATE       |
| What payment methods do you accept?  | GENERAL        |
