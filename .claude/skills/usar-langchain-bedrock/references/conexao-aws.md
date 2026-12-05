# Conectar o projeto ao Amazon Bedrock

Conferido em 03/12/2026 na documentação da AWS. Telas do console mudam; os nomes de serviços e permissões são o que vale.

Regra: **chave de acesso nunca entra no chat, no repositório nem no `.env` do projeto.** Ela fica no arquivo de credenciais da AWS (`~/.aws`), via `aws configure`.

## Plano gratuito não acessa o Bedrock

Visto no console desta conta em 03/12/2026: "Service unavailable. Upgrade to paid plan to access this service". A CLI (`get-foundation-model-availability`) respondia `AUTHORIZED` mesmo assim: não use essa resposta como prova de acesso. Plano atual: `aws freetier get-account-plan-state --region us-east-1`. Upgrade (decisão do dono): https://console.aws.amazon.com/billing/home?#/freetier/upgrade. No plano pago, o que passar dos créditos, ou não for coberto por eles, vai para o cartão.

## Esta conta é da "nova experiência" da AWS

A conta funciona como um **projeto**, com região própria (`us-east-2`) e políticas geridas pela AWS que não podemos alterar. Pela documentação, no plano pago o `bedrock:InvokeModel` é permitido em `us-east-1`, na região do projeto, em `us-west-2` e em `unspecified` (perfis `global.`). Conferir plano e limite de gasto em https://settings.aws.com . Recursos regionais (deploy do Dia 6) devem ir para a região do projeto. A parte de usuário IAM e chaves permanentes abaixo deve ser revista: `aws login` dá credencial temporária.

- https://docs.aws.amazon.com/accounts/latest/reference/scps-and-rcps-for-projects.html
- https://docs.aws.amazon.com/accounts/latest/reference/supported-services-sign-up-new.html

## O que funcionou (04/12/2026)

Outra conta/projeto, entrando com `aws login --profile como-usar-sp --region us-east-2`. No `.env`: `AWS_PROFILE=como-usar-sp`, `AWS_REGION=us-east-2`, `BEDROCK_MODEL_ID=global.amazon.nova-2-lite-v1:0`. O Python precisa de `botocore[crt]` (já nas dependências) para ler esse tipo de login. A sessão expira: rode o `aws login` de novo. Container e deploy vão precisar de outra credencial. Os passos de usuário IAM abaixo não foram o caminho usado.

## Como o acesso funciona

- Em regiões comerciais, o modelo é liberado **no primeiro uso**; não há pedido de acesso a enviar.
- No primeiro uso de modelo de terceiros o Bedrock assina o produto no AWS Marketplace em segundo plano (até 15 min). Quem faz essa primeira chamada precisa de `aws-marketplace:Subscribe`, `Unsubscribe` e `ViewSubscriptions`, e a conta precisa de forma de pagamento válida.
- Invocar o modelo equivale a aceitar o contrato de uso (EULA) do fornecedor.
- Formulário de primeiro uso da Anthropic: só para modelos **anteriores** ao Claude Opus 4.7.

## Passos

1. **Alerta de gasto** (Billing and Cost Management → Budgets → Create budget → orçamento mensal de custo, valor baixo, aviso por e-mail). Alerta avisa, não bloqueia.
2. **Forma de pagamento** (Billing → Payment preferences).
3. **Região:** console do Amazon Bedrock em `us-east-1`.
4. **Primeira chamada** com identidade que tenha permissão de Marketplace: Bedrock → Model catalog → escolher o modelo → abrir no playground → enviar "oi".
5. **Usuário só para o app** (IAM → Policies → Create policy → JSON abaixo; IAM → Users → Create user `como-usar-sp-dev`, sem acesso ao console; anexar a política; Security credentials → Create access key → CLI).
6. No terminal da própria pessoa: `aws configure --profile como-usar-sp` (região `us-east-1`, saída `json`).
7. No `.env`: `AWS_PROFILE=como-usar-sp`, `AWS_REGION=us-east-1`, `BEDROCK_MODEL_ID=global.anthropic.claude-haiku-5-5`.
8. Testar: `cd backend && uv run python conversar.py`.

## Política mínima

