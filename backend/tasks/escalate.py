from nodes.base import Context


def run(ctx: Context) -> Context:
    ctx["reply"] = (
        "I'm sorry to hear you're having trouble. "
        "I'm connecting you with a human agent now — "
        "please expect a response within 1 business hour."
    )
    ctx["reply_source"] = "escalate"
    return ctx
