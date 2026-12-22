"""Gera as páginas de conteúdo do site a partir de um Markdown, e refaz o sitemap.

Uso: python3 execution/gerar_paginas.py            gera e grava
     python3 execution/gerar_paginas.py --conferir  só diz se algo gerado está desatualizado (sai 1)

De onde sai cada coisa:
- `<pasta>/index.md` com `gerar: sim` no cabeçalho é a fonte. Ele mesmo é publicado e é a versão
  em Markdown que os agentes de IA leem (o vercel.json entrega quando pedem `text/markdown`).
- `<pasta>/index.html` é montado daqui: o visual vem do <style> de consultoria/index.html, para
  todas as páginas secundárias ficarem iguais. Não edite o HTML gerado à mão; edite o .md e rode.
- O topo e o rodapé (identidade do lançamento de 05/01/2027) saem de `topo()` e `rodape()`, e valem
  também para os cases (gerar_paginas_de_case.py) e para as páginas escritas à mão de MOLDE_A_MAO: nelas
  este script troca só o <style>, o topo e o rodapé, e nunca o texto do <main>.
- As perguntas da seção "## Perguntas" viram o FAQPage dos dados estruturados, com o mesmo texto
  que está na tela (o Google pede que seja igual).
- `sitemap.xml` é refeito com toda página que é canônica dela mesma, e só ela.

Três idiomas (04/12/2026): o português mora na raiz, o inglês em /en/ e o espanhol em /es/. Uma página
traduzida é um `en/<pasta>/index.md` ou `es/<pasta>/index.md` com `gerar: sim`, `lingua: en|es` e
`original: <pasta em português>` (ou `original: inicio` para a entrada do idioma). Daí saem sozinhos o
hreflang das três versões, o seletor PT, EN e ES do topo e o mapa do site. Mudou o texto em português,
mude também as traduções. As quatro páginas em inglês que já existiam na raiz (about, contact, privacy e
management-consulting) guardam o endereço e estão em PARES_A_MAO. Página nova em /en/ ou /es/ também
entra nas três listas de endereços do vercel.json e na seção "English and Spanish" do llms.txt.

O Markdown aceito é o pedaço que as páginas usam: #, ##, ###, parágrafo, lista com - ou 1.,
**negrito**, [link](endereço) e > citação.
"""
import html, json, os, re, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://genesiskore.com/'
ORGANIZACAO = {
    '@type': ['Organization', 'ProfessionalService'],
    '@id': BASE + '#organizacao',
    'name': 'GenesisKore',
    'alternateName': 'Genesis Kore',
    'url': BASE,
    'logo': BASE + 'logo.png',
    'foundingDate': '2025-08',
    'email': 'contato@genesiskore.com',
    'address': {'@type': 'PostalAddress', 'addressLocality': 'São Paulo', 'addressRegion': 'SP', 'addressCountry': 'BR'},
    'areaServed': {'@type': 'Country', 'name': 'Brasil'},
    'sameAs': ['https://www.instagram.com/genesiskore/', 'https://www.tiktok.com/@genesiskore', 'https://www.linkedin.com/company/genesiskore', 'https://www.facebook.com/genesiskore', 'https://x.com/genesiskore'],
}


# Identidade do lançamento de 05/01/2027 (25/11/2026): o topo azul das páginas de setor e o rodapé da página
# inicial. Um molde só para as páginas geradas, os cases e as escritas à mão, para nenhuma ficar para trás.
PRELOAD = ('    <link rel="preload" href="/fontes/inter-tight-latin.woff2" as="font" type="font/woff2" crossorigin>\n'
           '    <link rel="preload" href="/fontes/jetbrains-mono-latin.woff2" as="font" type="font/woff2" crossorigin>\n')
