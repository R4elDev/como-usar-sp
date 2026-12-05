/** Só reconhece pares de **negrito**. Todo o restante é texto escapado pelo React. */
export function TextoResposta({ texto }: { texto: string }) {
  return (
    <div className="whitespace-pre-wrap break-words">
      {texto.split(/(\*\*[^*\n]+\*\*)/g).map((parte, indice) => (
        parte.startsWith("**") && parte.endsWith("**") && parte.length > 4
          ? <strong key={indice}>{parte.slice(2, -2)}</strong>
          : parte
      ))}
    </div>
  );
}
