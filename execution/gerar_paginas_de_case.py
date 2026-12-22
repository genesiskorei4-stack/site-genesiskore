"""Gera cases/<nome>/index.html a partir do texto de cada case na página inicial (index.html).
Uso: python3 execution/gerar_paginas_de_case.py   (rodar de novo sempre que o texto do case mudar)
"""
import re, json, os, html, sys
# O topo, o rodapé e as fontes da identidade nova vêm do mesmo molde das outras páginas internas (25/11/2026).
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gerar_paginas import topo, rodape, PRELOAD, idiomas_de, alternativos, versoes
GRUPOS=versoes()  # as traduções de cada página, para o hreflang e o seletor PT/EN/ES
t=open('index.html',encoding='utf-8').read()
estilo=re.search(r'<style>.*?</style>',open('consultoria/index.html',encoding='utf-8').read(),re.S).group(0)
limpa=lambda s: re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',s)).strip()
TITULO={'auth':'Case AUTH: sistema para autenticar peças de luxo','cca':'Case Fazenda CCA: aplicativo de gestão da fazenda','rastro':'Case Rastro: aplicativo de frota e pneus','gmf':'Case GMF Gráfica: sistema de pedidos da gráfica'}
ATUALIZADO='2026-11-13'
# 15/11/2026: a página da Rastro ganhou o vídeo do aplicativo e as funções que faltavam, então a data dela anda sozinha.
ATUALIZADO_CASE={'auth':'2026-12-02','cca':'2026-12-02','rastro':'2026-12-02','gmf':'2026-12-02'}
# 18/11/2026: a GMF entrou nos cases neste dia, e a data de publicação dela é essa.
PUBLICADO_CASE={'gmf':'2026-11-18'}
# A GMF não tem registro de como a gráfica trabalhava antes: o texto de "Antes" fala do problema de uma
# gráfica rápida, e o título da seção diz isso. E ela não foi para produção, então o verbo é construiu (27/10/2026).
# 02/12/2026: cada título diz de quem e de que sistema fala, para a pergunta ficar em pé sozinha (varredura para o
# core update de dezembro de 2026, que mira perguntas mais longas e completas).
TITULO_ANTES={'auth':'Como a AUTH autenticava peças de luxo antes do sistema?',
              'cca':'Como a Fazenda CCA controlava a fazenda antes do aplicativo?',
              'rastro':'Como a Rastro controlava os pneus da frota antes do aplicativo?',
              'gmf':'Qual é o problema de uma gráfica rápida com os pedidos?'}
TITULO_FEZ={'auth':'O que a GenesisKore fez para a AUTH?','cca':'O que a GenesisKore fez para a Fazenda CCA?',
            'rastro':'O que a GenesisKore fez para a Rastro?','gmf':'O que a GenesisKore construiu para a GMF Gráfica?'}
O_QUE_FAZ={'auth':'O que o sistema da AUTH faz?','cca':'O que o aplicativo da Fazenda CCA faz?',
           'rastro':'O que o aplicativo da Rastro faz?','gmf':'O que o sistema de pedidos da GMF Gráfica faz?'}
COMO_COMECA={'auth':'Como começa um projeto de sistema sob medida como o da AUTH?','cca':'Como começa um projeto de aplicativo sob medida como o da Fazenda CCA?',
             'rastro':'Como começa um projeto de aplicativo sob medida como o da Rastro?','gmf':'Como começa um projeto de sistema sob medida como o da GMF Gráfica?'}
CASES={'auth':('auth','AUTH','Sistema sob medida para autenticação de peças de luxo'),
       'cca':('fazenda-cca','Fazenda CCA','Aplicativo de gestão de fazenda de gado feito sob medida'),
       'rastro':('rastro','Rastro','Aplicativo sob medida para controle de frota e de pneus'),
       'gmf':('gmf','GMF Gráfica','Sistema sob medida de pedidos para gráfica')}
