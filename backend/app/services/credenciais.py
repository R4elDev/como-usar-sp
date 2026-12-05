"""Acesso à AWS pela identidade da Vercel (OIDC): nenhuma chave guardada.

A Vercel entrega um token temporário no cabeçalho de cada pedido; a AWS o troca por credenciais
que também expiram. A permissão é a do papel (role) apontado em AWS_ROLE_ARN.
"""

from __future__ import annotations

import os

CABECALHO = "x-vercel-oidc-token"


class _Token:
    atual: str | None = None

    def guardar(self, valor: str | None) -> None:
        if valor:
            self.atual = valor

    def __call__(self) -> str:
        valor = self.atual or os.getenv("VERCEL_OIDC_TOKEN")
        if not valor:
            raise RuntimeError("sem token da Vercel: o pedido não trouxe a identidade")
        return valor


token = _Token()


def sessao_por_papel(papel: str, regiao: str):
    """Sessão boto3 que assume o papel quando for usada e renova antes de expirar."""
    import boto3
    from botocore.credentials import (
        AssumeRoleWithWebIdentityCredentialFetcher,
        DeferredRefreshableCredentials,
    )
    from botocore.session import get_session

    base = get_session()
    base.set_config_variable("region", regiao)
    busca = AssumeRoleWithWebIdentityCredentialFetcher(
        client_creator=get_session().create_client,
        web_identity_token_loader=token,
        role_arn=papel,
        extra_args={"RoleSessionName": "como-usar-sp"},
    )
    base._credentials = DeferredRefreshableCredentials(  # botocore não expõe um modo público
        method="assume-role-with-web-identity", refresh_using=busca.fetch_credentials
    )
    return boto3.Session(botocore_session=base)
