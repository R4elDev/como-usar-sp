import { afterEach, describe, expect, it, vi } from "vitest";

import { POST } from "@/app/api/conversa/stream/route";
import { INICIAL, reduzir } from "@/features/conversa/estado";
import { MAXIMO_DE_RECENTES, incluir, ler } from "@/features/conversa/recentes";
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
    let e = reduzir(INICIAL, { tipo: "enviar", id: "1", texto: "oi" });
    expect(e.andamento).not.toBeNull();
    e = reduzir(e, { tipo: "evento", id: "2", evento: { tipo: "fim", dados: { ...fim, situacao: "respondido" } } });
    expect([e.conversaId, e.andamento, e.mensagens.map((m) => m.autor)]).toEqual(["abc-12345", null, ["pessoa", "assistente"]]);
    expect(reduzir(e, { tipo: "nova" })).toEqual(INICIAL);
  });
});

describe("recentes", () => {
  it("não repete, limita e aguenta lixo no armazenamento", () => {
    let lista = ler("lixo");
    for (const destino of ["A", "B", "A", "C", "D", "E", "F"]) lista = incluir(lista, { origem: "Sé", destino });
    expect(lista).toHaveLength(MAXIMO_DE_RECENTES);
    expect(lista.filter((r) => r.destino === "A").length).toBeLessThanOrEqual(1);
    expect(ler('[{"origem":1}]')).toEqual([]);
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
