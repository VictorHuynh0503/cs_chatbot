import { useState, useCallback } from "react";
import { Message } from "../types/chat";
import { sendChat } from "./useApi";

function uid() {
  return Math.random().toString(36).slice(2, 10);
}

export function useChat() {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: uid(),
      role: "assistant",
      content: "Hi! I'm the ShopAlpha assistant. Ask me about products, orders, shipping, or anything else I can help with.",
      timestamp: new Date(),
    },
  ]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const sendMessage = useCallback(
    async (text: string) => {
      if (!text.trim() || loading) return;

      // Add user message to history
      const userMsg: Message = {
        id: uid(),
        role: "user",
        content: text.trim(),
        timestamp: new Date(),
      };
      const nextMessages = [...messages, userMsg];
      setMessages(nextMessages);
      setLoading(true);
      setError(null);

      try {
        // Group full history as one request payload
        const payload = {
          messages: nextMessages.map((m) => ({
            role: m.role,
            content: m.content,
          })),
        };

        const res = await sendChat(payload);

        const botMsg: Message = {
          id: uid(),
          role: "assistant",
          content: res.reply,
          intent: res.intent,
          source: res.source,
          sql: res.sql ?? undefined,
          telegramSent: res.telegram_sent,
          timestamp: new Date(),
        };
        setMessages((prev) => [...prev, botMsg]);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Unknown error");
      } finally {
        setLoading(false);
      }
    },
    [messages, loading]
  );

  return { messages, loading, error, sendMessage };
}
