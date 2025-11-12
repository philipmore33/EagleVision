import { useState } from "react";
import axios from "axios";

type DriveSyncButtonProps = {
  /** URL base da API FastAPI (ver `VITE_API_BASE_URL`). */
  apiBaseUrl: string;
};

/**
 * Botão utilitário que dispara `/drive/sync`.
 *
 * Usa o token armazenado no browser e comunica feedback textual simples,
 * para que operadores saibam quando o worker foi chamado.
 */
function DriveSyncButton({ apiBaseUrl }: DriveSyncButtonProps) {
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  const triggerSync = async () => {
    try {
      setLoading(true);
      setMessage(null);
      const token = localStorage.getItem("eaglevision_token");
      await axios.post(
        `${apiBaseUrl}/drive/sync`,
        {},
        { headers: token ? { Authorization: `Bearer ${token}` } : undefined }
      );
      setMessage("Sincronização em curso…");
    } catch (error) {
      console.error("Erro ao iniciar sincronização", error);
      setMessage("Ocorreu um erro ao iniciar a sincronização.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <button
        className="w-full rounded bg-cyan-500 px-4 py-2 text-sm font-semibold text-slate-900 transition hover:bg-cyan-400 disabled:cursor-not-allowed disabled:bg-slate-600"
        onClick={triggerSync}
        disabled={loading}
      >
        {loading ? "A sincronizar…" : "Reindexar Drive"}
      </button>
      {message && <p className="pt-2 text-xs text-slate-300">{message}</p>}
    </>
  );
}

export default DriveSyncButton;
