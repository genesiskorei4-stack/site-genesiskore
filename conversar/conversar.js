/*
 * Página do formulário, criada em 27/10/2026 (pedido do Felipe): o formulário saiu da janela da
 * página inicial e virou página própria, em cinco etapas, com a linha de progresso no alto.
 * O mais reservado (faturamento) fica por último, e cada etapa diz qual é a próxima.
 *
 * O envio é o mesmo de antes, para o workflow do n8n (Pipeline de Leads), com os mesmos campos:
 * nome, empresa, whatsapp, email, faturamento, gargalo, consent, website e origem, e desde
 * 25/11/2026 o setor (vazio quando não há). As respostas
 * das etapas 1 e 2 vão como texto dentro do gargalo, que é o campo livre que o workflow já lê.
 *
 * Cada etapa ganha um endereço (#etapa-2), então o botão de voltar do celular volta uma etapa
 * em vez de sair da página.
 */

const WEBHOOK_DIAGNOSTICO = 'https://n8n.srv1249694.hstgr.cloud/webhook/401bcc95-ad5d-4576-89f9-1ecb550fa667';
const TOTAL = 5;

/*
 * Três idiomas (04/12/2026): a mesma página existe em /en/talk/ e /es/conversar/, e este arquivo serve
 * as três. O idioma vem do <html lang>. O que segue para o n8n continua em português: cada opção das
 * páginas traduzidas traz o rótulo em português em data-pt, e o gargalo ganha uma linha com o idioma.
 */
