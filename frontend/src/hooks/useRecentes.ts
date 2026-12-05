"use client";

import { useCallback, useMemo, useSyncExternalStore } from "react";

import { incluir, ler } from "@/features/conversa/recentes";
import type { Trajeto } from "@/types/conversa";

const CHAVE = "como-usar-sp:recentes";
const MUDOU = "como-usar-sp:recentes-mudou";

function assinar(avisar: () => void) {
  window.addEventListener(MUDOU, avisar);
  window.addEventListener("storage", avisar);
  return () => {
    window.removeEventListener(MUDOU, avisar);
    window.removeEventListener("storage", avisar);
  };
}

function guardado(): string | null {
  try {
    return window.localStorage.getItem(CHAVE);
  } catch {
    return null; // navegador com armazenamento bloqueado
  }
}

export function useRecentes() {
  const texto = useSyncExternalStore(assinar, guardado, () => null);
  const recentes = useMemo(() => ler(texto), [texto]);
  const guardar = useCallback((t: Trajeto) => {
    try {
      window.localStorage.setItem(CHAVE, JSON.stringify(incluir(ler(guardado()), t)));
      window.dispatchEvent(new Event(MUDOU));
    } catch {
      // sem armazenamento, a conversa segue normalmente
    }
  }, []);
  return { recentes, guardar };
}
