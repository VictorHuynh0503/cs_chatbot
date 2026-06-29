"""
orchestrator.py
---------------
Builds and runs the full agent graph for one user message.

Graph shape:
                         ┌── GeneralAnswerNode ─────────────────────┐
  IntentClassifier ──────┤                                           ├── TelegramNode
                         └── Reasoning → TextToSQL → SQL → Synthesis ┘
                                               (ESCALATE sets reply directly)
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from nodes.base import Context, Node
from nodes.intent_classifier import IntentClassifierNode
from nodes.general_answer import GeneralAnswerNode
from nodes.retrieval_pipeline import (
    ReasoningNode, TextToSQLNode, SQLExecutorNode, SynthesisNode, init_demo_db
)
from tasks import telegram_notify, escalate

MODEL = "phi3"


class RouterNode(Node):
    """Branches to the right sub-graph based on ctx['intent']."""

    def __init__(self, general: Node, retrieve_head: Node, telegram: Node):
        super().__init__("Router")
        self.general      = general
        self.retrieve_head = retrieve_head
        self.telegram     = telegram

    def run(self, ctx: Context) -> Context:
        intent = ctx.get("intent", "GENERAL")

        if intent == "ESCALATE":
            ctx = escalate.run(ctx)

        elif intent == "RETRIEVE":
            ctx = self.retrieve_head.execute(ctx)

        else:  # GENERAL
            ctx = self.general.execute(ctx)

        # Always notify Telegram at the end
        ctx = self.telegram.execute(ctx)
        return ctx


class TelegramNode(Node):
    def __init__(self):
        super().__init__("Telegram Notify")

    def run(self, ctx: Context) -> Context:
        return telegram_notify.run(ctx)


def build_graph():
    init_demo_db()

    # retrieval chain
    reasoning  = ReasoningNode(MODEL)
    to_sql     = TextToSQLNode(MODEL)
    executor   = SQLExecutorNode()
    synthesis  = SynthesisNode(MODEL)
    reasoning.add_next(to_sql).add_next(executor).add_next(synthesis)

    telegram = TelegramNode()
    general  = GeneralAnswerNode(MODEL)
    router   = RouterNode(general, reasoning, telegram)

    classifier = IntentClassifierNode(MODEL)
    classifier.add_next(router)

    from nodes.base import Graph
    return Graph(entry=classifier)


def process_message(user_message: str) -> dict:
    graph = build_graph()
    ctx = graph.run({"user_message": user_message})
    return {
        "reply":        ctx.get("reply", "Sorry, I could not process that."),
        "intent":       ctx.get("intent", "GENERAL"),
        "source":       ctx.get("reply_source", "unknown"),
        "sql":          ctx.get("generated_sql"),
        "telegram_sent": ctx.get("telegram_sent", False),
    }


if __name__ == "__main__":
    msg = sys.argv[1] if len(sys.argv) > 1 else "Do you have any headphones in stock?"
    result = process_message(msg)
    print("\n── Result ──")
    for k, v in result.items():
        print(f"  {k}: {v}")
