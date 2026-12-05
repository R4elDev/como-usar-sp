import { useLayoutEffect, useRef } from "react";
import type { Mensagem } from "@/features/conversa/estado";
import { apresentar } from "@/features/conversa/resumo";
import type { Trajeto } from "@/types/conversa";
import { CartaoTrajeto } from "./CartaoTrajeto";
import { TextoDigitado } from "./TextoDigitado";
import { TextoResposta } from "./TextoResposta";

interface ConversaProps {
  mensagens: Mensagem[];
  andamento: string | null;
  trajetoParcial: Trajeto | null;
  enviando: boolean;
  digitando: string | null;
  onRepetir: (pergunta: string) => void;
}

export function Conversa({ mensagens, andamento, trajetoParcial, enviando, digitando, onRepetir }: ConversaProps) {
  const painel = useRef<HTMLDivElement>(null);
  const ultimaMensagem = useRef<HTMLElement>(null);
  const respostaParcial = useRef<HTMLElement>(null);
  useLayoutEffect(() => {
    const area = painel.current;
    if (!area) return;
    const inicio = trajetoParcial ? respostaParcial.current : ultimaMensagem.current;
    if (!inicio) {
      area.scrollTop = 0;
      return;
    }
    const margem = parseFloat(getComputedStyle(area).paddingTop) || 0;
    // Alinha só a área de mensagens, sem mover a página ou cobrir a resposta com a máscara.
    area.scrollTop = Math.max(0, area.scrollTop + inicio.getBoundingClientRect().top - area.getBoundingClientRect().top - margem);
  }, [mensagens, trajetoParcial]);

  return (
    <div className="conversa font-hand" ref={painel} tabIndex={0} aria-label="Mensagens da conversa">
      <div className="conteudo-conversa">
        {mensagens.map((mensagem, indice) => {
          const { frase, explicacao } = apresentar(mensagem);
          const pergunta = mensagens.slice(0, indice).reverse().find((anterior) => anterior.autor === "pessoa")?.texto;
          return (
            <section ref={indice === mensagens.length - 1 ? ultimaMensagem : undefined} key={mensagem.id} className={`mensagem mensagem-${mensagem.autor} ${mensagem.situacao === "erro" ? "mensagem-erro" : ""}`} aria-label={mensagem.autor === "pessoa" ? "Você" : "Como Usar SP"}>
              <p className="autor-mensagem">{mensagem.autor === "pessoa" ? "Você" : "Como Usar SP"}</p>
              <div className="balao-mensagem">{mensagem.id === digitando ? <TextoDigitado texto={frase} /> : <TextoResposta texto={frase} />}</div>
              {mensagem.trajeto && <CartaoTrajeto trajeto={mensagem.trajeto} explicacao={explicacao} />}
              {mensagem.situacao === "erro" && pergunta && <button className="tentar-novamente" type="button" disabled={enviando} onClick={() => onRepetir(pergunta)}>Tentar novamente ↻</button>}
            </section>
          );
        })}
        <p className="andamento" role="status" aria-live="polite" aria-atomic="true">{andamento ?? ""}</p>
        {trajetoParcial && <section ref={respostaParcial} className="mensagem mensagem-assistente" aria-label="Trajeto encontrado"><CartaoTrajeto trajeto={trajetoParcial} parcial /></section>}
      </div>
    </div>
  );
}