const LINGUA = ({ en: 'en', es: 'es' })[(document.documentElement.lang || '').slice(0, 2)] || 'pt';
const TEXTOS = {
    pt: {
        pronto: 'Pronto', etapa: (a, t) => `Etapa ${a} de ${t}`, respondido: (p) => `${p}% respondido`,
        mes: 'mês', meses: 'meses', numeros: 'pt-BR',
        semNumero: 'Ainda sem número',
        semNumeroTexto: 'Quase ninguém mede. Na conversa a gente mede junto com você, e esse é o primeiro número que vale ter.',
        ate: (h) => `Até ${h} horas`,
        ateTexto: (sem, meses, hm) => `Menos de 5 horas por semana, vezes ${sem} semanas. Pode chegar a ${meses} de uma pessoa trabalhando só nisso, contando ${hm} horas por mês.`,
        peloMenos: (h) => `Pelo menos ${h} horas`,
        peloMenosTexto: (rotulo, sem, meses, hm) => `${rotulo} por semana, vezes ${sem} semanas, contando pelo menor número da faixa. É o mesmo que ${meses} de uma pessoa trabalhando só nisso, a ${hm} horas por mês.`,
        erroNome: 'Escreva seu nome. Pode ser só o primeiro.',
        erroEmpresa: 'Escreva o nome da empresa. Se ainda não tiver, vale o ramo, como "distribuidora de bebidas".',
        erroContato: 'Deixe um WhatsApp ou um e-mail para a gente conseguir responder.',
        erroNumero: 'Falta número. Coloque o DDD e o número, como (11) 98765-4321.',
        erroEmail: 'Esse e-mail parece incompleto. Confira o @ e o final, como voce@empresa.com.br.',
        erroAceite: 'Marque a caixa acima para autorizar o contato. Sem ela a gente não pode responder.',
        recebido: (n) => `Recebido, ${n}.`,
        sucessoWhats: 'Uma pessoa da nossa equipe lê o que você mandou e chama você no WhatsApp para marcar a conversa de diagnóstico.',
        sucessoEmail: 'Uma pessoa da nossa equipe lê o que você mandou e responde por e-mail para marcar a conversa de diagnóstico.',
        sucessoConfirma: ' Você também recebe um e-mail confirmando que o pedido chegou.',
        enviando: 'Enviando…', enviar: 'Enviar',
        franqueza: {
            'ate-50k': 'Uma coisa com franqueza: com faturamento de até R$ 50 mil por mês, um sistema sob medida provavelmente custaria mais do que o problema. Uma ferramenta pronta, como o Bling ou o Omie, resolve pedido, estoque e financeiro por uma mensalidade. Na conversa a gente indica qual serve para o seu caso, sem proposta nenhuma.',
            '50k-150k': 'Uma coisa com franqueza: com faturamento entre R$ 50 mil e R$ 150 mil por mês, talvez ainda não seja hora de sistema sob medida, e uma ferramenta pronta, como o Bling ou o Omie, pode bastar. Se uma tarefa específica come horas da equipe toda semana, a conversa serve para ver se um projeto pequeno se paga. Se não se pagar, a gente diz.',
        },
    },
    en: {
        pronto: 'Done', etapa: (a, t) => `Step ${a} of ${t}`, respondido: (p) => `${p}% answered`,
        mes: 'month', meses: 'months', numeros: 'en-US',
        semNumero: 'No number yet',
        semNumeroTexto: 'Almost nobody measures it. In the conversation we measure it with you, and that is the first number worth having.',
        ate: (h) => `Up to ${h} hours`,
        ateTexto: (sem, meses, hm) => `Less than 5 hours per week, times ${sem} weeks. It can reach ${meses} of one person working only on this, at ${hm} hours per month.`,
        peloMenos: (h) => `At least ${h} hours`,
        peloMenosTexto: (rotulo, sem, meses, hm) => `${rotulo} per week, times ${sem} weeks, counting the lowest number of the range. That is the same as ${meses} of one person working only on this, at ${hm} hours per month.`,
        erroNome: 'Write your name. The first name is enough.',
        erroEmpresa: 'Write the company name. If there is none yet, the line of business will do, such as "beverage distributor".',
        erroContato: 'Leave a WhatsApp number or an email so we can answer.',
        erroNumero: 'The number is incomplete. Use the Brazilian area code and number, such as (11) 98765-4321. From another country, leave your email.',
        erroEmail: 'This email looks incomplete. Check the @ and the ending, such as you@company.com.',
        erroAceite: 'Tick the box above to authorize the contact. Without it we cannot answer.',
        recebido: (n) => `Received, ${n}.`,
        sucessoWhats: 'Someone from our team reads what you sent and reaches out on WhatsApp to set up the diagnosis conversation.',
        sucessoEmail: 'Someone from our team reads what you sent and answers by email to set up the diagnosis conversation.',
        sucessoConfirma: ' You also get an email confirming that the request arrived.',
        enviando: 'Sending…', enviar: 'Send',
        franqueza: {
            'ate-50k': 'To be frank: with revenue up to R$ 50 thousand per month, a custom system would probably cost more than the problem. An off-the-shelf tool, such as Bling or Omie, handles orders, stock and finance for a monthly fee. In the conversation we say which one fits your case, with no proposal at all.',
            '50k-150k': 'To be frank: with revenue between R$ 50 thousand and R$ 150 thousand per month, it may not be time for a custom system yet, and an off-the-shelf tool, such as Bling or Omie, may be enough. If one specific task eats hours of the team every week, the conversation is the place to see whether a small project pays for itself. If it does not, we say so.',
        },
    },
    es: {
        pronto: 'Listo', etapa: (a, t) => `Paso ${a} de ${t}`, respondido: (p) => `${p}% respondido`,
        mes: 'mes', meses: 'meses', numeros: 'es',
        semNumero: 'Todavía sin número',
        semNumeroTexto: 'Casi nadie lo mide. En la conversación lo medimos junto con usted, y ese es el primer número que vale tener.',
        ate: (h) => `Hasta ${h} horas`,
        ateTexto: (sem, meses, hm) => `Menos de 5 horas por semana, por ${sem} semanas. Puede llegar a ${meses} de una persona trabajando solo en esto, contando ${hm} horas por mes.`,
        peloMenos: (h) => `Por lo menos ${h} horas`,
        peloMenosTexto: (rotulo, sem, meses, hm) => `${rotulo} por semana, por ${sem} semanas, contando por el número más bajo del rango. Es lo mismo que ${meses} de una persona trabajando solo en esto, a ${hm} horas por mes.`,
        erroNome: 'Escriba su nombre. Alcanza con el primero.',
        erroEmpresa: 'Escriba el nombre de la empresa. Si todavía no tiene, vale el rubro, como "distribuidora de bebidas".',
        erroContato: 'Deje un WhatsApp o un correo para que podamos responder.',
        erroNumero: 'Falta número. Ponga el código de área de Brasil y el número, como (11) 98765-4321. Desde otro país, deje su correo.',
        erroEmail: 'Este correo parece incompleto. Revise el @ y el final, como usted@empresa.com.',
        erroAceite: 'Marque la casilla de arriba para autorizar el contacto. Sin ella no podemos responder.',
        recebido: (n) => `Recibido, ${n}.`,
        sucessoWhats: 'Una persona de nuestro equipo lee lo que usted envió y lo contacta por WhatsApp para agendar la conversación de diagnóstico.',
        sucessoEmail: 'Una persona de nuestro equipo lee lo que usted envió y responde por correo para agendar la conversación de diagnóstico.',
        sucessoConfirma: ' También recibe un correo confirmando que el pedido llegó.',
        enviando: 'Enviando…', enviar: 'Enviar',
        franqueza: {
            'ate-50k': 'Con franqueza: con una facturación de hasta R$ 50 mil al mes, un sistema a medida probablemente costaría más que el problema. Una herramienta lista, como Bling u Omie, resuelve pedidos, stock y finanzas por una mensualidad. En la conversación indicamos cuál sirve para su caso, sin ninguna propuesta.',
            '50k-150k': 'Con franqueza: con una facturación de entre R$ 50 mil y R$ 150 mil al mes, quizá todavía no sea hora de un sistema a medida, y una herramienta lista, como Bling u Omie, puede alcanzar. Si una tarea específica le come horas al equipo todas las semanas, la conversación sirve para ver si un proyecto chico se paga. Si no se paga, lo decimos.',
        },
    },
};
const T = TEXTOS[LINGUA];
const menosMovimento = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

