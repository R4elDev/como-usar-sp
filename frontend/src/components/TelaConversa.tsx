"use client";

import { useRef, useState } from "react";
import { useConversa } from "@/hooks/useConversa";
import { BoasVindas } from "./BoasVindas";
import { CampoMensagem } from "./CampoMensagem";
import { CartaoAcao } from "./CartaoAcao";
import { Conversa } from "./Conversa";
import { Lateral } from "./Lateral";
import { LinhasDecorativas } from "./LinhasDecorativas";

export function TelaConversa() {
  const { mensagens, andamento, trajetoParcial, enviando, recentes, enviar, novaConversa, repetir } = useConversa();
  const [rascunho, setRascunho] = useState("");
  const campo = useRef<HTMLTextAreaElement>(null);
  const inicial = mensagens.length === 0;

  function preparar(texto: string) {
    setRascunho(texto);
    campo.current?.focus();
  }
  function comecarDeNovo() {
    novaConversa();
    preparar("");
  }
  function repetirPergunta(pergunta: string) {
    setRascunho("");
    void repetir(pergunta);
    campo.current?.focus();
  }
  async function enviarRascunho() {
    if (!rascunho.trim() || enviando) return;
    const pergunta = rascunho;
    setRascunho("");
    if (!(await enviar(pergunta))) setRascunho(pergunta);
  }

  return (
    <div className={`tela ${inicial ? "tela-inicial" : "tela-conversa"}`}>
      <a className="pular-conteudo" href="#mensagem">Ir para a mensagem</a>
      <Lateral recentes={recentes} onNova={comecarDeNovo} onRepetir={repetirPergunta} />
      <main className="area-principal" aria-label={inicial ? "Planeje seu caminho" : "Conversa"}>
        {inicial ? (
          <>
            <BoasVindas />
            <section className="cartoes-acoes" aria-label="Sugestões de conversa">
              <CartaoAcao id="cartao-rota" titulo="Traçar uma rota" subtitulo="Descubra como chegar" onClick={() => preparar("Como vou de ")} />
              <CartaoAcao id="cartao-estacoes" titulo="Estações próximas" subtitulo="Encontre sua estação" emBreve />
              <CartaoAcao id="cartao-tarifa" titulo="Calcular tarifa" subtitulo="Quanto vou gastar?" onClick={() => preparar("Quanto custa ir de ")} />
            </section>
            <LinhasDecorativas />
          </>
        ) : (
          <>
            <header className="cabecalho-conversa">
              <h1 className="font-hand">Seu caminho, passo a passo.</h1>
              <span>Como Usar SP</span>
            </header>
            <Conversa mensagens={mensagens} andamento={andamento} trajetoParcial={trajetoParcial} enviando={enviando} onRepetir={repetirPergunta} />
          </>
        )}
        <CampoMensagem ref={campo} valor={rascunho} onChange={setRascunho} onEnviar={enviarRascunho} enviando={enviando} />
      </main>
    </div>
  );
}
