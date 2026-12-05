interface CartaoAcaoProps {
  id: string;
  titulo: string;
  subtitulo: string;
  emBreve?: boolean;
  onClick?: () => void;
}

export function CartaoAcao({ id, titulo, subtitulo, emBreve = false, onClick }: CartaoAcaoProps) {
  return (
    <button id={id} className="cartao-acao font-hand" type="button" disabled={emBreve} onClick={onClick}>
      {emBreve && <span className="selo-breve">em breve</span>}
      <span className="titulo-acao">{titulo}</span>
      <span className="subtitulo-acao">{subtitulo}</span>
    </button>
  );
}
