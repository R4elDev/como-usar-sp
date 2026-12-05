"use client";

import { useRef, useState } from "react";
import { useConversa } from "@/hooks/useConversa";
import { BoasVindas } from "./BoasVindas";
import { CampoMensagem } from "./CampoMensagem";
import { CartaoAcao } from "./CartaoAcao";
import { Conversa } from "./Conversa";
import { Lateral } from "./Lateral";
import { LinhasDecorativas } from "./LinhasDecorativas";
import { Mascote } from "./Mascote";

export function TelaConversa() {
  const { mensagens, andamento, trajetoParcial, enviando, digitando, recentes, enviar, novaConversa, abrir } = useConversa();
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
  function abrirRecente(id: string) {
    setRascunho("");
    abrir(id);
    campo.current?.focus();
  }
  // tentar de novo continua na mesma conversa
  function repetirPergunta(pergunta: string) {
    void enviar(pergunta);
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
      <Lateral recentes={recentes} onNova={comecarDeNovo} onAbrir={abrirRecente} />
      <main className="area-principal" aria-label={inicial ? "Planeje seu caminho" : "Conversa"}>
        <Mascote emConversa={!inicial} />
        <div className="camada-inicial" aria-hidden={!inicial} inert={!inicial}>
          <BoasVindas />
          <section className="cartoes-acoes" aria-label="Sugestões de conversa">
            <CartaoAcao id="cartao-rota" titulo="Traçar uma rota" subtitulo="Descubra como chegar" onClick={() => preparar("Como vou de ")} />
            <CartaoAcao id="cartao-estacoes" titulo="Estações próximas" subtitulo="Encontre sua estação" emBreve />
            <CartaoAcao id="cartao-tarifa" titulo="Calcular tarifa" subtitulo="Quanto vou gastar?" onClick={() => preparar("Quanto custa ir de ")} />
          </section>
          <LinhasDecorativas />
        </div>
        <div className="camada-conversa" aria-hidden={inicial} inert={inicial}>
          <h1 className="sr-only">Conversa com Como Usar SP</h1>
          <Conversa mensagens={mensagens} andamento={andamento} trajetoParcial={trajetoParcial} enviando={enviando} digitando={digitando} onRepetir={repetirPergunta} />
        </div>
        <CampoMensagem ref={campo} valor={rascunho} onChange={setRascunho} onEnviar={enviarRascunho} enviando={enviando} />
      </main>
    </div>
  );
}
