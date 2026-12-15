import { useState } from "react";
import { AgentPreviewChatBot } from "./agents/AgentPreviewChatBot";
import { ThemeProvider } from "./core/theme/ThemeProvider";
import { IChatItem } from "./agents/chatbot/types";

export default function App() {
  const [messages, setMessages] = useState<IChatItem[]>([]);
  const [busy, setBusy] = useState(false);
  const send = async (message: string) => {
    if (busy) return;
    setBusy(true);
    setMessages(m => [...m, { id: crypto.randomUUID(), content: message }]);
    let text = "Servicio no disponible / Service unavailable";
    try {
      const response = await fetch("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ message }) });
      const data = await response.json();
      text = response.ok ? data.text : data.error;
    } catch { /* No content or errors in browser telemetry. */ }
    setMessages(m => [...m, { id: crypto.randomUUID(), content: text, isAnswer: true }]);
    setBusy(false);
  };
  const reset = async () => {
    const response = await fetch("/api/new", { method: "POST" });
    if (response.ok) setMessages([]);
  };
  return <ThemeProvider><main style={{ maxWidth: 960, margin: "auto", padding: 16, height: "90dvh", display: "flex", flexDirection: "column" }}>
    <h1>SMID Compass</h1><p>Piloto interno DEV. No introduzca datos personales / Internal DEV pilot. Do not enter personal data.</p>
    <button disabled={busy} onClick={reset}>Nueva conversacion / New conversation</button>
    <AgentPreviewChatBot agentName="SMID Compass" agentLogo="robot" chatContext={{ messageList: messages, isResponding: busy, onSend: send }} />
  </main></ThemeProvider>;
}
