/**
 * Prospecção · Pixel Media — conector da planilha (v5).
 * Recebe os leads do prospectar.py e grava nas abas Local e Nacional. Quando o Status muda,
 * marca "Enviado em" e "Próximo contato", registra no Histórico e remonta a Fila do dia e o Placar.
 *
 * Fica preso à planilha (Extensões > Apps Script). Implantar como App da Web:
 *   Executar como: Eu  ·  Quem pode acessar: Qualquer pessoa
 * O TOKEN abaixo precisa ser igual à 2ª linha do arquivo prospeccao/.planilha.
 * onOpen e onEdit são acionadores simples: funcionam assim que o código é salvo.
 *
 * @OnlyCurrentDoc
 */
const TOKEN = 'd8i53IlNibLYp3HyR2aCdUREgWs1Ujjr';
const STATUS = ['Novo', 'Mensagem enviada', 'Follow-up 1 enviado', 'Follow-up 2 enviado', 'Respondeu',
                'Em conversa', 'Reunião marcada', 'Proposta enviada', 'Fechou', 'Não agora',
                'Sem resposta', 'Sem interesse', 'Não é WhatsApp'];
const ABAS = ['Local', 'Nacional'];
const FILA = 'Fila do dia', PLACAR = 'Placar', HIST = 'Histórico';
const ENVIOS_POR_DIA = 20;
// Dias até o próximo contato quando o Status muda. null apaga a data; status fora da lista não mexe nela.
const PROXIMO = { 'Novo': null, 'Mensagem enviada': 3, 'Follow-up 1 enviado': 4, 'Follow-up 2 enviado': 7,
                  'Respondeu': 0, 'Em conversa': 2, 'Proposta enviada': 3, 'Não agora': 30,
                  'Fechou': null, 'Sem resposta': null, 'Sem interesse': null, 'Não é WhatsApp': null };
const ENVIADOS = STATUS.filter(s => s !== 'Novo' && s !== 'Não é WhatsApp');
const RESPONDEU = ['Respondeu', 'Em conversa', 'Reunião marcada', 'Proposta enviada', 'Fechou', 'Não agora', 'Sem interesse'];
const REUNIAO = ['Reunião marcada', 'Proposta enviada', 'Fechou'];
const PROPOSTA = ['Proposta enviada', 'Fechou'];
const PRETO = '#0A0909', CLARO = '#F8F7F6', OURO = '#C4962A', OURO_CLARO = '#F1E4C3', CINZA = '#ECEBEA';

// ── Entrada do prospectar.py ────────────────────────────────────────────────

function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(30000);
  try {
    const dados = JSON.parse(e.postData.contents);
    if (dados.token !== TOKEN) return json_({ ok: false, erro: 'token' });
    if (dados.acao === 'ler') return json_({ ok: true, linhas: lerTudo_() });
    if (dados.acao === 'paineis') { prepararAbas_(); montarPaineis_(); return json_({ ok: true }); }
    const colunas = dados.colunas, atualizar = !!dados.atualizar;
    const iChave = colunas.indexOf('Chave'), iWa = colunas.indexOf('WhatsApp');
    // o que é da conversa (e não da pesquisa) nunca é sobrescrito
    const manter = ['Status', 'Observações', 'Enviado em', 'Próximo contato']
      .map(c => colunas.indexOf(c)).filter(i => i >= 0);
    let novos = 0, repetidos = 0, atualizados = 0;
    const porAba = {};
    dados.linhas.forEach(l => (porAba[l.Frente] = porAba[l.Frente] || []).push(l));
    Object.keys(porAba).forEach(nome => {
      const aba = aba_(nome, colunas);
      const ult = aba.getLastRow();
      const linhaDe = {};
      if (ult > 1) aba.getRange(2, iChave + 1, ult - 1, 1).getValues()
        .forEach((r, i) => { linhaDe[String(r[0])] = i + 2; });
      const vistas = new Set(), novas = [];
      porAba[nome].forEach(l => {
        const chave = String(l.Chave || '');
        const vals = colunas.map(c => texto_(c, l[c]));
        if (chave && (linhaDe[chave] || vistas.has(chave))) {
          repetidos++;
          if (atualizar && linhaDe[chave]) {
            const n = linhaDe[chave];
            const atual = aba.getRange(n, 1, 1, colunas.length).getValues()[0];
            manter.forEach(i => { vals[i] = atual[i]; });
            aba.getRange(n, 1, 1, colunas.length).setValues([vals]);
            link_(aba, n, iWa, l.WhatsApp);
            formatarLinhas_(aba, colunas, n, 1);
            atualizados++;
          }
          return;
        }
        vistas.add(chave);
        novas.push({ vals: vals, wa: l.WhatsApp });
      });
      if (novas.length) {
        const ini = aba.getLastRow() + 1;
        aba.getRange(ini, 1, novas.length, colunas.length).setValues(novas.map(x => x.vals));
        novas.forEach((x, i) => link_(aba, ini + i, iWa, x.wa));
        formatarLinhas_(aba, colunas, ini, novas.length);
        novos += novas.length;
      }
    });
    try { prepararAbas_(); montarPaineis_(); } catch (err) { console.error(err); }
    return json_({ ok: true, novos: novos, repetidos: repetidos, atualizados: atualizados });
  } catch (err) {
    return json_({ ok: false, erro: String(err) });
  } finally {
    lock.releaseLock();
  }
}

