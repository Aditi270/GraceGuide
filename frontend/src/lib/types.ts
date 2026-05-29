export type Denomination =
  | "non_denominational"
  | "catholic"
  | "protestant"
  | "orthodox"
  | "anglican"
  | "pentecostal";

export type MessageRole = "user" | "assistant" | "system";

export interface ChatMessage {
  role: MessageRole;
  content: string;
}

export interface ScriptureCitation {
  reference: string;
  text: string;
  translation: string;
  verified: boolean;
}

export interface SafetyResult {
  allowed: boolean;
  category?: string | null;
  reason?: string | null;
  severity?: string;
}

export interface ChatResponse {
  reply: string;
  citations: ScriptureCitation[];
  safety: SafetyResult;
  denomination: Denomination;
  image_url?: string | null;
  warnings: string[];
  metadata?: Record<string, unknown>;
}

export interface UIChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  citations?: ScriptureCitation[];
  imageUrl?: string | null;
  warnings?: string[];
  blocked?: boolean;
}

export const DENOMINATIONS: { value: Denomination; label: string }[] = [
  { value: "non_denominational", label: "Non-denominational" },
  { value: "catholic", label: "Catholic" },
  { value: "protestant", label: "Protestant" },
  { value: "orthodox", label: "Orthodox" },
  { value: "anglican", label: "Anglican" },
  { value: "pentecostal", label: "Pentecostal / Charismatic" },
];
