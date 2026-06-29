import { useState, KeyboardEvent } from "react";

interface Props {
  onSend: (text: string) => void;
  disabled?: boolean;
}

export function ChatInput({ onSend, disabled }: Props) {
  const [value, setValue] = useState("");

  const handleSend = () => {
    if (!value.trim() || disabled) return;
    onSend(value.trim());
    setValue("");
  };

  const handleKey = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div
      style={{
        display: "flex",
        gap: "8px",
        padding: "12px 16px",
        borderTop: "1px solid #e2e8f0",
        background: "#fff",
      }}
    >
      <textarea
        rows={1}
        value={value}
        onChange={(e) => setValue(e.target.value)}
        onKeyDown={handleKey}
        disabled={disabled}
        placeholder="Ask about products, orders, shipping…"
        style={{
          flex: 1,
          resize: "none",
          border: "1px solid #e2e8f0",
          borderRadius: "12px",
          padding: "10px 14px",
          fontSize: "14px",
          outline: "none",
          fontFamily: "inherit",
          lineHeight: "1.4",
          background: disabled ? "#f8fafc" : "#fff",
          color: "#1e293b",
        }}
      />
      <button
        onClick={handleSend}
        disabled={disabled || !value.trim()}
        style={{
          padding: "0 18px",
          borderRadius: "12px",
          border: "none",
          background: disabled || !value.trim() ? "#cbd5e1" : "#6366f1",
          color: "#fff",
          fontWeight: 600,
          fontSize: "14px",
          cursor: disabled || !value.trim() ? "not-allowed" : "pointer",
          transition: "background 0.15s",
          whiteSpace: "nowrap",
        }}
      >
        Send
      </button>
    </div>
  );
}
