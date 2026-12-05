"""O agente da conversa (usa LLM): fala com a pessoa e decide quando chamar uma ferramenta.

As ferramentas só são declaradas aqui; quem executa é o grafo, em código. O texto livre da IA
passa por uma conferência antes de ser entregue.
"""

from __future__ import annotations

import re
import unicodedata

from langchain_core.language_models import LanguageModelLike
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool

from app.agents.prompts import CONVERSA, VERSAO_CONVERSA
from app.agents.resposta import _COR, _LINHA, corrigir_portugues
from app.schemas.conversa import Estado, Perfil
from app.services.grafo import normalizar


@tool
def planejar_trajeto(
    origem: str | None = None,
    destino: str | None = None,
    perfil: Perfil | None = None,
    inverter: bool = False,
) -> str:
    """Calcula o caminho e a tarifa entre duas estações. Envie só o que a pessoa disse agora;
    o sistema lembra o resto. Use inverter=true quando ela pedir a volta."""
    return ""


@tool
def consultar_estacao(nome: str) -> str:
    """Quais linhas atendem uma estação e que ligações a pé ela tem."""
    return ""


@tool
def estacoes_da_linha(numero: str) -> str:
    """Lista em ordem as estações de uma linha de metrô ou trem."""
    return ""


@tool
def status_das_linhas() -> str:
    """Use quando perguntarem se uma linha está funcionando, parada, lotada ou atrasada."""
    return ""


FERRAMENTAS = [planejar_trajeto, consultar_estacao, estacoes_da_linha, status_das_linhas]

_PRECO = re.compile(r"r\$\s*\d+(?:[.,]\d{2})?")
_MINUTOS = re.compile(r"\b(\d+)\s*min")
_ORIENTACAO = re.compile(r"\b(?:embarque (?:em|na|no)|desca (?:em|na|no)|baldeie)\b")
_STATUS = re.compile(r"\b(?:esta|estao|segue|seguem) (?:funcionando|operando|parad|normal|lotad)")


def _sem_pensamento(texto: str) -> str:
    return re.sub(r"(?s)<thinking>.*?</thinking>", "", texto).strip()


def texto_de(mensagem: AIMessage) -> str:
    return corrigir_portugues(_sem_pensamento(str(mensagem.text)))


def citadas(texto: str, estacoes: tuple[str, ...]) -> set[str]:
    """Estações escritas no texto como nome próprio. A inicial maiúscula separa "Sé" de "se"."""
    sem_acento = "".join(
        c for c in unicodedata.normalize("NFD", texto) if not unicodedata.combining(c)
    )
    achadas = set()
    for nome in estacoes:
        base = nome.split(" (")[0].strip()
        formas = [(base, texto)]
        if len(base) >= 6:  # nomes longos valem também sem acento; os curtos se confundiriam
            limpa = "".join(
                c for c in unicodedata.normalize("NFD", base) if not unicodedata.combining(c)
            )
            formas.append((limpa, sem_acento))
        for forma, onde in formas:
            padrao = rf"(?<!\w){re.escape(forma[0])}(?i:{re.escape(forma[1:])})(?!\w)"
            if re.search(padrao, onde):
                achadas.add(base)
    return achadas


_HORA = re.compile(r"\b\d{1,2}\s?h(?:\d{2})?\b|\b\d{1,2}:\d{2}\b|meia[- ]noite")
# assuntos sem nenhuma fonte nos dados: só podem aparecer em pergunta ou dizendo que não sabe
_SEM_FONTE = re.compile(
    r"\b(?:permit|proib|pode levar|gratis|gratuit|de graca|nao paga|isent|bicicl|bagage|animais"
    r"|funciona (?:de|das|ate)|abre as|fecha as)"
)
_NAO_SEI = re.compile(
    r"\bnao (?:tenho|sei|busco|consigo|posso confirmar|faco)\b|\bsem (?:dados|informac)"
    r"|canais oficiais|\bconfira\b|\bconsulte\b"
)


def _afirma_sem_fonte(texto: str) -> bool:
    for frase in re.findall(r"[^.!?\n]+[.!?]?", texto):
        simples = normalizar(frase.replace("*", ""))
        if frase.rstrip().endswith("?") or _NAO_SEI.search(simples):
            continue
        if _SEM_FONTE.search(simples):
            return True
    return False


_DUVIDA = re.compile(
    r"\bnao (?:e|eh) (?:uma )?estacao\b|\bse\b[^.?!]*\b(?:e|eh)\b[^.?!]*\bestacao\b"
    r"|\bconfirmar se\b[^.?!]*\bestacao\b"
)


def _duvida_de_estacao(texto: str, estacoes: tuple[str, ...]) -> str | None:
    """A IA negou ou perguntou se um nome é estação, sendo que ele está nos dados."""
    for frase in re.findall(r"[^.!?\n]+[.!?]?", texto.replace("*", "")):
        if _DUVIDA.search(normalizar(frase)) and (nomes := sorted(citadas(frase, estacoes))):
            return nomes[0]
    return None