function doGet() {
  return json_({ ok: true, app: 'prospeccao-pixel-media', versao: 5 });
}

// ── Acionadores simples ─────────────────────────────────────────────────────

function onOpen() {
  SpreadsheetApp.getUi().createMenu('Prospecção')
    .addItem('Atualizar fila e placar', 'atualizarPaineis')
    .addToUi();
  try {
    prepararAbas_();
    montarPaineis_();
    const fila = SpreadsheetApp.getActive().getSheetByName(FILA);
    if (fila) SpreadsheetApp.getActive().setActiveSheet(fila);
  } catch (err) { console.error(err); }
}

function atualizarPaineis() {
  prepararAbas_();
  montarPaineis_();
}

function onEdit(e) {
  try {
    const aba = e.range.getSheet(), nome = aba.getName();
    if (nome === FILA) { editarFila_(e); return; }
    if (ABAS.indexOf(nome) < 0 || e.range.getLastRow() < 2) return;
    const cab = cabecalho_(aba), col = cab.indexOf('Status') + 1;
    if (!col || col < e.range.getColumn() || col > e.range.getLastColumn()) return;
    const ini = Math.max(e.range.getRow(), 2), fim = e.range.getLastRow();
    aba.getRange(ini, col, fim - ini + 1, 1).getValues()
      .forEach((v, i) => mudarStatus_(aba, cab, ini + i, String(v[0] || '')));
    montarPaineis_();
  } catch (err) { console.error(err); }
}

// Status mudou: datas, histórico. Vale tanto para a aba Local/Nacional quanto para a Fila.
function mudarStatus_(aba, cab, n, status) {
  const hoje = hoje_();
  const iEnv = cab.indexOf('Enviado em'), iProx = cab.indexOf('Próximo contato');
  if (iEnv >= 0 && ENVIADOS.indexOf(status) >= 0) {
    const c = aba.getRange(n, iEnv + 1);
    if (!c.getValue()) c.setValue(hoje).setNumberFormat('dd/mm/yyyy');
  }
  if (iEnv >= 0 && status === 'Novo') aba.getRange(n, iEnv + 1).setValue('');   // desfez o envio
  if (iProx >= 0 && Object.prototype.hasOwnProperty.call(PROXIMO, status)) {
    const d = PROXIMO[status];
    aba.getRange(n, iProx + 1).setValue(d === null ? '' : diaUtil_(somar_(hoje, d))).setNumberFormat('dd/mm/yyyy');
  }
  const linha = aba.getRange(n, 1, 1, cab.length).getValues()[0];
  const v = c => (cab.indexOf(c) >= 0 ? linha[cab.indexOf(c)] : '');
  historico_().appendRow([new Date(), aba.getName(), v('Empresa'), v('Nicho'), v('Nota'), status, "'" + v('Chave')]);
}