// A origem do lead e a contagem moram no contagem.js. Se ele não carregar, a origem vira 'direto'.
const origemDoLead = window.gkOrigem || 'direto';

/*
 * O setor da empresa (lançamento de 05/01/2027): vem do ?setor= do botão das páginas de setor ou,
 * sem ele, do que a pessoa escolheu na pergunta da página inicial (guardado no navegador, sem
 * cookie, pelo script.js). Só as nove chaves de plantas/setores.json passam. Sem setor o lead vai
 * como sempre foi, com o campo vazio.
 */
const SETORES = ['distribuidora', 'escritorio', 'varejo', 'industria', 'imobiliaria', 'agencia', 'escola', 'startup', 'outro'];
const setorDoLead = (() => {
    const valido = (v) => {
        const s = String(v || '').trim().toLowerCase();
        return SETORES.includes(s) ? s : '';
    };
    try {
        const doEndereco = valido(new URLSearchParams(location.search).get('setor'));
        if (doEndereco) return doEndereco;
    } catch { /* endereço estranho: tenta o navegador */ }
    try {
        return valido(localStorage.getItem('gk-setor'));
    } catch {
        return ''; // navegação privada sem armazenamento
    }
})();
// Em que etapa a pessoa para (13/11/2026): uma batida por etapa e por visita, pelo mesmo caminho
// que conta as seções da página inicial. A plataforma mostra em "Onde param no formulário".
const etapasContadas = new Set();
const registrarEtapa = (id) => {
    try {
        if (etapasContadas.has(id)) return;
        etapasContadas.add(id);
        window.gkSecao?.(id);
    } catch { /* contagem nunca quebra o site */ }
};
const registrarEvento = (evento) => {
    try { window.gkContar?.(evento); } catch { /* contagem nunca quebra o site */ }
};

const form = document.getElementById('leadForm');
const etapas = [...document.querySelectorAll('.etapa')];
const sucesso = document.getElementById('formSuccessMessage');
const erroGeral = document.getElementById('formErrorMessage');
const botaoEnviar = document.getElementById('submitBtn');
const progresso = document.getElementById('progresso');

// pergunta -> { valor, rotulo }
const escolhas = {};
let atual = 1;
let liberada = 1;

/* ------------------------------------------------------------ progresso e navegação */

function mostrarProgresso(feitas) {
    [...progresso.children].forEach((traco, i) => traco.classList.toggle('feita', i < feitas));
    const porcento = Math.round((feitas / TOTAL) * 100);
    progresso.setAttribute('aria-valuenow', String(porcento));
    document.getElementById('progressoEtapa').textContent = feitas >= TOTAL ? T.pronto : T.etapa(atual, TOTAL);
    document.getElementById('progressoFeito').textContent = T.respondido(porcento);
}

