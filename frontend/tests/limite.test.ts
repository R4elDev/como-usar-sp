import { describe, expect, it } from "vitest";

import { JANELA_EM_SEGUNDOS, ler, maximoConfigurado, selar } from "@/services/limite";

const AGORA = 1_800_000_000;

describe("limite de mensagens", () => {
  it("começa do zero sem cookie", async () => {
    expect(await ler(undefined, "k", AGORA)).toEqual({ quantas: 0, expira: AGORA + JANELA_EM_SEGUNDOS });
  });

  it("lembra quantas já foram", async () => {
    const cookie = await selar({ quantas: 7, expira: AGORA + 100 }, "k");
    expect(await ler(cookie, "k", AGORA)).toEqual({ quantas: 7, expira: AGORA + 100 });
  });

  it("ignora cookie adulterado ou assinado com outra chave", async () => {
    const cookie = await selar({ quantas: 10, expira: AGORA + 100 }, "k");
    expect((await ler(cookie.replace(/^10/, "1"), "k", AGORA)).quantas).toBe(0);
    expect((await ler(cookie, "outra", AGORA)).quantas).toBe(0);
    expect((await ler("lixo", "k", AGORA)).quantas).toBe(0);
  });

  it("zera depois que a janela acaba", async () => {
    const cookie = await selar({ quantas: 10, expira: AGORA - 1 }, "k");
    expect((await ler(cookie, "k", AGORA)).quantas).toBe(0);
  });

  it("sem configurar, não há limite", () => {
    expect(maximoConfigurado(undefined)).toBeNull();
    expect(maximoConfigurado("abc")).toBeNull();
    expect(maximoConfigurado("10")).toBe(10);
  });
});
