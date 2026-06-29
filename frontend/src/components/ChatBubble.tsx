import { Message } from "../types/chat";

const INTENT_COLOR: Record<string, string> = {
  GENERAL: "#6366f1",
  RETRIEVE: "#0ea5e9",
  ESCALATE: "#ef4444",
};

const SOURCE_LABEL: Record<string, string> = {
  general: "FAQ",
  retrieve: "Database",
  escalate: "Escalated",
};

interface Props {
  message: Message;
}

export function ChatBubble({ message }: Props) {
  const isUser = message.role === "user";

  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: isUser ? "flex-end" : "flex-start",
        marginBottom: "12px",
      }}
    >
      <div
        style={{
          maxWidth: "72%",
          padding: "10px 14px",
          borderRadius: isUser ? "18px 18px 4px 18px" : "18px 18px 18px 4px",
          background: isUser ? "#6366f1" : "#f1f5f9",
          color: isUser ? "#fff" : "#1e293b",
          fontSize: "14px",
          lineHeight: "1.55",
          whiteSpace: "pre-wrap",
          wordBreak: "break-word",
        }}
      >
        {message.content}
      </div>

      {/* Meta badges for assistant messages */}
      {!isUser && message.intent && (
        <div style={{ display: "flex", gap: "6px", marginTop: "4px", flexWrap: "wrap" }}>
          <Badge
            label={message.intent}
            color={INTENT_COLOR[message.intent] ?? "#64748b"}
          />
          {message.source && (
            <Badge
              label={SOURCE_LABEL[message.source] ?? message.source}
              color="#64748b"
            />
          )}
          {message.telegramSent && (
            <Badge label="📨 Telegram" color="#22c55e" />
          )}
          {message.sql && (
            <details style={{ marginTop: "4px", width: "100%" }}>
              <summary style={{ fontSize: "11px", color: "#64748b", cursor: "pointer" }}>
                View SQL
              </summary>
              <pre
                style={{
                  fontSize: "11px",
                  background: "#0f172a",
                  color: "#94a3b8",
                  padding: "8px 10px",
                  borderRadius: "6px",
                  marginTop: "4px",
                  overflowX: "auto",
                }}
              >
                {message.sql}
              </pre>
            </details>
          )}
        </div>
      )}
    </div>
  );
}

function Badge({ label, color }: { label: string; color: string }) {
  return (
    <span
      style={{
        fontSize: "10px",
        fontWeight: 600,
        padding: "2px 7px",
        borderRadius: "999px",
        background: color + "20",
        color,
        border: `1px solid ${color}40`,
        letterSpacing: "0.3px",
      }}
    >
      {label}
    </span>
  );
}
