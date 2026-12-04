"""Gera o formulário de diagnóstico em inglês (/en/talk/) e em espanhol (/es/conversar/).

Uso: python3 execution/gerar_formulario_idiomas.py            gera e grava
     python3 execution/gerar_formulario_idiomas.py --conferir  sai 1 se algo estiver desatualizado

A fonte é conversar/index.html, em português. Este script troca cada texto pelo par de TEXTOS e falha
se um texto da lista não estiver mais na fonte, para a tradução nunca ficar para trás em silêncio:
mudou um texto do formulário em português, mude o par aqui. O JavaScript é um só para os três idiomas
(conversar/conversar.js, que lê o idioma do <html lang>). Cada opção leva o rótulo em português em
data-pt, porque o que segue para o n8n continua em português.
"""
import os, re, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESTINO = {'en': 'en/talk', 'es': 'es/conversar'}
LANG = {'en': 'en', 'es': 'es'}
LOCALE = {'en': 'en_US', 'es': 'es_ES'}
INICIO = {'en': '/en/', 'es': '/es/'}
PRIVACIDADE = {'en': '/privacy/', 'es': '/es/privacidad/'}
ALTERNATIVOS = ('    <link rel="alternate" hreflang="pt-BR" href="https://genesiskore.com/conversar/">\n'
                '    <link rel="alternate" hreflang="en" href="https://genesiskore.com/en/talk/">\n'
                '    <link rel="alternate" hreflang="es" href="https://genesiskore.com/es/conversar/">\n'
                '    <link rel="alternate" hreflang="x-default" href="https://genesiskore.com/conversar/">\n')

