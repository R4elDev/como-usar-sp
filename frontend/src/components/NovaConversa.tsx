import Image from "next/image";

export function NovaConversa({ onClick }: { onClick: () => void }) {
  return (
    <button className="nova-conversa" type="button" onClick={onClick}>
      <Image src="/marca/nova-conversa.png" alt="" width={1312} height={1199} unoptimized />
      <span>Nova conversa</span>
    </button>
  );
}
