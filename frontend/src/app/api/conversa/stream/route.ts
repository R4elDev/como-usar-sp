// Ponte entre o navegador e a API: o endereço do backend fica só no servidor.
import { AVISO, COOKIE, ler, maximoConfigurado, selar } from "@/services/limite";
import { LIMITE_DA_MEMORIA, LIMITE_DA_MENSAGEM } from "@/types/conversa";

const ID = /^[A-Za-z0-9-]{8,64}$/;

function erro(status: number, mensagem: string) {
  return Response.json({ mensagem }, { status });
}

export async function POST(pedido: Request) {
  const corpo = await pedido.json().catch(() => null);
  const mensagem = typeof corpo?.mensagem === "string" ? corpo.mensagem.trim() : "";
  const id = corpo?.conversa_id ?? null;
  if (!mensagem || mensagem.length > LIMITE_DA_MENSAGEM) return erro(422, "Mensagem inválida.");
  if (id !== null && (typeof id !== "string" || !ID.test(id))) return erro(422, "Conversa inválida.");

  const memoria = corpo?.memoria ?? null;
  if (memoria !== null && (typeof memoria !== "string" || memoria.length > LIMITE_DA_MEMORIA)) {
    return erro(422, "Conversa inválida.");
  }

  // cada mensagem aceita conta uma; passou do máximo, o visitante recebe um aviso e a IA não é chamada
  const maximo = maximoConfigurado(process.env.LIMITE_DE_MENSAGENS);
  const segredo = process.env.CHAVE_DA_API ?? "";
  let cookieNovo: string | null = null;
  if (maximo) {
    const agora = Math.floor(Date.now() / 1000);
    const guardado = /(?:^|;\s*)uso=([^;]+)/.exec(pedido.headers.get("cookie") ?? "")?.[1];
    const uso = await ler(guardado, segredo, agora);
    if (uso.quantas >= maximo) return erro(429, AVISO(maximo));
    const valor = await selar({ quantas: uso.quantas + 1, expira: uso.expira }, segredo);
    cookieNovo = `${COOKIE}=${valor}; Path=/; HttpOnly; SameSite=Lax; Secure; Max-Age=${Math.max(uso.expira - agora, 1)}`;
  }

  const backend = process.env.BACKEND_URL ?? "http://127.0.0.1:8000";
  const chave = process.env.CHAVE_DA_API;
  try {
    const origem = await fetch(new URL("/conversa/stream", backend), {
      method: "POST",
      redirect: "error",
      headers: { "Content-Type": "application/json", ...(chave && { "x-chave-da-api": chave }) },
      body: JSON.stringify({ mensagem, conversa_id: id, memoria }),
      signal: pedido.signal,
    });
    if (!origem.ok || !origem.body) return erro(origem.status === 503 ? 503 : 502, "Assistente indisponível.");
    return new Response(origem.body, {
      headers: {
        "Content-Type": "text/event-stream; charset=utf-8",
        "Cache-Control": "no-cache, no-transform",
        "X-Accel-Buffering": "no",
        ...(cookieNovo && { "Set-Cookie": cookieNovo }),
      },
    });
  } catch {
    return erro(502, "Assistente indisponível.");
  }
}
