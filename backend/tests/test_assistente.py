"""Grafo de IA com LLM de mentira: sem rede, sem chave e sem custo."""

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.runnables import RunnableLambda

from app.agents.conversa import conferir_conversa, mencionadas
from app.agents.modelos import agente_de_mentira, chamada_para, criar_bedrock, criar_simulado
from app.agents.prompts import JUDGE_CONVERSA
from app.agents.resposta import conferir_texto, explicar_sem_ia, sem_emojis
from app.config import Configuracao
from app.evaluation.validador import validar_trajeto
from app.main import app
from app.schemas.trajeto import TrajetoEncontrado
from app.services.conversa import Assistente
from app.services.grafo import construir_rede
from app.services.gtfs import carregar
from app.services.rotas import planejar
from app.services.tarifas import carregar_tabela
from app.tools.resolver import resolver

FIXTURE = Path(__file__).parent / "fixtures" / "gtfs"
TARIFAS = carregar_tabela(Path(__file__).resolve().parents[2] / "datasets" / "tarifas.json")
CURADO = {
    "baldeacao_mesmo_nome": {"segundos": 240, "fonte": "estimado"},
    "nomes_ambiguos": {"avenida": ["Estação A", "Estação C"]},
    "nomes_alternativos": {"Estação D": ["fim da linha"]},
}
REDE = construir_rede(carregar(FIXTURE), CURADO)


def llm(*intencoes, texto=""):
    """Agente de mentira: segue as intenções em ordem; para a redação, devolve `texto`."""
    fila = list(intencoes)
    pedidos = []
    agir = agente_de_mentira(lambda _: fila.pop(0))

    def responder(mensagens):
        pedidos.append(mensagens)
        return agir(mensagens, texto)

    return RunnableLambda(responder), pedidos


def trajeto(origem="Estação A", destino="Estação D", **extra):
    return {"tipo": "trajeto", "origem": origem, "destino": destino, **extra}


def assistente(*intencoes, texto=""):
    modelo, pedidos = llm(*intencoes, texto=texto)
    return Assistente(modelo, REDE, TARIFAS), pedidos


def test_trajeto_completo_com_dados_do_planejador():
    a, pedidos = assistente(trajeto())
    r = a.perguntar("como vou da A até a D?")
    assert r.situacao == "respondido" and r.trajeto.num_baldeacoes == 1
    assert r.trajeto.tarifa is not None
    assert "Fontes:" in r.resposta and "Tempo estimado: 18 min" in r.resposta
    assert len(pedidos) == 2  # só duas chamadas de LLM: pedir a ferramenta e redigir


def test_falta_origem_pergunta_e_a_memoria_completa():
    a, pedidos = assistente(
        {"tipo": "trajeto", "destino": "Estação D"}, {"tipo": "trajeto", "origem": "Estação A"}
    )
    r1 = a.perguntar("quero ir para a D")
    assert r1.situacao == "precisa_info" and "De qual estação" in r1.resposta
    assert len(pedidos) == 2  # pedir a ferramenta e transformar o retorno em fala
    r2 = a.perguntar("saio da A", r1.conversa_id)
    assert r2.trajeto.origem == "Estação A" and r2.trajeto.destino == "Estação D"


def test_continuacao_inverte_e_troca_perfil():
    a, _ = assistente(trajeto(), {"tipo": "trajeto", "inverter": True, "perfil": "estudante"})
    r1 = a.perguntar("de A para D")
    r2 = a.perguntar("e a volta, como estudante?", r1.conversa_id)
    estado = a.grafo.get_state(a.configuracao(r1.conversa_id)).values
    assert (estado["origem"], estado["destino"]) == ("Estação D", "Estação A")
    assert estado["perfil"] == "estudante"
    # a rede de teste só tem viagens de ida: a volta não existe e isso é dito, não inventado
    assert r2.situacao == "nao_sei" and r2.trajeto is None


def test_continuacao_troca_so_o_perfil():
    a, _ = assistente(trajeto(), {"tipo": "trajeto", "perfil": "estudante"})
    r1 = a.perguntar("de A para D")
    r2 = a.perguntar("e como estudante?", r1.conversa_id)
    assert r2.trajeto.destino == "Estação D" and r2.trajeto.tarifa.perfil == "estudante"


