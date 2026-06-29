export type Role = "user" | "assistant";

export interface Message {
  id: string;
  role: Role;
  content: string;
  intent?: string;
  source?: string;
  sql?: string;
  telegramSent?: boolean;
  timestamp: Date;
}

export interface ChatRequest {
  messages: { role: Role; content: string }[];
}

export interface ChatResponse {
  reply: string;
  intent: string;
  source: string;
  sql?: string;
  telegram_sent: boolean;
}
