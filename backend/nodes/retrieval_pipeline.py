"""
Retrieval pipeline:
  1. ReasoningNode   - break the question into sub-questions
  2. TextToSQLNode   - convert each sub-question to SQL (or tool call)
  3. SQLExecutorNode - run SQL against a SQLite demo DB
  4. SynthesisNode   - combine raw results into a human answer
"""
import sqlite3, os, re
from nodes.base import Node, Context
from ollama_client import ask

# ── demo in-memory database ───────────────────────────────────────────────────
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "demo.db")

def init_demo_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY,
        name TEXT,
        category TEXT,
        price REAL,
        stock INTEGER,
        description TEXT
    );
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY,
        product_id INTEGER,
        customer TEXT,
        status TEXT,
        created_at TEXT
    );
    INSERT OR IGNORE INTO products VALUES
        (1,'Wireless Headphones','Electronics',49.99,120,'Noise-cancelling BT 5.0'),
        (2,'Running Shoes','Footwear',89.99,45,'Lightweight trail runners'),
        (3,'Coffee Maker','Appliances',34.99,0,'12-cup drip coffee maker'),
        (4,'Yoga Mat','Sports',22.99,200,'6mm non-slip'),
        (5,'Laptop Stand','Electronics',29.99,75,'Adjustable aluminium');
    INSERT OR IGNORE INTO orders VALUES
        (1,1,'Alice','shipped','2024-06-01'),
        (2,2,'Bob','processing','2024-06-10'),
        (3,3,'Alice','delivered','2024-05-28');
    """)
    conn.commit()
    conn.close()


# ── 1. Reasoning node ─────────────────────────────────────────────────────────
REASONING_SYSTEM = """
You are a data analyst assistant. Given a user question, output a short reasoning plan:
1. What data is needed?
2. Which table(s) to query? (available: products, orders)
3. What filter/aggregation is required?

Be brief - 3 lines max. Output only the plan, no preamble.
""".strip()

class ReasoningNode(Node):
    def __init__(self, model: str = "phi3"):
        super().__init__("Reasoning")
        self.model = model

    def run(self, ctx: Context) -> Context:
        if ctx.get("intent") != "RETRIEVE":
            return ctx
        plan = ask(ctx["user_message"], model=self.model, system=REASONING_SYSTEM)
        ctx["reasoning_plan"] = plan
        print(f"  plan → {plan[:80]}...")
        return ctx


# ── 2. Text-to-SQL node ───────────────────────────────────────────────────────
TEXT_TO_SQL_SYSTEM = """
You are a SQLite expert. Convert the user question to a single valid SQLite SELECT statement.

Schema:
  products(id, name, category, price, stock, description)
  orders(id, product_id, customer, status, created_at)

Rules:
- Output ONLY the SQL query, no explanation, no markdown fences.
- Use LOWER() for case-insensitive text search.
- Limit results to 10 rows unless the user asks for more.
""".strip()

class TextToSQLNode(Node):
    def __init__(self, model: str = "phi3"):
        super().__init__("Text-to-SQL")
        self.model = model

    def run(self, ctx: Context) -> Context:
        if ctx.get("intent") != "RETRIEVE":
            return ctx
        prompt = f"Question: {ctx['user_message']}\nPlan: {ctx.get('reasoning_plan','')}"
        sql = ask(prompt, model=self.model, system=TEXT_TO_SQL_SYSTEM).strip()
        # Strip any accidental markdown fences
        sql = re.sub(r"```[a-z]*", "", sql).replace("```", "").strip()
        ctx["generated_sql"] = sql
        print(f"  sql → {sql[:100]}")
        return ctx


# ── 3. SQL executor node ──────────────────────────────────────────────────────
class SQLExecutorNode(Node):
    def __init__(self):
        super().__init__("SQL Executor")

    def run(self, ctx: Context) -> Context:
        if ctx.get("intent") != "RETRIEVE":
            return ctx
        sql = ctx.get("generated_sql", "")
        if not sql:
            ctx["sql_results"] = []
            return ctx
        try:
            conn = sqlite3.connect(DB_PATH)
            conn.row_factory = sqlite3.Row
            rows = conn.execute(sql).fetchall()
            conn.close()
            ctx["sql_results"] = [dict(r) for r in rows]
            print(f"  rows → {len(ctx['sql_results'])}")
        except Exception as e:
            ctx["sql_results"] = []
            ctx["sql_error"] = str(e)
            print(f"  sql error → {e}")
        return ctx


# ── 4. Synthesis node ─────────────────────────────────────────────────────────
SYNTHESIS_SYSTEM = """
You are a friendly customer service assistant. Given a user question and raw database results,
write a clear, concise answer (2-4 sentences). Do not mention SQL or databases.
If results are empty, politely say the item was not found.
""".strip()

class SynthesisNode(Node):
    def __init__(self, model: str = "phi3"):
        super().__init__("Synthesis")
        self.model = model

    def run(self, ctx: Context) -> Context:
        if ctx.get("intent") != "RETRIEVE":
            return ctx
        prompt = (
            f"Question: {ctx['user_message']}\n"
            f"Data: {ctx.get('sql_results', [])}\n"
            f"Error (if any): {ctx.get('sql_error', 'none')}"
        )
        reply = ask(prompt, model=self.model, system=SYNTHESIS_SYSTEM)
        ctx["reply"] = reply
        ctx["reply_source"] = "retrieve"
        return ctx
