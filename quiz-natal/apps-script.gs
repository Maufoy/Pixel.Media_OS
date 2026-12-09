/**
 * @OnlyCurrentDoc
 * Pixel Media · Quizzes (Natal e Tráfego) → Planilha de leads
 *
 * Script preso à planilha "Leads do Quiz de Natal · Pixel Media"
 * (Extensões > Apps Script). Ele só pede acesso a ESTA planilha, uma permissão
 * que o Google libera sem verificar o app. A versão anterior, que mandava e-mail,
 * foi bloqueada com "Erro 401: disabled_client".
 *
 * Cada quiz cai na sua aba:
 * - Quiz de Natal (envio sem o campo "quiz")  → aba "Leads"
 * - Vendômetro (quiz: "trafego")              → aba "Leads Vendômetro"
 *
 * Como atualizar sem mudar a URL:
 * 1. Na planilha: Extensões > Apps Script. Cole este arquivo e salve.
 * 2. Rode a função "configurar" (cria as abas que faltam).
 * 3. Implantar > Gerenciar implantações > lápis > Versão: Nova versão > Implantar.
 *
 * Leitura (para a Central Pixel Media): GET <url do app>?token=<TOKEN_LEITURA>
 * devolve os leads do Vendômetro em JSON. O token verdadeiro fica fora deste
 * arquivo, em quiz-natal/.token-leitura, e só vai colado na versão do editor.
 */

var TOKEN_LEITURA = "COLE_AQUI_O_TOKEN";

var QUIZZES = {
  natal: {
    aba: "Leads",
    perguntas: ["oferta", "anuncio", "video", "whatsapp", "verba", "data"],
    titulos: ["Oferta", "Anúncio", "Vídeo e foto", "WhatsApp (atendimento)", "Verba", "Data de início"]
  },
  trafego: {
    aba: "Leads Vendômetro",
    email: true,
    perguntas: ["dor", "descoberta", "resposta", "conversao", "conteudo", "quemcuida", "verba"],
    titulos: ["Maior problema", "Como te encontram", "Tempo de resposta", "De 10, quantos compram", "Fotos e vídeos", "Quem cuida do Instagram", "Verba mensal"]
  }
};

function colunas_(q) {
  return ["Data", "Nome"].concat(q.email ? ["E-mail"] : []).concat(["Instagram", "WhatsApp", "Abrir WhatsApp", "Nicho", "Nota", "Faixa"])
    .concat(q.titulos)
    .concat(["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term", "gclid", "fbclid",
      "Teste", "Página", "ID do evento", "Status"]);
}

function aba_(q) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(q.aba) || ss.insertSheet(q.aba);
  var cols = colunas_(q);
  if (sh.getLastRow() === 0) {
    sh.appendRow(cols);
    sh.setFrozenRows(1);
    sh.getRange(1, 1, 1, cols.length).setFontWeight("bold");
  } else if (sh.getRange(1, 1, 1, cols.length).getValues()[0].join("|") !== cols.join("|")) {
    // a lista de colunas mudou (ex.: entrou o e-mail): atualiza o cabeçalho
    sh.getRange(1, 1, 1, cols.length).setValues([cols]).setFontWeight("bold");
  }
  return sh;
}

function limpa_(v, max) {
  v = v == null ? "" : String(v);
  // evita que um texto seja lido como fórmula na planilha
  if (/^[=+\-@]/.test(v)) v = "'" + v;
  return v.slice(0, max || 200);
}