def mencionadas(pergunta: str, estacoes: tuple[str, ...]) -> list[str]:
    """Estações que a pessoa escreveu, em qualquer caixa. Nomes longos valem sem acento."""
    escrito, limpo = pergunta.lower(), normalizar(pergunta)
    achadas = []
    for nome in estacoes:
        base = nome.split(" (")[0].strip()
        formas = [(base.lower(), escrito)]
        if len(base) >= 5:  # "se" sem acento não é a Sé
            formas.append((normalizar(base), limpo))
        if base not in achadas and any(
            re.search(rf"(?<!\w){re.escape(forma)}(?!\w)", onde) for forma, onde in formas
        ):
            achadas.append(base)
    # "Campo Limpo Paulista" não é também "Campo Limpo" nem "Paulista"
    return [n for n in achadas if not any(n != m and n.lower() in m.lower() for m in achadas)]


def conferir_conversa(
    texto: str, fontes: str, pergunta: str, estacoes: tuple[str, ...] = ()
) -> str | None:
    """Motivo para rejeitar uma fala livre da IA, ou None.

    `fontes` é o que veio das ferramentas (agora ou antes na conversa). Pega as invenções mais
    graves: preço, tempo, linha, cor, estação, instrução de embarque e situação de linha.
    `pergunta` é tudo o que a pessoa disse ou o sistema guardou.
    """
    if not texto:
        return "texto vazio"
    simples = normalizar(texto.replace("*", ""))
    base = normalizar(fontes)
    citado = f"{base} {normalizar(pergunta)}"
    if any(valor not in base for valor in _PRECO.findall(simples)):
        return "escreveu um preço que não veio das ferramentas"
    if any(not re.search(rf"\b{n}\s*min", base) for n in _MINUTOS.findall(simples)):
        return "escreveu um tempo que não veio das ferramentas"
    conhecidas = {int(n) for n in _LINHA.findall(citado)}
    if {int(n) for n in _LINHA.findall(simples)} - conhecidas:
        return "citou uma linha que não veio das ferramentas"
    if any(cor not in citado for cor in _COR.findall(simples)):
        return "citou cor ou apelido de linha"
    for nome in sorted(citadas(texto, estacoes)):
        if not re.search(rf"(?<!\w){re.escape(normalizar(nome))}(?!\w)", citado):
            return f"citou a estação {nome}, que não veio da pessoa nem das ferramentas"
    if any(hora not in base for hora in _HORA.findall(simples)):
        return "escreveu um horário que não veio das ferramentas"
    if _afirma_sem_fonte(texto):
        return "afirmou uma regra da rede sem ter fonte: diga que não sabe"
    if nome := _duvida_de_estacao(texto, estacoes):
        return f"pôs em dúvida que {nome} seja estação, e ela existe nos dados"
    if _ORIENTACAO.search(simples) and not base:
        return "deu orientação de caminho sem consultar o trajeto"
    for frase in re.split(r"[.!?\n]", simples):
        if _STATUS.search(frase) and not re.search(r"\b(?:nao|se)\b", frase):
            return "afirmou a situação de uma linha"
    return None


def mensagens_para_ia(
    estado: Estado, recusa: str | None = None, reconhecidas: list[str] | None = None
) -> list[BaseMessage]:
    sistema = CONVERSA.format(origem=estado.origem, destino=estado.destino, perfil=estado.perfil)
    if reconhecidas:
        sistema += (
            f"\n\nO sistema reconheceu nesta mensagem, como estações que existem: "
            f"{', '.join(reconhecidas)}. Não pergunte se são estações."
        )
    if recusa:  # vai no system prompt: como mensagem, a IA respondia ao aviso na frente da pessoa
        sistema += (
            f"\n\nUma resposta que você ia enviar foi barrada: {recusa}. A pessoa não a viu e não "
            "sabe disso: não peça desculpa nem comente. Responda sem esse problema; se ela disse um "
            "lugar, chame a ferramenta."
        )
    antes = [
        HumanMessage(t.texto) if t.autor == "pessoa" else AIMessage(t.texto[:700])
        for t in estado.historico
    ]
    return [SystemMessage(sistema), *antes, HumanMessage(estado.mensagem), *estado.passos]


def falar(
    llm: LanguageModelLike,
    mensagens: list[BaseMessage],
    config: RunnableConfig,
    obrigar: bool = False,
) -> AIMessage:
    """`obrigar` exige que a IA responda pedindo uma ferramenta."""
    extra = {"tool_choice": "any"} if obrigar else {}
    com_ferramentas = llm.bind_tools(FERRAMENTAS, **extra) if hasattr(llm, "bind_tools") else llm
    return com_ferramentas.invoke(mensagens, {**config, "run_name": VERSAO_CONVERSA})