# A descrição que aparece no resultado de busca: o que era, o que virou, sem número que não esteja na página.
DESCRICAO={'auth':'Como a AUTH, que autentica peças de luxo, ganhou 500% de capacidade de avaliação sem contratar: certificado automático e uma plataforma para equipe, loja e cliente.',
           'cca':'Como a Fazenda CCA trocou o bloquinho por um aplicativo só: pastos, lotes, entradas, saídas e o caixa, preenchidos pelo celular, direto do pasto.',
           'rastro':'Como a Rastro passou a controlar frota e pneus pelo celular: cada pneu com história, desgaste calculado na medição e relatório do que trocar todo mês.',
           'gmf':'O sistema de pedidos que a GenesisKore construiu para a GMF Gráfica Rápida: cada pedido no seu passo, a arte com aprovação e o link para o cliente acompanhar.'}
# 25/11/2026 (lançamento de 05/01/2027): cada case aponta para a página de setor mais próxima, e a página de setor
# aponta de volta para ele. Só texto que já está no case ou na página de setor, sem número novo.
VOLTA_AO_SETOR={'auth':'A página de <a href="/sistema-para-varejo/">sistema para loja e varejo de alto valor</a> mostra o que a GenesisKore constrói para quem vende peça de valor e não pode errar com o cliente.',
                'cca':'Empresa de outro setor, como o agro, começa pela página de <a href="/sistemas-sob-medida/">sistemas sob medida</a>, que mostra o caminho de qualquer operação.',
                'rastro':'Quem entrega com caminhão próprio encontra na página de <a href="/sistema-para-distribuidora/">sistema para distribuidora e atacado</a> o pedido, a nota e o lucro de cada entrega.',
                'gmf':'Quem produz sob pedido encontra na página de <a href="/sistema-para-industria/">sistema para indústria</a> o caminho do pedido à ordem de produção e ao custo de cada produto.'}
# 22/12/2026: a imagem do case é a tela do sistema, e o vídeo da tela entra nos dados estruturados, com a data em que foi para a página.
# A Fazenda CCA não tem tela publicada, então fica com a imagem da casa.
TELA={'auth':('tela-auth-fila.webp','tela-auth.mp4','2026-11-13','A plataforma da AUTH em uso','Fila, checklist, certificado e conferência pelo celular, com dados de exemplo.'),
      'rastro':('tela-rastro.webp','tela-rastro.mp4','2026-11-15','O aplicativo de pneus da Rastro em uso','O aplicativo de frota e pneus que a GenesisKore construiu para a Rastro, com dados de exemplo.'),
      'gmf':('tela-gmf.webp','tela-gmf.mp4','2026-11-18','O sistema de pedidos da GMF Gráfica Rápida em uso','O sistema de pedidos que a GenesisKore construiu para a GMF Gráfica Rápida, com dados de exemplo.')}
