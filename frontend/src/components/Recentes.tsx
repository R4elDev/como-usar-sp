import type { Recente } from "@/features/conversa/recentes";

export function Recentes({ recentes, onAbrir }: { recentes: Recente[]; onAbrir: (id: string) => void }) {
  return (
    <section className="recentes" aria-label="Conversas recentes">
      <h2>Recentes</h2>
      {recentes.length === 0 ? <p className="recentes-vazio">Seus caminhos vão aparecer aqui.</p> : (
        <ul>
          {recentes.map((recente, indice) => (
            <li key={recente.id}>
              <button type="button" onClick={() => onAbrir(recente.id)} title={recente.titulo}>
                <span className={`ponto-recente ${indice % 2 ? "ponto-azul" : "ponto-vermelho"}`} aria-hidden="true" />
                <span className="truncate">{recente.titulo}</span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
