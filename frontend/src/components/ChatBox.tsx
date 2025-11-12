import { FormEvent, useState } from "react";
import axios from "axios";

type ChatMessage = {
  /** Papel + payload a apresentar na linha do chat. */
  role: "user" | "assistant";
  content: string;
  /** Fontes devolvidas pela API (apenas para o assistente). */
  sources?: string[];
};

type ChatBoxProps = {
  /** URL base da API (derive de `VITE_API_BASE_URL`). */
  apiBaseUrl: string;
};

/**
 * Componente de chat síncrono com backend FastAPI.
 *
 * Mantém histórico local para evitar round-trips extra e renderiza fontes
 * recomendadas pelo backend. Assume que o token JWT está armazenado em
 * `localStorage` (ver README).
 */
function ChatBox({ apiBaseUrl }: ChatBoxProps) {
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!input.trim()) {
      return; // Guardrail: não envia perguntas vazias para o backend.
    }
    const token = localStorage.getItem("eaglevision_token");
    const question = input.trim();
    setInput("");
    setError(null);
    setMessages((prev) => [...prev, { role: "user", content: question }]);
    setLoading(true);
    try {
      const response = await axios.post(
        `${apiBaseUrl}/chat/query`,
        { question },
        { headers: token ? { Authorization: `Bearer ${token}` } : undefined }
      );
      const { answer, sources } = response.data as { answer: string; sources: string[] };
      setMessages((prev) => [...prev, { role: "assistant", content: answer, sources }]);
    } catch (apiError) {
      console.error("Erro ao obter resposta", apiError);
      setError("Não foi possível obter resposta neste momento.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <div className="flex h-80 flex-col space-y-3 overflow-y-auto rounded border border-slate-700 bg-slate-900 p-3 text-sm">
        {messages.map((message, index) => (
          <div key={index} className={message.role === "user" ? "self-end text-right" : "self-start text-left"}>
            <p className="rounded-lg bg-slate-800 px-3 py-2 text-slate-100">{message.content}</p>
            {message.role === "assistant" && message.sources && (
              <ul className="mt-1 space-y-1 text-xs text-slate-300">
                {message.sources.map((source, sourceIndex) => (
                  <li key={sourceIndex} className="underline decoration-cyan-400">
                    {source}
                  </li>
                ))}
              </ul>
            )}
          </div>
        ))}
      </div>
      {error && <p className="pt-2 text-xs text-red-400">{error}</p>}
      <form className="mt-3 flex gap-2" onSubmit={handleSubmit}>
        <input
          className="flex-1 rounded border border-slate-600 bg-slate-900 px-3 py-2 text-sm text-slate-100 focus:border-cyan-400 focus:outline-none"
          placeholder="Escreva a sua questão…"
          value={input}
          onChange={(event) => setInput(event.target.value)}
        />
        <button
          className="rounded bg-cyan-500 px-4 py-2 text-sm font-semibold text-slate-900 transition hover:bg-cyan-400 disabled:cursor-not-allowed disabled:bg-slate-600"
          type="submit"
          disabled={loading}
        >
          {loading ? "A pensar…" : "Enviar"}
        </button>
      </form>
      <p className="pt-2 text-[11px] text-slate-400">
        As respostas incluem referências e terminam sempre com "Resumo das fontes" conforme política interna.
      </p>
    </>
  );
}

export default ChatBox;
