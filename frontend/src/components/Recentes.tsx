import { perguntaDe, titulo, type Recente } from "@/features/conversa/recentes";

export function Recentes({ recentes, onRepetir }: { recentes: Recente[]; onRepetir: (pergunta: string) => void }) {
  return (
    <section className="recentes" aria-label="Conversas recentes">
      <h2>Recentes</h2>
      {recentes.length === 0 ? <p className="recentes-vazio">Seus caminhos vão aparecer aqui.</p> : (
        <ul>
          {recentes.map((recente, indice) => (
            <li key={titulo(recente)}>
              <button type="button" onClick={() => onRepetir(perguntaDe(recente))} title={titulo(recente)}>
                <span className={`ponto-recente ${indice % 2 ? "ponto-azul" : "ponto-vermelho"}`} aria-hidden="true" />
                <span className="truncate">{titulo(recente)}</span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
