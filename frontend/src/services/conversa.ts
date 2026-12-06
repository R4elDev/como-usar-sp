import { criarLeitorDeEventos } from "@/services/sse";
import type { Evento } from "@/types/conversa";

export const FALHA = "Não consegui falar com o assistente. Pode tentar de novo?";

/** Envia a mensagem e chama `aoReceber` a cada evento. Sempre termina em "fim" ou "erro". */
export async function enviarMensagem(
  mensagem: string,
  conversaId: string | null,
  aoReceber: (evento: Evento) => void,
  sinal?: AbortSignal,
  memoria: string | null = null,
): Promise<void> {
  const falhar = () => aoReceber({ tipo: "erro", dados: { mensagem: FALHA } });
  try {
    const resposta = await fetch("/api/conversa/stream", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mensagem, conversa_id: conversaId, memoria }),
      signal: sinal,
    });
    if (resposta.status === 429) {
      const { mensagem: aviso } = await resposta.json().catch(() => ({ mensagem: null }));
      return aoReceber({ tipo: "erro", dados: { mensagem: typeof aviso === "string" ? aviso : FALHA } });
    }
    if (!resposta.ok || !resposta.body) return falhar();
    const leitor = resposta.body.pipeThrough(new TextDecoderStream()).getReader();
    const ler = criarLeitorDeEventos();
    let terminou = false;
    for (;;) {
      const { value, done } = await leitor.read();
      if (done) break;
      for (const evento of ler(value)) {
        terminou ||= evento.tipo === "fim" || evento.tipo === "erro";
        aoReceber(evento);
      }
    }
    if (!terminou) falhar();
  } catch {
    if (!sinal?.aborted) falhar();
  }
}
