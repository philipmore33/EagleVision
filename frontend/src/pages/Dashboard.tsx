import { useEffect, useState } from "react";
import axios from "axios";
import DriveSyncButton from "../components/DriveSyncButton";
import ChatBox from "../components/ChatBox";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

/**
 * Dashboard operacional que mostra estado dos índices e expõe ações rápidas.
 *
 * Simplifica a monitorização inicial: apenas verifica `/health` e assume três
 * índices ativos (um por domínio). Pode ser expandido quando houver endpoint
 * próprio para métricas.
 */
function Dashboard() {
  const [activeIndices, setActiveIndices] = useState<number>(0);
  const [lastSync, setLastSync] = useState<string>("Desconhecido");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        await axios.get(`${API_BASE_URL}/health`);
        setActiveIndices(3); // Indicador hardcoded até termos telemetria real.
        setLastSync(new Date().toLocaleString("pt-PT"));
        setError(null);
      } catch (err) {
        console.error("Falha ao carregar dados do dashboard", err);
        setError("Não foi possível obter o estado atual. Tente novamente.");
      }
    };
    void fetchDashboardData();
  }, []);

  return (
    <div className="min-h-screen bg-slate-900 text-slate-100">
      <header className="border-b border-slate-700 bg-slate-800/60 backdrop-blur">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
          <h1 className="text-2xl font-semibold">Eagle Vision AI</h1>
          <span className="rounded bg-slate-700 px-3 py-1 text-sm">Utilizador</span>
        </div>
      </header>
      <main className="mx-auto grid max-w-6xl gap-6 px-6 py-6 lg:grid-cols-[1.2fr,1fr]">
        <section className="space-y-4">
          <div className="rounded-lg border border-slate-700 bg-slate-800 p-4 shadow-md">
            <h2 className="text-lg font-medium">Estado dos índices</h2>
            <hr className="my-3 border-slate-700" />
            {error ? (
              <p className="text-sm text-red-400">{error}</p>
            ) : (
              <div className="space-y-2 text-sm">
                <p>Índices ativos: {activeIndices}</p>
                <p>Última sincronização: {lastSync}</p>
              </div>
            )}
          </div>
          <DriveSyncButton apiBaseUrl={API_BASE_URL} />
        </section>
        <section className="rounded-lg border border-slate-700 bg-slate-800 p-4 shadow-md">
          <h2 className="mb-3 text-lg font-medium">Assistente Eagle Vision</h2>
          <ChatBox apiBaseUrl={API_BASE_URL} />
        </section>
      </main>
    </div>
  );
}

export default Dashboard;