# (português, inglês, espanhol). A ordem importa: o texto mais comprido vem antes do que está dentro dele.
TEXTOS = [
    ('Cinco perguntas rápidas sobre a sua operação. Uma pessoa da GenesisKore lê e chama você para a conversa de diagnóstico, que não custa nada.',
     'Five quick questions about your operation. Someone from GenesisKore reads them and reaches out for the diagnosis conversation, which costs nothing.',
     'Cinco preguntas rápidas sobre su operación. Una persona de GenesisKore las lee y lo contacta para la conversación de diagnóstico, que no cuesta nada.'),
    ('Cinco perguntas rápidas sobre a sua operação. A conversa de diagnóstico não custa nada.',
     'Five quick questions about your operation. The diagnosis conversation costs nothing.',
     'Cinco preguntas rápidas sobre su operación. La conversación de diagnóstico no cuesta nada.'),
    ('Conversa de diagnóstico | GenesisKore', 'Diagnosis conversation | GenesisKore', 'Conversación de diagnóstico | GenesisKore'),
    ('"name": "Início"', '"name": "Home"', '"name": "Inicio"'),
    ('"name": "Conversa de diagnóstico"', '"name": "Diagnosis conversation"', '"name": "Conversación de diagnóstico"'),
    ('aria-label="GenesisKore, voltar ao site"', 'aria-label="GenesisKore, back to the site"', 'aria-label="GenesisKore, volver al sitio"'),
    ('>Voltar ao site<', '>Back to the site<', '>Volver al sitio<'),
    ('aria-label="Quanto do formulário você já respondeu"', 'aria-label="How much of the form you have answered"', 'aria-label="Cuánto del formulario ya respondió"'),
    ('>Etapa 1 de 5<', '>Step 1 of 5<', '>Paso 1 de 5<'),
    ('>0% respondido<', '>0% answered<', '>0% respondido<'),
    ('<p class="etiqueta">Conversa de diagnóstico</p>', '<p class="etiqueta">Diagnosis conversation</p>', '<p class="etiqueta">Conversación de diagnóstico</p>'),
    ('Onde a sua empresa mais perde tempo hoje?', 'Where does your company lose the most time today?', '¿Dónde pierde más tiempo su empresa hoy?'),
    ('Escolha o que mais pesa. Daqui a pouco dá para contar com as suas palavras.', 'Pick what weighs most. In a moment you can tell it in your own words.', 'Elija lo que más pesa. En un momento puede contarlo con sus palabras.'),
    ('>Pedido, estoque e entrega<', '>Orders, stock and delivery<', '>Pedidos, stock y entrega<'),
    ('>Conferência, cobrança e boleto<', '>Checking, collections and payment slips<', '>Control, cobranza y comprobantes de pago<'),
    ('>Documento e relatório montados à mão<', '>Documents and reports put together by hand<', '>Documentos e informes armados a mano<'),
    ('>Tudo passa por mim antes de sair<', '>Everything goes through me before it goes out<', '>Todo pasa por mí antes de salir<'),
    ('>Não sei quanto sobra de cada venda<', '>I do not know how much is left from each sale<', '>No sé cuánto queda de cada venta<'),
    ('>Outra coisa<', '>Something else<', '>Otra cosa<'),
    ('A seguir: quanto isso custa em horas', 'Next: what this costs in hours', 'A continuación: cuánto cuesta esto en horas'),
    ('>Pergunta 2<', '>Question 2<', '>Pregunta 2<'),
    ('Quanto tempo isso toma da equipe por semana?', 'How much of the team\'s time does this take per week?', '¿Cuánto tiempo le quita esto al equipo por semana?'),
    ('Somando todo mundo que mexe nisso. Um palpite serve.', 'Adding up everyone who deals with it. A guess will do.', 'Sumando a todos los que tocan esto. Una estimación sirve.'),
    ('>Menos de 5 horas<', '>Less than 5 hours<', '>Menos de 5 horas<'),
    ('>De 5 a 15 horas<', '>5 to 15 hours<', '>De 5 a 15 horas<'),
    ('>De 15 a 40 horas<', '>15 to 40 hours<', '>De 15 a 40 horas<'),
    ('>Mais de 40 horas<', '>More than 40 hours<', '>Más de 40 horas<'),
    ('>Nunca medi<', '>I have never measured it<', '>Nunca lo medí<'),
    ('A seguir: a conta do ano', 'Next: the year added up', 'A continuación: la cuenta del año'),
    ('<p class="mini">A conta do ano</p>', '<p class="mini">The year added up</p>', '<p class="mini">La cuenta del año</p>'),
    ('Como isso acontece hoje?', 'How does this happen today?', '¿Cómo ocurre esto hoy?'),
    ('Conte do seu jeito, como contaria para alguém de fora. Quanto mais concreto, melhor a gente\n                        chega na conversa.',
     'Tell it your way, as you would to someone from outside. The more concrete, the better prepared we come to the conversation.',
     'Cuéntelo a su manera, como se lo contaría a alguien de afuera. Cuanto más concreto, mejor llegamos a la conversación.'),
    ('O que acontece, passo a passo <span class="opcional">(opcional)</span>', 'What happens, step by step <span class="opcional">(optional)</span>', 'Qué pasa, paso a paso <span class="opcional">(opcional)</span>'),
    ('placeholder="Ex.: o pedido chega no WhatsApp, alguém digita tudo de novo no sistema e o financeiro confere à mão antes de emitir o boleto"',
     'placeholder="E.g.: the order arrives on WhatsApp, someone types it all again into the system and finance checks it by hand before issuing the payment slip"',
     'placeholder="Ej.: el pedido llega por WhatsApp, alguien lo escribe todo de nuevo en el sistema y finanzas lo revisa a mano antes de emitir el cobro"'),
    ('>Continuar<', '>Continue<', '>Continuar<'),
    ('>Voltar<', '>Back<', '>Volver<'),
    ('A seguir: com quem a gente fala', 'Next: who we talk to', 'A continuación: con quién hablamos'),
    ('>Quase lá<', '>Almost there<', '>Casi listo<'),
    ('Com quem a gente fala?', 'Who do we talk to?', '¿Con quién hablamos?'),
    ('Uma pessoa da nossa equipe lê o que você mandou e chama você para marcar a conversa.', 'Someone from our team reads what you sent and reaches out to set up the conversation.', 'Una persona de nuestro equipo lee lo que usted envió y lo contacta para agendar la conversación.'),
    ('>Seu nome<', '>Your name<', '>Su nombre<'),
    ('placeholder="João da Silva"', 'placeholder="John Smith"', 'placeholder="Juan Pérez"'),
    ('>Nome da empresa<', '>Company name<', '>Nombre de la empresa<'),
    ('placeholder="Distribuidora Silva"', 'placeholder="Smith Distribution"', 'placeholder="Distribuidora Pérez"'),
    ('Como a gente fala com você', 'How we reach you', 'Cómo lo contactamos'),
    ('Preencha pelo menos um dos dois.', 'Fill in at least one of the two. WhatsApp takes Brazilian numbers.', 'Complete por lo menos uno de los dos. El WhatsApp acepta números de Brasil.'),
    ('<label for="email">E-mail</label>', '<label for="email">Email</label>', '<label for="email">Correo</label>'),
    ('placeholder="voce@empresa.com.br"', 'placeholder="you@company.com"', 'placeholder="usted@empresa.com"'),
    ('Falta só uma, e é a última', 'Only one left, and it is the last', 'Falta solo una, y es la última'),
    ('>Última pergunta<', '>Last question<', '>Última pregunta<'),
    ('Quanto a empresa fatura por mês, em média?', 'What is the company\'s average monthly revenue?', '¿Cuánto factura la empresa por mes, en promedio?'),
    ('Fica entre nós. Serve para a gente chegar na conversa sabendo se faz sentido, e dizer logo\n                        se não fizer.',
     'It stays between us. It lets us come to the conversation knowing whether it makes sense, and say so right away if it does not. Amounts in Brazilian reais.',
     'Queda entre nosotros. Sirve para llegar a la conversación sabiendo si tiene sentido, y decirlo enseguida si no lo tiene. Valores en reales brasileños.'),
    ('>Até R$ 50 mil<', '>Up to R$ 50 thousand<', '>Hasta R$ 50 mil<'),
    ('>De R$ 50 mil a R$ 150 mil<', '>R$ 50 thousand to R$ 150 thousand<', '>De R$ 50 mil a R$ 150 mil<'),
    ('>De R$ 150 mil a R$ 500 mil<', '>R$ 150 thousand to R$ 500 thousand<', '>De R$ 150 mil a R$ 500 mil<'),
    ('>Acima de R$ 500 mil<', '>Above R$ 500 thousand<', '>Más de R$ 500 mil<'),
    ('>Prefiro dizer na conversa<', '>I would rather say it in the conversation<', '>Prefiero decirlo en la conversación<'),
    ('Autorizo o uso dos meus dados para este contato e para o diagnóstico (LGPD).', 'I authorize the use of my data for this contact and for the diagnosis (LGPD, the Brazilian data protection law).', 'Autorizo el uso de mis datos para este contacto y para el diagnóstico (LGPD, la ley brasileña de protección de datos).'),
    ('>Como usamos os dados<', '>How we use the data<', '>Cómo usamos los datos<'),
    ('id="submitBtn">Enviar<', 'id="submitBtn">Send<', 'id="submitBtn">Enviar<'),
    ('Não deu para enviar agora. O que você escreveu continua aqui: tente de novo em instantes.', 'It could not be sent right now. What you wrote is still here: try again in a moment.', 'No se pudo enviar ahora. Lo que usted escribió sigue aquí: intente de nuevo en un momento.'),
    ('Se preferir, mande por e-mail. O botão abaixo já monta a mensagem com os seus dados.', 'If you prefer, send it by email. The button below writes the message with your details.', 'Si prefiere, envíelo por correo. El botón de abajo ya arma el mensaje con sus datos.'),
    ('>Mandar por e-mail<', '>Send by email<', '>Enviar por correo<'),
    ('Ou chame no Instagram ', 'Or message us on Instagram ', 'O escríbanos por Instagram '),
    ('>Pedido recebido<', '>Request received<', '>Pedido recibido<'),
    ('>Recebido.<', '>Received.<', '>Recibido.<'),
    ('Uma pessoa da nossa equipe lê o que você mandou e chama você no WhatsApp\n                    para marcar a conversa de diagnóstico.',
     'Someone from our team reads what you sent and reaches out on WhatsApp to set up the diagnosis conversation.',
     'Una persona de nuestro equipo lee lo que usted envió y lo contacta por WhatsApp para agendar la conversación de diagnóstico.'),
]


