// Regras da conversa, sem React: dá para testar sozinho.
import type { Evento, Situacao, Trajeto } from "@/types/conversa";

export interface Mensagem {
  id: string;
  autor: "pessoa" | "assistente";
  texto: string;
  trajeto: Trajeto | null;
  situacao: Situacao | null;
}

export interface EstadoDaConversa {
  conversaId: string | null;
  memoria: string | null;
  mensagens: Mensagem[];
  /** Frase do passo atual ("Calculando o caminho"); null quando não há nada em andamento. */
  andamento: string | null;
  /** Cartão da rota que já chegou, enquanto o texto ainda está sendo escrito. */
  trajetoParcial: Trajeto | null;
  /** Resposta que acabou de chegar e aparece sendo digitada. Conversa reaberta não digita. */
  digitando: string | null;
}

export const INICIAL: EstadoDaConversa = {
  conversaId: null,
  memoria: null,
  mensagens: [],
  andamento: null,
  trajetoParcial: null,
  digitando: null,
};

export type Acao =
  | { tipo: "enviar"; id: string; texto: string; conversaId: string }
  | { tipo: "evento"; id: string; evento: Evento }
  | { tipo: "abrir"; conversaId: string; mensagens: Mensagem[]; memoria?: string | null }
  | { tipo: "nova" };

const doAssistente = (
  id: string,
  texto: string,
  situacao: Situacao,
  trajeto: Trajeto | null = null,
): Mensagem => ({ id, autor: "assistente", texto, situacao, trajeto });

export function reduzir(estado: EstadoDaConversa, acao: Acao): EstadoDaConversa {
  if (acao.tipo === "nova") return INICIAL;
  if (acao.tipo === "abrir") {
    return { ...INICIAL, conversaId: acao.conversaId, mensagens: acao.mensagens, memoria: acao.memoria ?? null };
  }
  if (acao.tipo === "enviar") {
    const pergunta: Mensagem = { id: acao.id, autor: "pessoa", texto: acao.texto, trajeto: null, situacao: null };
    return {
      ...estado,
      conversaId: acao.conversaId,
      mensagens: [...estado.mensagens, pergunta],
      andamento: "Enviando",
      trajetoParcial: null,
      digitando: null,
    };
  }
  const { evento, id } = acao;
  const encerrar = (m: Mensagem) => ({
    ...estado,
    mensagens: [...estado.mensagens, m],
    andamento: null,
    trajetoParcial: null,
  });
  switch (evento.tipo) {
    case "inicio":
      return { ...estado, conversaId: evento.dados.conversa_id, andamento: evento.dados.texto };
    case "etapa":
      return { ...estado, andamento: evento.dados.texto };
    case "trajeto":
      return { ...estado, trajetoParcial: evento.dados };
    case "fim": {
      const { resposta, situacao, trajeto, conversa_id, memoria } = evento.dados;
      return {
        ...encerrar(doAssistente(id, resposta, situacao, trajeto)),
        conversaId: conversa_id,
        memoria: memoria ?? estado.memoria,
        digitando: id,
      };
    }
    case "erro":
      return encerrar(doAssistente(id, evento.dados.mensagem, "erro"));
  }
}
