import { describe, expect, it } from "vitest";

import type { Mensagem } from "@/features/conversa/estado";
import { apresentar, caminhadaApos } from "@/features/conversa/resumo";
import type { Etapa, Trajeto } from "@/types/conversa";

const etapa = (embarque: string, desembarque: string): Etapa => ({
  rota: "Linha 2", modal: "metro", sentido: desembarque, embarque, desembarque,
  paradas: 1, minutos_viagem: 2, minutos_espera: 1, fonte_tempo: "GTFS",
});
const trajeto = (minutos: number): Trajeto => ({
  origem: "Vila Madalena", destino: "Higienópolis",
  etapas: [etapa("Vila Madalena", "Paulista"), etapa("Consolação", "Higienópolis")],
  baldeacoes: minutos ? [{ estacao: "Paulista", minutos, fonte: "GTFS" }] : [],
  num_baldeacoes: 1, minutos_total: 20, aviso: "", tarifa: null,
});
const mensagem = (parte: Partial<Mensagem>): Mensagem => ({
  id: "1", autor: "assistente", texto: "Texto longo.", situacao: "respondido", trajeto: trajeto(5), ...parte,
});

describe("apresentação da resposta", () => {
  it("resume quando há rota e guarda o texto completo", () => {
    expect(apresentar(mensagem({}))).toEqual({
      frase: "Achei seu caminho até Higienópolis. Olha só:", explicacao: "Texto longo.",
    });
  });

  it("deixa à vista o lugar achado no mapa", () => {
    const comLugar = { ...trajeto(5), lugares: ["Achei a Loja no OpenStreetMap."] };
    expect(apresentar(mensagem({ trajeto: comLugar })).frase).toBe(
      "Achei a Loja no OpenStreetMap. Achei seu caminho até Higienópolis. Olha só:",
    );
  });

  it("mostra inteiro sem rota, em erro ou na fala da pessoa", () => {
    for (const parte of [{ trajeto: null }, { situacao: "erro" as const }, { autor: "pessoa" as const }]) {
      expect(apresentar(mensagem(parte))).toEqual({ frase: "Texto longo.", explicacao: null });
    }
  });
});

describe("troca a pé", () => {
  it("avisa quando a parada muda de nome", () => {
    expect(caminhadaApos(trajeto(5), 0)).toBe("Desça em Paulista e caminhe até Consolação (cerca de 5 min a pé).");
  });

  it("não inventa tempo sem dado", () => {
    expect(caminhadaApos(trajeto(0), 0)).toBe("Desça em Paulista e caminhe até Consolação.");
  });

  it("fica calada na última etapa", () => {
    expect(caminhadaApos(trajeto(5), 1)).toBeNull();
  });
});