def montar(fonte, lingua):
    i = 1 if lingua == 'en' else 2
    pagina = fonte
    # O rótulo em português de cada opção segue junto, antes de o texto ser trocado.
    pagina = re.sub(r'(<button type="button" class="opcao" aria-pressed="false" data-valor="[^"]*")>([^<]+)<',
                    lambda m: f'{m.group(1)} data-pt="{m.group(2)}">{m.group(2)}<', pagina)
    for par in TEXTOS:
        if par[0] not in pagina:
            raise SystemExit(f'conversar/index.html não tem mais o texto: {par[0][:70]!r}. Acerte o par em TEXTOS.')
        pagina = pagina.replace(par[0], par[i])
    url = f'https://genesiskore.com/{DESTINO[lingua]}/'
    pagina = pagina.replace('<html lang="pt-BR">', f'<html lang="{LANG[lingua]}">')
    pagina = pagina.replace('"inLanguage": "pt-BR"', f'"inLanguage": "{LANG[lingua]}"')
    pagina = pagina.replace('content="pt_BR"', f'content="{LOCALE[lingua]}"')
    pagina = pagina.replace('https://genesiskore.com/conversar/', url)
    pagina = pagina.replace('"item": "https://genesiskore.com/"', f'"item": "https://genesiskore.com{INICIO[lingua]}"')
    pagina = pagina.replace('href="../privacidade/"', f'href="{PRIVACIDADE[lingua]}"')
    pagina = pagina.replace('href="../" class="marca"', f'href="{INICIO[lingua]}" class="marca"')
    pagina = pagina.replace('href="../" class="conversa-sair"', f'href="{INICIO[lingua]}" class="conversa-sair"')
    pagina = pagina.replace('href="../" class="botao botao-vazio botao-largo"', f'href="{INICIO[lingua]}" class="botao botao-vazio botao-largo"')
    pagina = pagina.replace('src="conversar.js"', 'src="/conversar/conversar.js"')
    pagina = re.sub(r'(href|src)="\.\./', r'\1="/', pagina)
    pagina = pagina.replace('<head>', f'<!-- Gerado por execution/gerar_formulario_idiomas.py a partir de conversar/index.html. Não edite à mão. -->\n<head>', 1)
    return com_alternativos(pagina, url)


