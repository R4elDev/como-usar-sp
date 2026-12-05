// Espelho de backend/app/schemas: mude lá primeiro.

export type Perfil = "comum" | "vale_transporte" | "estudante";
export type Situacao = "respondido" | "precisa_info" | "nao_sei" | "erro";

export interface Etapa {
  rota: string;
  modal: "metro" | "trem" | "onibus";
  sentido: string;
  embarque: string;
  desembarque: string;
  paradas: number;
  minutos_viagem: number;
  minutos_espera: number;
  fonte_tempo: string;
}

export interface Baldeacao {
  estacao: string;
  minutos: number;
  fonte: string;
}

export interface Tarifa {
  perfil: Perfil;
  /** null quando não dá para confirmar o total: nunca mostre um valor no lugar. */
  valor_brl: number | null;
  valor_minimo_brl: number | null;
  vigente_desde: string;
  verificado_em: string;
  fonte_url: string;
  observacoes: string[];
}

export interface Trajeto {
  origem: string;
  destino: string;
  etapas: Etapa[];
  baldeacoes: Baldeacao[];
  num_baldeacoes: number;
  minutos_total: number;
  aviso: string;
  tarifa: Tarifa | null;
  /** Origem ou destino achados no mapa: precisa ficar à vista. */
  lugares?: string[];
}

export interface RespostaConversa {
  conversa_id: string;
  /** Pacote assinado pelo servidor: devolva na próxima mensagem, sem mexer. */
  memoria?: string | null;
  situacao: Situacao;
  resposta: string;
  trajeto: Trajeto | null;
}

export type Evento =
  | { tipo: "inicio"; dados: { conversa_id: string; texto: string } }
  | { tipo: "etapa"; dados: { no: string; texto: string } }
  | { tipo: "trajeto"; dados: Trajeto }
  | { tipo: "fim"; dados: RespostaConversa }
  | { tipo: "erro"; dados: { mensagem: string } };

export const LIMITE_DA_MENSAGEM = 500;
export const LIMITE_DA_MEMORIA = 40_000;
