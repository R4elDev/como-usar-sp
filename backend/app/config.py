"""Configuração lida do .env da raiz do projeto. Nenhum valor secreto fica no código."""

from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

RAIZ = Path(__file__).resolve().parents[2]


class Configuracao(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=RAIZ / ".env", env_file_encoding="utf-8", extra="ignore", env_ignore_empty=True
    )

    aws_region: str | None = None
    aws_profile: str | None = None
    bedrock_model_id: str | None = None
    aws_role_arn: str | None = None  # só na hospedagem (OIDC da Vercel)
    # alternativas de hospedagem sem OIDC; nomes sem o prefixo AWS_, que a Vercel reserva
    bedrock_api_key: SecretStr | None = None
    bedrock_access_key_id: SecretStr | None = None
    bedrock_secret_access_key: SecretStr | None = None
    # assina a memória que vai ao navegador; sem ele, vale só enquanto o processo viver
    segredo_memoria: SecretStr | None = None
    langfuse_public_key: str | None = None
    langfuse_secret_key: SecretStr | None = None
    langfuse_host: str = "https://cloud.langfuse.com"

    @property
    def tem_bedrock(self) -> bool:
        return bool(self.aws_region and self.bedrock_model_id)

    @property
    def tem_langfuse(self) -> bool:
        return bool(self.langfuse_public_key and self.langfuse_secret_key)
