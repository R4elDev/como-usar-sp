"use client";

import { useCallback, useEffect, useReducer, useRef } from "react";

import { INICIAL, reduzir } from "@/features/conversa/estado";
import { useRecentes } from "@/hooks/useRecentes";
import { enviarMensagem } from "@/services/conversa";
import { LIMITE_DA_MENSAGEM } from "@/types/conversa";

/** Tudo que a tela precisa para conversar. Os componentes só desenham o que sai daqui. */
export function useConversa() {
  const [estado, despachar] = useReducer(reduzir, INICIAL);
  const { recentes, guardar } = useRecentes();
  const emAndamento = useRef<AbortController | null>(null);

  useEffect(() => () => emAndamento.current?.abort(), []);

  const enviar = useCallback(
    async (texto: string, conversaId: string | null = estado.conversaId) => {
      const mensagem = texto.trim().slice(0, LIMITE_DA_MENSAGEM);
      if (!mensagem || emAndamento.current) return false;
      const controle = new AbortController();
      emAndamento.current = controle;
      despachar({ tipo: "enviar", id: crypto.randomUUID(), texto: mensagem });
      const id = crypto.randomUUID();
      await enviarMensagem(
        mensagem,
        conversaId,
        (evento) => {
          if (controle.signal.aborted) return;
          if (evento.tipo === "fim" && evento.dados.trajeto) guardar(evento.dados.trajeto);
          despachar({ tipo: "evento", id, evento });
        },
        controle.signal,
      );
      if (emAndamento.current === controle) emAndamento.current = null;
      return true;
    },
    [estado.conversaId, guardar],
  );

  const novaConversa = useCallback(() => {
    emAndamento.current?.abort();
    emAndamento.current = null;
    despachar({ tipo: "nova" });
  }, []);

  /** Um trajeto recente abre uma conversa nova com a mesma pergunta. */
  const repetir = useCallback(
    (pergunta: string) => {
      novaConversa();
      return enviar(pergunta, null);
    },
    [enviar, novaConversa],
  );

  return { ...estado, enviando: estado.andamento !== null, recentes, enviar, novaConversa, repetir };
}