// Mudar o Status direto na Fila: grava na aba de origem e remonta.
function editarFila_(e) {
  const fila = e.range.getSheet();
  if (e.range.getRow() < 3) return;
  const cab = fila.getRange(2, 1, 1, fila.getLastColumn()).getValues()[0];
  const iSt = cab.indexOf('Status'), iAba = cab.indexOf('Aba'), iCh = cab.indexOf('Chave');
  const iObs = cab.indexOf('Observações');
  const colEd = e.range.getColumn() - 1;
  if (e.range.getNumColumns() !== 1 || (colEd !== iSt && colEd !== iObs)) return;
  const ss = SpreadsheetApp.getActive();
  const ini = e.range.getRow(), fim = e.range.getLastRow();
  const linhas = fila.getRange(ini, 1, fim - ini + 1, cab.length).getValues();
  linhas.forEach(r => {
    const aba = ss.getSheetByName(String(r[iAba]));
    if (!aba) return;
    const cabO = cabecalho_(aba);
    const n = linhaDaChave_(aba, cabO, String(r[iCh]));
    if (!n) return;
    if (colEd === iObs) { aba.getRange(n, cabO.indexOf('Observações') + 1).setValue(r[iObs]); return; }
    aba.getRange(n, cabO.indexOf('Status') + 1).setValue(r[iSt]);
    mudarStatus_(aba, cabO, n, String(r[iSt] || ''));
  });
  if (colEd === iSt) montarPaineis_();
}

// ── Fila do dia ─────────────────────────────────────────────────────────────

const ORDEM = ['Responder hoje', 'Follow-up 1', 'Follow-up 2', 'Retomar', 'Encerrar', 'Enviar'];
const COR_ACAO = { 'Responder hoje': [OURO, PRETO], 'Follow-up 1': [OURO_CLARO, PRETO], 'Follow-up 2': [OURO_CLARO, PRETO],
                   'Retomar': [OURO_CLARO, PRETO], 'Encerrar': [CINZA, '#5A5856'], 'Enviar': [CLARO, PRETO] };

function montarPaineis_() {
  const linhas = lerAbas_();
  const hist = lerHistorico_();
  montarFila_(linhas);
  montarPlacar_(linhas, hist);
}

