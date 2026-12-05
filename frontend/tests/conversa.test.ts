import { afterEach, describe, expect, it, vi } from "vitest";

import { POST } from "@/app/api/conversa/stream/route";
import { trecho } from "@/features/conversa/digitacao";
import { INICIAL, reduzir } from "@/features/conversa/estado";
import { MAXIMO_DE_RECENTES, incluir, ler, resumir } from "@/features/conversa/recentes";
import { enviarMensagem } from "@/services/conversa";
import { criarLeitorDeEventos } from "@/services/sse";
import type { Evento } from "@/types/conversa";

afterEach(() => vi.unstubAllGlobals());

const bloco = (tipo: string, dados: unknown) => `event: ${tipo}\ndata: ${JSON.stringify(dados)}\n\n`;
const fim = { conversa_id: "abc-12345", situacao: "respondido", resposta: "Vá.", trajeto: null };
const pedido = (corpo: unknown) =>
  new Request("http://local/api/conversa/stream", { method: "POST", body: JSON.stringify(corpo) });

describe("leitor de eventos", () => {
  it("espera o bloco completar mesmo cortado no meio", () => {
    const ler = criarLeitorDeEventos();
    const texto = bloco("etapa", { no: "planejar", texto: "Calculando" });
    expect(ler(texto.slice(0, 9))).toEqual([]);
    expect(ler(texto.slice(9))).toEqual([{ tipo: "etapa", dados: { no: "planejar", texto: "Calculando" } }]);
  });

  it("ignora tipo desconhecido e JSON quebrado", () => {
    const ler = criarLeitorDeEventos();
    expect(ler(bloco("outro", {}) + "event: fim\ndata: {\n\n")).toEqual([]);
  });
});

describe("envio", () => {
  const receber = async (corpo: string, status = 200) => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response(corpo, { status })));
    const eventos: Evento[] = [];
    await enviarMensagem("oi", null, (e) => eventos.push(e));
    return eventos.map((e) => e.tipo);
  };

  it("entrega os eventos em ordem", async () => {
    expect(await receber(bloco("inicio", { conversa_id: "x", texto: "y" }) + bloco("fim", fim))).toEqual(["inicio", "fim"]);
  });

  it("vira erro se a API falha ou o fluxo acaba sem fim", async () => {
    expect(await receber("", 502)).toEqual(["erro"]);
    expect(await receber(bloco("etapa", { no: "a", texto: "b" }))).toEqual(["etapa", "erro"]);
  });
});

describe("estado", () => {
  it("guarda a conversa e limpa o andamento no fim", () => {
    let e = reduzir(INICIAL, { tipo: "enviar", id: "1", texto: "oi", conversaId: "abc-12345" });
    expect(e.andamento).not.toBeNull();
    e = reduzir(e, { tipo: "evento", id: "2", evento: { tipo: "fim", dados: { ...fim, situacao: "respondido" } } });
    expect([e.conversaId, e.andamento, e.mensagens.map((m) => m.autor)]).toEqual(["abc-12345", null, ["pessoa", "assistente"]]);
    expect(reduzir(e, { tipo: "nova" })).toEqual(INICIAL);
  });
});

describe("recentes", () => {
  const rota = (destino: string) => ({
    origem: "Sé", destino, etapas: [], baldeacoes: [], num_baldeacoes: 0, minutos_total: 5, aviso: "", tarifa: null,
  });
  const conversa = (id: string, destino: string) =>
    resumir(id, [{ id: "m", autor: "assistente", texto: "ok", situacao: "respondido", trajeto: rota(destino) }])!;

  it("guarda uma entrada por conversa, a mais nova primeiro, com limite", () => {
    let lista = ler("lixo");
    for (const id of ["1", "2", "1", "3", "4", "5", "6"]) lista = incluir(lista, conversa(id, "Luz"));
    expect(lista).toHaveLength(MAXIMO_DE_RECENTES);
    expect(lista.map((r) => r.id)).toEqual(["6", "5", "4", "3", "1"]);
  });

  it("já entra na lista com a primeira pergunta, antes da resposta", () => {
    const estado = reduzir(INICIAL, { tipo: "enviar", id: "p", texto: "eae", conversaId: "abc-12345" });
    expect(resumir(estado.conversaId!, estado.mensagens)?.titulo).toBe("eae");
  });

  it("não lista conversa vazia e descarta o formato antigo", () => {
    expect(resumir("1", [])).toBeNull();
    expect(ler('[{"origem":"Sé","destino":"Luz"}]')).toEqual([]);
  });

  it("reabre a conversa salva com as mensagens, sem enviar nada", () => {
    const [salva] = ler(JSON.stringify([conversa("abc-12345", "Luz")]));
    const estado = reduzir(INICIAL, { tipo: "abrir", conversaId: salva.id, mensagens: salva.mensagens });
    expect(salva.titulo).toBe("Sé - Luz");
    expect(estado).toMatchObject({ conversaId: "abc-12345", andamento: null });
    expect(estado.mensagens).toEqual(salva.mensagens);
  });
});

describe("ponte com a API", () => {
  it("recusa entrada inválida sem chamar o backend", async () => {
    const f = vi.fn();
    vi.stubGlobal("fetch", f);
    for (const corpo of [{}, { mensagem: " " }, { mensagem: "x".repeat(501) }, { mensagem: "oi", conversa_id: "../x" }]) {
      expect((await POST(pedido(corpo))).status).toBe(422);
    }
    expect(f).not.toHaveBeenCalled();
  });

  it("repassa o fluxo e esconde o detalhe da falha", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response(bloco("fim", fim))));
    const ok = await POST(pedido({ mensagem: "oi" }));
    expect(ok.headers.get("content-type")).toContain("text/event-stream");
    expect(await ok.text()).toContain("event: fim");
    vi.stubGlobal("fetch", vi.fn(async () => Promise.reject(new Error("segredo interno"))));
    const falha = await POST(pedido({ mensagem: "oi" }));
    expect(falha.status).toBe(502);
    expect(await falha.text()).not.toContain("segredo");
  });
});

describe("digitação", () => {
  it("revela aos poucos e termina no texto inteiro", () => {
    const texto = "Achei seu caminho até a Sé.";
    expect(trecho(texto, 0)).toBe("");
    const meio = trecho(texto, 200);
    expect(texto.startsWith(meio) && meio.length > 0 && meio.length < texto.length).toBe(true);
    expect(trecho(texto, 10_000)).toBe(texto);
  });

  it("não deixa asteriscos soltos no meio de um negrito", () => {
    const texto = "Desça na **Ana Rosa** agora.";
    for (let ms = 0; ms < 600; ms += 7) {
      const parte = trecho(texto, ms);
      expect((parte.split("**").length - 1) % 2).toBe(0);
    }
  });
});

describe("memória da conversa", () => {
  it("guarda o pacote do servidor e o leva junto ao reabrir", () => {
    let e = reduzir(INICIAL, { tipo: "enviar", id: "1", texto: "oi", conversaId: "abc-12345" });
    e = reduzir(e, { tipo: "evento", id: "2", evento: { tipo: "fim", dados: { ...fim, situacao: "respondido", memoria: "pacote" } } });
    const [salva] = ler(JSON.stringify([resumir(e.conversaId!, e.mensagens, e.memoria)]));
    const aberta = reduzir(INICIAL, { tipo: "abrir", conversaId: salva.id, mensagens: salva.mensagens, memoria: salva.memoria });
    expect(aberta.memoria).toBe("pacote");
  });
});
