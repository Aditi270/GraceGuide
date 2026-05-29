import type { ChatMessage, ChatResponse, Denomination } from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

export async function sendChatMessage(params: {
  message: string;
  sessionId: string;
  denomination: Denomination;
  generateImage: boolean;
  history: ChatMessage[];
}): Promise<ChatResponse> {
  const response = await fetch(`${API_BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message: params.message,
      session_id: params.sessionId,
      denomination: params.denomination,
      generate_image: params.generateImage,
      history: params.history,
    }),
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `API error (${response.status})`);
  }

  return response.json();
}

export function formatFetchError(error: unknown): string {
  if (error instanceof TypeError && /fetch/i.test(error.message)) {
    return "Cannot reach the backend. Make sure it is running at http://localhost:8000 and refresh the page.";
  }
  if (error instanceof Error) return error.message;
  return "Something went wrong. Please try again.";
}

export async function clearSession(sessionId: string): Promise<void> {
  await fetch(`${API_BASE}/session/${sessionId}`, { method: "DELETE" });
}

export async function lookupVerse(reference: string) {
  const response = await fetch(`${API_BASE}/verse/lookup`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ reference }),
  });
  return response.json();
}