def test_conversas_diferentes_nao_se_misturam():
    a, _ = assistente(trajeto(), {"tipo": "trajeto", "inverter": True})
    a.perguntar("de A para D")
    assert a.perguntar("e a volta?").situacao == "precisa_info"


def test_lugar_desconhecido_nao_inventa():
    a, _ = assistente(trajeto(destino="Atlântida"))
    r = a.perguntar("de A para Atlântida")
    assert r.situacao == "precisa_info" and r.trajeto is None and "Não encontrei" in r.resposta


def test_conversa_cita_o_nome_que_nao_achou_no_trajeto():
    a, _ = assistente(trajeto(destino="Atlântida"))
    assert '"Atlântida"' in a.perguntar("de A para Atlântida").resposta


def test_conversa_aceita_terminal_e_vl_e_segue_o_trajeto():
    a, _ = assistente(trajeto(origem="term. Estação A"))
    r = a.perguntar("de term. Estação A para D")
    assert r.trajeto is not None and r.trajeto.origem == "Estação A"


def test_pergunta_sobre_estacao_desconhecida_cita_o_nome():
    a, _ = assistente({"tipo": "estacao", "estacao": "Atlântida"})
    r = a.perguntar("o que tem em Atlântida?")
    assert r.situacao == "precisa_info" and '"Atlântida"' in r.resposta


def test_nome_ambiguo_pergunta_em_vez_de_escolher():
    a, _ = assistente(trajeto(destino="avenida"))
    r = a.perguntar("de A para a avenida")
    assert r.trajeto is None and "Estação A ou Estação C" in r.resposta


def test_status_de_linha_e_declarado_como_desconhecido():
    a, _ = assistente({"tipo": "status", "linha": "1"})
    r = a.perguntar("a linha 1 está parada?")
    assert r.situacao == "nao_sei" and "tempo real" in r.resposta


def test_informa_estacoes_da_linha():
    a, _ = assistente({"tipo": "linha", "linha": "linha 1"})
    assert "Estação B" in a.perguntar("quais estações da linha 1?").resposta


def test_ia_fora_do_ar_vira_erro_amigavel():
    def cair(_):
        raise TimeoutError

    r = Assistente(RunnableLambda(cair), REDE, TARIFAS).perguntar("oi")
    assert r.situacao == "erro" and r.trajeto is None


julgados: list[str] = []


def test_a_fala_chega_sem_emojis():
    a, _ = falante("E aí! 🚇 Onde você está? 😅🗺️\nPara onde vai? 🇧🇷")
    assert a.perguntar("oi").resposta == "E aí! Onde você está?\nPara onde vai?"


def test_sem_emojis_preserva_texto_e_setas():
    assert sem_emojis("Sé → Luz: R$ 5,40 (1º).") == "Sé → Luz: R$ 5,40 (1º)."


def test_limite_da_aws_avisa_para_esperar():
    class ThrottlingException(Exception):
        pass

    def cair(_):
        raise ThrottlingException

    r = Assistente(RunnableLambda(cair), REDE, TARIFAS).perguntar("oi")
    assert r.situacao == "erro" and "Espere um minutinho" in r.resposta


def falante(*falas, aprova=True):
    fila = list(falas)
    pedidos = []
    julgados.clear()

    def responder(mensagens):
        if mensagens[0].content == JUDGE_CONVERSA:
            julgados.append(json.loads(mensagens[-1].content)["resposta"])
            return AIMessage(json.dumps({"motivo": "teste", "aprovada": aprova}))
        pedidos.append(mensagens)
        return AIMessage(fila.pop(0))

    return Assistente(RunnableLambda(responder), REDE, TARIFAS), pedidos


def test_cumprimento_recebe_a_fala_da_ia():
    a, _ = falante("E aí! Em qual estação você está e para onde vai?")
    r = a.perguntar("eae")
    assert r.resposta == "E aí! Em qual estação você está e para onde vai?"
    assert r.situacao == "precisa_info" and r.trajeto is None