function doPost(e) {
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  var avisar = null;
  try {
    var d = JSON.parse(e.postData.contents);
    var q = QUIZZES[d.quiz] || QUIZZES.natal;
    var r = {};
    (d.respostas || []).forEach(function (x) { r[x.pergunta] = x.resposta + (x.pontos == null ? "" : " (" + x.pontos + ")"); });
    var o = d.origem || {};
    var zap = String(d.whatsapp || "").replace(/\D/g, "");
    var sh = aba_(q);

    // evita linha duplicada se o mesmo envio chegar duas vezes
    if (d.id && sh.getLastRow() > 1) {
      var idCol = colunas_(q).indexOf("ID do evento") + 1;
      var ids = sh.getRange(2, idCol, sh.getLastRow() - 1, 1).getValues();
      for (var i = 0; i < ids.length; i++) if (ids[i][0] === d.id) return ok_();
    }

    sh.appendRow(
      [new Date(), limpa_(d.nome, 60)].concat(q.email ? [limpa_(d.email, 120)] : []).concat([limpa_(d.instagram, 40), zap,
        zap ? "https://wa.me/" + zap : "", limpa_(d.nicho, 40), Number(d.nota) || 0, limpa_(d.faixa, 20)])
      .concat(q.perguntas.map(function (k) { return limpa_(r[k]); }))
      .concat([limpa_(o.utm_source), limpa_(o.utm_medium), limpa_(o.utm_campaign), limpa_(o.utm_content), limpa_(o.utm_term),
        limpa_(o.gclid), limpa_(o.fbclid), d.teste ? "sim" : "", limpa_(d.pagina, 300), limpa_(d.id, 40), "Novo"])
    );
    SpreadsheetApp.flush();
    if (q === QUIZZES.trafego) avisar = d;
    return ok_();
  } catch (err) {
    return ContentService.createTextOutput(JSON.stringify({ ok: false, erro: String(err) })).setMimeType(ContentService.MimeType.JSON);
  } finally {
    lock.releaseLock();
    if (avisar && avisar.meta) {
      try { enviaLeadMeta_(avisar); }
      catch (e) { console.error("Meta Lead: falha no envio. ID: " + limpa_(avisar.id, 40)); }
    }
  }
}

function enviaLeadMeta_(d) {
  var props = PropertiesService.getScriptProperties();
  var token = props.getProperty("META_CAPI_ACCESS_TOKEN");
  var codigoTeste = d.teste && props.getProperty("META_CAPI_TEST_EVENT_CODE");
  if (d.teste && !codigoTeste) return;
  if (!token) throw new Error("META_CAPI_ACCESS_TOKEN ausente");
  if (!d.id || !d.navegador) throw new Error("Lead sem ID ou navegador");

  var url = "https://maufoy.github.io/pixel-co-site/quiz-trafego/";
  var userData = { client_user_agent: limpa_(d.navegador, 180) };
  ["fbp", "fbc"].forEach(function (chave) {
    var valor = d.meta[chave];
    if (typeof valor === "string" && /^fb\.\d+\.\d+\.[A-Za-z0-9_-]{1,500}$/.test(valor)) {
      userData[chave] = valor;
    }
  });
  var payload = { data: [{
    event_name: "Lead",
    event_time: Math.floor(Date.now() / 1000),
    event_id: limpa_(d.id, 40),
    action_source: "website",
    event_source_url: url,
    user_data: userData,
    custom_data: { content_name: "Vendômetro" }
  }] };
  if (codigoTeste) payload.test_event_code = codigoTeste;

  var resposta = UrlFetchApp.fetch("https://graph.facebook.com/v25.0/4032135943586542/events", {
    method: "post",
    contentType: "application/json",
    headers: { Authorization: "Bearer " + token },
    payload: JSON.stringify(payload),
    muteHttpExceptions: true
  });
  if (resposta.getResponseCode() !== 200 || JSON.parse(resposta.getContentText()).events_received !== 1) {
    throw new Error("Evento rejeitado pela Meta");
  }
}


// Rode uma vez no editor: cria as abas que faltam, com o cabeçalho
function configurar() {
  Object.keys(QUIZZES).forEach(function (k) { aba_(QUIZZES[k]); });
  Logger.log("Abas prontas: " + Object.keys(QUIZZES).map(function (k) { return QUIZZES[k].aba; }).join(", "));
}

