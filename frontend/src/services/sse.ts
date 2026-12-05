import type { Evento } from "@/types/conversa";

const TIPOS = new Set(["inicio", "etapa", "trajeto", "fim", "erro"]);

/** Junta os pedaços que chegam da rede e devolve só os eventos completos. */
export function criarLeitorDeEventos() {
  let resto = "";
  return (pedaco: string): Evento[] => {
    const blocos = (resto + pedaco).replace(/\r\n/g, "\n").split("\n\n");
    resto = blocos.pop() ?? "";
    return blocos.flatMap((bloco) => {
      const linhas = bloco.split("\n");
      const tipo = linhas.find((l) => l.startsWith("event: "))?.slice(7);
      const dados = linhas.find((l) => l.startsWith("data: "))?.slice(6);
      if (!tipo || !dados || !TIPOS.has(tipo)) return [];
      try {
        return [{ tipo, dados: JSON.parse(dados) } as Evento];
      } catch {
        return [];
      }
    });
  };
}
