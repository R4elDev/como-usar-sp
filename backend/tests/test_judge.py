"""O juiz com LLM de mentira: formato do veredito e regra de concordância, sem custo."""

import json

import pytest
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from app.evaluation.judge import CRITERIOS, concorda, julgar
from calibrar import carregar_casos


def juiz(**notas):
    corpo = {"motivo": "m", **{c: 5 for c in CRITERIOS}, **notas}
    return RunnableLambda(lambda _: AIMessage(json.dumps(corpo)))


def test_casos_tem_bons_e_ruins_nos_dois_grupos():
    for grupo in ("ajuste", "reserva"):
        casos = carregar_casos(grupo)
        assert any(c["reprovar_em"] for c in casos) and any(not c["reprovar_em"] for c in casos)
        assert all(set(c["reprovar_em"]) <= set(CRITERIOS) for c in casos)


def test_juiz_que_sempre_da_cinco_perde_os_erros_plantados():
    for c in carregar_casos():
        v = julgar(juiz(), c["pergunta"], c["dados"], c["resposta"])
        assert concorda(c, v) is (not c["reprovar_em"])


def test_nota_fora_da_escala_e_recusada():
    with pytest.raises(ValueError):
        julgar(juiz(clareza=9), "p", {}, "r")