def test_a_ia_recebe_a_conversa_anterior():
    a, pedidos = falante("Para onde você vai?", "E de onde você sai?")
    r = a.perguntar("eae")
    a.perguntar("A", r.conversa_id)
    assert [m.content for m in pedidos[1][1:]] == ["eae", "Para onde você vai?", "A"]


def test_fala_com_preco_inventado_ganha_segunda_chance():
    a, pedidos = falante("Custa R$ 1,00!", "Me diga as estações que eu calculo.")
    r = a.perguntar("quanto custa?")
    assert r.resposta == "Me diga as estações que eu calculo." and len(pedidos) == 2


def test_segunda_chance_pode_chamar_a_ferramenta():
    fila = [AIMessage("Pegue a linha 9."), chamada_para({"tipo": "trajeto", "origem": "Estação A"})]

    def responder(mensagens):
        if isinstance(mensagens[-1], ToolMessage):
            return AIMessage(mensagens[-1].content)
        return fila.pop(0)

    a = Assistente(RunnableLambda(responder), REDE, TARIFAS)
    r = a.perguntar("A")
    assert r.resposta == "Para qual estação você quer ir?"
    assert a.grafo.get_state(a.configuracao(r.conversa_id)).values["origem"] == "Estação A"


def test_fala_que_insiste_na_invencao_vira_frase_reserva():
    a, _ = falante("Pegue a linha 9.", "A linha 9 resolve.")
    r = a.perguntar("oi")
    assert "linha 9" not in r.resposta.lower() and "qual estação" in r.resposta


@pytest.mark.parametrize(
    "fala",
    [
        "A linha está funcionando normalmente.",
        "Leva uns 20 min.",
        "Vá pela linha azul.",
        "Embarque na Estação A.",
    ],
)
def test_conferencia_da_conversa_barra_invencoes(fala):
    assert conferir_conversa(fala, "", "oi")


ESTACOES = ("Sé", "Estação A", "Luz", "Jundiai")


def test_estacao_que_ninguem_disse_e_barrada():
    assert "Luz" in conferir_conversa("Que tal descer na Luz?", "", "oi", ESTACOES)
    assert conferir_conversa("Jundiaí é longe!", "", "oi", ESTACOES)
    assert conferir_conversa("Se quiser, me diga a estação.", "", "oi", ESTACOES) is None
    assert conferir_conversa("Você está na Luz?", "", "to na luz", ESTACOES) is None


@pytest.mark.parametrize(
    "fala",
    [
        "O Jardim Silveira não é uma estação de trem.",
        "Preciso confirmar se o Jardim Silveira é uma estação ou um ponto próximo.",
    ],
)
def test_duvidar_de_estacao_que_existe_e_barrado(fala):
    nomes = ("Jardim Silveira",)
    assert "dúvida" in conferir_conversa(fala, "", "estou no jardim silveira", nomes)


def test_toda_fala_livre_passa_pelo_juiz():
    a, _ = falante("Oi! De qual estação você sai?")
    a.perguntar("oi")
    assert julgados == ["Oi! De qual estação você sai?"]


def test_estacoes_que_a_pessoa_escreveu_sao_reconhecidas():
    nomes = ("Sé", "Luz", "Jardim Silveira", "Campo Limpo", "Campo Limpo Paulista", "Jundiai")
    assert mencionadas("estou no jardim silveira e vou pra luz", nomes) == ["Luz", "Jardim Silveira"]
    assert mencionadas("se der, vou a jundiaí", nomes) == ["Jundiai"]
    assert mencionadas("campo limpo paulista", nomes) == ["Campo Limpo Paulista"]


def test_citou_estacao_e_a_ia_so_falou_ela_e_obrigada_a_usar_a_ferramenta():
    fila = [
        AIMessage("A Estação A é mesmo uma estação?"),
        chamada_para({"tipo": "trajeto", "origem": "Estação A", "destino": "mec 1000"}),
    ]

    def responder(mensagens):
        if mensagens[0].content == JUDGE_CONVERSA:
            return AIMessage('{"motivo": "ok", "aprovada": true}')
        if isinstance(mensagens[-1], ToolMessage):
            return AIMessage(mensagens[-1].content)
        return fila.pop(0)

    a = Assistente(RunnableLambda(responder), REDE, TARIFAS)
    r = a.perguntar("estou na Estação A e preciso ir para o mec 1000")
    assert "mec 1000" in r.resposta and "mesmo uma estação" not in r.resposta
    assert a.grafo.get_state(a.configuracao(r.conversa_id)).values["origem"] == "Estação A"


