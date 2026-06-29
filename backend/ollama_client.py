import ollama

DEFAULT_MODEL = "phi3"


def pull_model(model: str = DEFAULT_MODEL) -> None:
    print(f"[ollama] Pulling '{model}'...")
    for progress in ollama.pull(model, stream=True):
        status = progress.get("status") or ""
        total  = progress.get("total")
        done   = progress.get("completed")
        if total and done is not None:
            pct = int(done / total * 100)
            print(f"\r  {status}  {pct}%", end="", flush=True)
        else:
            print(f"\r  {status}", end="", flush=True)
    print("\n[ollama] Ready.")


def ask(prompt: str, model: str = DEFAULT_MODEL, system: str = "") -> str:
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    response = ollama.chat(model=model, messages=messages)
    msg = response["message"]
    if isinstance(msg, dict):
        return msg.get("content", "")
    return getattr(msg, "content", str(msg))
