Dia 1 de 7 — Como Usar SP 🚇

Já tive dificuldade para me locomover por São Paulo. Para quem não conhece a rede, saber onde embarcar, qual sentido pegar e onde fazer baldeação pode virar um desafio.

Daí nasceu o Como Usar SP: um assistente de IA para explicar o trajeto de transporte público em linguagem clara, com espaço para continuar perguntando sem repetir o contexto.

Hoje foi dia de pesquisar fontes e definir a arquitetura.

Escolhi monorepo: frontend e backend no mesmo repositório, porque o contrato entre eles vai mudar bastante durante o MVP. Assim, uma mudança fica no mesmo commit, com um único README e CI.

No backend, monólito modular: um serviço com responsabilidades separadas. Sou um desenvolvedor, com 7 dias e tráfego inicial perto de zero. Microsserviços acrescentariam comunicação pela rede, autenticação e rastreamento entre serviços. As divisões internas deixam espaço para separar algo depois, se houver necessidade.

A descoberta que mudou o plano: na pesquisa, não encontrei GTFS oficial de metrô e trem — o formato usado para compartilhar dados de transporte. A decisão foi curar um dataset próprio de estações, linhas, sentidos, conexões e tempos médios. Uma cobertura menor, que dê para verificar.

O próximo passo é backend, dados e o primeiro trajeto validado. Depois vêm IA, avaliação, interface, testes e lançamento.

Vou registrar esse caminho por aqui. Acompanhe os 7 dias — inclusive os ajustes no cronograma.
