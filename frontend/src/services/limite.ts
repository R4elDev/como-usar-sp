// Limite de mensagens por visitante: um cookie assinado guarda quantas já foram e quando a janela acaba.
// Sem login, quem limpa os cookies começa de novo; serve para um projeto aberto a poucas pessoas.

export const COOKIE = "uso";
export const JANELA_EM_SEGUNDOS = 24 * 60 * 60;
export const AVISO = (maximo: number) =>
  `Você já usou as ${maximo} mensagens de teste deste projeto. Obrigado por experimentar o Como Usar SP!`;

export interface Uso {
  quantas: number;
  expira: number; // segundos desde 1970
}

async function assinar(texto: string, chave: string): Promise<string> {
  const k = await crypto.subtle.importKey("raw", new TextEncoder().encode(chave), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const bytes = new Uint8Array(await crypto.subtle.sign("HMAC", k, new TextEncoder().encode(texto)));
  return Array.from(bytes, (b) => b.toString(16).padStart(2, "0")).join("");
}

export async function selar(uso: Uso, chave: string): Promise<string> {
  const corpo = `${uso.quantas}.${uso.expira}`;
  return `${corpo}.${await assinar(corpo, chave)}`;
}

/** O uso guardado no cookie; sem cookie, vencido ou adulterado, começa do zero. */
export async function ler(cookie: string | undefined, chave: string, agora: number): Promise<Uso> {
  const [quantas, expira, assinatura] = (cookie ?? "").split(".");
  const novo: Uso = { quantas: 0, expira: agora + JANELA_EM_SEGUNDOS };
  if (!/^\d{1,4}$/.test(quantas ?? "") || !/^\d{9,12}$/.test(expira ?? "") || !assinatura) return novo;
  if (assinatura !== (await assinar(`${quantas}.${expira}`, chave))) return novo;
  return Number(expira) > agora ? { quantas: Number(quantas), expira: Number(expira) } : novo;
}

export function maximoConfigurado(valor: string | undefined): number | null {
  const n = Number(valor);
  return Number.isInteger(n) && n > 0 ? n : null; // sem configurar, não há limite (desenvolvimento)
}
