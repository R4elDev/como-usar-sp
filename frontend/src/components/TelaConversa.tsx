"use client";

import { useEffect, useRef, useState } from "react";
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
  const tela = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const viewport = window.visualViewport;
    if (!viewport) return;
    const mobile = window.matchMedia("(max-width: 640px)");
    let quadro = 0;
    function atualizar() {
      cancelAnimationFrame(quadro);
      quadro = requestAnimationFrame(() => {
        const elemento = tela.current;
        if (!elemento || !viewport) return;
        // iOS resizes the visual viewport when its keyboard covers the page.
        // Ignore pinch zoom so the user's zoom does not reflow the interface.
        if (mobile.matches && viewport.scale === 1) {
          elemento.style.setProperty("--altura-mobile", viewport.height + "px");
          elemento.style.setProperty("--topo-mobile", viewport.offsetTop + "px");
        } else {
          elemento.style.removeProperty("--altura-mobile");
          elemento.style.removeProperty("--topo-mobile");
        }
      });
    }
    atualizar();
    viewport.addEventListener("resize", atualizar);
    viewport.addEventListener("scroll", atualizar);
    mobile.addEventListener("change", atualizar);
    return () => {
      cancelAnimationFrame(quadro);
      viewport.removeEventListener("resize", atualizar);
      viewport.removeEventListener("scroll", atualizar);
      mobile.removeEventListener("change", atualizar);
    };
  }, []);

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
    <div ref={tela} className={`tela ${inicial ? "tela-inicial" : "tela-conversa"}`}>
      <a className="pular-conteudo" href="#mensagem">Ir para a mensagem</a>
      <Lateral recentes={recentes} onNova={comecarDeNovo} onAbrir={abrirRecente} />
      <main className="area-principal" aria-label={inicial ? "Planeje seu caminho" : "Conversa"}>
        <div className="conteudo-tela">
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
        </div>
        <div className="rodape-mensagem">
          <CampoMensagem ref={campo} valor={rascunho} onChange={setRascunho} onEnviar={enviarRascunho} enviando={enviando} />
        </div>
      </main>
    </div>
  );
}
