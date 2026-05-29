"use client";

import { useEffect, useRef, useState } from "react";
import { v4 as uuidv4 } from "uuid";
import { clearSession, formatFetchError, sendChatMessage } from "@/lib/api";
import type { Denomination, UIChatMessage } from "@/lib/types";
import { DENOMINATIONS } from "@/lib/types";
import styles from "./chat.module.css";

const SESSION_KEY = "graceguide_session_id";

export default function ChatApp() {
  const [sessionId, setSessionId] = useState("");
  const [messages, setMessages] = useState<UIChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [denomination, setDenomination] = useState<Denomination>("non_denominational");
  const [generateImage, setGenerateImage] = useState(false);
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const stored = localStorage.getItem(SESSION_KEY);
    setSessionId(stored || uuidv4());
  }, []);

  useEffect(() => {
    if (sessionId) localStorage.setItem(SESSION_KEY, sessionId);
  }, [sessionId]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const handleSend = async () => {
    const trimmed = input.trim();
    if (!trimmed || loading || !sessionId) return;

    const userMessage: UIChatMessage = {
      id: uuidv4(),
      role: "user",
      content: trimmed,
    };
    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setLoading(true);

    try {
      const history = messages.map((m) => ({ role: m.role, content: m.content }));
      const response = await sendChatMessage({
        message: trimmed,
        sessionId,
        denomination,
        generateImage,
        history,
      });

      setMessages((prev) => [
        ...prev,
        {
          id: uuidv4(),
          role: "assistant",
          content: response.reply,
          citations: response.citations,
          imageUrl: response.image_url,
          warnings: response.warnings,
          blocked: !response.safety.allowed,
        },
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          id: uuidv4(),
          role: "assistant",
          content: formatFetchError(error),
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleNewConversation = async () => {
    if (sessionId) await clearSession(sessionId);
    const newId = uuidv4();
    setSessionId(newId);
    setMessages([]);
  };

  return (
    <div className={styles.page}>
      <header className={styles.header}>
        <div>
          <p className={styles.eyebrow}>GraceGuide</p>
          <h1 className={styles.headerTitle}>Christianity-focused AI Assistant</h1>
          <p className={styles.subtitle}>
            Scripture-grounded answers, denomination-aware guidance, and reverent Christian art.
          </p>
        </div>
        <div className={styles.controls}>
          <label className={styles.selectLabel}>
            Tradition
            <select
              className={styles.selectInput}
              value={denomination}
              onChange={(e) => setDenomination(e.target.value as Denomination)}
            >
              {DENOMINATIONS.map((d) => (
                <option key={d.value} value={d.value}>
                  {d.label}
                </option>
              ))}
            </select>
          </label>
          <label className={styles.checkboxLabel}>
            <input
              type="checkbox"
              checked={generateImage}
              onChange={(e) => setGenerateImage(e.target.checked)}
            />
            Generate Christian-themed image
          </label>
          <button type="button" className={styles.secondaryBtn} onClick={handleNewConversation}>
            New conversation
          </button>
        </div>
      </header>

      <main className={styles.chatPanel}>
        {messages.length === 0 && (
          <div className={styles.emptyState}>
            <h2 className={styles.emptyTitle}>Ask a faith question</h2>
            <p>Try: &quot;Explain John 3:16&quot; or &quot;Write a short morning prayer.&quot;</p>
            <div className={styles.suggestions}>
              {[
                "What does Romans 8:28 mean in suffering?",
                "How do Catholics and Protestants view the Eucharist?",
                "Create a devotional about Psalm 23",
              ].map((s) => (
                <button key={s} type="button" className={styles.suggestionBtn} onClick={() => setInput(s)}>
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((msg) => (
          <article
            key={msg.id}
            className={`${styles.message} ${msg.role === "user" ? styles.user : styles.assistant} ${
              msg.blocked ? styles.blocked : ""
            }`}
          >
            <div className={styles.messageRole}>{msg.role === "user" ? "You" : "GraceGuide"}</div>
            <div className={styles.messageBody}>{msg.content}</div>

            {msg.citations && msg.citations.length > 0 && (
              <div className={styles.citations}>
                <h4 className={styles.citationsTitle}>Verified Scripture</h4>
                {msg.citations.map((c) => (
                  <blockquote key={c.reference} className={styles.citationQuote}>
                    <strong>{c.reference}</strong> ({c.translation})
                    <p className={styles.citationText}>{c.text}</p>
                  </blockquote>
                ))}
              </div>
            )}

            {msg.imageUrl && (
              <div className={styles.imageWrap}>
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img src={msg.imageUrl} alt="Generated Christian-themed artwork" className={styles.generatedImage} />
              </div>
            )}

            {msg.warnings && msg.warnings.length > 0 && (
              <ul className={styles.warnings}>
                {msg.warnings.map((w) => (
                  <li key={w}>{w}</li>
                ))}
              </ul>
            )}
          </article>
        ))}

        {loading && (
          <div className={`${styles.message} ${styles.assistant}`}>
            <div className={styles.messageRole}>GraceGuide</div>
            <div className={styles.typing}>Reflecting with Scripture…</div>
          </div>
        )}
        <div ref={bottomRef} />
      </main>

      <footer className={styles.composer}>
        <textarea
          className={styles.textarea}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              handleSend();
            }
          }}
          placeholder="Ask about Scripture, theology, prayer, or Christian living…"
          rows={3}
          disabled={loading}
        />
        <button type="button" className={styles.sendBtn} onClick={handleSend} disabled={loading || !input.trim()}>
          Send
        </button>
      </footer>
    </div>
  );
}
