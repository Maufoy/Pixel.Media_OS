// Lê a página montada e descreve cada tela em camadas (forma, foto, logo, texto) para o photocraft.py.
const camadas = async () => {
  await document.fonts.ready;
  const num = s => parseFloat(s) || 0, hex = c => { const m = c.match(/[\d.]+/g).map(Number); return m[3] === 0 ? null : '#' + m.slice(0, 3).map(v => v.toString(16).padStart(2, '0')).join(''); };
  const ASC = .878; // subida da Archivo: o retângulo do texto começa aqui acima da linha de base
  const uma = async t => { const o = t.getBoundingClientRect(), L = [], rel = r => [r.left - o.left, r.top - o.top, r.width, r.height];
    const andar = async e => { const s = getComputedStyle(e), r = rel(e.getBoundingClientRect()), [x, y, w, h] = r;
      if (e.tagName == 'svg') { const f = [...e.querySelectorAll('path')].map(p => hex(getComputedStyle(p).fill)); L.push({tipo: 'logo', com: 'simbolo', cores: f, r}); return; }
      if (e.firstElementChild?.tagName == 'svg' && e.textContent == 'Pixel Media') { const v = e.firstElementChild, f = [...v.querySelectorAll('path')].map(p => hex(getComputedStyle(p).fill)); L.push({tipo: 'logo', com: 'logo', cores: f, r: rel(v.getBoundingClientRect())}); return; }
      const corte = s.clipPath.startsWith('polygon') ? s.clipPath.slice(8, -1).split(',').map(p => p.trim().split(' ').map((v, i) => (i ? y : x) + (v.endsWith('%') ? num(v) / 100 * (i ? h : w) : num(v)))) : null;
      const url = s.backgroundImage.match(/url\("(.*?)"\)/), cor = hex(s.backgroundColor);
      if (cor) L.push({tipo: 'forma', cor, r, corte});
      if (url) { const i = new Image(); await new Promise((ok, erro) => { i.onload = ok; i.onerror = erro; i.src = url[1]; }); const nw = i.naturalWidth, nh = i.naturalHeight;
        const k = s.backgroundSize == 'cover' ? Math.max(w / nw, h / nh) : num(s.backgroundSize) / nw, p = s.backgroundPosition.split(' ');
        const c = p.map((v, j) => { const box = j ? h : w, im = (j ? nh : nw) * k; return (j ? y : x) + (v.endsWith('%') ? (box - im) * num(v) / 100 : num(v)) + im / 2; });
        L.push({tipo: 'foto', url: url[1], escala: k * 100, centro: c, corte}); }
      for (const [lado, q] of [['Right', [x + w - num(s.borderRightWidth), y, num(s.borderRightWidth), h]], ['Bottom', [x, y + h - num(s.borderBottomWidth), w, num(s.borderBottomWidth)]]])
        if (num(s[`border${lado}Width`]) && s[`border${lado}Style`] != 'none') L.push({tipo: 'linha', cor: hex(s[`border${lado}Color`]), r: q, tracejada: s[`border${lado}Style`] == 'dashed'});
      // texto: um bloco por elemento, com as quebras de linha que o navegador fez
      const nos = []; const colher = n => { for (const c of n.childNodes) if (c.nodeType == 3) nos.push(c); else if (getComputedStyle(c).display == 'inline' && c.tagName != 'BR') colher(c); }; colher(e);
      let txt = '', base = null, ant = null, esq = 1e9; const trechos = [];
      for (const n of nos) { const q = getComputedStyle(n.parentElement), tam = num(q.fontSize), ini = [...txt].length;
        for (let i = 0; i < n.length; i++) { const g = document.createRange(); g.setStart(n, i); g.setEnd(n, i + 1); const b = g.getClientRects()[0]; if (!b || !b.width) continue;
          const ln = b.top - o.top + ASC * tam; if (base === null) base = ln; if (ant !== null && ln - ant > 8) txt = txt.trimEnd() + '\r'; ant = ln; esq = Math.min(esq, b.left - o.left); txt += n.data[i]; }
        trechos.push({de: ini, ate: [...txt].length, peso: num(q.fontWeight), cor: hex(q.color)}); }
      if (txt.trim()) { const tam = num(s.fontSize), centro = s.textAlign == 'center'; L.push({tipo: 'texto', txt: txt.trimEnd(), x: centro ? x + w / 2 : esq, y: base, tam, entre: num(s.letterSpacing) / tam * 1000, linha: num(s.lineHeight) || tam * 1.088, peso: num(s.fontWeight), cor: hex(s.color), centro, trechos: trechos.filter(a => a.peso != num(s.fontWeight) || a.cor != hex(s.color))}); }
      for (const c of e.children) if (!(getComputedStyle(c).display == 'inline' && c.tagName != 'SVG') || c.tagName == 'svg') await andar(c); };
    await andar(t); return {nome: t.dataset.nome, alt: +t.dataset.alt, camadas: L}; };
  const saida = []; for (const t of document.querySelectorAll('.tela')) saida.push(await uma(t));
  const j = document.createElement('script'); j.type = 'application/json'; j.id = 'camadas'; j.textContent = JSON.stringify(saida); document.body.append(j);
};
if (location.hash == '#camadas') window.addEventListener('load', camadas);
