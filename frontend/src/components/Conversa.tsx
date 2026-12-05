import { useEffect, useRef } from "react";
import type { Mensagem } from "@/features/conversa/estado";
import type { Trajeto } from "@/types/conversa";
import { CartaoTrajeto } from "./CartaoTrajeto";
import { TextoResposta } from "./TextoResposta";

interface ConversaProps {
  mensagens: Mensagem[];
  andamento: string | null;
  trajetoParcial: Trajeto | null;
  enviando: boolean;
  onRepetir: (pergunta: string) => void;
}

export function Conversa({ mensagens, andamento, trajetoParcial, enviando, onRepetir }: ConversaProps) {
  const painel = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (painel.current) painel.current.scrollTop = painel.current.scrollHeight;
  }, [mensagens, andamento, trajetoParcial]);

  return (
    <div className="conversa font-hand" ref={painel} tabIndex={0} aria-label="Mensagens da conversa">
      <div className="conteudo-conversa">
        {mensagens.map((mensagem, indice) => {
          const pergunta = mensagens.slice(0, indice).reverse().find((anterior) => anterior.autor === "pessoa")?.texto;
          return (
            <section key={mensagem.id} className={`mensagem mensagem-${mensagem.autor} ${mensagem.situacao === "erro" ? "mensagem-erro" : ""}`} aria-label={mensagem.autor === "pessoa" ? "Você" : "Como Usar SP"}>
              <p className="autor-mensagem">{mensagem.autor === "pessoa" ? "Você" : "Como Usar SP"}</p>
              <div className="balao-mensagem"><TextoResposta texto={mensagem.texto} /></div>
              {mensagem.trajeto && <CartaoTrajeto trajeto={mensagem.trajeto} />}
              {mensagem.situacao === "erro" && pergunta && <button className="tentar-novamente" type="button" disabled={enviando} onClick={() => onRepetir(pergunta)}>Tentar novamente ↻</button>}
            </section>
          );
        })}
        <p className="andamento" role="status" aria-live="polite" aria-atomic="true">{andamento ?? ""}</p>
        {trajetoParcial && <CartaoTrajeto trajeto={trajetoParcial} parcial />}
      </div>
    </div>
  );
}
