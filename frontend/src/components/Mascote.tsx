import Image from "next/image";

export function Mascote({ emConversa = false }: { emConversa?: boolean }) {
  return (
    <figure className="mascote-ancora">
      <Image id="mascote" src="/marca/mascote-trem.png" alt="Mascote: trem de óculos e fones de ouvido" width={1312} height={1199} unoptimized preload />
      <figcaption className="mascote-etiqueta" aria-hidden={!emConversa}>Como Usar SP</figcaption>
    </figure>
  );
}