function irPara(n, { historico = true } = {}) {
    atual = Math.min(Math.max(1, n), liberada);
    etapas.forEach((etapa) => { etapa.hidden = Number(etapa.dataset.etapa) !== atual; });
    if (atual === 3) montarConta();
    registrarEtapa(`etapa-${atual}`);
    mostrarProgresso(atual - 1);
    if (historico) history.pushState({ etapa: atual }, '', `${location.search}#etapa-${atual}`);
    window.scrollTo({ top: 0, behavior: menosMovimento ? 'auto' : 'smooth' });
    document.getElementById(`t${atual}`)?.focus({ preventScroll: true });
}

function avancar() {
    liberada = Math.max(liberada, atual + 1);
    irPara(atual + 1);
}

window.addEventListener('popstate', (e) => {
    const n = e.state?.etapa || Number((location.hash.match(/etapa-(\d)/) || [])[1]) || 1;
    if (!sucesso.hidden) return;
    irPara(n, { historico: false });
});

document.querySelectorAll('[data-voltar]').forEach((b) => b.addEventListener('click', () => history.back()));

/* ------------------------------------------------------------ escolhas de um toque */

document.querySelectorAll('.opcoes').forEach((grupo) => {
    const pergunta = grupo.dataset.pergunta;
    grupo.addEventListener('click', (e) => {
        const botao = e.target.closest('.opcao');
        if (!botao) return;
        grupo.querySelectorAll('.opcao').forEach((b) => b.setAttribute('aria-pressed', String(b === botao)));
        escolhas[pergunta] = { valor: botao.dataset.valor, rotulo: botao.textContent.trim(), rotuloPt: botao.dataset.pt || botao.textContent.trim() };
        const erro = document.getElementById(`${pergunta}Error`);
        if (erro) erro.textContent = '';
        // Nas duas primeiras, o toque já leva para a próxima. No faturamento só marca, porque ainda tem a autorização.
        if (pergunta !== 'faturamento') setTimeout(avancar, menosMovimento ? 0 : 280);
    });
});

/* ------------------------------------------------------------ a conta do ano (etapa 3) */

// Horas por semana: o piso da faixa escolhida, para o número nunca passar do que a pessoa disse.
const PISO_POR_SEMANA = { '5-15': 5, '15-40': 15, 'mais-40': 40 };
const SEMANAS = 52;
const HORAS_POR_MES = 160; // a mesma jornada da calculadora da página inicial
const um = (v) => new Intl.NumberFormat(T.numeros, { maximumFractionDigits: 1 }).format(v);

function mesesDeTrabalho(horas) {
    const meses = horas / HORAS_POR_MES;
    return `${um(meses)} ${meses < 2 ? T.mes : T.meses}`;
}

function montarConta() {
    const tempo = escolhas.tempo;
    const caixa = document.getElementById('contaDoAno');
    const forte = document.getElementById('contaHoras');
    const texto = document.getElementById('contaTexto');
    if (!tempo) {
        caixa.hidden = true;
        return;
    }
    caixa.hidden = false;
    if (tempo.valor === 'nao-sei') {
        forte.textContent = T.semNumero;
        texto.textContent = T.semNumeroTexto;
    } else if (tempo.valor === 'ate-5') {
        const horas = 5 * SEMANAS;
        forte.textContent = T.ate(um(horas));
        texto.textContent = T.ateTexto(SEMANAS, mesesDeTrabalho(horas), HORAS_POR_MES);
    } else {
        const piso = PISO_POR_SEMANA[tempo.valor];
        const horas = piso * SEMANAS;
        forte.textContent = T.peloMenos(um(horas));
        texto.textContent = T.peloMenosTexto(tempo.rotulo, SEMANAS, mesesDeTrabalho(horas), HORAS_POR_MES);
    }
}

/* ------------------------------------------------------------ campos e regras */

const EMAIL_VALIDO = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const digitos = (v) => String(v || '').replace(/\D/g, '');

