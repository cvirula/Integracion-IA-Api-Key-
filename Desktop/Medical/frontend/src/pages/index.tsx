import { useMemo, useState } from "react";
import type { FormEvent } from "react";

type ToolTraceItem = { tool: string; reason: string; success: boolean };
type ApiResponse = {
  status: "success" | "needs_review" | "error";
  document_type: string;
  summary: string;
  extracted_data: Record<string, any>;
  warnings: string[];
  needs_clarification: boolean;
  clarifying_questions: string[];
  tool_trace: ToolTraceItem[];
};

export default function HomePage() {
  const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";
  const endpoint = useMemo(() => `${API_BASE_URL}/api/organize`, [API_BASE_URL]);

  const [file, setFile] = useState<File | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string>("");
  const [result, setResult] = useState<ApiResponse | null>(null);

  const statusColor =
    result?.status === "success" ? "#22c55e" : result?.status === "needs_review" ? "#f59e0b" : "#ef4444";

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setErrorMsg("");
    setResult(null);

    if (!file) {
      setErrorMsg("Selecciona un archivo PDF o una imagen primero.");
      return;
    }

    setIsProcessing(true);
    try {
      const form = new FormData();
      form.append("file", file);

      const res = await fetch(endpoint, { method: "POST", body: form });
      const data = (await res.json()) as ApiResponse;

      setResult(data);
    } catch (err: any) {
      setErrorMsg(err?.message ?? "Error al llamar al backend.");
    } finally {
      setIsProcessing(false);
    }
  }

  return (
    <div style={{ maxWidth: 980, margin: "0 auto", padding: 24 }}>
      <h1 style={{ margin: "8px 0 6px", fontSize: 24 }}>Medical Note Organizer AI</h1>
      <p style={{ margin: 0, color: "#9aa4b2" }}>
        Sube un PDF o imagen no clínica (receta/orden/constancia) y recibe extracción validada y preguntas si falta información.
      </p>

      <form onSubmit={onSubmit} style={{ marginTop: 20, background: "#0f1a2b", borderRadius: 12, padding: 16 }}>
        <div style={{ display: "flex", gap: 12, alignItems: "center", flexWrap: "wrap" }}>
          <input
            type="file"
            accept="application/pdf,image/*"
            onChange={(e) => setFile(e.target.files?.[0] ?? null)}
          />
          <button
            type="submit"
            disabled={isProcessing}
            style={{
              padding: "10px 14px",
              borderRadius: 10,
              border: "1px solid #233047",
              background: "#111c2d",
              color: "#e6edf3",
              cursor: isProcessing ? "not-allowed" : "pointer",
            }}
          >
            Procesar
          </button>
        </div>

        {isProcessing && (
          <div style={{ marginTop: 12, color: "#cbd5e1" }}>
            Procesando... (extractor &gt; clasificador &gt; LLM &gt; validación &gt; decisiones)
          </div>
        )}

        {errorMsg && <div style={{ marginTop: 12, color: "#fecaca" }}>{errorMsg}</div>}
      </form>

      {result && (
        <div style={{ marginTop: 18, background: "#0f1a2b", borderRadius: 12, padding: 16 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
            <h2 style={{ margin: 0, fontSize: 18 }}>Resultado</h2>
            <div style={{ fontWeight: 700, color: statusColor }}>
              {result.status === "success" ? "Success" : result.status === "needs_review" ? "Needs Review" : "Error"}
            </div>
          </div>

          <div style={{ marginTop: 10, color: "#cbd5e1" }}>
            <div>
              <b>document_type:</b> {result.document_type}
            </div>
            <div style={{ marginTop: 6 }}>
              <b>summary:</b> {result.summary || "(vacío)"}
            </div>
          </div>

          {result.warnings?.length > 0 && (
            <div style={{ marginTop: 12 }}>
              <b>warnings:</b>
              <ul style={{ marginTop: 6 }}>
                {result.warnings.map((w, i) => (
                  <li key={i} style={{ color: "#fca5a5" }}>
                    {w}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {result.needs_clarification && (
            <div style={{ marginTop: 12 }}>
              <b>clarifying_questions:</b>
              <ul style={{ marginTop: 6 }}>
                {result.clarifying_questions.map((q, i) => (
                  <li key={i}>{q}</li>
                ))}
              </ul>
            </div>
          )}

          <details style={{ marginTop: 14 }}>
            <summary style={{ cursor: "pointer", color: "#cbd5e1" }}>Ver extracted_data</summary>
            <pre style={{ whiteSpace: "pre-wrap", wordBreak: "break-word" }}>
              {JSON.stringify(result.extracted_data, null, 2)}
            </pre>
          </details>

          <details style={{ marginTop: 14 }}>
            <summary style={{ cursor: "pointer", color: "#cbd5e1" }}>tool_trace</summary>
            <pre style={{ whiteSpace: "pre-wrap", wordBreak: "break-word" }}>
              {JSON.stringify(result.tool_trace, null, 2)}
            </pre>
          </details>
        </div>
      )}
    </div>
  );
}

