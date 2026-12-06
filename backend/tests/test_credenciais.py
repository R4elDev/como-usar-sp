"""Identidade da hospedagem: o token vem do pedido e só é trocado quando a IA é chamada."""

import os

import pytest
from fastapi.testclient import TestClient

from app.agents.modelos import criar_bedrock
from app.config import Configuracao
from app.main import app
from app.services.credenciais import CABECALHO, token


@pytest.fixture(autouse=True)
def sem_token(monkeypatch):
    monkeypatch.delenv("VERCEL_OIDC_TOKEN", raising=False)
    monkeypatch.setattr(token, "atual", None)


def test_o_token_do_pedido_fica_guardado():
    with pytest.raises(RuntimeError):
        token()
    TestClient(app).get("/health", headers={CABECALHO: "abc"})
    assert token() == "abc"


def test_com_chave_configurada_so_quem_a_traz_entra(monkeypatch):
    monkeypatch.setenv("CHAVE_DA_API", "segredo-de-teste")
    cliente = TestClient(app)
    assert cliente.get("/health").status_code == 200
    assert cliente.get("/linhas").status_code == 401
    assert cliente.get("/linhas", headers={"x-chave-da-api": "errada"}).status_code == 401
    assert cliente.get("/linhas", headers={"x-chave-da-api": "segredo-de-teste"}).status_code != 401


def test_chave_do_bedrock_vira_credencial_do_boto(monkeypatch):
    monkeypatch.delenv("AWS_BEARER_TOKEN_BEDROCK", raising=False)
    cfg = Configuracao(
        _env_file=None, aws_region="us-east-2", bedrock_model_id="m", bedrock_api_key="chave-falsa"
    )
    criar_bedrock(cfg)
    assert os.environ["AWS_BEARER_TOKEN_BEDROCK"] == "chave-falsa"
    monkeypatch.delenv("AWS_BEARER_TOKEN_BEDROCK")


def test_chave_de_acesso_vai_direto_ao_modelo():
    cfg = Configuracao(
        _env_file=None, aws_region="us-east-2", bedrock_model_id="m",
        bedrock_access_key_id="AKIAFALSA", bedrock_secret_access_key="falsa",
    )
    assert criar_bedrock(cfg).client.meta.region_name == "us-east-2"


def test_com_papel_o_modelo_nasce_sem_perfil_e_sem_chamar_a_aws():
    cfg = Configuracao(
        _env_file=None,
        aws_region="us-east-2",
        bedrock_model_id="global.amazon.nova-2-lite-v1:0",
        aws_role_arn="arn:aws:iam::000000000000:role/exemplo",
        aws_profile=None,
    )
    modelo = criar_bedrock(cfg)
    assert modelo.client.meta.region_name == "us-east-2"
    assert modelo.client.meta.config.read_timeout == 20