feitos=[]
for cid,(slug,nome,tit) in CASES.items():
    art=re.search(r'<(?:article|section) class="case" id="case-%s".*?</(?:article|section)>'%cid,t,re.S).group(0)
    setor=limpa(re.search(r'<p class="etiqueta">(.*?)</p>',art,re.S).group(1))
    h3=limpa(re.search(r'<h3>(.*?)</h3>',art,re.S).group(1))
    res=re.search(r'<div class="case-resultado">(.*?)</div>',art,re.S).group(1)
    num=limpa(re.search(r'<p class="resultado-numero">(.*?)</p>',res,re.S).group(1))
    resto=limpa(re.sub(r'<p class="resultado-numero">.*?</p>','',res,flags=re.S))
    hist=re.findall(r'<p class="mini">(.*?)</p>\s*<p>(.*?)</p>',art,re.S)
    antes,fez=limpa(hist[0][1]),limpa(hist[1][1])
    itens=[(limpa(a),limpa(b)) for a,b in re.findall(r'<li><strong>(.*?)</strong>(.*?)</li>',art,re.S)]
    U=f'https://genesiskore.com/cases/{slug}/'
    idi=idiomas_de(f'/cases/{slug}/', GRUPOS)
    desc=DESCRICAO[cid]
    ld={"@context":"https://schema.org","@graph":[
      {"@type":["Organization","ProfessionalService"],"@id":"https://genesiskore.com/#organizacao","name":"GenesisKore","alternateName":"Genesis Kore","url":"https://genesiskore.com/","logo":"https://genesiskore.com/logo.png","foundingDate":"2025-08","email":"contato@genesiskore.com","address":{"@type":"PostalAddress","addressLocality":"São Paulo","addressRegion":"SP","addressCountry":"BR"},"areaServed":{"@type":"Country","name":"Brasil"},"sameAs":["https://www.instagram.com/genesiskore/","https://www.tiktok.com/@genesiskore","https://www.linkedin.com/company/genesiskore","https://www.facebook.com/genesiskore", "https://x.com/genesiskore"]},
      {"@type":"Article","@id":U+"#case","headline":h3,"description":f"{antes} {fez}","inLanguage":"pt-BR","url":U,"mainEntityOfPage":U,"articleSection":setor,
       "image":"https://genesiskore.com/"+TELA.get(cid,('previa-link.png',))[0],"datePublished":PUBLICADO_CASE.get(cid,"2026-11-10"),"dateModified":ATUALIZADO_CASE.get(cid,ATUALIZADO),
       "author":{"@id":"https://genesiskore.com/#organizacao"},"publisher":{"@id":"https://genesiskore.com/#organizacao"},
       "about":[{"@type":"Thing","name":"sistema sob medida"},{"@type":"Thing","name":setor}]},
      {"@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":1,"name":"GenesisKore","item":"https://genesiskore.com/"},
        {"@type":"ListItem","position":2,"name":"Sistemas sob medida","item":"https://genesiskore.com/sistemas-sob-medida/"},
        {"@type":"ListItem","position":3,"name":nome,"item":U}]}]}
    if cid in TELA:
        img,mp4,dia,nome_video,sobre_video=TELA[cid]
        ld['@graph'][1]['video']={"@type":"VideoObject","name":nome_video,"description":sobre_video,"thumbnailUrl":f"https://genesiskore.com/{img}",
                                  "contentUrl":f"https://genesiskore.com/{mp4}","uploadDate":f"{dia}T12:00:00-03:00","inLanguage":"pt-BR"}
    outros=' · '.join(f'<a href="../{s}/">{n}</a>' for k,(s,n,_) in CASES.items() if k!=cid)
    lis='\n'.join(f'        <section class="produto">\n            <h3>{a}</h3>\n            <p>{b}</p>\n        </section>' for a,b in itens)
    insta='\n        <p class="suave"><a href="https://www.instagram.com/auth.br/" target="_blank" rel="noopener noreferrer">Ver a AUTH no Instagram</a></p>' if cid=='auth' else ''
    # 13/11/2026: a página da AUTH leva as telas reais (dados de exemplo) e o depoimento do fundador,
    # recomendação pública no LinkedIn em 29/10/2026. Texto dele, sem correção.
    # 13/11/2026: o número do case diz de onde vem. O da AUTH é o que ela mesma divulga, medido por ela.
    fonte='\n        <p class="suave">Número divulgado pela própria AUTH: aumento da capacidade de avaliação da equipe, com as mesmas pessoas.</p>' if cid=='auth' else ''
    extra='''
        <p><video class="video-auto" muted loop playsinline disablepictureinpicture preload="none" poster="/tela-auth-fila.webp" width="1006" height="948" style="max-width:100%;height:auto;background:#000" aria-label="Vídeo sem som da plataforma da AUTH: a fila de autenticação, o checklist da peça, o certificado emitido e a conferência pelo celular"><source src="/tela-auth.mp4" type="video/mp4"><source src="/tela-auth.webm" type="video/webm"></video></p>
        <p class="suave">A plataforma da AUTH em uso: fila, checklist, certificado e conferência pelo celular. Dados de exemplo.</p>
        <h2>O que o fundador da AUTH diz?</h2>
        <blockquote>&ldquo;A GenesisKore tornou nossos processos na AUTH muito mais rápidos, completos e seguros.&rdquo;</blockquote>
        <p>&ldquo;Iniciamos com o processo de automatização da emissão dos Certificados AUTH, onde isso tornou-se possível com o trabalho executado com total excelência e compreensão do Felipe Concílio, após o Emissor de Certificados AUTH, os contatamos novamente para o desenvolvimento do sistema interno operacional da equipe de autenticação e sistema de administração geral, onde o resultado seguiu a mesma lógica, excelência do total.&rdquo;</p>
        <p>&ldquo;E no momento, estão trabalhando no desenvolvimento da plataforma geral de autenticações da AUTH, após mostrarem responsabilidade, comprometimento e expertise técnica nos projetos propostos.&rdquo;</p>
        <p class="suave">Theodoro Janz, fundador da AUTH. Recomendação publicada no LinkedIn em 29/10/2026.</p>''' if cid=='auth' else ''
    # 15/11/2026, pedido do Felipe: o vídeo do aplicativo da Rastro (frota inventada, dados de exemplo, sem som)
    # e o que o aplicativo faz além dos três itens do case na inicial. Fundo do vídeo na cor do aplicativo (#f9f8f4).
    mais_rastro='''

        <style>.video-cel{display:none}@media (max-width:767px){.video-pc{display:none}.video-cel{display:block;margin:0 auto}}</style>
        <p><video class="video-pc video-auto" muted loop playsinline disablepictureinpicture preload="none" poster="/tela-rastro.webp" width="1280" height="720" style="max-width:100%;height:auto;background:#f9f8f4" aria-label="Vídeo sem som do aplicativo da Rastro: o mapa de pneus do caminhão, a medição pelo celular, as carcaças na recapadora e o painel do mês"><source src="/tela-rastro.mp4" type="video/mp4"><source src="/tela-rastro.webm" type="video/webm"></video><video class="video-cel video-auto" muted loop playsinline disablepictureinpicture preload="none" poster="/tela-rastro-vertical.webp" width="720" height="1280" style="max-width:100%;height:auto;background:#f9f8f4" aria-label="Vídeo sem som do aplicativo da Rastro: o mapa de pneus do caminhão, a medição pelo celular, as carcaças na recapadora e o painel do mês"><source src="/tela-rastro-vertical.mp4" type="video/mp4"><source src="/tela-rastro-vertical.webm" type="video/webm"></video></p>
        <p class="suave">O aplicativo de pneus que a GenesisKore construiu para a Rastro. Dados de exemplo.</p>

        <h2>O que mais o aplicativo da Rastro faz?</h2>
        <section class="produto">
            <h3>Mapa do caminhão</h3>
            <p>Cada posição mostra o sulco medido e quanto falta até a troca, em verde, amarelo ou vermelho. Quando um lado gasta mais que o outro, o aplicativo sugere o rodízio.</p>
        </section>
        <section class="produto">
            <h3>Medição guiada</h3>
            <p>O km entra uma vez e a medição segue um pneu de cada vez. Sulco abaixo do limite de troca da transportadora para a tela, pede confirmação e abre um alerta.</p>
        </section>
        <section class="produto">
            <h3>Pátio e recapagem</h3>
            <p>Estoque endereçado por prateleira, inventário e o caminho da carcaça até a recapadora e de volta, com os dias que cada uma está lá.</p>
        </section>
        <section class="produto">
            <h3>Etiqueta com QR Code</h3>
            <p>O leitor do celular abre a ficha do pneu, com todo o histórico dele.</p>
        </section>
        <section class="produto">
            <h3>Ordens de serviço</h3>
            <p>A oficina abre, executa e fecha o serviço no mesmo lugar onde o pneu está registrado.</p>
        </section>
        <section class="produto">
            <h3>Painel do mês</h3>
            <p>Primeiro o que precisa de ação. Depois o gasto do mês contra o anterior, o custo por km rodado e quanto a recapagem evitou de compra de pneu novo.</p>
        </section>
        <section class="produto">
            <h3>Relatório por link</h3>
            <p>A transportadora recebe um endereço para ver o relatório da frota dela, que vale por 30 dias.</p>
        </section>''' if cid=='rastro' else ''
    # 18/11/2026, pedido do Felipe: o vídeo do sistema da GMF (pedidos e clientes inventados, dados de exemplo, sem som),
    # como o da Rastro, e o que o sistema faz além dos três itens do case na inicial. Fundo na cor do sistema (#0a0e1a).
    if cid=='gmf':
        mais_rastro='''

        <style>.video-cel{display:none}@media (max-width:767px){.video-pc{display:none}.video-cel{display:block;margin:0 auto}}</style>
        <p><video class="video-pc video-auto" muted loop playsinline disablepictureinpicture preload="none" poster="/tela-gmf.webp" width="1280" height="720" style="max-width:100%;height:auto;background:#0a0e1a" aria-label="Vídeo sem som do sistema da GMF Gráfica: o quadro de pedidos, o acompanhamento do cliente pelo celular, o pedido aberto e o caixa dos próximos 30 dias"><source src="/tela-gmf.mp4" type="video/mp4"><source src="/tela-gmf.webm" type="video/webm"></video><video class="video-cel video-auto" muted loop playsinline disablepictureinpicture preload="none" poster="/tela-gmf-vertical.webp" width="720" height="1280" style="max-width:100%;height:auto;background:#0a0e1a" aria-label="Vídeo sem som do sistema da GMF Gráfica: o quadro de pedidos, o acompanhamento do cliente pelo celular, o pedido aberto e o caixa dos próximos 30 dias"><source src="/tela-gmf-vertical.mp4" type="video/mp4"><source src="/tela-gmf-vertical.webm" type="video/webm"></video></p>
        <p class="suave">O sistema de pedidos que a GenesisKore construiu para a GMF Gráfica Rápida. Dados de exemplo.</p>

        <h2>O que mais o sistema da GMF Gráfica faz?</h2>
        <section class="produto">
            <h3>Arte com versão e aprovação</h3>
            <p>Cada arquivo de arte fica no pedido, com o número da versão. A arte só segue para a impressão depois de aprovada.</p>
        </section>
        <section class="produto">
            <h3>Pedido aberto</h3>
            <p>Prazo, arte, valor, sinal pago e o que falta receber na mesma tela, com o histórico de quem mexeu em cada passo.</p>
        </section>
        <section class="produto">
            <h3>Cada função na sua parte</h3>
            <p>Comercial, arte, produção e financeiro entram com o próprio acesso e veem o que a função pede.</p>
        </section>
        <section class="produto">
            <h3>Controle de qualidade</h3>
            <p>Antes de faturar, o pedido passa pela conferência, que aprova ou devolve.</p>
        </section>
        <section class="produto">
            <h3>Clientes, agenda e metas</h3>
            <p>A ficha de cada cliente com os pedidos dele, a agenda com o prazo de cada pedido e as metas do mês.</p>
        </section>
        <section class="produto">
            <h3>Financeiro</h3>
            <p>Gastos, fluxo de caixa e o cálculo do preço de cada produto.</p>
        </section>'''
    # 15/11/2026, pedido do Felipe: o vídeo da página do case roda sozinho, sem som, quando aparece na tela,
    # como os da página inicial. Para fora da tela, com a aba escondida ou com "menos movimento" ligado, fica parado.
    auto='''
    <script>
    (() => {
        const videos = [...document.querySelectorAll('video.video-auto')];
        if (!videos.length || !('IntersectionObserver' in window)) return;
        if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
        const ver = new IntersectionObserver((entradas) => {
            entradas.forEach((e) => {
                const v = e.target;
                if (e.isIntersecting && e.intersectionRatio >= 0.5 && !document.hidden) { v.preload = 'auto'; v.play().catch(() => {}); }
                else v.pause();
            });
        }, { threshold: [0, 0.5, 0.75] });
        videos.forEach((v) => { v.muted = true; ver.observe(v); });
        document.addEventListener('visibilitychange', () => { if (document.hidden) videos.forEach((v) => v.pause()); });
    })();
    </script>''' if ('video-auto' in extra or 'video-auto' in mais_rastro) else ''
    pg=f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{TITULO[cid]} | GenesisKore</title>
    <meta name="description" content="{html.escape(desc,quote=True)}">
    <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
    <meta name="theme-color" content="#120A8F">
    <link rel="canonical" href="{U}">
{alternativos(idi)}    <link rel="alternate" type="text/markdown" href="{U}index.md" title="Versão em Markdown para agentes de IA">
    <meta property="og:type" content="article">
    <meta property="og:url" content="{U}">
    <meta property="og:locale" content="pt_BR">
    <meta property="og:title" content="{h3} | GenesisKore">
    <meta property="og:description" content="{num} {resto}">
    <meta property="og:image" content="https://genesiskore.com/previa-link.png">
    <link rel="icon" type="image/png" href="/icone-tema-claro.png?v=1" media="(prefers-color-scheme: light)">
    <link rel="icon" type="image/png" href="/icone-tema-escuro.png?v=1" media="(prefers-color-scheme: dark)">
    <link rel="help" type="text/plain" href="https://genesiskore.com/llms.txt">
    <!-- Gerada do texto do case na página inicial ({"/".join(reversed(PUBLICADO_CASE.get(cid,"2026-11-10").split("-")))}). Mudou lá, mude aqui. -->
{PRELOAD}    <script type="application/ld+json">
{json.dumps(ld,ensure_ascii=False,indent=2)}
    </script>
    {estilo}