function doGet(e) {
  var p = (e && e.parameter) || {};
  if (TOKEN_LEITURA.length < 30 || p.token !== TOKEN_LEITURA) {
    return ContentService.createTextOutput("Quizzes da Pixel Media: recebendo leads.");
  }
  // leads do Vendômetro em JSON, sem as linhas de teste (a não ser com &testes=1)
  var q = QUIZZES.trafego, sh = aba_(q), cols = colunas_(q), out = [];
  if (sh.getLastRow() > 1) {
    sh.getRange(2, 1, sh.getLastRow() - 1, cols.length).getValues().forEach(function (row) {
      var o = {};
      cols.forEach(function (c, i) { o[c] = row[i] instanceof Date ? row[i].toISOString() : row[i]; });
      if (o["Teste"] === "sim" && p.testes !== "1") return;
      // só linhas gravadas por este formato (id do quiz começa com "q"); ignora linhas antigas fora do lugar
      if (!/^q[a-z0-9]{8,}$/.test(String(o["ID do evento"]))) return;
      out.push(o);
    });
  }
  return ContentService.createTextOutput(JSON.stringify({ ok: true, leads: out })).setMimeType(ContentService.MimeType.JSON);
}

function ok_() {
  return ContentService.createTextOutput(JSON.stringify({ ok: true })).setMimeType(ContentService.MimeType.JSON);
}

// ---------- Aviso no WhatsApp do dono (CallMeBot) ----------
// Configurações do projeto > Propriedades do script:
//   CALLMEBOT_APIKEY = a chave que o robô do CallMeBot mandou (obrigatória)
//   AVISO_TELEFONE   = o seu WhatsApp com +55 (opcional; padrão abaixo)
var AVISO_TELEFONE_PADRAO = "+5511940374318";

function avisa_(d) {
  var props = PropertiesService.getScriptProperties();
  var chave = props.getProperty("CALLMEBOT_APIKEY");
  if (!chave) return "sem CALLMEBOT_APIKEY nas Propriedades do script";
  var tel = props.getProperty("AVISO_TELEFONE") || AVISO_TELEFONE_PADRAO;
  var r = {};
  (d.respostas || []).forEach(function (x) { r[x.pergunta] = x.resposta; });
  var zap = String(d.whatsapp || "").replace(/\D/g, "");
  var msg = (d.teste ? "[TESTE] " : "") + "🔔 *Novo lead no Vendômetro*\n" +
    (d.nome || "Sem nome") + " · " + (d.nicho || "—") + " · nota " + (Number(d.nota) || 0) + "/10\n" +
    "Maior problema: " + (r.dor || "—") + "\n" +
    "Verba: " + (r.verba || "—") + "\n" +
    "Instagram: " + (d.instagram || "—") + "\n" +
    "E-mail: " + (d.email || "—") + "\n\n" +
    "Conversar agora: " + (zap ? "https://wa.me/" + zap : "sem número");
  var url = "https://api.callmebot.com/whatsapp.php?phone=" + encodeURIComponent(tel) +
    "&text=" + encodeURIComponent(msg) + "&apikey=" + encodeURIComponent(chave);
  var resp = UrlFetchApp.fetch(url, { muteHttpExceptions: true });
  return resp.getResponseCode() + " " + resp.getContentText().replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").slice(0, 160);
}

// Rode no editor depois de colar a chave: pede a permissão de acessar sites externos e manda um aviso de teste
function testarAviso() {
  Logger.log(avisa_({ teste: true, nome: "Lead de teste", nicho: "Loja", nota: 6, instagram: "@teste", email: "teste@exemplo.com",
    whatsapp: "5511900000000", respostas: [{ pergunta: "dor", resposta: "Perguntam o preço e somem" }, { pergunta: "verba", resposta: "R$ 1.000 a R$ 3.000" }] }));
}
