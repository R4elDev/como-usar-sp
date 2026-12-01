"""Prepare six local HTML cards; source excerpts are extracted without rewriting.

Run from build-in-public: python assets/cards/build_cards.py
Rendering is a separate, explicit Chrome headless step.
"""
from pathlib import Path
import html
import re

ROOT = Path(__file__).resolve().parents[2]
CARDS = ROOT / 'assets' / 'cards'
PROJECT = ROOT.parent

def read_source(relative):
    return (ROOT / relative).read_text(encoding='utf-8-sig')

def inline(text):
    text = html.escape(text)
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    return re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', text)

def table_excerpt(source, heading):
    section = source.split(heading, 1)[1].split('\n## ', 1)[0]
    lines = [line for line in section.splitlines() if line.startswith('|')]
    assert len(lines) > 2
    rows = [[cell.strip() for cell in line.strip('|').split('|')] for line in lines]
    def row(cells, tag):
        return '<tr>' + ''.join(f'<{tag}>{inline(c)}</{tag}>' for c in cells) + '</tr>'
    return '<table><thead>' + row(rows[0], 'th') + '</thead><tbody>' + ''.join(row(r, 'td') for r in rows[2:]) + '</tbody></table>'

sources = read_source('../docs/fontes-de-dados.md')
brief = read_source('../CLAUDE.md')
decisions = read_source('../docs/decisoes.md')
adr = decisions.split('## ADR-011 —', 1)[1]
fields = []
for name in ('Decisão', 'Plano B'):
    line = next(line for line in adr.splitlines() if line.startswith(f'- **{name}:**'))
    fields.append('<p>' + inline(line[2:]) + '</p>')

items = [
    dict(number='01', folder='01-dia-1-problema-e-escolhas', title='Validei os dados.<br><em>Mudei o plano.</em>', subtitle='Validar o GTFS corrigiu minha primeira conclusão.', heading='Validação do GTFS', caption='O arquivo mudou a decisão.', excerpt='<h2>Validação do GTFS (30/11/2026)</h2>' + table_excerpt(sources, '## Validação do GTFS (30/11/2026)'), source='../docs/fontes-de-dados.md — tabela completa da seção Validação do GTFS (30/11/2026)'),
    dict(number='02', folder='02-antes-de-codar-escopo-em-skills', title='Antes do código,<br><em>as instruções.</em>', subtitle='Escopo, procedimentos e verificações para orientar os agentes.', heading='Skills são procedimentos', caption='O contexto orienta. Os passos conduzem.', excerpt='<h2>Skills (procedimentos)</h2>' + table_excerpt(brief, '## Skills (procedimentos)'), source='../CLAUDE.md — tabela completa Skills (procedimentos)'),
    dict(number='03', folder='03-meu-time-de-agentes', title='Delegar pesquisa.<br><em>Conferir os fatos.</em>', subtitle='Um time de agentes, com revisão e validação.', heading='Uma decisão revista', caption='Validar os dados mudou o plano.', excerpt=''.join(fields), source='../docs/decisoes.md — ADR-011, campos Decisão e Plano B, copiados integralmente'),
]

template = (CARDS / 'template.html').read_text(encoding='utf-8')
for item in items:
    folder = ROOT / 'posts' / item['folder'] / 'prints'
    folder.mkdir(parents=True, exist_ok=True)
    for kind in ('capa', 'print'):
        content = ('<h1>' + item['title'] + '</h1><p class="subtitle">' + item['subtitle'] + '</p>') if kind == 'capa' else ('<h1>' + item['heading'] + '</h1><p class="caption">' + item['caption'] + '</p><article class="frame">' + item['excerpt'] + '</article>')
        substitutions = {'TITLE': f"Como Usar SP — {item['number']} — {kind}", 'KIND': 'cover' if kind == 'capa' else 'document', 'NUMBER': item['number'], 'CONTENT': content}
        result = template
        for key, value in substitutions.items():
            result = result.replace('{{' + key + '}}', value)
        (CARDS / f"{item['number']}-{kind}.html").write_text(result, encoding='utf-8')
    title_plain = re.sub('<[^>]+>', ' ', item['title'])
    assert len(title_plain.split()) <= 8
    assert len(item['subtitle'].split()) <= 12
    assert len(item['caption'].split()) <= 10
    (folder / 'LEIAME.txt').write_text(
        f"Imagens do post {item['number']} — 1200 x 1200 pixels.\n\n"
        f"capa.png: {title_plain.strip()} {item['subtitle']}\n"
        "Capa editorial com o logo fornecido em assets/logo.png, papel creme e traços pretos e vermelhos. Logo ampliado e bloco centralizado verticalmente; ponto azul decorativo removido.\n"
        "Logo integrado ao papel nos dois cards por multiply, ajuste CSS de brilho/contraste e bordas suavizadas por máscara. O PNG original do logo foi preservado.\n\n"
        f"print.png: recorte real renderizado em moldura, com a legenda: {item['caption']}\n"
        f"Fonte (relativa a build-in-public): {item['source']}.\n"
        "O conteúdo do recorte é extraído diretamente da fonte pelo gerador, sem resumo ou reescrita. A sintaxe Markdown é renderizada como tabela, negrito e código.\n\n"
        f"HTMLs: assets/cards/{item['number']}-capa.html e assets/cards/{item['number']}-print.html.\n"
        "Template: assets/cards/template.html; estilo: assets/cards/cards.css; gerador: assets/cards/build_cards.py.\n"
        "Os termos de uso e a licença do GTFS continuam não confirmados.\n"
        "As imagens mostram documentos e decisões; não são evidência de app funcionando nem reproduzem o feed bruto.\n",
        encoding='utf-8'
    )
    post = (folder.parent / 'post.md').read_text(encoding='utf-8').strip()
    assert len(post) <= 1500, (item['number'], len(post))
    print(f"Post {item['number']}: {len(post)} caracteres; HTMLs preparados.")
