import type { Trajeto } from "@/types/conversa";

const numero = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 1 });
const moeda = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });
const modais = { metro: "Metrô", trem: "Trem", onibus: "Ônibus" };

function linkSeguro(texto: string): string | undefined {
  try {
    const url = new URL(texto);
    return ["https:", "http:"].includes(url.protocol) ? url.href : undefined;
  } catch { return undefined; }
}

function dataLegivel(data: string) {
  const partes = /^(\d{4})-(\d{2})-(\d{2})$/.exec(data);
  return partes ? `${partes[3]}/${partes[2]}/${partes[1]}` : data;
}

export function CartaoTrajeto({ trajeto, parcial = false }: { trajeto: Trajeto; parcial?: boolean }) {
  const { tarifa } = trajeto;
  const fonte = tarifa ? linkSeguro(tarifa.fonte_url) : undefined;
  const fontesDoCaminho = [...new Set([...trajeto.etapas.map((etapa) => etapa.fonte_tempo), ...trajeto.baldeacoes.map((troca) => troca.fonte)].filter(Boolean))];
  return (
    <article className="cartao-trajeto" aria-label={`Trajeto de ${trajeto.origem} para ${trajeto.destino}`}>
      <header className="resumo-trajeto">
        <p className="rotulo-pequeno">{parcial ? "Caminho encontrado · preparando a resposta" : "Seu caminho"}</p>
        <h2>{trajeto.origem} <span aria-hidden="true">→</span><span className="sr-only">para</span> {trajeto.destino}</h2>
        <div className="flex flex-wrap gap-x-6 gap-y-2">
          <p><strong>{numero.format(Math.round(trajeto.minutos_total))} min</strong><span>estimados</span></p>
          <p><strong>{trajeto.num_baldeacoes}</strong><span>{trajeto.num_baldeacoes === 1 ? "baldeação" : "baldeações"}</span></p>
          <p><strong>{tarifa?.valor_brl != null ? moeda.format(tarifa.valor_brl) : "Tarifa não confirmada"}</strong>{tarifa?.valor_brl != null && <span>tarifa · {tarifa.perfil.replaceAll("_", " ")}</span>}</p>
        </div>
      </header>
      <ol className="etapas-trajeto">
        {trajeto.etapas.map((etapa, indice) => (
          <li key={`${indice}-${etapa.rota}`}>
            <span className="numero-etapa" aria-hidden="true">{indice + 1}</span>
            <div className="min-w-0">
              <h3>Embarque em {etapa.embarque}</h3>
              <p><strong>{modais[etapa.modal]} · {etapa.rota}</strong></p>
              <p>Sentido <strong>{etapa.sentido}</strong></p>
              <p>{etapa.paradas} {etapa.paradas === 1 ? "parada" : "paradas"} até <strong>{etapa.desembarque}</strong>.</p>
            </div>
          </li>
        ))}
      </ol>
      {trajeto.baldeacoes.length > 0 && (
        <section className="baldeacoes-trajeto" aria-label="Baldeações">
          <h3>Baldeações</h3>
          <ul>{trajeto.baldeacoes.map((troca, indice) => <li key={`${indice}-${troca.estacao}`}>Troca em <strong>{troca.estacao}</strong> · {numero.format(troca.minutos)} min de caminhada estimados.</li>)}</ul>
        </section>
      )}
      {trajeto.aviso && <p className="aviso-trajeto">{trajeto.aviso}</p>}
      {tarifa && tarifa.observacoes.length > 0 && <ul className="observacoes-tarifa">{tarifa.observacoes.map((observacao, indice) => <li key={indice}>{observacao}</li>)}</ul>}
      <details className="fontes-trajeto" open>
        <summary>Fontes e verificação</summary>
        {fontesDoCaminho.length > 0 && <ul>{fontesDoCaminho.map((texto) => <li key={texto}>{texto}</li>)}</ul>}
        {fonte && <p><a href={fonte} target="_blank" rel="noopener noreferrer">Fonte da tarifa ↗</a></p>}
        {tarifa?.verificado_em && <p>Tarifa verificada em {dataLegivel(tarifa.verificado_em)}.</p>}
        {!fonte && !fontesDoCaminho.length && <p>Fonte não informada.</p>}
      </details>
    </article>
  );
}