function lerFormulario() {
    return {
        nome: document.getElementById('nome').value.trim(),
        empresa: document.getElementById('empresa').value.trim(),
        whatsapp: document.getElementById('whatsapp').value.trim(),
        email: document.getElementById('email').value.trim(),
        faturamento: escolhas.faturamento?.valor || '',
        gargalo: document.getElementById('gargalo').value.trim(),
        consent: document.getElementById('consent').checked,
    };
}

// Cada regra devolve a mensagem de erro, ou vazio quando o campo está certo.
const REGRAS = {
    nome: (d) => (d.nome.length >= 2 ? '' : T.erroNome),
    empresa: (d) => (d.empresa.length >= 2 ? '' : T.erroEmpresa),
    whatsapp: (d) => {
        const n = digitos(d.whatsapp);
        if (!n && !d.email) return T.erroContato;
        if (n && (n.length < 10 || n.length > 11)) return T.erroNumero;
        return '';
    },
    email: (d) => (d.email && !EMAIL_VALIDO.test(d.email) ? T.erroEmail : ''),
    consent: (d) => (d.consent ? '' : T.erroAceite),
};

const DA_ETAPA = { 4: ['nome', 'empresa', 'whatsapp', 'email'], 5: ['consent'] };

function mostrarErro(id, mensagem) {
    const campo = document.getElementById(id);
    const erro = document.getElementById(`${id}Error`);
    campo?.classList.toggle('field-invalid', !!mensagem);
    if (mensagem) campo?.setAttribute('aria-invalid', 'true');
    else campo?.removeAttribute('aria-invalid');
    if (erro) erro.textContent = mensagem;
}

function conferirCampo(id) {
    const mensagem = REGRAS[id](lerFormulario());
    mostrarErro(id, mensagem);
    return !mensagem;
}

function validarEtapa(n) {
    const invalidos = (DA_ETAPA[n] || []).filter((id) => !conferirCampo(id));
    if (invalidos.length) document.getElementById(invalidos[0])?.focus();
    return invalidos.length === 0;
}

// Aceita colar com +55 na frente: o país sai, fica DDD e número.
function mascaraTelefone(bruto) {
    let d = digitos(bruto);
    if (d.length > 11 && d.startsWith('55')) d = d.slice(2);
    d = d.slice(0, 11);
    if (d.length <= 2) return d;
    if (d.length <= 6) return `(${d.slice(0, 2)}) ${d.slice(2)}`;
    if (d.length <= 10) return `(${d.slice(0, 2)}) ${d.slice(2, 6)}-${d.slice(6)}`;
    return `(${d.slice(0, 2)}) ${d.slice(2, 7)}-${d.slice(7)}`;
}

document.getElementById('whatsapp').addEventListener('input', (e) => {
    e.target.value = mascaraTelefone(e.target.value);
});

Object.keys(REGRAS).forEach((id) => {
    const campo = document.getElementById(id);
    // Ao sair do campo, confere, mas só se a pessoa escreveu algo (não acusa erro em campo que ela nem tocou).
    campo.addEventListener('blur', () => {
        if (id !== 'consent' && campo.value.trim()) conferirCampo(id);
    });
    // Enquanto corrige, o erro some assim que o campo fica certo.
    campo.addEventListener(id === 'consent' ? 'change' : 'input', () => {
        if (campo.classList.contains('field-invalid')) conferirCampo(id);
        // WhatsApp e e-mail andam juntos: escrever num resolve o "falta um dos dois" do outro.
        if (id === 'email' && document.getElementById('whatsapp').classList.contains('field-invalid')) conferirCampo('whatsapp');
    });
});

/* ------------------------------------------------------------ envio */

// O texto do campo gargalo: o que a pessoa escreveu e, embaixo, as escolhas das etapas 1 e 2.
function gargaloComEscolhas(gargalo) {
    const linhas = [
        escolhas.onde && `Onde mais perde tempo: ${escolhas.onde.rotuloPt}`,
        escolhas.tempo && `Tempo por semana: ${escolhas.tempo.rotuloPt}`,
        LINGUA !== 'pt' && `Idioma do formulário: ${LINGUA === 'en' ? 'inglês' : 'espanhol'}`,
    ].filter(Boolean);
    const bloco = linhas.length ? ['Respostas do formulário do site', ...linhas].join('\n') : '';
    return [gargalo, bloco].filter(Boolean).join('\n\n');
}