def test_fala_que_afirma_passa_pelo_juiz():
    a, _ = falante("O metrô tem wi-fi.")
    assert a.perguntar("e bicicleta?").resposta == "O metrô tem wi-fi."
    assert julgados == ["O metrô tem wi-fi."]


def test_fala_reprovada_pelo_juiz_nao_chega_a_pessoa():
    a, _ = falante("O metrô tem wi-fi.", "O trem tem tomada.", aprova=False)
    r = a.perguntar("e bicicleta?")
    assert r.resposta.startswith("Essa eu não consigo confirmar") and len(julgados) == 2


def test_sem_veredito_a_fala_nao_sai():
    def responder(mensagens):
        if mensagens[0].content == JUDGE_CONVERSA:
            return AIMessage("sem json")
        return AIMessage("O metrô tem wi-fi.")

    r = Assistente(RunnableLambda(responder), REDE, TARIFAS).perguntar("e bicicleta?")
    assert "wi-fi" not in r.resposta


@pytest.mark.parametrize(
    "fala",
    [
        "O metrô permite bicicletas.",
        "Idoso não paga passagem.",
        "Vá entre 9h30 e 11h.",
        "Fica aberto até meia-noite.",
    ],
)
def test_regra_ou_horario_sem_fonte_e_barrado_sem_depender_do_juiz(fala):
    assert conferir_conversa(fala, "", "posso?")


def test_dizer_que_nao_sabe_a_regra_e_aceito():
    assert conferir_conversa("Não sei as regras para bicicleta, confira nos canais oficiais.", "", "bike?") is None


def test_segunda_chance_nao_vira_mensagem_para_a_pessoa():
    a, pedidos = falante("Pegue a linha 9.", "Onde você está?")
    a.perguntar("oi")
    assert [m.content for m in pedidos[1][1:]] == ["oi"] and "barrada" in pedidos[1][0].content


def test_conferencia_da_conversa_aceita_o_que_veio_das_ferramentas():
    assert conferir_conversa("Estação A é atendida pela linha 1.", "atendida por: L1", "e a A?") is None
    assert conferir_conversa("Não sei se está funcionando.", "", "a linha está parada?") is None


def test_texto_da_ia_que_inventa_linha_e_descartado():
    a, _ = assistente(trajeto(), texto="Pegue a Linha 9 até Estação B e Estação D.")
    r = a.perguntar("de A para D")
    assert "Linha 9" not in r.resposta and "1. Em Estação A" in r.resposta


def test_texto_correto_da_ia_e_mantido():
    texto = "Suba na Estação A, desça na Estação B e siga até a Estação D."
    a, _ = assistente(trajeto(), texto=texto)
    assert a.perguntar("de A para D").resposta.startswith(texto)


def test_conferencia_rejeita_preco_escrito_pela_ia():
    t = TrajetoEncontrado.model_validate(planejar(REDE, "Estação A", "Estação C"))
    assert conferir_texto("Vá até Estação C por R$ 3,00", t) == "escreveu um preço"


def test_conferencia_rejeita_cor_de_linha_que_nao_veio_nos_dados():
    t = TrajetoEncontrado.model_validate(planejar(REDE, "Estação A", "Estação D"))
    base = "Suba na Estação A, desça na Estação B e siga até a Estação D"
    assert conferir_texto(base + ".", t) is None
    for invencao in (" pela linha 1 (azul).", " pela Linha 1-Verde.", " na linha Esmeralda."):
        assert "cor ou apelido" in conferir_texto(base + invencao, t)


def test_cor_que_faz_parte_do_nome_da_estacao_e_aceita():
    t = TrajetoEncontrado.model_validate(planejar(REDE, "Estação A", "Estação B"))
    etapa = t.etapas[0].model_copy(update={"desembarque": "Vila Prata"})
    t = t.model_copy(update={"etapas": [etapa]})
    assert conferir_texto("Suba na Estação A e desça em Vila Prata.", t) is None