function montarFila_(linhas) {
  const ss = SpreadsheetApp.getActive(), hoje = hoje_();
  const itens = [];
  linhas.forEach(l => {
    const st = l.v['Status'] || 'Novo', prox = l.v['Próximo contato'];
    const venceu = !(prox instanceof Date) || prox.getTime() <= hoje.getTime();
    const num = (String(l.wa).match(/wa\.me\/(\d+)/) || [])[1] || '';
    const chat = t => (num ? 'https://wa.me/' + num + (t ? '?text=' + encodeURIComponent(t) : '') : '');
    const add = (acao, texto, url) => itens.push({ acao: acao, l: l, texto: texto || '', url: url });
    if (st === 'Respondeu') add('Responder hoje', 'Responda ainda hoje. Para o material prometido: py prospectar.py --entregar "' + l.v['Empresa'] + '"', chat(''));
    else if (st === 'Mensagem enviada' && venceu) add('Follow-up 1', l.v['Follow-up 1'], chat(l.v['Follow-up 1']));
    else if (st === 'Follow-up 1 enviado' && venceu) add('Follow-up 2', l.v['Follow-up 2'], chat(l.v['Follow-up 2']));
    else if (st === 'Follow-up 2 enviado' && venceu) add('Encerrar', 'Sem resposta depois dos 2 follow-ups. Marque "Sem resposta" e não chame de novo.', '');
    else if (['Em conversa', 'Proposta enviada', 'Não agora', 'Reunião marcada'].indexOf(st) >= 0 && prox instanceof Date && venceu)
      add('Retomar', st === 'Proposta enviada' ? 'Proposta sem resposta: pergunte o que ficou em dúvida.' :
                     st === 'Não agora' ? 'Pediu para falar depois. Retome com uma ideia nova.' :
                     st === 'Reunião marcada' ? 'Dia da reunião: confirme o horário.' : 'Conversa parada: retome.', chat(''));
  });
  const novos = linhas.filter(l => (l.v['Status'] || 'Novo') === 'Novo')
    .sort((a, b) => (b.wa ? 1 : 0) - (a.wa ? 1 : 0) || Number(b.v['Prioridade'] || 0) - Number(a.v['Prioridade'] || 0))
    .slice(0, ENVIOS_POR_DIA);
  novos.forEach(l => itens.push({ acao: 'Enviar', l: l, url: l.wa || '',
    texto: (semGancho_(l) ? '[Sem gancho: pesquise à mão antes de enviar]\n\n' : '') + (l.v['Mensagem'] || '') }));
  itens.sort((a, b) => ORDEM.indexOf(a.acao) - ORDEM.indexOf(b.acao));

  let fila = ss.getSheetByName(FILA);
  if (!fila) { fila = ss.insertSheet(FILA, 0); }
  fila.clear();
  fila.getRange(1, 1, fila.getMaxRows(), fila.getMaxColumns()).clearDataValidations();
  const conta = a => itens.filter(x => x.acao === a).length;
  const fu = conta('Follow-up 1') + conta('Follow-up 2');
  const titulo = 'Fila de ' + Utilities.formatDate(hoje, Session.getScriptTimeZone(), 'dd/MM') + ' · ' +
    conta('Responder hoje') + ' para responder · ' + fu + ' follow-up(s) · ' + conta('Retomar') + ' para retomar · ' +
    conta('Enviar') + ' para enviar   (mude o Status aqui mesmo: a linha sai da fila e as datas se ajustam)';
  fila.getRange(1, 1).setValue(titulo).setFontWeight('bold');
  const cab = ['Ação', 'Empresa', 'Frente', 'Nota', 'Mensagem', 'WhatsApp', 'Status', 'Observações', 'Enviado em', 'Ver na aba', 'Aba', 'Chave'];
  fila.getRange(2, 1, 1, cab.length).setValues([cab]).setFontWeight('bold').setBackground(PRETO).setFontColor(CLARO);
  fila.setFrozenRows(2);
  [130, 200, 80, 70, 420, 120, 160, 260, 90, 100, 80, 80].forEach((w, i) => fila.setColumnWidth(i + 1, w));
  if (fila.getMaxColumns() >= 11) fila.hideColumns(11, 2);
  if (!itens.length) { fila.getRange(3, 1).setValue('Nada para hoje.'); return; }
  const vals = itens.map(x => [x.acao, x.l.v['Empresa'], x.l.aba, x.l.v['Nota'], x.texto, x.url ? 'Abrir conversa' : '',
                               x.l.v['Status'] || 'Novo', x.l.v['Observações'] || '', x.l.v['Enviado em'] || '', 'Abrir linha',
                               x.l.aba, "'" + x.l.v['Chave']]);
  fila.getRange(3, 1, vals.length, cab.length).setValues(vals).setVerticalAlignment('top').setWrap(true);
  fila.getRange(3, 9, vals.length, 1).setNumberFormat('dd/mm/yyyy');
  fila.getRange(3, 7, vals.length, 1).setDataValidation(
    SpreadsheetApp.newDataValidation().requireValueInList(STATUS, true).setAllowInvalid(false).build());
  // tudo em lote: a fila é remontada a cada mudança de Status e precisa ser rápida
  const rt = (txt, url) => (url ? SpreadsheetApp.newRichTextValue().setText(txt).setLinkUrl(url).build()
                                : SpreadsheetApp.newRichTextValue().setText('').build());
  const acao = fila.getRange(3, 1, vals.length, 1);
  acao.setBackgrounds(itens.map(x => [COR_ACAO[x.acao][0]])).setFontColors(itens.map(x => [COR_ACAO[x.acao][1]]))
      .setFontWeight('bold');
  fila.getRange(3, 6, vals.length, 1).setRichTextValues(itens.map(x => [rt('Abrir conversa', x.url)]));
  fila.getRange(3, 10, vals.length, 1).setRichTextValues(itens.map(x => [rt('Abrir linha', '#gid=' + x.l.gid + '&range=A' + x.l.n)]));
  fila.setRowHeightsForced(3, vals.length, 84);
}

// ── Placar ──────────────────────────────────────────────────────────────────

