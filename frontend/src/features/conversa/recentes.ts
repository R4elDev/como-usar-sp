// Trajetos recentes ficam só no navegador da pessoa.
import type { Trajeto } from "@/types/conversa";

export interface Recente {
  origem: string;
  destino: string;
}

export const MAXIMO_DE_RECENTES = 5;

export const titulo = (r: Recente) => `${r.origem} - ${r.destino}`;
export const perguntaDe = (r: Recente) => `Como vou de ${r.origem} para ${r.destino}?`;

export function incluir(lista: Recente[], t: Pick<Trajeto, "origem" | "destino">): Recente[] {
  const novo = { origem: t.origem, destino: t.destino };
  return [novo, ...lista.filter((r) => titulo(r) !== titulo(novo))].slice(0, MAXIMO_DE_RECENTES);
}

export function ler(texto: string | null): Recente[] {
  try {
    const lista: unknown = JSON.parse(texto ?? "[]");
    if (!Array.isArray(lista)) return [];
    return lista
      .filter((r) => typeof r?.origem === "string" && typeof r?.destino === "string")
      .slice(0, MAXIMO_DE_RECENTES);
  } catch {
    return [];
  }
}