def test_conferencia_exige_o_embarque_e_nao_aceita_subir_no_destino():
    t = TrajetoEncontrado.model_validate(planejar(REDE, "Estação A", "Estação D"))
    assert "não citou o embarque" in conferir_texto("Desça na Estação B e depois na Estação D.", t)
    for errado in (
        "Vá até a Estação A e à Estação B. Embarque e desembre em **Estação D**.",
        "Saia da Estação A, passe na Estação B e embarque na estação Estação D.",
    ):
        assert "embarcar no destino" in conferir_texto(errado, t)
    certo = "Embarque na Estação A e desembarque na Estação B. Embarque na Estação B até a Estação D."
    assert conferir_texto(certo, t) is None


def test_desembre_vira_desca_no_texto_entregue():
    texto = "Suba na Estação A, desembre na Estação B. Desembre na Estação D."
    a, _ = assistente(trajeto(), texto=texto)
    r = a.perguntar("de A para D").resposta
    assert r.startswith("Suba na Estação A, desça na Estação B. Desça na Estação D.")


def test_troca_entre_nomes_diferentes_manda_descer_e_caminhar():
    # sem a baldeação de mesmo nome, A -> D só existe andando de C até a Estação B
    rede = construir_rede(
        carregar(FIXTURE),
        {"baldeacoes_manuais": [{"de": "Estação C", "para": "Estação B", "segundos": 300,
                                 "fonte": "estimado"}]},
    )
    t = TrajetoEncontrado.model_validate(planejar(rede, "Estação A", "Estação D"))
    texto = explicar_sem_ia(t)
    assert "Desça em Estação C e caminhe até Estação B (cerca de 5 min a pé)." in texto
    assert texto.index("Desça em Estação C") > texto.index("1. Em Estação A")


def test_troca_com_mesmo_nome_nao_ganha_frase_de_caminhada():
    t = TrajetoEncontrado.model_validate(planejar(REDE, "Estação A", "Estação D"))
    texto = explicar_sem_ia(t)
    assert "caminhe" not in texto and "Desça em" not in texto
    assert texto.startswith("1. Em Estação A, pegue a")


def test_validador_reprova_trajeto_adulterado():
    t = TrajetoEncontrado.model_validate(planejar(REDE, "Estação A", "Estação D"))
    assert validar_trajeto(REDE, t) == []
    falso = t.etapas[0].model_copy(update={"desembarque": "Estação E"})
    assert validar_trajeto(REDE, t.model_copy(update={"etapas": [falso, t.etapas[1]]}))


def test_resolver_ignora_prefixo_e_sugere_parecidas():
    assert resolver(REDE, "estação da Estação A").nome == "Estação A"
    assert resolver(REDE, "o fim da linha").nome == "Estação D"
    parecida = resolver(REDE, "fim da linhaa")
    assert parecida.nome is None and parecida.opcoes == ["Estação D"]


def test_llm_simulada_entende_o_formato_simples():
    r = Assistente(criar_simulado(), REDE, TARIFAS).perguntar("de Estação A para Estação C")
    assert r.trajeto.destino == "Estação C"


def test_api_conversa_sem_ia_configurada_responde_503():
    app.state.assistente = None
    assert TestClient(app).post("/conversa", json={"mensagem": "oi"}).status_code == 503


def test_api_conversa():
    app.state.assistente = Assistente(criar_simulado(), REDE, TARIFAS)
    r = TestClient(app).post("/conversa", json={"mensagem": "de Estação A para Estação C"})
    assert r.status_code == 200 and r.json()["situacao"] == "respondido"
    app.state.assistente = None


def test_chamada_ao_bedrock_tem_tempo_limite_e_repeticao(monkeypatch):
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "AKIDFALSA")  # nada é chamado: só monta o cliente
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "falsa")
    cfg = Configuracao(
        _env_file=None,
        aws_region="us-east-1",
        aws_profile=None,
        bedrock_model_id="global.anthropic.claude-haiku-5-5",
    )
    ajustes = criar_bedrock(cfg).client.meta.config
    assert ajustes.read_timeout == ajustes.connect_timeout == 20
    assert ajustes.retries["total_max_attempts"] == 4