function montarPlacar_(linhas, hist) {
  const ss = SpreadsheetApp.getActive();
  // todos os status por que cada lead já passou (histórico + o atual)
  const passou = {};
  hist.forEach(h => (passou[h.chave] = passou[h.chave] || new Set()).add(h.status));
  linhas.forEach(l => (passou[l.chave] = passou[l.chave] || new Set()).add(l.v['Status'] || 'Novo'));
  const tem = (l, lista) => lista.some(s => passou[l.chave].has(s));
  const pct = (a, b) => (b ? Math.round(100 * a / b) + '%' : '—');
  const funil = (titulo, grupos) => {
    const out = [[titulo, 'Leads', 'Enviadas', 'Responderam', 'Taxa de resposta', 'Reunião', 'Proposta', 'Fechou']];
    Object.keys(grupos).forEach(g => {
      const ls = grupos[g];
      const env = ls.filter(l => tem(l, ENVIADOS)), resp = ls.filter(l => tem(l, RESPONDEU));
      out.push([g, ls.length, env.length, resp.length, pct(resp.length, env.length),
                ls.filter(l => tem(l, REUNIAO)).length, ls.filter(l => tem(l, PROPOSTA)).length,
                ls.filter(l => tem(l, ['Fechou'])).length]);
    });
    return out;
  };
  const por = f => linhas.reduce((g, l) => { const k = f(l) || '(vazio)'; (g[k] = g[k] || []).push(l); return g; }, {});
  const blocos = [
    funil('Por frente', Object.assign(por(l => l.aba), { Total: linhas })),
    funil('Por nicho', por(l => l.aba + ' · ' + l.v['Nicho'])),
    funil('Por nota (a prioridade acerta?)', por(l => l.v['Nota'])),
    funil('Com gancho x sem gancho', por(l => (semGancho_(l) ? 'Sem gancho' : 'Com gancho'))),
  ];
  // semana a semana, pelo Histórico (cada lead conta uma vez por status na semana)
  const sem = {};
  hist.forEach(h => {
    const k = Utilities.formatDate(segunda_(h.quando), Session.getScriptTimeZone(), 'dd/MM/yyyy');
    const s = (sem[k] = sem[k] || { env: new Set(), fu: new Set(), resp: new Set(), reu: new Set(), fec: new Set() });
    if (h.status === 'Mensagem enviada') s.env.add(h.chave);
    if (/^Follow-up/.test(h.status)) s.fu.add(h.chave + h.status);
    if (h.status === 'Respondeu') s.resp.add(h.chave);
    if (h.status === 'Reunião marcada') s.reu.add(h.chave);
    if (h.status === 'Fechou') s.fec.add(h.chave);
  });
  const semanas = [['Semana (segunda)', 'Enviadas', 'Follow-ups', 'Respostas', 'Reuniões', 'Fechou']];
  Object.keys(sem).sort((a, b) => data_(b) - data_(a)).forEach(k => {
    const s = sem[k];
    semanas.push([k, s.env.size, s.fu.size, s.resp.size, s.reu.size, s.fec.size]);
  });
  if (semanas.length === 1) semanas.push(['(começa a contar quando o primeiro Status mudar)', '', '', '', '', '']);
  blocos.push(semanas);

  let pl = ss.getSheetByName(PLACAR);
  if (!pl) pl = ss.insertSheet(PLACAR, 1);
  pl.clear();
  pl.getRange(1, 1).setValue('Placar da prospecção · atualizado em ' +
    Utilities.formatDate(new Date(), Session.getScriptTimeZone(), "dd/MM/yyyy 'às' HH:mm")).setFontWeight('bold');
  let r = 3;
  blocos.forEach(b => {
    const larg = Math.max.apply(null, b.map(x => x.length));
    const vals = b.map(x => x.concat(Array(larg - x.length).fill('')));
    pl.getRange(r, 1, vals.length, larg).setValues(vals);
    pl.getRange(r, 1, 1, larg).setFontWeight('bold').setBackground(PRETO).setFontColor(CLARO);
    r += vals.length + 2;
  });
  pl.setColumnWidth(1, 300);
  for (let c = 2; c <= 8; c++) pl.setColumnWidth(c, 115);
}

// ── Leitura ─────────────────────────────────────────────────────────────────

function lerAbas_() {
  const ss = SpreadsheetApp.getActive(), out = [];
  ABAS.forEach(nome => {
    const aba = ss.getSheetByName(nome);
    if (!aba || aba.getLastRow() < 2) return;
    const cab = cabecalho_(aba), n = aba.getLastRow() - 1;
    const vals = aba.getRange(2, 1, n, cab.length).getValues();
    const iWa = cab.indexOf('WhatsApp');
    const links = iWa >= 0 ? aba.getRange(2, iWa + 1, n, 1).getRichTextValues() : [];
    vals.forEach((r, i) => {
      const v = {};
      cab.forEach((c, j) => { v[c] = r[j]; });
      if (!v['Empresa']) return;
      out.push({ aba: nome, gid: aba.getSheetId(), n: i + 2, v: v, chave: String(v['Chave']),
                 wa: (links[i] && links[i][0] && links[i][0].getLinkUrl()) || '' });
    });
  });
  return out;
}

