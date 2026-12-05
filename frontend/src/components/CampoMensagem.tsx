import type { Ref } from "react";
import { LIMITE_DA_MENSAGEM } from "@/types/conversa";

interface CampoMensagemProps {
  ref: Ref<HTMLTextAreaElement>;
  valor: string;
  onChange: (texto: string) => void;
  onEnviar: () => void;
  enviando: boolean;
}

export function CampoMensagem({ ref, valor, onChange, onEnviar, enviando }: CampoMensagemProps) {
  return (
    <form id="campo-mensagem" className="campo-mensagem" onSubmit={(evento) => { evento.preventDefault(); onEnviar(); }} aria-label="Enviar uma mensagem">
      <label className="sr-only" htmlFor="mensagem">Para onde você quer ir?</label>
      <textarea
        ref={ref}
        id="mensagem"
        className="font-hand"
        rows={1}
        maxLength={LIMITE_DA_MENSAGEM}
        value={valor}
        onChange={(evento) => onChange(evento.target.value)}
        onKeyDown={(evento) => {
          if (evento.key === "Enter" && !evento.shiftKey && !evento.nativeEvent.isComposing) {
            evento.preventDefault();
            onEnviar();
          }
        }}
        placeholder="Para onde você quer ir?"
        aria-describedby="limite-mensagem"
        enterKeyHint="send"
      />
      <button className="botao-enviar" type="submit" disabled={enviando || !valor.trim()} aria-label={enviando ? "Aguardando resposta" : "Enviar mensagem"}>
        <svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 26V6M6 16 16 6 26 16" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" fill="none" /></svg>
      </button>
      <span id="limite-mensagem" className="sr-only">Até {LIMITE_DA_MENSAGEM} caracteres. Enter envia; Shift e Enter adiciona uma linha.</span>
      {valor.length > LIMITE_DA_MENSAGEM - 50 && <span className="contador-mensagem" aria-live="polite">{valor.length}/{LIMITE_DA_MENSAGEM}</span>}
    </form>
  );
}
