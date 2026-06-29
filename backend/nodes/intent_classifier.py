from nodes.base import Node, Context
from ollama_client import ask

CLASSIFIER_SYSTEM = """
You are an intent classifier. Given a user message, reply with EXACTLY one token:

GENERAL   - question answerable from store policy / FAQ (shipping, returns, hours, payment)
RETRIEVE  - question needing data lookup (product details, stock, price, order status)
ESCALATE  - complaint, refund dispute, angry user, or anything you cannot handle

Reply with only the token, nothing else.
""".strip()


class IntentClassifierNode(Node):
    def __init__(self, model: str = "phi3"):
        super().__init__("Intent Classifier")
        self.model = model

    def run(self, ctx: Context) -> Context:
        user_msg = ctx.get("user_message", "")
        intent = ask(user_msg, model=self.model, system=CLASSIFIER_SYSTEM).strip().upper()

        # Normalise - model may add punctuation
        for token in ("GENERAL", "RETRIEVE", "ESCALATE"):
            if token in intent:
                intent = token
                break
        else:
            intent = "GENERAL"

        ctx["intent"] = intent
        print(f"  intent → {intent}")
        return ctx