TOPO = {
    'pt': ('Pular para o conteúdo', 'GenesisKore, página inicial', 'Páginas', 'Conversar',
           [('/#sistemas', 'Sistemas'), ('/consultoria/', 'Consultoria'), ('/#cases', 'Resultados'),
            ('/#como-funciona', 'Como funciona'), ('/#perguntas', 'Perguntas')]),
    'en': ('Skip to content', 'GenesisKore, home page', 'Pages', 'Talk to us',
           [('/en/custom-systems/', 'Systems'), ('/management-consulting/', 'Consulting'), ('/en/ai-consulting/', 'AI Consulting'),
            ('/about/', 'About'), ('/contact/', 'Contact')]),
    'es': ('Saltar al contenido', 'GenesisKore, página de inicio', 'Páginas', 'Conversar',
           [('/es/sistemas-a-medida/', 'Sistemas'), ('/es/consultoria/', 'Consultoría'), ('/es/consultoria-de-ia/', 'Consultoría de IA'),
            ('/es/sobre/', 'Quiénes somos'), ('/es/contacto/', 'Contacto')]),
}
# Três idiomas (04/12/2026). O português mora na raiz, o espanhol em /es/ e o inglês em /en/, menos as quatro
# páginas em inglês que já existiam na raiz (about, contact, privacy, management-consulting) e guardam o endereço.
LINGUAS = ('pt', 'en', 'es')
HTML_LANG = {'pt': 'pt-BR', 'en': 'en', 'es': 'es'}
OG_LOCALE = {'pt': 'pt_BR', 'en': 'en_US', 'es': 'es_ES'}
INICIO = {'pt': '/', 'en': '/en/', 'es': '/es/'}
CONVERSAR = {'pt': '/conversar/', 'en': '/en/talk/', 'es': '/es/conversar/'}
NOME_LINGUA = {'pt': 'Português', 'en': 'English', 'es': 'Español'}
ROTULO_IDIOMA = {'pt': 'Idioma', 'en': 'Language', 'es': 'Idioma'}
MESES = {'en': ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'],
         'es': ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']}
TEXTO = {
    'pt': {'inicio': 'Início', 'md': 'Versão em Markdown para agentes de IA', 'fixa': 'Quero meu diagnóstico', 'pais': 'Brasil', 'leia': 'Leia também'},
    'en': {'inicio': 'Home', 'md': 'Markdown version for AI agents', 'fixa': 'Talk to us', 'pais': 'Brazil', 'leia': 'Read also'},
    'es': {'inicio': 'Inicio', 'md': 'Versión en Markdown para agentes de IA', 'fixa': 'Quiero conversar', 'pais': 'Brasil', 'leia': 'Lea también'},
}
# Páginas escritas à mão que são a mesma em dois idiomas. As geradas dizem de quem são tradução no cabeçalho
# do Markdown (`original: <pasta em português>`, ou `original: inicio` para a página de entrada do idioma).
PARES_A_MAO = {'consultoria': {'en': '/management-consulting/'}, 'sobre': {'en': '/about/'},
               'contato': {'en': '/contact/'}, 'privacidade': {'en': '/privacy/'},
               'conversar': {'en': '/en/talk/', 'es': '/es/conversar/'}}


def atualizado_em(data, lingua):
    a, m, d = data.split('-')
    if lingua == 'en':
        return f'Updated on {MESES["en"][int(m) - 1]} {int(d)}, {a}.'
    if lingua == 'es':
        return f'Actualizado el {int(d)} de {MESES["es"][int(m) - 1]} de {a}.'
    return f'Atualizado em {d}/{m}/{a}.'
REDES = [('mailto:contato@genesiskore.com', 'contato@genesiskore.com'),
         ('https://www.instagram.com/genesiskore/', 'Instagram @genesiskore'),
         ('https://www.tiktok.com/@genesiskore', 'TikTok @genesiskore'),
         ('https://www.linkedin.com/company/genesiskore', 'LinkedIn GenesisKore'),
         ('https://www.facebook.com/genesiskore', 'Facebook GenesisKore'),
         ('https://x.com/genesiskore', 'X GenesisKore')]
REL = ' rel="noopener"'
COLUNAS = {
    'pt': [('Sistemas sob medida', [('/sistemas-sob-medida/', 'Como funciona'), ('/sistema-para-distribuidora/', 'Para distribuidora e atacado'),
                                    ('/sistema-para-distribuidora-de-alimentos/', 'Para distribuidora de alimentos'), ('/sistema-de-pedidos-b2b/', 'Pedidos B2B'),
                                    ('/lucro-por-produto/', 'Lucro por produto'), ('/automacao-de-processos/', 'Automação de processos'),
                                    ('/automacao-para-escritorio/', 'Para escritório')]),
           ('Para decidir', [('/bling-omie-ou-sistema-sob-medida/', 'Bling, Omie ou sob medida'), ('/quanto-custa-um-sistema-sob-medida/', 'Quanto custa'),
                             ('/sistema-para-substituir-planilhas/', 'Substituir planilhas'), ('/consultoria-de-ia/', 'Consultoria de IA'),
                             ('/consultoria-financeira/', 'Consultoria financeira'), ('/dre-gerencial-para-distribuidora/', 'DRE gerencial (modelo)')]),
           ('Contato', REDES)],
    'en': [('Pages', [('/en/', 'Home'), ('/en/custom-systems/', 'Custom systems'), ('/management-consulting/', 'Management consulting'),
                      ('/en/ai-consulting/', 'AI Consulting'), ('/about/', 'About'), ('/contact/', 'Contact'), ('/privacy/', 'Privacy')]),
           ('By industry', [('/en/systems-for-distributors/', 'Distributors and wholesale'), ('/en/automation-for-professional-firms/', 'Professional firms'),
                            ('/en/systems-for-retail/', 'Retail'), ('/en/systems-for-manufacturers/', 'Manufacturers'),
                            ('/en/systems-for-real-estate-agencies/', 'Real estate agencies'), ('/en/systems-for-agencies/', 'Agencies and events'),
                            ('/en/systems-for-schools/', 'Schools and courses'), ('/en/for-startups/', 'Startups')]),
           ('Contact', REDES)],
    'es': [('Páginas', [('/es/', 'Inicio'), ('/es/sistemas-a-medida/', 'Sistemas a medida'), ('/es/consultoria/', 'Consultoría de gestión'),
                        ('/es/consultoria-de-ia/', 'Consultoría de IA'), ('/es/sobre/', 'Quiénes somos'), ('/es/contacto/', 'Contacto'),
                        ('/es/privacidad/', 'Privacidad')]),
           ('Por sector', [('/es/sistema-para-distribuidoras/', 'Distribuidoras y mayoristas'), ('/es/automatizacion-para-estudios/', 'Estudios profesionales'),
                           ('/es/sistema-para-comercios/', 'Comercios'), ('/es/sistema-para-industrias/', 'Industrias'),
                           ('/es/sistema-para-inmobiliarias/', 'Inmobiliarias'), ('/es/sistema-para-agencias/', 'Agencias y eventos'),
                           ('/es/sistema-para-escuelas/', 'Escuelas y cursos'), ('/es/para-startups/', 'Startups')]),
           ('Contacto', REDES)],
}
RODAPE_FIM = {
    'pt': ('A empresa cresceu e ainda depende de você.',
           '© 2026 GenesisKore. Sistemas sob medida e consultoria de gestão. São Paulo, atendimento em todo o Brasil.',
           [('/consultoria/', 'Consultoria'), ('/sobre/', 'Sobre'), ('/contato/', 'Contato'), ('/privacidade/', 'Privacidade')]),
    'en': ('Custom systems and management consulting.',
           '© 2026 GenesisKore. Custom systems and management consulting.', []),
    'es': ('Sistemas a medida y consultoría de gestión.',
           '© 2026 GenesisKore. Sistemas a medida y consultoría de gestión.', []),
}


# O menu do celular (25/11/2026): os mesmos itens do menu de três tracinhos da página inicial, em toda página
# interna, de setor e de case. É um <details>, então abre e fecha sem JavaScript; o painel cobre a tela e o topo
# fica preso em cima enquanto ele está aberto. Some a partir de 1024 px, onde o menu de cima aparece.
MENU_CELULAR = {
    'pt': ('Menu', 'Seções', [('/#sistemas', 'Sistemas sob medida'), ('/#consultoria', 'Consultoria de gestão'),
                              ('/#calculadora', 'Calculadora'), ('/#cases', 'Resultados'), ('/#como-funciona', 'Como funciona'),
                              ('/#compromissos', 'Compromissos'), ('/#perguntas', 'Perguntas')], 'Quero conversar'),
    'en': ('Menu', 'Pages', [('/en/', 'Home'), ('/en/custom-systems/', 'Custom systems'), ('/management-consulting/', 'Consulting'),
                             ('/en/ai-consulting/', 'AI Consulting'), ('/about/', 'About'), ('/contact/', 'Contact')], 'Talk to us'),
    'es': ('Menú', 'Páginas', [('/es/', 'Inicio'), ('/es/sistemas-a-medida/', 'Sistemas a medida'), ('/es/consultoria/', 'Consultoría'),
                               ('/es/consultoria-de-ia/', 'Consultoría de IA'), ('/es/sobre/', 'Quiénes somos'), ('/es/contacto/', 'Contacto')], 'Quiero conversar'),
}
# O estilo do menu mora no molde (consultoria/index.html) e no ESTILO das páginas de setor. Os dois usam este texto,
# e o main() confere que o molde está com ele, para os dois menus não andarem cada um para um lado.
MENU_CSS = ('.menu-cel>summary{list-style:none;width:44px;height:44px;margin-right:-10px;display:grid;place-content:center;cursor:pointer;color:#fff}'
            '.menu-cel>summary::-webkit-details-marker{display:none}'
            '.menu-cel .sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}'
            '.menu-cel-icone{display:grid;gap:7px}'
            '.menu-cel-icone i{display:block;width:22px;height:1.5px;background:currentColor;transition:transform .35s ease}'
            '.menu-cel[open] .menu-cel-icone i:first-child{transform:translateY(4.25px) rotate(45deg)}'
            '.menu-cel[open] .menu-cel-icone i:last-child{transform:translateY(-4.25px) rotate(-45deg)}'
            '.topo:has(.menu-cel[open]){position:sticky;top:0;z-index:70}'
            'body:has(.menu-cel[open]){overflow:hidden}'
            '.menu-cel-painel{position:fixed;inset:0;z-index:-1;background:var(--azul);color:#fff;display:flex;flex-direction:column;'
            'padding:88px 20px calc(28px + env(safe-area-inset-bottom));overflow-y:auto}'
            '.menu-cel-painel a{display:flex;align-items:center;min-height:56px;border-bottom:1px solid rgba(255,255,255,.18);'
            'font:500 clamp(22px,6.4vw,28px)/1.1 var(--letra);letter-spacing:-.02em;text-transform:uppercase;text-decoration:none;color:#fff}'
            '.menu-cel-painel a.menu-cel-botao{justify-content:center;flex:none;margin-top:28px;min-height:52px;border:0;background:#fff;color:var(--azul);'
            'font:500 13px var(--letra);letter-spacing:.14em}'
            '.menu-cel-painel p{margin-top:auto;padding-top:28px;font:500 12px var(--mono);letter-spacing:.08em;color:rgba(255,255,255,.6)}'
            '@media (min-width:1024px){.menu-cel{display:none}}'
            # Seletor de idioma (04/12/2026): no computador fica no topo, no celular dentro do menu.
            '.idiomas{display:none;gap:2px}'
            '.idiomas a{display:inline-flex;align-items:center;justify-content:center;min-width:36px;min-height:44px;'
            'font:500 12px var(--mono);letter-spacing:.08em;color:#fff;text-decoration:none;opacity:.7}'
            '.idiomas a:hover,.idiomas a[aria-current]{opacity:1}'
            '.idiomas a[aria-current]{text-decoration:underline;text-underline-offset:6px}'
            '@media (min-width:1024px){.topo>.idiomas{display:flex}}'
            '.menu-cel-painel .idiomas{display:flex;gap:8px;margin-top:20px}'
            '.menu-cel-painel .idiomas a{min-width:48px;min-height:48px;border:1px solid rgba(255,255,255,.3);font:500 13px var(--mono);letter-spacing:.08em;text-transform:uppercase}'
            '@media (prefers-reduced-motion:reduce){.menu-cel-icone i{transition:none}}')


def seletor(lingua, idiomas=None):
    """Os três idiomas. Quando a página não tem tradução, o link leva à entrada daquele idioma."""
    idiomas = idiomas or {}
    links = ''
    for l in LINGUAS:
        atual = ' aria-current="true"' if l == lingua else ''
        links += f'<a href="{idiomas.get(l, INICIO[l])}" hreflang="{HTML_LANG[l]}" lang="{HTML_LANG[l]}" title="{NOME_LINGUA[l]}"{atual}>{l.upper()}</a>'
    return f'<nav class="idiomas" aria-label="{ROTULO_IDIOMA[lingua]}">{links}</nav>'


def menu_celular(lingua='pt', conversar=None, idiomas=None):
    rotulo, rotulo_nav, itens, cta = MENU_CELULAR[lingua]
    links = ''.join(f'<a href="{h}">{t}</a>' for h, t in itens)
    return (f'<details class="menu-cel"><summary><span class="sr">{rotulo}</span><span class="menu-cel-icone" aria-hidden="true"><i></i><i></i></span></summary>'
            f'<nav class="menu-cel-painel" aria-label="{rotulo_nav}">{links}<a class="menu-cel-botao" href="{conversar or CONVERSAR[lingua]}">{cta}</a>'
            f'{seletor(lingua, idiomas)}<p>contato@genesiskore.com</p></nav></details>')


def topo(lingua='pt', conversar=None, idiomas=None):
    pular, rotulo, rotulo_nav, cta, menu = TOPO[lingua]
    conversar = conversar or CONVERSAR[lingua]
    links = ''.join(f'<a href="{h}">{t}</a>' for h, t in menu)
    return (f'    <a class="pular" href="#conteudo">{pular}</a>\n'
            f'    <header class="topo">\n'
            f'        <a href="{INICIO[lingua]}" class="marca" aria-label="{rotulo}"><img src="/logo.webp" alt="" width="36" height="40"><span>GenesisKore</span></a>\n'
            f'        <nav class="menu" aria-label="{rotulo_nav}">{links}</nav>\n'
            f'        {seletor(lingua, idiomas)}\n'
            f'        <a class="topo-cta" href="{conversar}">{cta}</a>\n'
            f'        {menu_celular(lingua, conversar, idiomas)}\n'
            f'    </header>')


def rodape(lingua='pt', idiomas=None):
    """idiomas: {'pt': endereço, 'en': endereço, 'es': endereço} da mesma página nos outros idiomas."""
    frase, direitos, fim = RODAPE_FIM[lingua]
    idiomas = idiomas or {}
    colunas = ''
    for titulo, links in COLUNAS[lingua]:
        itens = ''.join(f'                <li><a href="{h}"{REL if h.startswith("https") else ""}>{t}</a></li>\n' for h, t in links)
        colunas += (f'            <ul class="rodape-links" aria-label="{titulo}">\n'
                    f'                <li class="rodape-titulo">{titulo}</li>\n{itens}            </ul>\n')
    links = [f'<a href="{h}">{t}</a>' for h, t in fim]
    for l in LINGUAS:
        if l != lingua:
            links.append(f'<a href="{idiomas.get(l, INICIO[l])}" hreflang="{HTML_LANG[l]}" lang="{HTML_LANG[l]}">{NOME_LINGUA[l]}</a>')
    return (f'    <footer class="rodape">\n'
            f'        <div class="rodape-grade">\n'
            f'            <div>\n'
            f'                <a href="{INICIO[lingua]}" class="marca" aria-label="{TOPO[lingua][1]}"><img src="/logo.webp" alt="" width="32" height="36" loading="lazy"><span>GenesisKore</span></a>\n'
            f'                <p>{frase}</p>\n'
            f'            </div>\n{colunas}'
            f'        </div>\n'
            f'        <p class="rodape-fim">{direitos} {" · ".join(links)}</p>\n'
            f'    </footer>')


def alternativos(idiomas, recuo='    '):
    """As linhas de hreflang do <head>. Sem tradução, nenhuma linha."""
    if not idiomas or len(idiomas) < 2:
        return ''
    linhas = [f'{recuo}<link rel="alternate" hreflang="{HTML_LANG[l]}" href="{BASE[:-1]}{idiomas[l]}">\n' for l in LINGUAS if l in idiomas]
    linhas.append(f'{recuo}<link rel="alternate" hreflang="x-default" href="{BASE[:-1]}{idiomas.get("pt", INICIO["pt"])}">\n')
    return ''.join(linhas)


# Páginas escritas à mão: o texto é delas, mas o estilo, o topo e o rodapé vêm do molde acima.
MOLDE_A_MAO = ('consultoria', 'management-consulting', 'sobre', 'about', 'contato', 'contact', 'privacidade', 'privacy', '404.html')


def vestir(pagina, estilo, trocar_estilo=True, idiomas=None):
    """Põe o estilo, o topo e o rodapé do molde numa página pronta, sem tocar no <main>."""
    lingua = 'en' if '<html lang="en">' in pagina else 'pt'
    rod = re.search(r'\n    <footer\b.*?\n    </footer>', pagina, re.S)
    if trocar_estilo:
        pagina = re.sub(r'<style>.*?</style>', lambda m: f'<style>{estilo}</style>', pagina, count=1, flags=re.S)
    pagina = pagina.replace('<meta name="theme-color" content="#000000">', '<meta name="theme-color" content="#120A8F">')
    if 'inter-tight-latin.woff2" as="font"' not in pagina:
        pagina = pagina.replace('    <style>', PRELOAD + '    <style>', 1)
    if idiomas:
        pagina = re.sub(r'    <link rel="alternate" hreflang="[^"]+" href="[^"]+">\n', '', pagina)
        pagina = re.sub(r'(    <link rel="canonical" href="[^"]+">\n)', lambda m: m.group(1) + alternativos(idiomas), pagina, count=1)
    pagina = re.sub(r'\n    (?:<a class="pular"[^\n]*\n    )?<header\b.*?\n    </header>', lambda m: '\n' + topo(lingua, idiomas=idiomas), pagina, count=1, flags=re.S)
    if rod:
        pagina = pagina.replace(rod.group(0), '\n' + rodape(lingua, idiomas), 1)
    return pagina.replace('<main>', '<main id="conteudo">', 1)


def ler(rel):
    return open(os.path.join(RAIZ, rel), encoding='utf-8').read()


def gravar(rel, texto, conferir, mudados):
    caminho = os.path.join(RAIZ, rel)
    antigo = open(caminho, encoding='utf-8').read() if os.path.isfile(caminho) else None
    if antigo != texto:
        mudados.append(rel)
        if not conferir:
            open(caminho, 'w', encoding='utf-8').write(texto)


def cabecalho(md):
    m = re.match(r'---\n(.*?)\n---\n', md, re.S)
    if not m:
        return {}, md
    dados = {}
    for linha in m.group(1).splitlines():
        if ':' in linha:
            k, v = linha.split(':', 1)
            dados[k.strip()] = v.strip()
    return dados, md[m.end():]


def pastas_geradas():
    """Toda pasta com index.md de `gerar: sim`: as da raiz, a entrada de cada idioma e as de /en/ e /es/."""
    candidatas = sorted(os.listdir(RAIZ))
    for l in ('en', 'es'):
        if os.path.isdir(os.path.join(RAIZ, l)):
            candidatas += sorted(l + '/' + p for p in os.listdir(os.path.join(RAIZ, l)))
    saida = []
    for pasta in candidatas:
        fonte = os.path.join(RAIZ, pasta, 'index.md')
        if os.path.isfile(fonte):
            dados, _ = cabecalho(open(fonte, encoding='utf-8').read())
            if dados.get('gerar') == 'sim':
                saida.append((pasta, dados))
    return saida


def versoes():
    """{pasta em português: {'pt': endereço, 'en': endereço, 'es': endereço}}. A página inicial é a chave 'inicio'."""
    grupos = {'inicio': {'pt': '/'}}
    for pt, pares in PARES_A_MAO.items():
        grupos[pt] = {'pt': f'/{pt}/', **pares}
    for pasta, dados in pastas_geradas():
        if dados.get('original'):
            grupos.setdefault(dados['original'], {'pt': f'/{dados["original"]}/'})[dados.get('lingua', 'pt')] = f'/{pasta}/'
    return grupos


def idiomas_de(endereco, grupos=None):
    """As versões da página deste endereço ('/sobre/', '/en/ai-consulting/'), ou None quando ela só existe num idioma."""
    for grupo in (grupos or versoes()).values():
        if endereco in grupo.values() and len(grupo) > 1:
            return grupo
    return None


def em_linha(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    def link(m):
        alvo = m.group(2)
        if alvo.startswith(BASE):
            alvo = '/' + alvo[len(BASE):]
        return f'<a href="{html.escape(alvo)}">{m.group(1)}</a>'
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', link, t)


def texto_puro(t):
    t = re.sub(r'\*\*(.+?)\*\*', r'\1', t)
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'\1', t)


def blocos(corpo):
    """Quebra o Markdown em blocos: (tipo, conteúdo)."""
    saida, paragrafo, lista, tipo_lista = [], [], [], None
    def fechar():
        nonlocal paragrafo, lista, tipo_lista
        if paragrafo:
            saida.append(('p', ' '.join(paragrafo)))
            paragrafo = []
        if lista:
            saida.append((tipo_lista, lista))
            lista, tipo_lista = [], None
    for linha in corpo.splitlines():
        s = linha.strip()
        if not s:
            fechar()
            continue
        m = re.match(r'(#{1,3}) (.*)', s)
        if m:
            fechar()
            saida.append((f'h{len(m.group(1))}', m.group(2)))
            continue
        m = re.match(r'(-|\d+\.) (.*)', s)
        if m:
            if paragrafo:
                fechar()
            novo = 'ul' if m.group(1) == '-' else 'ol'
            if tipo_lista and tipo_lista != novo:
                fechar()
            tipo_lista = novo
            lista.append(m.group(2))
            continue
        if s.startswith('> '):
            fechar()
            saida.append(('blockquote', s[2:]))
            continue
        if s.startswith('|') and s.endswith('|'):
            celulas = [c.strip() for c in s.strip('|').split('|')]
            if all(re.fullmatch(r':?-{3,}:?', c) for c in celulas):
                continue
            if not saida or saida[-1][0] != 'table' or paragrafo or lista:
                fechar()
                saida.append(('table', []))
            saida[-1][1].append(celulas)
            continue
        if lista:
            lista[-1] += ' ' + s
        else:
            paragrafo.append(s)
    fechar()
    return saida


# "Leia também" no fim de cada página gerada (13/11/2026, auditoria de SEO): duas ou três vizinhas do
# mesmo assunto, para nenhuma página depender de um link só. O nome vem do campo `trilha` de cada uma.
RELACIONADAS = {
    'automacao-de-processos': ['cobranca-automatica', 'documento-automatico', 'sistemas-sob-medida'],
    'automacao-para-escritorio': ['documento-automatico', 'cobranca-automatica', 'automacao-de-processos'],
    'bling-omie-ou-sistema-sob-medida': ['erp-sob-medida-para-distribuidora', 'quanto-custa-um-sistema-sob-medida', 'sistema-para-substituir-planilhas'],
    'cobranca-automatica': ['automacao-de-processos', 'documento-automatico', 'lucro-por-produto'],
    'como-escolher-empresa-de-software-sob-medida': ['quanto-custa-um-sistema-sob-medida', 'bling-omie-ou-sistema-sob-medida', 'sistemas-sob-medida'],
    'consultoria-de-ia': ['consultoria-financeira', 'automacao-de-processos'],
    'consultoria-financeira': ['dre-gerencial-para-distribuidora', 'lucro-por-produto', 'consultoria-de-ia'],
    'documento-automatico': ['automacao-para-escritorio', 'cobranca-automatica', 'automacao-de-processos'],
    'dre-gerencial-para-distribuidora': ['lucro-por-produto', 'consultoria-financeira', 'sistema-para-distribuidora'],
    'erp-sob-medida-para-distribuidora': ['sistema-para-distribuidora', 'bling-omie-ou-sistema-sob-medida', 'sistema-de-pedidos-b2b'],
    'ficha-de-cliente-para-joalheria': ['sistemas-sob-medida', 'documento-automatico', 'automacao-de-processos'],
    'lucro-por-produto': ['dre-gerencial-para-distribuidora', 'sistema-para-distribuidora', 'consultoria-financeira'],
    'quanto-custa-um-sistema-sob-medida': ['como-escolher-empresa-de-software-sob-medida', 'bling-omie-ou-sistema-sob-medida', 'sistemas-sob-medida'],
    'sistema-de-pedidos-b2b': ['sistema-para-distribuidora', 'erp-sob-medida-para-distribuidora', 'cobranca-automatica'],
    'sistema-para-distribuidora': ['erp-sob-medida-para-distribuidora', 'sistema-para-distribuidora-de-alimentos', 'sistema-de-pedidos-b2b'],
    'sistema-para-distribuidora-de-alimentos': ['sistema-para-distribuidora', 'lucro-por-produto', 'dre-gerencial-para-distribuidora'],
    'sistema-para-substituir-planilhas': ['bling-omie-ou-sistema-sob-medida', 'como-escolher-empresa-de-software-sob-medida', 'automacao-de-processos'],
    'sistemas-sob-medida': ['como-escolher-empresa-de-software-sob-medida', 'quanto-custa-um-sistema-sob-medida', 'erp-sob-medida-para-distribuidora'],
}


def leia_tambem(pasta, lingua='pt', original=None, grupos=None):
    """As vizinhas da página. Numa tradução, as vizinhas da original que existem no mesmo idioma."""
    itens = []
    for vizinha in RELACIONADAS.get(original or pasta, []):
        endereco = f'/{vizinha}/' if lingua == 'pt' else (grupos or {}).get(vizinha, {}).get(lingua)
        fonte = os.path.join(RAIZ, (endereco or '').strip('/'), 'index.md')
        if not endereco or not os.path.isfile(fonte):
            continue
        dados, _ = cabecalho(open(fonte, encoding='utf-8').read())
        if dados.get('trilha'):
            itens.append(f'            <li><a href="{endereco}">{html.escape(dados["trilha"])}</a></li>')
    if not itens:
        return ''
    return f'\n        <h2>{TEXTO[lingua]["leia"]}</h2>\n        <ul class="leia-tambem">\n' + '\n'.join(itens) + '\n        </ul>'


def montar(pasta, md, estilo, grupos=None):
    dados, corpo = cabecalho(md)
    url = BASE + pasta + '/'
    lingua = dados.get('lingua', 'pt')
    txt = TEXTO[lingua]
    idiomas = idiomas_de(f'/{pasta}/', grupos)
    if dados.get('original') and dados['original'] != 'inicio' and not dados.get('tipo_pagina'):
        # O tipo da página (Article nos guias) vem da original, para a tradução não precisar repetir.
        fonte_pt = os.path.join(RAIZ, dados['original'], 'index.md')
        if os.path.isfile(fonte_pt):
            tipo = cabecalho(open(fonte_pt, encoding='utf-8').read())[0].get('tipo_pagina')
            if tipo:
                dados['tipo_pagina'] = tipo
    partes = blocos(corpo)
    h1 = next(c for t, c in partes if t == 'h1')

    # Perguntas: cada ### depois de "## Perguntas" com o parágrafo que vem logo abaixo.
    perguntas, dentro, pergunta = [], False, None
    for t, c in partes:
        if t == 'h2':
            dentro = c.lower().startswith(('perguntas', 'preguntas', 'questions'))
        elif dentro and t == 'h3':
            pergunta = c
        elif dentro and pergunta and t == 'p':
            perguntas.append((pergunta, texto_puro(c)))
            pergunta = None

    corpo_html = []
    for t, c in partes:
        if t in ('h1', 'h2', 'h3'):
            if t == 'h1':
                if dados.get('etiqueta'):
                    corpo_html.append(f'        <p class="etiqueta">{html.escape(dados["etiqueta"])}</p>')
                corpo_html.append(f'        <h1>{em_linha(c)}</h1>')
            else:
                corpo_html.append(f'\n        <{t}>{em_linha(c)}</{t}>')
        elif t == 'p':
            botao = re.fullmatch(r'\[([^\]]+)\]\((/conversar/[^)]*|/en/talk/[^)]*|/es/conversar/[^)]*)\)', c)
            if botao:
                corpo_html.append(f'        <a class="botao" href="{html.escape(botao.group(2))}">{html.escape(botao.group(1))}</a>')
            else:
                corpo_html.append(f'        <p>{em_linha(c)}</p>')
        elif t == 'blockquote':
            corpo_html.append(f'        <blockquote>{em_linha(c)}</blockquote>')
        elif t == 'table':
            cab = ''.join(f'<th scope="col">{em_linha(x)}</th>' for x in c[0])
            # data-rotulo: no celular a tabela vira cartão, e cada célula mostra o nome da coluna antes.
            linhas = '\n'.join('            <tr><th scope="row">' + em_linha(r[0]) + '</th>' + ''.join(f'<td data-rotulo="{html.escape(texto_puro(c[0][i + 1]))}">{em_linha(x)}</td>' for i, x in enumerate(r[1:])) + '</tr>' for r in c[1:])
            corpo_html.append(f'        <div class="tabela"><table>\n            <thead><tr>{cab}</tr></thead>\n            <tbody>\n{linhas}\n            </tbody>\n        </table></div>')
        else:
            itens = '\n'.join(f'            <li>{em_linha(i)}</li>' for i in c)
            corpo_html.append(f'        <{t}>\n{itens}\n        </{t}>')
    corpo_html.append(leia_tambem(pasta, lingua, dados.get('original'), grupos))
    atualizado = dados.get('atualizado', '')
    if atualizado:
        corpo_html.insert(2, f'        <p class="suave">{atualizado_em(atualizado, lingua)}</p>')

    grafo = [ORGANIZACAO, {
        '@type': dados.get('tipo_pagina', 'WebPage'),
        '@id': url + '#pagina',
        'url': url,
        'name': dados['titulo'],
        'description': dados['descricao'],
        'inLanguage': HTML_LANG[lingua],
        'isPartOf': {'@id': BASE + '#site'},
        'publisher': {'@id': BASE + '#organizacao'},
        # 02/12/2026: quem responde pelo texto. Os sócios estão descritos em /sobre/.
        'author': {'@id': BASE + '#organizacao'},
        'dateModified': atualizado,
        'breadcrumb': {'@id': url + '#trilha'},
    }, {
        '@type': 'BreadcrumbList',
        '@id': url + '#trilha',
        'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': txt['inicio'], 'item': BASE[:-1] + INICIO[lingua]}]
        + ([] if f'/{pasta}/' == INICIO[lingua] else [{'@type': 'ListItem', 'position': 2, 'name': dados.get('trilha', texto_puro(h1)), 'item': url}]),
    }]
    if dados.get('servico'):
        servico = {
            '@type': 'Service',
            '@id': url + '#servico',
            'name': dados['servico'],
            'serviceType': dados.get('tipo_servico', dados['servico']),
            'url': url,
            'provider': {'@id': BASE + '#organizacao'},
            'areaServed': {'@type': 'Country', 'name': txt['pais']},
            'description': dados['descricao'],
        }
        if dados.get('publico'):
            servico['audience'] = {'@type': 'BusinessAudience', 'name': dados['publico']}
        grafo[1]['about'] = {'@id': url + '#servico'}
        grafo.append(servico)
    if perguntas:
        grafo.append({
            '@type': 'FAQPage',
            '@id': url + '#perguntas',
            'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': r}} for q, r in perguntas],
        })
    ld = json.dumps({'@context': 'https://schema.org', '@graph': grafo}, ensure_ascii=False, indent=2)
    titulo = html.escape(dados['titulo'])
    descricao = html.escape(dados['descricao'])
    return f'''<!DOCTYPE html>
<html lang="{HTML_LANG[lingua]}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <!-- Página gerada por execution/gerar_paginas.py a partir de {pasta}/index.md. Edite o .md e rode o script. -->
    <title>{titulo}</title>
    <meta name="description" content="{descricao}">
    <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
    <meta name="theme-color" content="#120A8F">
    <link rel="canonical" href="{url}">
    <link rel="alternate" type="text/markdown" href="{url}index.md" title="{txt['md']}">
{alternativos(idiomas)}    <meta property="og:type" content="website">
    <meta property="og:url" content="{url}">
    <meta property="og:locale" content="{OG_LOCALE[lingua]}">
    <meta property="og:site_name" content="GenesisKore">
    <meta property="og:title" content="{html.escape(dados.get('titulo_curto', dados['titulo']))}">
    <meta property="og:description" content="{descricao}">
    <meta property="og:image" content="https://genesiskore.com/previa-link.png">
    <link rel="icon" type="image/png" href="/icone-tema-claro.png?v=1" media="(prefers-color-scheme: light)">
    <link rel="icon" type="image/png" href="/icone-tema-escuro.png?v=1" media="(prefers-color-scheme: dark)">
    <link rel="help" type="text/plain" href="https://genesiskore.com/llms.txt">
{PRELOAD}    <script type="application/ld+json">
{ld}
    </script>
    <style>{estilo}</style>
</head>
<body>
{topo(lingua, idiomas=idiomas)}
    <main id="conteudo">
{chr(10).join(corpo_html)}
    </main>
{rodape(lingua, idiomas)}
    <!-- Contagem de visitas sem cookie e sem IP. -->
    <script src="/contagem.js" defer></script>
    <a class="conversa-fixa" href="{CONVERSAR[lingua]}">{txt['fixa']}</a>
</body>
</html>
'''


