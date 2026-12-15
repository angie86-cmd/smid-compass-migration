import { useState } from "react";
import { AgentPreviewChatBot } from "./agents/AgentPreviewChatBot";
import { ThemeProvider } from "./core/theme/ThemeProvider";
import { IChatItem } from "./agents/chatbot/types";
import "./App.css";

export default function App() {
  const [messages, setMessages] = useState<IChatItem[]>([]);
  const [busy, setBusy] = useState(false);
  const [resetting, setResetting] = useState(false);
  const [conversationKey, setConversationKey] = useState(0);
  const [resetError, setResetError] = useState("");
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
    setResetting(true);
    setResetError("");
    try {
      const response = await fetch("/api/new", { method: "POST" });
      if (!response.ok) throw new Error();
      setMessages([]);
      setConversationKey(k => k + 1);
    } catch { setResetError("No se pudo iniciar una nueva conversación. Inténtalo de nuevo."); }
    finally { setResetting(false); }
  };
  return <ThemeProvider><main className="compass-shell">
    <header className="compass-header">
      <img className="compass-logo" src="/static/assets/SMID_Logo.jpg" alt="Save My Identity (SMID)" />
      <div><h1>SMID Compass</h1><p>Este es un asistente de inteligencia artificial de Save My Identity (SMID).</p></div>
    </header>
    <section className="compass-notices" aria-label="Privacidad y uso interno">
      <aside className="compass-notice compass-privacy">
        <h2>🔒 Recuerda proteger tus datos personales.</h2>
        <p>Para proteger tu privacidad, SMID Compass está diseñado para detectar y eliminar datos personales, contraseñas, claves y códigos antes de guardarlos en su memoria conversacional, en el marco de las medidas de protección de datos del RGPD.</p>
      </aside>
      <aside className="compass-notice compass-internal">
        <p>⚠️ <strong>Recuerda: este es un piloto interno y privado, exclusivo para los miembros de Save My Identity. No está permitido compartir el enlace de acceso con terceros.</strong></p>
      </aside>
    </section>
    <div className="compass-toolbar"><button className="compass-new" disabled={busy || resetting} onClick={reset}><span aria-hidden="true">＋</span> {resetting ? "Iniciando…" : "Nueva conversación"}</button></div>
    {resetError && <p role="alert">{resetError}</p>}
    <section className="compass-chat" aria-label="Conversación con SMID Compass">
      <AgentPreviewChatBot key={conversationKey} agentName="SMID Compass" agentLogo="SMID_Logo.jpg" chatContext={{ messageList: messages, isResponding: busy || resetting, onSend: send }} />
    </section>
  </main></ThemeProvider>;
}