function semGancho_(l) { return /^sem gancho/i.test(String(l.v['Gancho e fontes'] || '')); }

function lerTudo_() {
  const tz = Session.getScriptTimeZone();
  const d = x => (x instanceof Date ? Utilities.formatDate(x, tz, 'dd/MM/yyyy') : String(x || ''));
  return lerAbas_().map(l => ({ Aba: l.aba, Chave: l.chave, Empresa: l.v['Empresa'], Status: l.v['Status'] || 'Novo',
    'Observações': l.v['Observações'] || '', 'Enviado em': d(l.v['Enviado em']), 'Próximo contato': d(l.v['Próximo contato']) }));
}

function lerHistorico_() {
  const h = SpreadsheetApp.getActive().getSheetByName(HIST);
  if (!h || h.getLastRow() < 2) return [];
  return h.getRange(2, 1, h.getLastRow() - 1, 7).getValues()
    .map(r => ({ quando: new Date(r[0]), status: String(r[5]), chave: String(r[6]) }));
}

function historico_() {
  const ss = SpreadsheetApp.getActive();
  let h = ss.getSheetByName(HIST);
  if (!h) {
    const ativa = ss.getActiveSheet();   // criar a aba muda a ativa; quem está na Fila continua na Fila
    h = ss.insertSheet(HIST, ss.getSheets().length);
    ss.setActiveSheet(ativa);
    h.getRange(1, 1, 1, 7).setValues([['Quando', 'Aba', 'Empresa', 'Nicho', 'Nota', 'Status', 'Chave']])
      .setFontWeight('bold').setBackground(PRETO).setFontColor(CLARO);
    h.setFrozenRows(1);
    h.getRange('A:A').setNumberFormat('dd/mm/yyyy HH:mm');
  }
  return h;
}

// ── Abas Local e Nacional ───────────────────────────────────────────────────

// Lista de status nova, formato de data e largura das colunas do pós-envio.
function prepararAbas_() {
  const ss = SpreadsheetApp.getActive();
  ABAS.forEach(nome => {
    const aba = ss.getSheetByName(nome);
    if (!aba || aba.getMaxRows() < 2) return;
    const cab = cabecalho_(aba), linhas = aba.getMaxRows() - 1;
    const st = cab.indexOf('Status') + 1;
    if (st) aba.getRange(2, st, linhas, 1).setDataValidation(
      SpreadsheetApp.newDataValidation().requireValueInList(STATUS, true).setAllowInvalid(false).build());
    ['Enviado em', 'Próximo contato'].forEach(c => {
      const i = cab.indexOf(c) + 1;
      if (i) aba.getRange(2, i, linhas, 1).setNumberFormat('dd/mm/yyyy');
    });
  });
}

function cabecalho_(aba) {
  return aba.getRange(1, 1, 1, Math.max(aba.getLastColumn(), 1)).getValues()[0].map(String);
}

function linhaDaChave_(aba, cab, chave) {
  const i = cab.indexOf('Chave');
  if (i < 0 || aba.getLastRow() < 2) return 0;
  const vals = aba.getRange(2, i + 1, aba.getLastRow() - 1, 1).getValues();
  for (let k = 0; k < vals.length; k++) if (String(vals[k][0]) === chave) return k + 2;
  return 0;
}

// Texto que o Sheets não deve converter (telefone, nota "4,8", "+55…").
function texto_(coluna, v) {
  if (v === null || v === undefined) return '';
  if (coluna === 'WhatsApp') return v ? 'Abrir conversa' : '';   // o link entra em link_()
  if (coluna === 'Prioridade' || coluna === 'Avaliações') return v === '' ? '' : Number(v);
  const s = String(v);
  return /^[=+\-@]/.test(s) || coluna === 'Telefone' || coluna === 'Avaliação' ? "'" + s : s;
}