def sitemap(lastmods):
    """Toda página canônica dela mesma entra, com os pares de idioma que ela declara."""
    entradas = []
    pastas = [''] + sorted(p for p in os.listdir(RAIZ) if os.path.isfile(os.path.join(RAIZ, p, 'index.html')))
    # As páginas de case moram um nível abaixo (cases/<nome>/), geradas por gerar_paginas_de_case.py.
    casos = os.path.join(RAIZ, 'cases')
    if os.path.isdir(casos):
        pastas += sorted('cases/' + p for p in os.listdir(casos) if os.path.isfile(os.path.join(casos, p, 'index.html')))
    for l in ('en', 'es'):
        if os.path.isdir(os.path.join(RAIZ, l)):
            pastas += sorted(l + '/' + p for p in os.listdir(os.path.join(RAIZ, l)) if os.path.isfile(os.path.join(RAIZ, l, p, 'index.html')))
    for pasta in pastas:
        rel = (pasta + '/' if pasta else '') + 'index.html'
        pagina = ler(rel)
        url = BASE + (pasta + '/' if pasta else '')
        canonica = re.search(r'rel="canonical" href="([^"]+)"', pagina)
        if not canonica or canonica.group(1) != url or 'noindex' in pagina[:3000]:
            continue
        pares = re.findall(r'rel="alternate" hreflang="(pt-BR|en|es)" href="([^"]+)"', pagina)
        data = lastmods.get(url, '2026-10-30')
        if pares:
            linhas = ''.join(f'\n    <xhtml:link rel="alternate" hreflang="{h}" href="{u}"/>' for h, u in pares)
            entradas.append(f'  <url>\n    <loc>{url}</loc><lastmod>{data}</lastmod>{linhas}\n  </url>')
        else:
            entradas.append(f'  <url><loc>{url}</loc><lastmod>{data}</lastmod></url>')
    # 02/12/2026: o llms.txt e o index.md saíram daqui. Mapa do site é lista de página, e os dois não são página.
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + '\n'.join(entradas) + '\n</urlset>\n')


