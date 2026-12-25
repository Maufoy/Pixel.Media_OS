// Modelos da marca 2027 em tamanho real. Cada função devolve uma tela pronta para o exportar.py.
// Cores e símbolo vêm de rebranding-2027/pecas (kit.js e pc.js): AZ azul, GE gelo, CL gelo claro, NO azul-noite, GR grafite.
const tela = (nome, alt, fundo, cor, x) => `<div class="tela" data-nome="${nome}" data-alt="${alt}" style="height:${alt}px;background:${fundo};color:${cor}">${x}</div>`;
const simb = (cor, px, st = 'left:56px;top:56px', w = 84) => `<div style="position:absolute;${st}">${L(w, cor, px)}</div>`;
const tit = (t, st) => `<div class="txt tit" style="${st}">${t}</div>`;
const txt = (t, st) => `<div class="txt" style="${st}">${t}</div>`;

// Post 1080 x 1350: cor lisa, título, foto com o canto recortado e apoio no canto vazio.
const feed = ({nome, fundo, titulo, foto: f, pos = '50% 45%', apoio, tam = 112}) => { const [c, p] = T(fundo);
  return tela(nome, 1350, fundo, c, simb(c, p, 'left:82px;top:82px', 106) + tit(titulo, `left:78px;right:58px;top:240px;font-size:${tam}px`)
    + foto(f, pos, 'left:82px;right:82px;bottom:82px;height:652px')
    + txt(apoio, 'left:682px;right:56px;bottom:158px;height:172px;font-size:44px') + txt('Pixel Media', 'left:682px;bottom:78px;font-size:44px;font-weight:700')); };

// Tela de carrossel 1080 x 1350 (modelo 1B): foto cheia e texto num bloco em degrau, com um pixel no degrau.
// alto e baixo = altura dos dois lados do bloco; lado = onde fica a parte alta; claro = símbolo branco sobre a foto.
const carrossel = ({nome, foto: f, fundo, lado = 'esq', alto = 560, baixo = 400, claro = false, chamada, texto = '', tam = 146, leitura = 74, extra = ''}) => {
  const c = T(fundo)[0], px = fundo == AZ ? CE : CO, a = 1350 - alto, b = 1350 - baixo, e = 690, esq = lado == 'esq';
  const forma = esq ? `0 ${a}px,${e}px ${a}px,${e}px ${b}px,100% ${b}px,100% 100%,0 100%` : `${1080 - e}px ${a}px,100% ${a}px,100% 100%,0 100%,0 ${b}px,${1080 - e}px ${b}px`;
  return tela(nome, 1350, `url(${f}) center/cover`, c, extra + `<div style="position:absolute;inset:0;background:${fundo};clip-path:polygon(${forma})"></div><i style="position:absolute;width:74px;height:74px;top:${b - 74}px;left:${esq ? e : 1080 - e - 74}px;background:${px}"></i>`
    + simb(claro ? '#fff' : GR, CO) + tit(chamada, `left:${esq ? 52 : 424}px;bottom:${baixo + 6}px;font-size:${tam}px;line-height:.92;letter-spacing:-.05em`) + txt(texto, `left:56px;right:56px;bottom:62px;font-size:${leitura}px`)); };

// Story 1080 x 1920. O Instagram cobre o topo e o rodapé: texto só entre 250 e 1600 px de altura.
const story = ({nome, fundo, cor = GR, px = CO, x}) => tela(nome, 1920, fundo, cor, `<div style="position:absolute;left:82px;top:250px">${LK(82, cor, px)}</div>` + x);
const storyFoto = ({nome, fundo, titulo, foto: f, pos = '50% 22%', apoio}) => { const [c, p] = T(fundo);
  return story({nome, fundo, cor: c, px: p, x: tit(titulo, 'left:78px;right:58px;top:400px;font-size:118px') + foto(f, pos, 'left:82px;right:82px;bottom:320px;height:780px') + txt(apoio, 'left:682px;right:56px;bottom:324px;height:320px;font-size:56px')}); };

// Monta a página e acusa texto que sai da tela, da zona segura do story ou bate em outro texto.
const montar = lista => { document.body.innerHTML = lista.join('');
  document.fonts.ready.then(() => document.querySelectorAll('.tela').forEach(t => { const T0 = t.getBoundingClientRect(), s = t.dataset.alt == '1920', cx = [...t.querySelectorAll('.txt')].filter(e => e.textContent).map(e => { const r = document.createRange(); r.selectNodeContents(e); const b = r.getBoundingClientRect(); return {n: e.textContent.slice(0, 30), l: b.left, r: b.right, t: b.top - T0.top, b: b.bottom - T0.top}; });
    const erro = cx.filter(b => b.l < 40 || b.r > 1050 || b.t < (s ? 250 : 40) || b.b > (s ? 1610 : 1310)).map(b => 'fora: ' + b.n);
    cx.forEach((a, i) => cx.slice(i + 1).forEach(b => { if (a.l < b.r && b.l < a.r && a.t + 14 < b.b && b.t + 14 < a.b) erro.push('bate: ' + a.n + ' / ' + b.n); }));
    if (![...document.fonts].some(f => f.status == 'loaded')) erro.push('a letra Archivo não carregou');
    if (erro.length) t.dataset.erro = erro.join('; '); })); };
