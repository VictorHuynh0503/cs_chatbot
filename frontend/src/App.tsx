import { useEffect, useRef } from "react";
import { useChat } from "./hooks/useChat";
import { ChatBubble } from "./components/ChatBubble";
import { ChatInput } from "./components/ChatInput";

export default function App() {
  const { messages, loading, error, sendMessage } = useChat();
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        height: "100vh",
        maxWidth: "720px",
        margin: "0 auto",
        fontFamily: "'Inter', system-ui, sans-serif",
        background: "#fff",
        boxShadow: "0 0 40px rgba(0,0,0,0.08)",
      }}
    >
      {/* Header */}
      <div
        style={{
          padding: "16px 20px",
          borderBottom: "1px solid #e2e8f0",
          display: "flex",
          alignItems: "center",
          gap: "10px",
          background: "#fff",
        }}
      >
        <div
          style={{
            width: "36px",
            height: "36px",
            borderRadius: "50%",
            background: "linear-gradient(135deg,#6366f1,#8b5cf6)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            color: "#fff",
            fontWeight: 700,
            fontSize: "16px",
          }}
        >
          S
        </div>
        <div>
          <div style={{ fontWeight: 600, fontSize: "15px", color: "#1e293b" }}>
            ShopAlpha Support
          </div>
          <div style={{ fontSize: "12px", color: "#64748b" }}>
            AI assistant · usually replies instantly
          </div>
        </div>
      </div>

      {/* Message list */}
      <div
        style={{
          flex: 1,
          overflowY: "auto",
          padding: "20px 16px",
          background: "#f8fafc",
        }}
      >
        {messages.map((msg) => (
          <ChatBubble key={msg.id} message={msg} />
        ))}

        {loading && (
          <div style={{ display: "flex", alignItems: "flex-start", marginBottom: "12px" }}>
            <div
              style={{
                padding: "10px 16px",
                borderRadius: "18px 18px 18px 4px",
                background: "#f1f5f9",
                color: "#94a3b8",
                fontSize: "14px",
              }}
            >
              Thinking…
            </div>
          </div>
        )}

        {error && (
          <div
            style={{
              padding: "10px 14px",
              borderRadius: "8px",
              background: "#fef2f2",
              color: "#dc2626",
              fontSize: "13px",
              marginBottom: "12px",
              border: "1px solid #fecaca",
            }}
          >
            ⚠ {error}
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <ChatInput onSend={sendMessage} disabled={loading} />
    </div>
  );
}