Troque `<CONTA>` pelo número da conta (12 dígitos) e `<MODELO>` por, por exemplo, `anthropic.claude-haiku-5-5`. As três partes são exigidas pelo perfil `global.`.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "PerfilGlobalNaRegiao",
      "Effect": "Allow",
      "Action": ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
      "Resource": "arn:aws:bedrock:us-east-1:<CONTA>:inference-profile/global.<MODELO>",
      "Condition": {"StringEquals": {"aws:RequestedRegion": "us-east-1"}}
    },
    {
      "Sid": "ModeloNaRegiao",
      "Effect": "Allow",
      "Action": ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
      "Resource": "arn:aws:bedrock:us-east-1::foundation-model/<MODELO>",
      "Condition": {
        "StringEquals": {
          "aws:RequestedRegion": "us-east-1",
          "bedrock:InferenceProfileArn": "arn:aws:bedrock:us-east-1:<CONTA>:inference-profile/global.<MODELO>"
        }
      }
    },
    {
      "Sid": "ModeloGlobal",
      "Effect": "Allow",
      "Action": ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
      "Resource": "arn:aws:bedrock:::foundation-model/<MODELO>",
      "Condition": {
        "StringEquals": {
          "aws:RequestedRegion": "unspecified",
          "bedrock:InferenceProfileArn": "arn:aws:bedrock:us-east-1:<CONTA>:inference-profile/global.<MODELO>"
        }
      }
    }
  ]
}
```

A estrutura segue o exemplo da AWS para inferência global; `InvokeModelWithResponseStream` foi acrescentado para o streaming. Esta política **ainda não foi testada nesta conta**.

## Conferir sem custo

```
aws sts get-caller-identity --profile como-usar-sp
aws bedrock list-inference-profiles --region us-east-1
aws bedrock get-foundation-model-availability --region us-east-1 --model-id anthropic.claude-haiku-5-5
```

Os dois últimos exigem permissão de leitura do Bedrock: rode com o perfil administrador. `agreementAvailability` = `AVAILABLE` quando a assinatura existe, `PENDING` em andamento, `NOT_AVAILABLE` antes do primeiro uso.

## Erros comuns

| Erro | Causa provável | O que fazer |
|---|---|---|
| `Operation not allowed` com plano `PAID` e cotas por minuto em `0.0` (visto em 03/12/2026: 247 de 256 em `us-east-2`) | conta sem cota de Bedrock liberada (causa provável) | comparar `aws service-quotas list-service-quotas` com `list-aws-default-service-quotas --service-code bedrock`; pedir liberação no AWS Support |
| `ValidationException: Operation not allowed` em **todos** os modelos e regiões (visto em 03/12/2026, depois do aviso de verificação) | provável restrição na conta (não confirmado) | não é o código: abrir caso de conta no AWS Support |
| `AccessDeniedException: Your account is currently being verified` (visto em 03/12/2026 pela API, logo após o upgrade) | verificação da conta em andamento | esperar até 2 h; depois escrever para aws-verification@amazon.com. Para ler a mensagem completa, chame `converse` direto pelo boto3 (o app registra só o tipo do erro) |
| `403 ... is not available for this account ... contact AWS Sales` (visto em 03/12/2026 com Claude Haiku 5.5, já no plano pago) | o modelo exige liberação por conta; assinar ou pagar não basta | usar outro modelo e pedir acesso em https://aws.amazon.com/contact-us/sales-support/ |
| `AccessDeniedException` logo no primeiro uso | assinatura em andamento, sem permissão de Marketplace ou sem pagamento válido | esperar alguns minutos; fazer o passo 4 com o administrador; conferir pagamento |
| `AccessDeniedException` só com o usuário do app | política não cobre perfil, região ou modelo | conferir os três ARNs |
| `ValidationException` sobre o model ID | usou o ID do modelo no lugar do perfil, ou região errada | usar `global.` ou `us.` |
| `ThrottlingException` | cota da conta | Service Quotas → Amazon Bedrock, na região de origem |
| credencial não encontrada | perfil errado | conferir `AWS_PROFILE` |

## Fontes

- https://docs.aws.amazon.com/bedrock/latest/userguide/model-access.html
- https://docs.aws.amazon.com/bedrock/latest/userguide/global-cross-region-inference.html
- https://docs.aws.amazon.com/bedrock/latest/userguide/inference-profiles-prereq.html
