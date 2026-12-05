// Efeito de digitação sobre um texto que já chegou inteiro e conferido.

const MS_POR_LETRA = 18;
const DURACAO_MAXIMA_MS = 2500;

/** Quanto do texto aparece depois de `decorrido` ms. Textos longos aceleram para não cansar. */
export function trecho(texto: string, decorrido: number): string {
  const letras = Array.from(texto);
  const duracao = Math.min(letras.length * MS_POR_LETRA, DURACAO_MAXIMA_MS);
  if (decorrido >= duracao) return texto;
  const parte = letras.slice(0, Math.floor((letras.length * Math.max(decorrido, 0)) / duracao)).join("");
  // um negrito pela metade apareceria como asteriscos soltos
  const semSobra = parte.replace(/(?<!\*)\*$/, "");
  return (semSobra.split("**").length - 1) % 2 ? `${semSobra}**` : semSobra;
}
