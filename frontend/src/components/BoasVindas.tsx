import { Mascote } from "./Mascote";

export function BoasVindas() {
  return (
    <section id="boas-vindas" className="boas-vindas font-hand" aria-labelledby="titulo">
      <Mascote />
      <h1 id="titulo">Bora pra onde hoje?</h1>
      <p>São Paulo é um caos, mas a gente chega lá.</p>
    </section>
  );
}