// Se o envio falhar, o botão de e-mail leva tudo pronto, para nada se perder.
function montarEmailReserva(d) {
    const linhas = [
        `Nome: ${d.nome}`,
        `Empresa: ${d.empresa}`,
        d.whatsapp && `WhatsApp: ${d.whatsapp}`,
        d.email && `E-mail: ${d.email}`,
        escolhas.faturamento?.valor && `Faturamento: ${escolhas.faturamento.rotuloPt}`,
        d.gargalo && `\n${d.gargalo}`,
    ].filter(Boolean);
    const assunto = `Conversa de diagnóstico: ${d.empresa}`;
    document.getElementById('formErroEmail').href = `mailto:contato@genesiskore.com?subject=${encodeURIComponent(assunto)}&body=${encodeURIComponent(linhas.join('\n'))}`;
}

// Regra da casa: abaixo de R$ 150 mil por mês, dizer com franqueza o que ele não precisa comprar.
const FRANQUEZA = T.franqueza;

function mostrarSucesso(d) {
    const primeiroNome = d.nome.split(/\s+/)[0];
    document.getElementById('formSucessoTitulo').textContent = T.recebido(primeiroNome);
    let texto = d.whatsapp ? T.sucessoWhats : T.sucessoEmail;
    if (d.email) texto += T.sucessoConfirma;
    document.getElementById('formSucessoTexto').textContent = texto;
    const franqueza = document.getElementById('formFranqueza');
    franqueza.textContent = FRANQUEZA[d.faturamento] || '';
    franqueza.hidden = !franqueza.textContent;
    form.hidden = true;
    sucesso.hidden = false;
    mostrarProgresso(TOTAL);
    history.replaceState({ etapa: 'fim' }, '', `${location.search}#recebido`);
    window.scrollTo({ top: 0 });
    document.getElementById('formSucessoTitulo').focus({ preventScroll: true });
}

async function enviar() {
    if (botaoEnviar.disabled) return;
    erroGeral.hidden = true;
    const lido = lerFormulario();
    const dados = {
        ...lido,
        gargalo: gargaloComEscolhas(lido.gargalo),
        website: document.getElementById('website').value || '',
        origem: origemDoLead,
        setor: setorDoLead,
    };

    // Campo escondido preenchido é robô: finge que enviou e não dispara o workflow, que
    // chamaria a IA e mandaria e-mail para um endereço inventado.
    if (dados.website) {
        mostrarSucesso(dados);
        return;
    }

    botaoEnviar.disabled = true;
    botaoEnviar.setAttribute('aria-busy', 'true');
    botaoEnviar.textContent = T.enviando;
    // Internet ruim no navegador do Instagram não pode deixar o botão girando para sempre.
    const controle = new AbortController();
    const prazo = setTimeout(() => controle.abort(), 20000);
    try {
        const resposta = await fetch(WEBHOOK_DIAGNOSTICO, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(dados),
            signal: controle.signal,
        });
        if (!resposta.ok) throw new Error(`Falha ao enviar (${resposta.status})`);
        registrarEvento('formulario_enviado');
        registrarEtapa('recebido');
        mostrarSucesso(dados);
    } catch (erro) {
        console.error('Erro ao enviar o pedido de diagnóstico:', erro);
        montarEmailReserva(dados);
        erroGeral.hidden = false;
        erroGeral.scrollIntoView({ behavior: menosMovimento ? 'auto' : 'smooth', block: 'nearest' });
    } finally {
        clearTimeout(prazo);
        botaoEnviar.disabled = false;
        botaoEnviar.removeAttribute('aria-busy');
        botaoEnviar.textContent = T.enviar;
    }
}

form.addEventListener('submit', (e) => {
    e.preventDefault();
    if (!validarEtapa(atual)) return;
    if (atual < TOTAL) avancar();
    else enviar();
});

/* ------------------------------------------------------------ começo */

// Quem recarrega no meio, ou chega por um link com #etapa-3, começa da primeira: as respostas
// de antes não ficam guardadas em lugar nenhum.
history.replaceState({ etapa: 1 }, '', `${location.pathname}${location.search}`);
irPara(1, { historico: false });
registrarEvento('formulario_aberto');