def llms_idiomas(texto):
    """Refaz a seção "English and Spanish" do llms.txt com toda página traduzida que existe."""
    nomes = {'en': 'English', 'es': 'Español'}
    fixas = {'en': [('/management-consulting/', 'Management consulting'), ('/about/', 'About'), ('/contact/', 'Contact'),
                    ('/privacy/', 'Privacy'), ('/en/talk/', 'Diagnosis form')],
             'es': [('/es/conversar/', 'Formulario de diagnóstico')]}
    linhas = ['## English and Spanish', '',
              'Every page exists in three languages. Portuguese is the original. GenesisKore works with companies in Brazil only.', '']
    for l in ('en', 'es'):
        itens = [(f'/{p}/', d.get('trilha', p)) for p, d in pastas_geradas() if d.get('lingua') == l] + fixas[l]
        linhas.append(f'- {nomes[l]}: ' + ' · '.join(f'[{t}]({BASE[:-1]}{h})' for h, t in itens))
    bloco = '\n'.join(linhas) + '\n'
    if '## English and Spanish' not in texto:
        raise SystemExit('llms.txt: falta a seção "## English and Spanish"')
    return re.sub(r'## English and Spanish\n.*?(?=\n## |\Z)', lambda m: bloco, texto, flags=re.S)


