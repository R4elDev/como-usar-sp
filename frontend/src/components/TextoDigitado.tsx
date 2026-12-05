"use client";

import { useEffect, useState } from "react";
import { trecho } from "@/features/conversa/digitacao";
import { TextoResposta } from "./TextoResposta";

/** Mostra a resposta letra por letra. Leitores de tela recebem o texto inteiro de uma vez. */
export function TextoDigitado({ texto }: { texto: string }) {
  const [visivel, setVisivel] = useState("");
  useEffect(() => {
    const semMovimento = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const inicio = performance.now();
    let quadro = requestAnimationFrame(function passo(agora) {
      const parte = semMovimento ? texto : trecho(texto, agora - inicio);
      setVisivel(parte);
      if (parte !== texto) quadro = requestAnimationFrame(passo);
    });
    return () => cancelAnimationFrame(quadro);
  }, [texto]);

  return (
    <>
      <span className="sr-only">{texto}</span>
      <div aria-hidden="true"><TextoResposta texto={visivel} /></div>
    </>
  );
}
