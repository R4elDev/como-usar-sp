// Conversas recentes ficam só no navegador da pessoa: dá para reabrir sem perguntar de novo.
import type { Mensagem } from "./estado";

export interface Recente {
  /** O mesmo id que o servidor usa: reabrir continua a conversa de onde parou. */
  id: string;
  titulo: string;
  mensagens: Mensagem[];
  memoria?: string | null;
}

export const MAXIMO_DE_RECENTES = 5;
export const MAXIMO_DE_MENSAGENS = 40;

/** A conversa como entrada da lista, ou null se está vazia. O título é o caminho ou a 1ª pergunta. */
export function resumir(id: string, mensagens: Mensagem[], memoria: string | null = null): Recente | null {
  const rota = [...mensagens].reverse().find((m) => m.trajeto)?.trajeto;
  const titulo = rota ? `${rota.origem} - ${rota.destino}` : mensagens.find((m) => m.autor === "pessoa")?.texto;
  if (!titulo) return null;
  return { id, titulo, mensagens: mensagens.slice(-MAXIMO_DE_MENSAGENS), memoria };
}

export function incluir(lista: Recente[], novo: Recente): Recente[] {
  return [novo, ...lista.filter((r) => r.id !== novo.id)].slice(0, MAXIMO_DE_RECENTES);
}

const mensagemValida = (m: Partial<Mensagem> | null) =>
  typeof m?.id === "string" && typeof m.texto === "string" && (m.autor === "pessoa" || m.autor === "assistente") &&
  (m.trajeto === null || (Array.isArray(m.trajeto?.etapas) && Array.isArray(m.trajeto?.baldeacoes)));

export function ler(texto: string | null): Recente[] {
  try {
    const lista: unknown = JSON.parse(texto ?? "[]");
    if (!Array.isArray(lista)) return [];
    return lista
      .filter((r) => typeof r?.id === "string" && typeof r?.titulo === "string" &&
        Array.isArray(r?.mensagens) && r.mensagens.every(mensagemValida))
      .slice(0, MAXIMO_DE_RECENTES);
  } catch {
    return [];
  }
}