</head>
<body>
{topo('pt', '/conversar/', idi)}
    <main id="conteudo">
        <p class="etiqueta">Case · {setor}</p>
        <h1>{h3}</h1>
        <p class="suave">Atualizado em {"/".join(reversed(ATUALIZADO_CASE.get(cid,ATUALIZADO).split("-")))}.</p>
        <blockquote>{num} {resto}</blockquote>{fonte}{extra}

        <h2>{TITULO_ANTES[cid]}</h2>
        <p>{antes}</p>

        <h2>{TITULO_FEZ[cid]}</h2>
        <p>{fez}</p>

        <h2>{O_QUE_FAZ[cid]}</h2>
{lis}{insta}{mais_rastro}

        <h2>{COMO_COMECA[cid]}</h2>
        <p>Com uma conversa de diagnóstico, que não custa nada. Você conta como o trabalho acontece hoje, e a gente diz o que vale automatizar e o que não vale. A proposta vem com preço fechado, em três opções, e o sistema entra em uso por partes, começando pela que mais pesa. O passo a passo está na página dos <a href="/sistemas-sob-medida/">Sistemas sob medida</a>.</p>
        <a class="botao" href="/conversar/">Quero conversar</a>

        <h2>E no seu setor?</h2>
        <p>{VOLTA_AO_SETOR[cid]}</p>

        <h2>Outros projetos</h2>
        <p>{outros}</p>
    </main>
{rodape('pt', idi)}
    <script src="/contagem.js" defer></script>{auto}
    <a class="conversa-fixa" href="/conversar/">Quero meu diagnóstico</a>
</body>
</html>
'''
    os.makedirs(f'cases/{slug}',exist_ok=True)
    open(f'cases/{slug}/index.html','w',encoding='utf-8').write(pg)
    feitos.append((slug,nome,len(itens),desc))
for f in feitos: print(f)
