import Image from "next/image";

export function Mascote() {
  return <Image id="mascote" src="/marca/mascote-trem.png" alt="Mascote: trem de óculos e fones de ouvido" width={1312} height={1199} unoptimized preload />;
}
