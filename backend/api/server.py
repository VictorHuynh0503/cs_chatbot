"""
api/server.py
-------------
FastAPI backend.  Run with:
    cd backend
    uvicorn api.server:app --reload --port 8000
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from orchestrator import process_message

app = FastAPI(title="ShopAlpha Chatbot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class Message(BaseModel):
    role: str          # "user" | "assistant"
    content: str


class ChatRequest(BaseModel):
    messages: List[Message]   # full conversation history grouped as one request


class ChatResponse(BaseModel):
    reply: str
    intent: str
    source: str
    sql: Optional[str] = None
    telegram_sent: bool = False


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    # Use the last user message as the active prompt
    # (history available in req.messages for future multi-turn context)
    user_message = next(
        (m.content for m in reversed(req.messages) if m.role == "user"), ""
    )
    result = process_message(user_message)
    return ChatResponse(**result)


@app.get("/health")
def health():
    return {"status": "ok"}
