// O que a conversa mostra primeiro quando há rota: frase curta, cartão e, recolhido, o resto.
import type { Trajeto } from "@/types/conversa";
import type { Mensagem } from "./estado";

export interface Apresentacao {
  /** Texto que fica à vista no balão. */
  frase: string;
  /** Texto completo da resposta, para abrir sob demanda; null quando a frase já é o texto todo. */
  explicacao: string | null;
}

export function apresentar({ autor, texto, situacao, trajeto }: Mensagem): Apresentacao {
  // Só resume resposta com rota: pergunta, "não sei" e erro aparecem inteiros.
  if (autor !== "assistente" || situacao !== "respondido" || !trajeto) return { frase: texto, explicacao: null };
  const achado = trajeto.lugares ?? [];
  const frase = [...achado, `Achei seu caminho até ${trajeto.destino}. Olha só:`].join(" ");
  return { frase, explicacao: texto };
}

const simples = (nome: string) => nome.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase().trim();

/** Troca a pé depois da etapa `indice`, quando as paradas têm nomes diferentes; senão null. */
export function caminhadaApos({ etapas, baldeacoes }: Trajeto, indice: number): string | null {
  const saida = etapas[indice]?.desembarque;
  const chegada = etapas[indice + 1]?.embarque;
  if (!saida || !chegada || simples(saida) === simples(chegada)) return null;
  const minutos = baldeacoes.find((troca) => troca.estacao === saida && troca.minutos > 0)?.minutos;
  const frase = `Desça em ${saida} e caminhe até ${chegada}`;
  // Sem dado de tempo, a frase sai sem ele: nada é inventado.
  if (minutos === undefined) return `${frase}.`;
  const n = Math.round(minutos);
  return `${frase} (${n < 1 ? "menos de 1 min a pé" : `cerca de ${n} min a pé`}).`;
}