function aba_(nome, colunas) {
  const ss = SpreadsheetApp.getActive();
  let aba = ss.getSheetByName(nome);
  if (aba) { completarCabecalho_(aba, colunas); return aba; }
  aba = ss.insertSheet(nome);
  aba.getRange(1, 1, 1, colunas.length).setValues([colunas])
     .setFontWeight('bold').setBackground(PRETO).setFontColor(CLARO);
  aba.setFrozenRows(1);
  aba.setFrozenColumns(5);
  const larg = { Data: 85, Frente: 75, Prioridade: 80, Nota: 70, Empresa: 200, Nicho: 130, Categoria: 140,
                 Cidade: 130, Telefone: 120, WhatsApp: 120, Instagram: 140, Site: 160, 'Avaliação': 75,
                 'Avaliações': 85, 'Anúncios Meta': 150, Tem: 260, Falta: 220, Oportunidades: 380,
                 Oferta: 230, Mensagem: 380, Status: 150, 'Observações': 220, Chave: 120 };
  colunas.forEach((c, i) => aba.setColumnWidth(i + 1, larg[c] || LARG_NOVAS[c] || 120));
  aba.hideColumns(colunas.indexOf('Chave') + 1);
  const nota = colunas.indexOf('Nota') + 1;
  const faixa = aba.getRange(2, nota, aba.getMaxRows() - 1, 1);
  aba.setConditionalFormatRules([
    regra_(faixa, 'Quente', OURO, PRETO),
    regra_(faixa, 'Morno', OURO_CLARO, PRETO),
    regra_(faixa, 'Frio', CINZA, '#5A5856'),
  ]);
  ss.getSheets().filter(s => /^(Página|Sheet|Planilha)\d+$/.test(s.getName()) && s.getLastRow() === 0)
    .forEach(s => ss.deleteSheet(s));
  return aba;
}

// Colunas novas entram no fim, nas abas que já existem (as linhas antigas ficam em branco nelas).
const LARG_NOVAS = { Resumo: 320, 'Gancho e fontes': 360, 'Posição no Google': 200, 'Enviado em': 95,
                     'Próximo contato': 110, 'Follow-up 1': 340, 'Follow-up 2': 340 };
function completarCabecalho_(aba, colunas) {
  const atual = aba.getRange(1, 1, 1, Math.max(aba.getLastColumn(), 1)).getValues()[0];
  colunas.forEach((c, i) => {
    if (atual[i] === c) return;
    if (i >= aba.getMaxColumns()) aba.insertColumnsAfter(aba.getMaxColumns(), i - aba.getMaxColumns() + 1);
    aba.getRange(1, i + 1).setValue(c).setFontWeight('bold').setBackground(PRETO).setFontColor(CLARO);
    aba.setColumnWidth(i + 1, LARG_NOVAS[c] || 160);
  });
}

function regra_(faixa, texto, fundo, cor) {
  return SpreadsheetApp.newConditionalFormatRule().whenTextEqualTo(texto)
    .setBackground(fundo).setFontColor(cor).setRanges([faixa]).build();
}

// Link do WhatsApp como texto clicável (a fórmula HYPERLINK não aceita a URL longa com a mensagem).
function link_(aba, linha, iWa, url) {
  if (iWa < 0 || !url) return;
  aba.getRange(linha, iWa + 1).setRichTextValue(
    SpreadsheetApp.newRichTextValue().setText('Abrir conversa').setLinkUrl(String(url)).build());
}

function formatarLinhas_(aba, colunas, ini, n) {
  aba.getRange(ini, 1, n, colunas.length).setVerticalAlignment('top').setWrap(true);
  aba.setRowHeightsForced(ini, n, 63);
}

// ── Datas ───────────────────────────────────────────────────────────────────

function hoje_() {
  const tz = Session.getScriptTimeZone();
  const p = Utilities.formatDate(new Date(), tz, 'yyyy-MM-dd').split('-').map(Number);
  return new Date(p[0], p[1] - 1, p[2]);
}
function somar_(d, dias) { const x = new Date(d.getTime()); x.setDate(x.getDate() + dias); return x; }
function diaUtil_(d) { return d.getDay() === 0 ? somar_(d, 1) : d; }   // domingo vira segunda
function segunda_(d) { const x = new Date(d.getFullYear(), d.getMonth(), d.getDate()); return somar_(x, -((x.getDay() + 6) % 7)); }
function data_(s) { const p = s.split('/').map(Number); return new Date(p[2], p[1] - 1, p[0]).getTime(); }

function json_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
