"use client";

import { useCallback, useEffect, useReducer, useRef } from "react";

import { INICIAL, reduzir } from "@/features/conversa/estado";
import { resumir } from "@/features/conversa/recentes";
import { useRecentes } from "@/hooks/useRecentes";
import { enviarMensagem } from "@/services/conversa";
import { LIMITE_DA_MENSAGEM } from "@/types/conversa";

/** Tudo que a tela precisa para conversar. Os componentes só desenham o que sai daqui. */
export function useConversa() {
  const [estado, despachar] = useReducer(reduzir, INICIAL);
  const { recentes, guardar } = useRecentes();
  const emAndamento = useRef<AbortController | null>(null);

  /** Salva do envio até a resposta. Reabrir uma conversa não mexe na lista. */
  const porSalvar = useRef(false);

  useEffect(() => () => emAndamento.current?.abort(), []);

  useEffect(() => {
    if (!porSalvar.current || !estado.conversaId) return;
    if (estado.andamento === null) porSalvar.current = false;
    const conversa = resumir(estado.conversaId, estado.mensagens, estado.memoria);
    if (conversa) guardar(conversa);
  }, [estado.andamento, estado.conversaId, estado.mensagens, estado.memoria, guardar]);

  const enviar = useCallback(
    async (texto: string, conversaId: string | null = estado.conversaId) => {
      const mensagem = texto.trim().slice(0, LIMITE_DA_MENSAGEM);
      if (!mensagem || emAndamento.current) return false;
      const controle = new AbortController();
      emAndamento.current = controle;
      // o id nasce aqui para a conversa entrar em Recentes antes de o servidor responder
      const conversa = conversaId ?? crypto.randomUUID();
      porSalvar.current = true;
      despachar({ tipo: "enviar", id: crypto.randomUUID(), texto: mensagem, conversaId: conversa });
      const id = crypto.randomUUID();
      await enviarMensagem(
        mensagem,
        conversa,
        (evento) => {
          if (controle.signal.aborted) return;
          despachar({ tipo: "evento", id, evento });
        },
        controle.signal,
        estado.memoria,
      );
      if (emAndamento.current === controle) emAndamento.current = null;
      return true;
    },
    [estado.conversaId, estado.memoria],
  );

  const interromper = useCallback(() => {
    emAndamento.current?.abort();
    emAndamento.current = null;
    porSalvar.current = false;
  }, []);

  const novaConversa = useCallback(() => {
    interromper();
    despachar({ tipo: "nova" });
  }, [interromper]);

  /** Mostra uma conversa salva, sem enviar nada. */
  const abrir = useCallback(
    (id: string) => {
      const conversa = recentes.find((r) => r.id === id);
      if (!conversa) return;
      interromper();
      despachar({ tipo: "abrir", conversaId: conversa.id, mensagens: conversa.mensagens, memoria: conversa.memoria });
    },
    [interromper, recentes],
  );

  return { ...estado, enviando: estado.andamento !== null, recentes, enviar, novaConversa, abrir };
}