def main():
    conferir = '--conferir' in sys.argv
    estilo = re.search(r'<style>(.*?)</style>', ler('consultoria/index.html'), re.S).group(1)
    if MENU_CSS not in estilo:
        raise SystemExit('consultoria/index.html: o <style> do molde precisa ter o MENU_CSS do gerar_paginas.py, igual')
    mudados = []
    lastmods = dict(re.findall(r'<loc>(.*?)</loc><lastmod>(.*?)</lastmod>', ler('sitemap.xml')))
    grupos = versoes()
    for pasta, dados in pastas_geradas():
        gravar(os.path.join(pasta, 'index.html'), montar(pasta, ler(os.path.join(pasta, 'index.md')), estilo, grupos), conferir, mudados)
        lastmods[BASE + pasta + '/'] = dados.get('atualizado', '2026-10-30')
    for pagina in MOLDE_A_MAO:
        rel = pagina if pagina.endswith('.html') else os.path.join(pagina, 'index.html')
        gravar(rel, vestir(ler(rel), estilo, trocar_estilo=pagina != 'consultoria', idiomas=idiomas_de(f'/{pagina}/', grupos)), conferir, mudados)
    gravar('llms.txt', llms_idiomas(ler('llms.txt')), conferir, mudados)
    gravar('sitemap.xml', sitemap(lastmods), conferir, mudados)
    if conferir:
        print('Desatualizado: ' + ', '.join(mudados) if mudados else 'Tudo gerado está em dia.')
        return 1 if mudados else 0
    print('Gravado: ' + (', '.join(mudados) if mudados else 'nada mudou'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
