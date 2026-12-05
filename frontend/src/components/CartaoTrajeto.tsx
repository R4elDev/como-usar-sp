import type { Trajeto } from "@/types/conversa";
import { caminhadaApos } from "@/features/conversa/resumo";
import { TextoResposta } from "./TextoResposta";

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

export function CartaoTrajeto({ trajeto, parcial = false, explicacao = null }: { trajeto: Trajeto; parcial?: boolean; explicacao?: string | null }) {
  const { tarifa } = trajeto;
  const fonte = tarifa ? linkSeguro(tarifa.fonte_url) : undefined;
  const fontesDoCaminho = [...new Set([...trajeto.etapas.map((etapa) => etapa.fonte_tempo), ...trajeto.baldeacoes.map((troca) => troca.fonte)].filter(Boolean))];
  const caminhadas = trajeto.etapas.map((_, indice) => caminhadaApos(trajeto, indice));
  const trocasRestantes = trajeto.baldeacoes.filter((troca) => !trajeto.etapas.some((etapa, indice) => caminhadas[indice] && etapa.desembarque.trim().localeCompare(troca.estacao.trim(), "pt-BR", { sensitivity: "base" }) === 0));
  return (
    <article className="cartao-trajeto" aria-label={`Trajeto de ${trajeto.origem} para ${trajeto.destino}`}>
      <header className="resumo-trajeto">
        {parcial && <p className="rotulo-pequeno">Caminho encontrado · preparando a resposta</p>}
        <h2>{trajeto.origem} <span aria-hidden="true">→</span><span className="sr-only">para</span> {trajeto.destino}</h2>
        <dl className="indicadores-trajeto">
          <div><dt>Tempo estimado</dt><dd>{numero.format(Math.round(trajeto.minutos_total))} min</dd></div>
          <div><dt>{trajeto.num_baldeacoes === 1 ? "Baldeação" : "Baldeações"}</dt><dd>{trajeto.num_baldeacoes}</dd></div>
          <div className={tarifa?.valor_brl == null ? "tarifa-pendente" : undefined}>
            <dt className={tarifa?.valor_brl == null ? "sr-only" : undefined}>Tarifa{tarifa ? ` · ${tarifa.perfil.replaceAll("_", " ")}` : ""}</dt>
            <dd>{tarifa?.valor_brl != null ? moeda.format(tarifa.valor_brl) : "Tarifa não confirmada"}</dd>
          </div>
        </dl>
      </header>
      <ol className="etapas-trajeto">
        {trajeto.etapas.map((etapa, indice) => (
          <li key={`${indice}-${etapa.rota}`}>
            <span className="numero-etapa" aria-hidden="true">{indice + 1}</span>
            <div className="min-w-0">
              <h3>{etapa.embarque} <span aria-hidden="true">→</span><span className="sr-only">até</span> {etapa.desembarque}</h3>
              <p><strong>{modais[etapa.modal]} · {etapa.rota}</strong></p>
              <p>Sentido <strong>{etapa.sentido}</strong> · {etapa.paradas} {etapa.paradas === 1 ? "parada" : "paradas"}</p>
              {caminhadas[indice] && <p className="caminhada-trajeto">{caminhadas[indice]}</p>}
            </div>
          </li>
        ))}
      </ol>
      {trocasRestantes.length > 0 && (
        <section className="baldeacoes-trajeto" aria-label="Baldeações">
          <h3>Baldeações</h3>
          <ul>{trocasRestantes.map((troca, indice) => <li key={`${indice}-${troca.estacao}`}>Troca em <strong>{troca.estacao}</strong> · {numero.format(troca.minutos)} min a pé, estimados.</li>)}</ul>
        </section>
      )}
      <details className="detalhes-trajeto">
        <summary>Ver detalhes</summary>
        <div className="conteudo-detalhes">
          {explicacao && <section className="explicacao-trajeto" aria-label="Explicação completa"><TextoResposta texto={explicacao} /></section>}
          {trajeto.aviso && <p className="aviso-trajeto">{trajeto.aviso}</p>}
          {tarifa && tarifa.observacoes.length > 0 && <ul className="observacoes-tarifa">{tarifa.observacoes.map((observacao, indice) => <li key={indice}>{observacao}</li>)}</ul>}
          <section className="fontes-trajeto" aria-label="Fontes e verificação">
            <h3>Fontes e verificação</h3>
            {fontesDoCaminho.length > 0 && <ul>{fontesDoCaminho.map((texto) => <li key={texto}>{texto}</li>)}</ul>}
            {fonte && <p><a href={fonte} target="_blank" rel="noopener noreferrer">Fonte da tarifa ↗</a></p>}
            {tarifa?.verificado_em && <p>Tarifa verificada em {dataLegivel(tarifa.verificado_em)}.</p>}
            {!fonte && !fontesDoCaminho.length && <p>Fonte não informada.</p>}
          </section>
        </div>
      </details>
    </article>
  );
}
