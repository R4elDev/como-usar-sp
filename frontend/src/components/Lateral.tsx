import Image from "next/image";
import { useRef } from "react";
import type { Recente } from "@/features/conversa/recentes";
import { NovaConversa } from "./NovaConversa";
import { Recentes } from "./Recentes";

interface LateralProps {
  recentes: Recente[];
  onNova: () => void;
  onRepetir: (pergunta: string) => void;
}

function ConteudoLateral({ recentes, onNova, onRepetir }: LateralProps) {
  return (
    <>
      <Image className="logo-lateral" src="/marca/logo.png" alt="Como Usar SP" width={1752} height={897} unoptimized loading="eager" />
      <NovaConversa onClick={onNova} />
      <section className="caminhos-salvos" aria-label="Caminhos Salvos, em breve">
        <h2>Caminhos Salvos</h2>
        <span className="selo-breve">em breve</span>
      </section>
      <Recentes recentes={recentes} onRepetir={onRepetir} />
    </>
  );
}

export function Lateral(props: LateralProps) {
  const menu = useRef<HTMLDetailsElement>(null);
  function fechar() { if (menu.current) menu.current.open = false; }
  return (
    <>
      <aside className="lateral" aria-label="Suas conversas"><ConteudoLateral {...props} /></aside>
      <header className="cabecalho-mobile">
        <Image src="/marca/logo.png" alt="Como Usar SP" width={1752} height={897} unoptimized loading="eager" />
        <details className="menu-mobile" ref={menu}>
          <summary aria-label="Menu de conversas">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6H21M3 12H21M3 18H21" fill="none" stroke="currentColor" strokeWidth="2" /></svg>
          </summary>
          <aside className="painel-mobile" aria-label="Suas conversas">
            <button className="fechar-menu" type="button" onClick={fechar} aria-label="Fechar menu">×</button>
            <ConteudoLateral {...props} onNova={() => { fechar(); props.onNova(); }} onRepetir={(pergunta) => { fechar(); props.onRepetir(pergunta); }} />
          </aside>
        </details>
      </header>
    </>
  );
}