def com_alternativos(pagina, url):
    pagina = re.sub(r'    <link rel="alternate" hreflang="[^"]+" href="[^"]+">\n', '', pagina)
    linha = f'    <link rel="canonical" href="{url}">\n'
    if linha not in pagina:
        raise SystemExit(f'canonical não encontrado: {url}')
    return pagina.replace(linha, linha + ALTERNATIVOS, 1)


ENDERECO = {'pt': '/conversar/', 'en': '/en/talk/', 'es': '/es/conversar/'}
NOMES = {'pt': ('pt-BR', 'Português'), 'en': ('en', 'English'), 'es': ('es', 'Español')}
ROTULO = {'pt': 'Idioma', 'en': 'Language', 'es': 'Idioma'}


def com_seletor(pagina, lingua):
    """Põe o PT, EN e ES no topo do formulário, antes do link de voltar ao site."""
    pagina = re.sub(r' *<nav class="idiomas idiomas-conversa".*?</nav>\n', '', pagina, flags=re.S)
    links = ''.join(f'<a href="{ENDERECO[l]}" hreflang="{NOMES[l][0]}" lang="{NOMES[l][0]}" title="{NOMES[l][1]}"'
                    + (' aria-current="true"' if l == lingua else '') + f'>{l.upper()}</a>' for l in ('pt', 'en', 'es'))
    nav = f'                    <nav class="idiomas idiomas-conversa" aria-label="{ROTULO[lingua]}">{links}</nav>\n'
    novo, n = re.subn(r'( *<a href="[^"]*" class="conversa-sair">)', lambda m: nav + m.group(1), pagina, count=1)
    if n != 1:
        raise SystemExit('não achei o link de voltar ao site no topo do formulário')
    return novo


def main():
    conferir = '--conferir' in sys.argv
    caminho = os.path.join(RAIZ, 'conversar', 'index.html')
    fonte = open(caminho, encoding='utf-8').read()
    saidas = {'conversar/index.html': com_seletor(com_alternativos(fonte, 'https://genesiskore.com/conversar/'), 'pt')}
    limpa = re.sub(r'    <link rel="alternate" hreflang="[^"]+" href="[^"]+">\n', '', fonte)
    limpa = re.sub(r' *<nav class="idiomas idiomas-conversa".*?</nav>\n', '', limpa, flags=re.S)
    for lingua in ('en', 'es'):
        saidas[DESTINO[lingua] + '/index.html'] = com_seletor(montar(limpa, lingua), lingua)
    mudados = []
    for rel, texto in saidas.items():
        destino = os.path.join(RAIZ, rel)
        antigo = open(destino, encoding='utf-8').read() if os.path.isfile(destino) else None
        if antigo != texto:
            mudados.append(rel)
            if not conferir:
                os.makedirs(os.path.dirname(destino), exist_ok=True)
                open(destino, 'w', encoding='utf-8').write(texto)
    if conferir:
        print('Desatualizado: ' + ', '.join(mudados) if mudados else 'Formulário em dia nos três idiomas.')
        return 1 if mudados else 0
    print('Gravado: ' + (', '.join(mudados) if mudados else 'nada mudou'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
