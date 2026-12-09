"""Prospecção diária da Pixel Media.

Busca empresas no Google Maps (google-maps-scraper-kit), confere site, pixel, Instagram e anúncios
ativos na Biblioteca de Anúncios da Meta, escreve o resumo, as oportunidades e a mensagem de cada
lead, salva tudo em leads/ e manda para a planilha (abas Local e Nacional).

Uso (da pasta prospeccao):
    py prospectar.py                 # rodada do dia (Local + Nacional) e envio para a planilha
    py prospectar.py --so Local      # só uma frente
    py prospectar.py --sem-planilha  # não envia, só salva em leads/
    py prospectar.py --sem-anuncios  # pula a Biblioteca de Anúncios (mais rápido)
    py prospectar.py --reenviar leads/2026-11-13.csv   # manda de novo um lote para a planilha
    py prospectar.py --cnpj leads/fichas/2026-11-13.json # acha CNPJ e dono de um lote já pesquisado
    py prospectar.py --enriquecer leads/fichas/2026-11-13.json  # CNPJ, Instagram que falta, Google Ads, site
    py prospectar.py --cobertura leads/fichas/2026-11-13.json   # quanto de cada dado o lote tem
    py prospectar.py --entregar "Suelem"   # kit de resposta de quem respondeu (leads/entregas/)
    py prospectar.py --paineis             # remonta a Fila do dia e o Placar na planilha
"""
import argparse, csv, datetime as dt, json, re, subprocess, sys, time, unicodedata, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cnpj
import pesquisa

AQUI = Path(__file__).resolve().parent
KIT = AQUI / "google-maps-scraper-kit"
LEADS = AQUI / "leads"
BRUTOS = LEADS / "brutos"
HIST = LEADS / "historico.csv"
ESTADO = AQUI / "estado.json"
PLANILHA = AQUI / ".planilha"          # linha 1: URL do Apps Script; linha 2: token
SESSAO = "prospeccao-pixel"            # sessão do agent-browser
PY = sys.executable

COLUNAS = ["Data", "Frente", "Prioridade", "Nota", "Empresa", "Nicho", "Categoria", "Cidade",
           "Telefone", "WhatsApp", "Instagram", "Site", "Avaliação", "Avaliações",
           "Anúncios Meta", "Tem", "Falta", "Oportunidades", "Oferta", "Mensagem",
           "Status", "Observações", "Chave", "Resumo", "Gancho e fontes", "Posição no Google",
           "CNPJ", "Dono", "Empresa na Receita", "Telefone comercial", "Telefone CNPJ",
           "Google Ads", "Site no celular", "Motivos da prioridade",
           "Enviado em", "Próximo contato", "Follow-up 1", "Follow-up 2"]
FICHAS = LEADS / "fichas"
MESES = {"jan": 1, "fev": 2, "mar": 3, "abr": 4, "mai": 5, "jun": 6, "jul": 7, "ago": 8,
         "set": 9, "out": 10, "nov": 11, "dez": 12}


def log(*a):
    print(*a, flush=True)


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", s)).strip()


def compacto(s):
    return norm(s).replace(" ", "")


# ── Plano do dia ────────────────────────────────────────────────────────────

def plano(cfg, estado, frente):
    """Cidade, buscas e profundidade da rodada de hoje para a frente (rodízio salvo em estado.json)."""
    bloco = cfg["local" if frente == "Local" else "nacional"]
    buscas = [(b, n) for n in bloco["nichos"] for b in n["buscas"]]
    cidades = bloco["cidades"]
    i = estado.get(frente, 0)
    k = cfg.get("buscas_por_dia", 2)
    cidade = cidades[i % len(cidades)]
    hoje = [buscas[(i * k + j) % len(buscas)] for j in range(min(k, len(buscas)))]
    ciclo = max(1, len(buscas) * len(cidades) // k)
    depth = min(3, 1 + i // ciclo)  # quando o rodízio volta ao começo, busca mais fundo
    return cidade, hoje, depth


def palavra_chave(busca, cidade):
    nome, uf = [p.strip() for p in cidade.split(",")]
    return f"{busca} em {nome} {uf}"


# ── Google Maps ─────────────────────────────────────────────────────────────

def motor_ligado():
    r = subprocess.run([PY, "scripts/engine.py", "status"], cwd=KIT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode != 0:
        log("▶ Ligando o motor do Google Maps…")
        subprocess.run([PY, "scripts/engine.py", "start"], cwd=KIT, capture_output=True)
        r = subprocess.run([PY, "scripts/engine.py", "status"], cwd=KIT, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
    if r.returncode != 0:
        sys.exit("✗ O motor do Google Maps não ligou:\n" + r.stdout + r.stderr)


def buscar(cidade, buscas, depth, saida):
    """Roda o Maps sem filtros nem ordenação, para guardar a posição real de cada empresa na busca.
    --full traz horário, descrição, fotos e categorias; --reviews 3 traz as avaliações escritas.
    O histórico e o filtro de telefone são aplicados depois, aqui no script."""
    kws = [palavra_chave(b, cidade) for b, _ in buscas]
    cmd = [PY, "scripts/scrape.py", kws[0], "--city", cidade, "--depth", str(depth), "--full", "--reviews", "3",
           "--no-email", "--lang", "pt", "--country", "br", "--max-time", "1500", "--out", str(saida)]
    for k in kws[1:]:
        cmd += ["--keyword", k]
    log(f"▶ Maps: {' | '.join(kws)} (profundidade {depth})")
    r = subprocess.run(cmd, cwd=KIT, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
    resumo = [l for l in r.stdout.splitlines() if l.startswith(("✓", "⚠", "✗", "  filters", "  socials found",
                                                                  "  Meta Pixel", "Incomplete"))]
    for l in resumo:
        log("   " + l.strip())
    if not saida.exists():
        log("   ✗ Nenhum arquivo gerado.\n" + (r.stderr or r.stdout)[-800:])
        return []
    with open(saida, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    pos = {}
    for r_ in rows:  # posição de cada empresa dentro da sua busca, na ordem do Maps
        k = r_.get("input_id", "")
        pos[k] = pos.get(k, 0) + 1
        r_["_posicao"], r_["_busca_maps"] = pos[k], k
    return rows


def ja_prospectado():
    """Chaves (telefone, site, nome) de quem já entrou em algum lote."""
    chaves = set()
    if HIST.exists():
        with open(HIST, encoding="utf-8-sig", newline="") as f:
            for h in csv.DictReader(f):
                chaves |= chaves_de(h)
    return chaves


def chaves_de(r):
    ks = set()
    tel = re.sub(r"\D", "", r.get("phone") or "")[-8:]
    if tel:
        ks.add("t" + tel)
    h = host(r.get("website") or "")
    if h and not any(h.endswith(x) for x in REDES_SOCIAIS):
        ks.add("s" + h)
    if r.get("title"):
        ks.add("n" + compacto(r["title"]))
    return ks


# ── Limpeza e qualificação ──────────────────────────────────────────────────

REDES_SOCIAIS = ("instagram.com", "facebook.com", "fb.com", "wa.me", "whatsapp.com", "linktr.ee",
                 "linkedin.com", "tiktok.com", "youtube.com", "bio.link", "beacons.ai")


def host(url):
    try:
        return urllib.parse.urlparse(url if "://" in url else "https://" + url).netloc.lower().removeprefix("www.")
    except ValueError:
        return ""


CLASSIFICADOS = ("bemix.com.br", "webmotors.com.br", "olx.com.br", "mercadolivre.com.br", "icarros.com.br",
                 "bit.ly", "linktr.ee", "heylink.me", "bio.site", "ifood.com.br", "booksy.com", "trinks.com")


def site_proprio(url):
    h = host(url or "")
    return bool(url) and not any(h.endswith(r) for r in REDES_SOCIAIS + CLASSIFICADOS)


def nome_limpo(titulo):
    n = re.split(r"\s+[-|–—]\s+|,|\(|@", titulo or "")[0].strip()
    n = n[:60] or (titulo or "")[:60]
    if n.isupper() and len(n) > 4:  # "CLÍNICA DRA VANUSA" → "Clínica Dra Vanusa"
        n = n.title()
    return n


def instagram(row):
    url = row.get("instagram") or (row.get("website") if "instagram.com" in (row.get("website") or "") else "")
    m = re.search(r"instagram\.com/([A-Za-z0-9_.]+)", url or "")
    # perfis genéricos que aparecem em botões de compartilhar ou em classificados não são da empresa
    if m and m.group(1).lower() not in {"p", "reel", "explore", "accounts", "stories", "whatsapp", "instagram",
                                         "facebook", "meta", "bemixbelem", "olx", "webmotors", "icarros"}:
        return "@" + m.group(1)
    m = re.search(r"@([A-Za-z0-9_.]{3,30})", row.get("title") or "")
    return "@" + m.group(1) if m else ""


def celular(tel):
    """Número no formato do wa.me (55 + DDD + 9 dígitos) quando é celular; fixo não tem WhatsApp garantido."""
    d = re.sub(r"\D", "", tel or "")
    if d.startswith("55") and len(d) in (12, 13):
        d = d[2:]
    if len(d) == 11 and d[2] == "9":
        return "55" + d
    return ""


def eh_rede(row, cfg):
    t = norm(row.get("title"))
    for r in cfg["redes_excluir"]:
        rn = norm(r)
        if rn and re.search(rf"(^| ){re.escape(rn)}( |$)", t):
            return True
    h = host(row.get("website") or "")
    if any(h == d or h.endswith("." + d) for d in cfg.get("dominios_excluir", [])):
        return True
    ig = instagram(row).lower()
    return bool(re.search(r"(oficial|brasil|_br$|\.br$)", ig))


def num(v, tipo=float):
    try:
        return tipo(str(v).replace(",", "."))
    except (TypeError, ValueError):
        return None


# ── Biblioteca de Anúncios da Meta ──────────────────────────────────────────

def _ab_exe():
    """O .exe nativo do agent-browser: chamar o .cmd quebraria as URLs com & no Windows."""
    import os, shutil
    if sys.platform == "win32":
        for base in (os.environ.get("APPDATA", ""),):
            exe = Path(base) / "npm" / "node_modules" / "agent-browser" / "bin" / "agent-browser-win32-x64.exe"
            if exe.exists():
                return str(exe)
    return shutil.which("agent-browser") or "agent-browser"


AB = _ab_exe()


def ab(*args, timeout=60):
    r = subprocess.run([AB, "--session", SESSAO, *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout)
    return r.stdout


def ler_biblioteca(termo, exato=True):
    q = urllib.parse.quote(f'"{termo}"' if exato else termo)
    tipo = "keyword_exact_phrase" if exato else "keyword_unordered"
    url = ("https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=BR"
           f"&media_type=all&q={q}&search_type={tipo}")
    ab("open", url)
    ab("wait", "--load", "networkidle", timeout=45)
    for _ in range(6):
        txt = ab("eval", "document.body.innerText")
        if "resultado" in txt or "result" in txt or "Nenhum" in txt or "No ads" in txt:
            break
        time.sleep(1.5)
    try:
        txt = json.loads(txt)
    except (ValueError, TypeError):
        pass
    anuncios = []
    for bloco in re.split(r"Identificação da biblioteca:|Library ID:", txt)[1:]:
        m = re.search(r"\n([^\n]{2,80})\n(?:Patrocinado|Sponsored)\n", bloco)
        d = re.search(r"(?:Veiculação iniciada em|Started running on) (\d{1,2}) de (\w{3}) de (\d{4})", bloco)
        data = None
        if d and d.group(2).lower() in MESES:
            data = dt.date(int(d.group(3)), MESES[d.group(2).lower()], int(d.group(1)))
        if m:
            anuncios.append((m.group(1).strip(), data))
    return anuncios


GENERICAS = {"loja", "lojas", "store", "shop", "oficial", "official", "moda", "modas", "ltda", "me", "eireli",
             "cia", "e", "de", "da", "do", "das", "dos", "the", "brasil", "br"}


def essencia(s, cidade=""):
    """Nome sem palavras genéricas nem a cidade: 'Loja Atitude Macapá' → 'atitude'."""
    fora = GENERICAS | set(norm(cidade).split())
    t = [w for w in norm(s).split() if w not in fora]
    return "".join(t) or compacto(s)


def bate(anunciante, nome, ig, cidade=""):
    if not compacto(anunciante):
        return False
    if ig and compacto(anunciante) == compacto(ig.lstrip("@")):
        return True
    a, n = essencia(anunciante, cidade), essencia(nome, cidade)
    return len(n) >= 3 and a == n


def checar_anuncios(nome, ig, cidade=""):
    """{'ativos': n, 'anunciante': ..., 'desde': data} ou {'erro': ...}."""
    cid = cidade.split(",")[0]
    try:
        achados = [x for x in ler_biblioteca(nome) if bate(x[0], nome, ig, cid)]
        if not achados and ig:
            achados = [x for x in ler_biblioteca(ig.lstrip("@"), exato=False) if bate(x[0], nome, ig, cid)]
    except Exception as e:  # rede, timeout, página mudou
        return {"erro": str(e)[:120]}
    datas = [d for _, d in achados if d]
    return {"ativos": len(achados), "anunciante": achados[0][0] if achados else "",
            "desde": min(datas) if datas else None}


# ── Análise, oferta e mensagem ──────────────────────────────────────────────

def br(x):
    return f"{x:.1f}".replace(".", ",")


def oferta_local(tipo, hoje):
    if tipo == "natal":
        if hoje <= dt.date(hoje.year, 11, 24):
            return "Campanha de Natal (R$ 2.490) ou Temporada Natal + Réveillon (R$ 3.490)"
        if hoje <= dt.date(hoje.year, 12, 15):
            return "Campanha Express (R$ 1.490)"
    return "Gestão de Tráfego (R$ 1.000/mês)"


def analisar(row, frente, nicho, cidade, ads, hoje, cfg, busca=""):
    nome = nome_limpo(row.get("title"))
    ig = instagram(row)
    site = row.get("website") if site_proprio(row.get("website")) else ""
    wa = celular(row.get("phone"))
    nota, aval = num(row.get("review_rating")), num(row.get("review_count"), int)
    pixel = row.get("fb_pixel") == "yes"
    gads = row.get("google_ads_tag") == "yes"
    analytics = row.get("analytics") == "yes"
    ativos = ads.get("ativos") if "erro" not in ads else None
    cidade_nome = cidade.split(",")[0]

    tem, falta, ops = [], [], []
    if site: tem.append("site")
    else: falta.append("site")
    if ig: tem.append(f"Instagram {ig}")
    else: falta.append("Instagram no site/Maps")
    if site:
        (tem if pixel else falta).append("Pixel da Meta")
        (tem if gads else falta).append("tag do Google Ads")
        if analytics: tem.append("Analytics")
        if row.get("mobile_friendly") == "no": falta.append("site bom no celular")
    if ativos: tem.append(f"{ativos} anúncio(s) ativo(s) na Meta")
    elif ativos == 0: falta.append("anúncio ativo na Meta")
    if wa: tem.append("WhatsApp")
    if nota and aval: tem.append(f"nota {br(nota)} ({aval} avaliações)")

    prova = nota is not None and nota >= 4.3 and (aval or 0) >= 30
    if ativos == 0 and prova:
        ops.append(f"Tem prova social forte ({br(nota)} com {aval} avaliações) e não anuncia: campanha usando as avaliações no criativo.")
    elif ativos == 0:
        ops.append("Não anuncia na Meta: começar com campanha de mensagens para o WhatsApp.")
    if ativos and site and not pixel:
        ops.append("Anuncia, mas o site não tem Pixel da Meta: paga sem medir. Instalar pixel e otimizar para conversão.")
    if ativos and not site:
        ops.append("Anuncia sem site: estruturar a oferta e o atendimento no WhatsApp para não perder conversa.")
    if not site:
        ops.append("Sem site: página de oferta para usar no Google e nos anúncios.")
    elif not gads:
        ops.append(f"Sem Google Ads: não aparece para quem procura {nicho['nicho'].lower()} em {cidade_nome} no Google.")
    if nota is not None and nota < 4.0:
        ops.append(f"Nota baixa no Google ({br(nota)}): pedir avaliações antes de investir em anúncio.")
    elif aval is not None and aval < 15:
        ops.append("Poucas avaliações no Google: campanha de avaliações com clientes atuais.")
    if site and row.get("mobile_friendly") == "no":
        ops.append("Site ruim no celular: quem chega pelo anúncio sai sem comprar.")

    # Prioridade 0–100: chance de fechar agora
    p = 0
    if wa: p += 20
    if prova: p += 20
    elif (aval or 0) >= 10: p += 10
    if (aval or 0) >= 150: p += 10
    if ativos: p += 20
    elif pixel or gads: p += 10
    if ig: p += 10
    if not site: p += 5
    if ativos == 0 and prova: p += 10
    p = min(p, 100)
    nivel = "Quente" if p >= 70 else "Morno" if p >= 45 else "Frio"

    tipo = nicho.get("tipo", "trafego")
    if frente == "Local":
        oferta = oferta_local(tipo, hoje)
    else:
        oferta = "Gestão de Tráfego (R$ 1.000/mês)" if ativos else "Diagnóstico grátis por vídeo → Oferta Pronta (R$ 297) ou Gestão de Tráfego"

    msg = mensagem({"nome": nome, "frente": frente, "tipo": tipo, "cidade": cidade_nome, "nicho": nicho["nicho"],
                    "busca": busca, "nota": nota, "aval": aval, "prova": prova, "ativos": ativos, "site": site,
                    "pixel": pixel, "gads": gads, "hoje": hoje, "remetente": cfg.get("remetente", "")})
    link = f"https://wa.me/{wa}?text={urllib.parse.quote(msg)}" if wa else ""

    return {
        "Data": hoje.strftime("%d/%m/%Y"), "Frente": frente, "Prioridade": p, "Nota": nivel,
        "Empresa": nome, "Nicho": nicho["nicho"], "Categoria": row.get("category", ""), "Cidade": cidade,
        "Telefone": row.get("phone", ""), "WhatsApp": link, "Instagram": ig, "Site": site,
        "Avaliação": br(nota) if nota is not None else "", "Avaliações": aval if aval is not None else "",
        "Anúncios Meta": ("não checado" if ativos is None else "nenhum ativo" if ativos == 0 else
                          f"{ativos} ativo(s)" + (f" desde {ads['desde']:%d/%m/%Y}" if ads.get("desde") else "")),
        "Tem": "; ".join(tem), "Falta": "; ".join(falta), "Oportunidades": " ".join(f"• {o}" for o in ops),
        "Oferta": oferta, "Mensagem": msg, "Status": "Novo", "Observações": "" if wa else "Telefone fixo: ligar ou achar o WhatsApp no Instagram.",
        "Chave": row.get("phone") or row.get("website") or row.get("title"),
        "Posição no Google": (f"{row['_posicao']}º em \"{row.get('_busca_maps', '')}\"" if row.get("_posicao") else ""),
        **dict(zip(("Follow-up 1", "Follow-up 2"), follow_ups_padrao(nome, frente, tipo, hoje))),
        "_titulo": row.get("title", ""), "_website": row.get("website", ""), "_phone": row.get("phone", ""),
    }


def follow_ups_padrao(nome, frente, tipo, hoje):
    """Follow-ups de reserva (dia 3 e dia 7), para quando a escrita do Claude não trouxer os dela.
    O 1º muda o ângulo e repete o pedido pequeno; o 2º é a despedida, que deixa a porta aberta e
    encerra a sequência (depois dele, não se chama de novo)."""
    if frente == "Local" and tipo == "natal":
        prazo = "o dia 24" if hoje <= dt.date(hoje.year, 12, 10) else "o Réveillon"
        fu1 = escolher([
            f"Oi! Ainda dá tempo de montar uma campanha de fim de ano pra {nome} rodar até {prazo}. "
            "Quer que eu te mande a ideia?",
            f"Oi! Pensei numa oferta de fim de ano simples pra {nome}, com prazo até {prazo} e o pedido "
            "direto no WhatsApp. Posso te mandar?"], nome + "fu1")
    elif frente == "Local":
        fu1 = escolher([
            f"Oi! Se fizer sentido, eu te mando em poucas linhas como eu começaria os anúncios da {nome} aqui na cidade. Posso?",
            f"Oi! Separei uma ideia de anúncio pra {nome} que dá pra testar com pouca verba. Quer que eu te mande?"], nome + "fu1")
    else:
        fu1 = escolher([
            f"Oi! Se fizer sentido, eu gravo um vídeo curto com o que eu mudaria nos anúncios da {nome}. Posso mandar?",
            f"Oi! Separei duas ou três coisas que eu ajustaria na {nome} pra trazer mais conversa pelo anúncio. "
            "Quer que eu te mostre num vídeo curto?"], nome + "fu1")
    fu2 = escolher([
        "Oi, essa é a última mensagem minha sobre isso, pra não ficar incomodando. Se não for o momento, "
        "sem problema. Se quiser retomar depois, é só me chamar aqui.",
        "Oi, passo aqui uma última vez. Se agora não for a hora, tudo bem. A ideia fica de pé, é só responder "
        "quando fizer sentido."], nome + "fu2")
    return fu1, fu2


PLURAL = {"Veículos": "revendas de veículos", "Imóveis": "imobiliárias", "Escolas": "escolas",
          "Estética e beleza": "clínicas e salões", "Moda": "lojas de roupa", "Alimentação": "restaurantes",
          "Ótica, eletro e móveis": "lojas"}


def escolher(opcoes, semente):
    """Varia a frase de um lead para outro (sempre a mesma para o mesmo lead): textos idênticos em
    massa parecem robô e o WhatsApp desconfia."""
    return opcoes[sum(map(ord, semente)) % len(opcoes)]


def mensagem(c):
    """Primeira mensagem no WhatsApp: quem fala (1 linha), uma observação concreta sobre a empresa
    ligada ao problema (1–2 frases) e um pedido pequeno de permissão. Sem elogio vazio, sem jargão,
    sem pedir reunião. Modelo 'value-first' da skill cold-email."""
    nome, cid, rem = c["nome"], c["cidade"], c["remetente"]
    quem = f"Sou o {rem}, da Pixel Media" if rem else "Aqui é da Pixel Media"
    local = c["frente"] == "Local"
    ola = escolher(["Oi, tudo bem?", "Oi! Tudo bem?", "Olá, tudo bom?"], nome + "oi")
    if local:
        oi = f"{ola} {quem}, aqui de {cid}."
    else:
        oi = f"{ola} {quem}. Trabalho com anúncios para {PLURAL.get(c['nicho'], 'empresas')}."
    n_av, nota = c["aval"], br(c["nota"]) if c["nota"] is not None else ""

    if local and c["tipo"] == "natal" and c["hoje"] <= dt.date(c["hoje"].year, 12, 15):
        if c["ativos"]:
            obs = escolher([
                "Vi que vocês já estão anunciando no Instagram. Com o 13º caindo em dezembro, é agora que uma oferta de Natal bem montada mais vende.",
                "Vi uns anúncios de vocês rodando no Instagram. Dezembro, com o 13º na mão do pessoal, é o mês em que uma boa oferta de Natal mais faz diferença.",
            ], nome + "obs")
        elif c["prova"]:
            obs = escolher([
                f"Vi que vocês têm {n_av} avaliações no Google, com nota {nota}. Isso é o que mais convence num anúncio, e não achei nenhum anúncio de vocês rodando agora.",
                f"Vi as {n_av} avaliações de vocês no Google, nota {nota}. Dá pra fazer um anúncio de Natal que já chega com essa prova, e não vi nenhum anúncio de vocês no ar agora.",
                f"Nota {nota} com {n_av} avaliações no Google é difícil de achar por aqui. Procurei e não vi nenhum anúncio de vocês rodando agora.",
            ], nome + "obs")
        else:
            obs = escolher([
                "Não achei nenhum anúncio de vocês rodando agora. Com o 13º caindo em dezembro, muita gente aqui decide onde comprar pelo que aparece no Instagram.",
                "Procurei e não vi nenhum anúncio de vocês no ar agora. Em dezembro, com o 13º, muita gente escolhe onde comprar pelo Instagram.",
            ], nome + "obs")
        pedido = escolher(["Posso te mandar uma ideia de campanha de Natal pra vocês?",
                           "Quer que eu te mande por aqui uma ideia de oferta de Natal pra vocês?",
                           "Posso te mandar uma ideia de como eu faria o Natal de vocês?"], nome)
        return f"{oi}\n\n{obs}\n\n{pedido}"

    pesquisa = f'"{c["busca"]} em {cid}"' if c.get("busca") else f"pelo serviço de vocês em {cid}"
    if c["ativos"] and c["site"] and not c["pixel"]:
        obs = ("Vi que vocês estão anunciando, mas o site não tem o pixel da Meta. Sem ele, o Instagram "
               "não sabe quem chegou a pedir orçamento e segue mostrando o anúncio pra quem só olha.")
    elif c["ativos"]:
        obs = ("Vi que vocês já anunciam no Instagram. Quase sempre dá pra baixar o custo de cada "
               "conversa ajustando o público e a oferta.")
    elif c["site"] and not c["gads"]:
        obs = (f"Vi que o site de vocês não tem a tag do Google Ads. Então, quando alguém pesquisa "
               f"{pesquisa}, vocês provavelmente não aparecem nos anúncios do topo.")
    elif not c["site"]:
        obs = (f"Procurei vocês no Google e só achei o perfil do Maps, sem site. Quem pesquisa {pesquisa} "
               "acaba vendo primeiro quem tem página e anúncio.")
    else:
        obs = "Não achei nenhum anúncio de vocês rodando agora, nem no Instagram nem no Google."
    if c["prova"] and not c["ativos"]:
        obs += escolher([f" Com {n_av} avaliações e nota {nota} no Google, vocês já têm meio caminho andado.",
                         f" E as {n_av} avaliações com nota {nota} que vocês têm no Google ajudam muito nisso."],
                        nome + "prova")
    pedido = escolher(["Se quiser, eu gravo um vídeo curto mostrando o que eu mudaria. Posso te mandar?",
                       "Posso gravar um vídeo de 3 minutos com o que eu faria aí e te mandar por aqui?",
                       "Quer que eu grave um vídeo rápido mostrando o que eu ajustaria?"], nome)
    return f"{oi}\n\n{obs}\n\n{pedido}"


# ── Saída: CSV local e planilha ─────────────────────────────────────────────

def salvar_csv(path, linhas, campos, modo="w"):
    novo = not path.exists() or modo == "w"
    with open(path, modo, encoding="utf-8-sig" if novo else "utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        if novo:
            w.writeheader()
        w.writerows(linhas)


def enviar_planilha(linhas, atualizar=False):
    if not PLANILHA.exists():
        log("⚠ Planilha não configurada (falta o arquivo .planilha). Os leads ficaram só em leads/.")
        return False
    url, token = PLANILHA.read_text(encoding="utf-8").split()[:2]
    corpo = json.dumps({"token": token, "colunas": COLUNAS, "atualizar": atualizar,
                        "linhas": [{c: l.get(c, "") for c in COLUNAS} for l in linhas]}).encode()
    req = urllib.request.Request(url, data=corpo, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=90) as r:
        resp = json.loads(r.read().decode())
    if not resp.get("ok"):
        log(f"✗ A planilha recusou: {resp}")
        return False
    log(f"✓ Planilha: {resp.get('novos', 0)} lead(s) novo(s), {resp.get('repetidos', 0)} já existia(m)"
        + (f", {resp.get('atualizados', 0)} atualizado(s)." if atualizar else "."))
    return True


# ── Central Pixel Media ─────────────────────────────────────────────────────

CENTRAL = LEADS / "central"
CENTRAL_URL = "https://claude.ai/artifact/3L9pUZc2irxy86bbgABEBh"   # coleção "prospeccao" do banco
# coluna do lote → campo na Central (só pesquisa e escrita; status, datas e observações são da conversa)
CAMPOS_CENTRAL = {"Frente": "frente", "Nota": "nota", "Empresa": "empresa", "Nicho": "nicho",
                  "Categoria": "categoria", "Cidade": "cidade", "Telefone": "telefone",
                  "Instagram": "instagram", "Site": "site", "Avaliação": "avaliacao", "Anúncios Meta": "anuncios",
                  "Tem": "tem", "Falta": "falta", "Oportunidades": "oportunidades", "Oferta": "oferta",
                  "Mensagem": "mensagem", "Chave": "chave", "Resumo": "resumo", "Gancho e fontes": "gancho",
                  "Posição no Google": "posicao", "CNPJ": "cnpj", "Dono": "dono", "Empresa na Receita": "receita",
                  "Telefone comercial": "telComercial", "Telefone CNPJ": "telCnpj", "Google Ads": "googleAds",
                  "Site no celular": "siteCelular", "Motivos da prioridade": "motivos",
                  "Follow-up 1": "fu1", "Follow-up 2": "fu2"}


def destino():
    """Para onde vão os leads: "central" (padrão) ou "planilha" (config.json, campo "destino")."""
    try:
        return json.loads((AQUI / "config.json").read_text(encoding="utf-8")).get("destino", "central")
    except (OSError, ValueError):
        return "central"


def id_central(chave):
    d = re.sub(r"\D", "", chave or "")
    return d[-11:] if len(d) >= 8 else (compacto(chave)[:60] or "sem-chave")


def exportar_central(linhas, lote):
    """Um JSON por lead em leads/central/<lote>/, pronto para o Claude importar na Central com
    ArtifactData batch (file_path): "set" para quem é novo lá, "update" para quem já está.
    Nunca leva status, datas nem observações: isso é da conversa e só a Central muda."""
    pasta = CENTRAL / lote
    pasta.mkdir(parents=True, exist_ok=True)
    indice, usados = [], set()
    for l in linhas:
        doc = {campo: (l.get(col) or "") for col, campo in CAMPOS_CENTRAL.items()}
        doc["lote"] = lote
        # a Central monta o link com a mensagem; telefone fixo? vale o 1º celular do Maps ou do site
        doc["whatsapp"] = celular(l.get("Telefone")) or next(
            (c for c in map(celular, re.findall(r"\(?\d{2}\)?\s?9\d{4}-?\d{4}", l.get("Telefone comercial") or "")) if c), "")
        doc["prioridade"] = num(l.get("Prioridade"), int) or 0
        doc["avaliacoes"] = num(l.get("Avaliações"), int) or 0
        doc["semGancho"] = str(l.get("Gancho e fontes") or "").lower().startswith("sem gancho")
        doc["importadoEm"] = dt.date.today().isoformat()
        i = id_central(l.get("Chave"))
        while i in usados:
            i += "-2"
        usados.add(i)
        (pasta / f"{i}.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
        indice.append({"id": i, "empresa": doc["empresa"], "arquivo": str(pasta / f"{i}.json")})
    (pasta / "_indice.json").write_text(json.dumps(indice, ensure_ascii=False, indent=1), encoding="utf-8")
    log(f"✓ {len(indice)} lead(s) prontos para a Central em {pasta} (coleção prospeccao; o Claude importa)")
    return pasta


def publicar(linhas, lote, atualizar=False):
    """Manda o lote para onde o config.json manda: a Central (padrão) ou a planilha antiga."""
    if destino() == "planilha":
        return enviar_planilha(linhas, atualizar=atualizar)
    return exportar_central(linhas, lote)


# ── Rodada ──────────────────────────────────────────────────────────────────

def busca_e_nicho(r, buscas):
    """A busca (e o nicho) que trouxe a empresa: primeiro pela própria busca do Maps (input_id),
    depois pela categoria. Sem isso, quem não batia caía no primeiro nicho da lista."""
    veio = norm(r.get("_busca_maps") or r.get("input_id"))
    for b, n in buscas:
        if veio.startswith(norm(b)):
            return b, n
    cat = norm(r.get("category"))
    for b, n in buscas:
        if any(w in cat for w in norm(b).split() if len(w) > 4):
            return b, n
    return buscas[0]


def refazer(csv_dia, cfg):
    """Reescreve análise e mensagem de um lote já salvo (sem buscar de novo), a partir dos brutos do dia.
    Guarda Data, Status e Observações."""
    p = Path(csv_dia)
    with open(p, encoding="utf-8-sig", newline="") as f:
        leads = list(csv.DictReader(f))
    brutos = {}
    for b in BRUTOS.glob(f"{p.stem}-*.csv"):
        with open(b, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                brutos[r.get("phone", "")] = r
    hoje = dt.date.today()
    novos = []
    for l in leads:
        r = brutos.get(l["Telefone"])
        if not r:
            log(f"   ⚠ sem dado bruto para {l['Empresa']}; mantido como está")
            novos.append(l)
            continue
        bloco = cfg["local" if l["Frente"] == "Local" else "nacional"]
        nichos = [n for n in bloco["nichos"] if n["nicho"] == l["Nicho"]] or bloco["nichos"]
        busca, nicho = busca_e_nicho(r, [(b, n) for n in nichos for b in n["buscas"]])
        am = l.get("Anúncios Meta", "")
        m = re.match(r"(\d+)", am)
        ads = {"ativos": int(m.group(1))} if m else {"ativos": 0} if am.startswith("nenhum") else {"erro": "não checado"}
        n = analisar(r, l["Frente"], nicho, l["Cidade"], ads, hoje, cfg, busca)
        n["Anúncios Meta"] = am
        for campo in ("Data", "Status", "Observações", "CNPJ", "Dono", "Empresa na Receita",
                      "Telefone comercial", "Telefone CNPJ", "Anúncios parados", "Google Ads",
                      "Site no celular", "Motivos da prioridade"):
            n[campo] = l.get(campo, n.get(campo, ""))
        for campo in ("Follow-up 1", "Follow-up 2"):
            n[campo] = l.get(campo) or n.get(campo, "")
        novos.append(n)
    salvar_csv(p, novos, COLUNAS)
    log(f"✓ {len(novos)} mensagem(ns) refeita(s) em {p}")
    return novos


def pesquisar(rows, frente, cidade, buscas, hoje, sem_anuncios=False):
    """Ficha de cada empresa: perfil no Google, site, Receita, Instagram público e anúncios."""
    log(f"▶ Pesquisa de {len(rows)} empresa(s): site, Receita, Instagram, anúncios (Meta e Google) e perfil no Google")
    sites = [r.get("website") if site_proprio(r.get("website")) else "" for r in rows]
    with ThreadPoolExecutor(6) as ex:
        infos_site = list(ex.map(pesquisa.site_info, sites))
    fichas = []
    for r, s, site in zip(rows, infos_site, sites):
        if s.get("tem_site") and "erro" not in s:  # a análise usa os mesmos campos do --tech do kit
            r["fb_pixel"] = "yes" if s["pixel_meta"] else "no"
            r["google_ads_tag"] = "yes" if s["google_ads"] else "no"
            r["analytics"] = "yes" if s["analytics"] else "no"
            r["mobile_friendly"] = "yes" if s["ajusta_celular"] else "no"
        busca, nicho = busca_e_nicho(r, buscas)
        fichas.append({
            "empresa": nome_limpo(r.get("title")), "nome_no_maps": r.get("title"), "frente": frente,
            "nicho": nicho["nicho"], "tipo_nicho": nicho.get("tipo"), "cidade": cidade, "telefone": r.get("phone"),
            "whatsapp": bool(celular(r.get("phone"))),
            "maps": pesquisa.maps_info(r, r.get("_posicao"), r.get("_busca_maps") or busca),
            "site": s, "_site_original": site, "instagram": {"tem": False, "handle_maps": instagram(r)},
            "anuncios": {"erro": "não checado"}, "pesquisado_em": hoje.isoformat()})
    completar(fichas, sem_anuncios=sem_anuncios)
    for f_ in fichas:
        f_.pop("_site_original", None)
    return fichas


def receita(nome, cidade, telefone, endereco, site, info_site=None, categoria=""):
    """CNPJ, dono e porte (cnpj.py). Nunca derruba a rodada: se der erro, fica 'nao_achado'."""
    info_site = info_site or {}
    if info_site.get("tem_site") and "erro" not in info_site:
        achados = info_site.get("cnpjs_no_site")   # None em fichas antigas: abre o site de novo
    else:
        achados = []                               # site não abriu: tenta só domínio e nome
    try:
        return cnpj.identificar(nome, cidade, telefone or "", endereco or "", site or "", achados, categoria or "")
    except Exception as e:
        return {"status": "nao_achado", "erro": str(e)[:120]}


# "parados" (anúncios inativos da Meta) fica fora: no Brasil a Biblioteca só mostra inativos de anúncio
# político/social, então para comércio sempre vem "nenhum". Rode com passos=(..., "parados") se isso mudar.
PASSOS = ("receita", "instagram", "anuncios", "google", "site")
IG_GENERICOS = {"whatsapp", "instagram", "facebook", "meta", "bemixbelem", "olx", "webmotors", "icarros",
                "p", "reel", "explore", "accounts", "stories"}


def completar(fichas, passos=PASSOS, sem_anuncios=False):
    """Preenche o que falta em cada ficha, na ordem certa (o nome fantasia da Receita ajuda a achar o
    Instagram; o Instagram ajuda a confirmar os anúncios). Serve para a rodada e para lotes antigos."""
    cfg = json.loads((AQUI / "config.json").read_text(encoding="utf-8"))
    chave_ps = cfg.get("pagespeed_key", "")

    def site_url(f_):
        return f_.get("_site_original") or (f_.get("site") or {}).get("url", "")

    def site_ok(f_):  # basta ter o endereço: o navegador abre sites que bloqueiam o urllib
        s = f_.get("site") or {}
        return bool(s.get("tem_site") and site_proprio(s.get("url")))  # encurtador/classificado não conta

    if "receita" in passos:
        log("   Receita Federal (CNPJ e dono)…")
        for f_ in fichas:
            if not f_.get("receita") or f_["receita"].get("status") == "nao_achado":
                m = f_.get("maps") or {}
                f_["receita"] = receita(f_["empresa"], f_.get("cidade"), f_.get("telefone"), m.get("endereco"),
                                        site_url(f_), f_.get("site"), m.get("categoria"))

    if "instagram" in passos:
        log("   Instagram (do Maps/site ou procurado na web)…")
        for f_ in fichas:
            ig = f_.get("instagram") or {}
            if (ig.get("handle") or "").lstrip("@").lower() in IG_GENERICOS:
                ig = f_["instagram"] = {"tem": False}  # link genérico (botão de WhatsApp, classificado)
            if ig.get("tem") or ig.get("procurado_na_web"):
                continue
            handle, extra = ig.get("handle_maps", ""), {"fonte": "Maps ou site"}
            if not handle:
                rec = f_.get("receita") or {}
                fantasia = rec.get("nome_fantasia", "") if rec.get("status") == "confirmado" else ""
                achado = pesquisa.achar_instagram(f_["empresa"], f_.get("cidade", ""), f_.get("telefone", ""),
                                                  [fantasia.title()] if fantasia else [])
                if achado:
                    handle = achado["handle"]
                    extra = {"fonte": "busca na web", "como_conferiu": achado["como_conferiu"]}
            if handle:
                f_["instagram"] = {**pesquisa.instagram_info(handle), **extra}
            else:
                f_["instagram"] = {"tem": False, "procurado_na_web": True}
        pesquisa.fechar_instagram()

    def handle_de(f_):
        return (f_.get("instagram") or {}).get("handle", "")

    if "anuncios" in passos and not sem_anuncios:
        pend = [f_ for f_ in fichas if (f_.get("anuncios") or {}).get("erro") in ("não checado", "sem resposta")]
        if pend:
            log(f"   Biblioteca de Anúncios: ativos de {len(pend)} empresa(s)…")
            brutos = pesquisa.buscar_anuncios(sorted({f_["empresa"] for f_ in pend}))
            for f_ in pend:
                f_["anuncios"] = pesquisa.classificar_anuncios(
                    brutos.get(f_["empresa"], {"erro": "sem resposta"}), f_["empresa"], handle_de(f_),
                    site_url(f_), f_.get("cidade", ""), f_.get("telefone"))

    if "parados" in passos and not sem_anuncios:
        pend = [f_ for f_ in fichas if "erro" not in (f_.get("anuncios") or {"erro": 1})
                and not f_["anuncios"].get("confirmados") and not f_["anuncios"].get("provaveis")
                and "erro" in (f_.get("anuncios_parados") or {"erro": 1})]
        if pend:
            log(f"   Biblioteca de Anúncios: anúncios que pararam, de {len(pend)} empresa(s) sem anúncio ativo…")
            brutos = pesquisa.buscar_anuncios(sorted({f_["empresa"] for f_ in pend}), status="inactive")
            for f_ in pend:
                f_["anuncios_parados"] = pesquisa.resumir_parados(
                    brutos.get(f_["empresa"], {"erro": "sem resposta"}), f_["empresa"], handle_de(f_),
                    site_url(f_), f_.get("cidade", ""), f_.get("telefone"))

    if "google" in passos or "site" in passos:
        com_site = [f_ for f_ in fichas if site_ok(f_)]
        if com_site:
            log(f"   Google Ads e site no celular de {len(com_site)} empresa(s)…")
        for f_ in com_site:
            s = f_["site"]
            if "google" in passos and "erro" in (s.get("anuncios_google") or {"erro": 1}):
                s["anuncios_google"] = pesquisa.google_ads(s.get("url"))
            if "site" in passos and "erro" in (s.get("desempenho") or {"erro": 1}):
                s["desempenho"] = pesquisa.site_desempenho(s.get("url"), chave_ps)
        pesquisa.fechar_web()

    for i, f_ in enumerate(fichas, 1):
        ig, an, rc = f_.get("instagram") or {}, f_.get("anuncios") or {}, f_.get("receita") or {}
        st_ig = ig.get("erro") or (f"{ig.get('handle')} ({ig.get('fonte', '')})" if ig.get("tem") else "sem Instagram")
        st_an = an.get("erro") or f"{len(an.get('confirmados', []))}+{len(an.get('provaveis', []))} ativo(s)"
        par = f_.get("anuncios_parados") or {}
        if par.get("anuncios"):
            st_an += f", {par['anuncios']} parado(s)"
        gg = ((f_.get("site") or {}).get("anuncios_google") or {}).get("anuncios")
        log(f"   {i}/{len(fichas)} {f_['empresa'][:28]}: IG {st_ig} · Meta {st_an}"
            + (f" · Google {gg}" if gg is not None else "") + f" · CNPJ {rc.get('status', '-')}")
    return fichas


def _data_br(iso):
    try:
        return dt.date.fromisoformat(iso).strftime("%d/%m/%Y")
    except (TypeError, ValueError):
        return ""


def colunas_ficha(ficha):
    """Colunas que saem da ficha: CNPJ, dono, porte, telefones, Instagram achado na web, anúncios
    parados, Google Ads, site no celular e a prioridade ajustada.
    Telefone comercial = o do Maps + os do site (links tel: e WhatsApp).
    Telefone CNPJ = o cadastrado na Receita (às vezes é do contador)."""
    rec = ficha.get("receita") or {}
    cols = cnpj.para_planilha(rec)
    comerciais, vistos = [], set()
    for t in [ficha.get("telefone")] + list((ficha.get("site") or {}).get("telefones_no_site") or []):
        d = re.sub(r"\D", "", t or "")
        if len(d) >= 10 and d[-8:] not in vistos:
            vistos.add(d[-8:])
            comerciais.append(cnpj.telefone_fmt(d))
    cols["Telefone comercial"] = " · ".join(comerciais)
    receita_tels = []
    if rec.get("status") not in (None, "", "nao_achado"):
        for t in rec.get("telefones_receita") or []:
            igual = re.sub(r"\D", "", t)[-8:] in vistos
            receita_tels.append(t + (" (igual ao comercial)" if igual else ""))
        if receita_tels and rec["status"] == "a_confirmar":
            receita_tels[-1] += " · CNPJ a confirmar"
    cols["Telefone CNPJ"] = " · ".join(receita_tels)

    # toda coluna é sempre escrita (vazia quando não há dado), para não sobrar valor de rodada antiga
    cols.update({"Google Ads": "", "Site no celular": "", "Motivos da prioridade": ""})
    ig = ficha.get("instagram") or {}
    cols["Instagram"] = (ig["handle"] + (" (achado na web)" if ig.get("fonte") == "busca na web" else "")
                         if ig.get("tem") and ig.get("handle") else "")
    par = ficha.get("anuncios_parados") or {}
    if par.get("anuncios"):
        cols["Anúncios parados"] = (f"{par['anuncios']} anúncio(s) que já pararam"
                                    + (f", o último até {_data_br(par['ultimo_fim'])}" if par.get("ultimo_fim") else ""))
    elif "anuncios_parados" in ficha:
        cols["Anúncios parados"] = "nenhum" if "erro" not in par else "não checado"
    s = ficha.get("site") or {}
    gg = (s.get("anuncios_google") or {}) if site_proprio(s.get("url")) else {}
    if gg.get("anuncios") is not None:
        cols["Google Ads"] = (f"{gg['anuncios']} anúncio(s) para o site" if gg["anuncios"] else "nenhum anúncio para o site")
    elif not s.get("tem_site") or not site_proprio(s.get("url")):
        cols["Google Ads"] = "sem site"
    de = (s.get("desempenho") or {}) if site_proprio(s.get("url")) else {}
    if de.get("nota_celular") is not None:
        cols["Site no celular"] = f"nota {de['nota_celular']}/100 no PageSpeed · LCP {de.get('lcp')} · {de.get('peso_mb')} MB"
    elif de.get("carregamento_s") is not None:
        peso = f"{br(de['peso_mb_minimo'])} MB ou mais" if (de.get("peso_mb_minimo") or 0) >= 0.1 else "peso não medido"
        cols["Site no celular"] = (f"{br(de['carregamento_s'])} s para carregar · {peso}"
                                   + (" · imagens gigantes" if de.get("imagens_gigantes") else "")
                                   + (" · vaza da tela" if de.get("vaza_na_tela") else ""))
    p, motivos = prioridade_final(ficha)
    if p is not None:
        cols["Prioridade"] = p
        cols["Nota"] = "Quente" if p >= 70 else "Morno" if p >= 45 else "Frio"
        cols["Motivos da prioridade"] = "; ".join(motivos)
    return cols


def prioridade_final(ficha):
    """Prioridade da análise (pre_analise) ajustada pelos dados novos. Parte sempre da base, então
    rodar de novo não acumula."""
    base = num((ficha.get("pre_analise") or {}).get("Prioridade"), int)
    if base is None:
        return None, []
    p, motivos = base, [f"base {base}"]
    rec = ficha.get("receita") or {}
    if rec.get("status") == "confirmado":
        anos = rec.get("anos_de_empresa")
        if anos is not None and anos >= 5 and not rec.get("filial"):
            p += 5
            motivos.append(f"+5 {anos} anos de empresa")
        if (rec.get("porte") or "").upper() in ("EMPRESA DE PEQUENO PORTE", "DEMAIS") and not rec.get("mei"):
            p += 5
            motivos.append("+5 porte maior (aguenta verba)")
        nova = anos is not None and anos < 1 and not rec.get("filial")  # filial nova de empresa antiga não conta
        if (rec.get("mei") or nova) and ficha.get("tipo_nicho") != "natal":
            p -= 10
            motivos.append("-10 MEI ou menos de 1 ano (verba curta para gestão)")
    par = ficha.get("anuncios_parados") or {}
    if par.get("anuncios"):
        fim = par.get("ultimo_fim") or ""
        recente = bool(fim) and fim >= (dt.date.today() - dt.timedelta(days=120)).isoformat()
        p += 15 if recente else 10
        motivos.append("+15 parou de anunciar há pouco" if recente else "+10 já anunciou na Meta e parou")
    s = ficha.get("site") or {}
    gg = (s.get("anuncios_google") or {}).get("anuncios") if site_proprio(s.get("url")) else None
    if gg:
        p += 5
        motivos.append("+5 anuncia ou anunciou no Google")
    ig = ficha.get("instagram") or {}
    if (ig.get("posts_ultimos_30_dias") or 0) >= 4:
        p += 5
        motivos.append("+5 Instagram ativo")
    de = (s.get("desempenho") or {}) if site_proprio(s.get("url")) else {}
    if (de.get("carregamento_s") or 0) >= 4 or (de.get("peso_mb_minimo") or 0) >= 5 or \
            (de.get("nota_celular") is not None and de["nota_celular"] < 50):
        p += 5
        motivos.append("+5 site lento no celular (gancho concreto)")
    if ficha.get("grupo"):
        p -= 30
        motivos.append(f"-30 {ficha['grupo']}")
    return max(0, min(p, 100)), motivos


GRUPOS = LEADS / "grupos.csv"


def marcar_grupos(fichas):
    """Mesma raiz de CNPJ (8 primeiros dígitos) = mesmo dono. Marca quem repete dentro do lote ou já foi
    abordado em outro dia (leads/grupos.csv); a de maior prioridade do lote fica sem marca."""
    antes = {}
    if GRUPOS.exists():
        with open(GRUPOS, encoding="utf-8-sig", newline="") as f:
            for g in csv.DictReader(f):
                antes.setdefault(g["raiz"], g)

    def raizes(f_):
        """Chaves de 'mesmo dono': raiz do CNPJ e o @ do Instagram (duas lojas, um perfil)."""
        rec, ig = f_.get("receita") or {}, f_.get("instagram") or {}
        ks = []
        if rec.get("status") in ("confirmado", "outra_unidade"):
            ks.append(re.sub(r"\D", "", rec.get("cnpj", ""))[:8])
        if ig.get("tem") and ig.get("handle"):
            ks.append("ig:" + ig["handle"].lower())
        return ks

    ordem = sorted(fichas, key=lambda f_: num((f_.get("pre_analise") or {}).get("Prioridade"), int) or 0, reverse=True)
    vistos = {}
    for f_ in ordem:
        f_.pop("grupo", None)
        for r in raizes(f_):
            g = antes.get(r)
            if g and g.get("chave") != f_.get("chave") and g.get("empresa") != f_["empresa"]:
                f_["grupo"] = f"mesmo dono de {g['empresa']} (abordada em {g['data']})"
            elif r in vistos and vistos[r] != f_["empresa"]:
                f_["grupo"] = f"mesmo dono de {vistos[r]} (neste lote): abordar junto"
        for r in raizes(f_):
            vistos.setdefault(r, f_["empresa"])
    return fichas


def guardar_grupos(fichas, data):
    existentes = set()
    if GRUPOS.exists():
        with open(GRUPOS, encoding="utf-8-sig", newline="") as f:
            existentes = {(g["raiz"], g["chave"]) for g in csv.DictReader(f)}
    novos = []
    for f_ in fichas:
        rec, ig = f_.get("receita") or {}, f_.get("instagram") or {}
        ks = []
        if rec.get("status") in ("confirmado", "outra_unidade"):
            ks.append(re.sub(r"\D", "", rec.get("cnpj", ""))[:8])
        if ig.get("tem") and ig.get("handle"):
            ks.append("ig:" + ig["handle"].lower())
        for r in ks:
            if (r, f_.get("chave", "")) not in existentes:
                novos.append({"raiz": r, "empresa": f_["empresa"], "chave": f_.get("chave", ""), "data": data})
    if novos:
        salvar_csv(GRUPOS, novos, ["raiz", "empresa", "chave", "data"], modo="a")


COBERTURA = LEADS / "cobertura.csv"


def cobertura(arq_fichas, salvar=True):
    """Quanto de cada dado o lote conseguiu: mostra se cada melhoria funcionou."""
    p = Path(arq_fichas)
    fichas = json.loads(p.read_text(encoding="utf-8"))
    n = len(fichas) or 1

    def pct(k):
        return f"{round(100 * k / n)}%"

    esc = p.with_name(p.stem + "-escrita.json")
    escrita = json.loads(esc.read_text(encoding="utf-8")) if esc.exists() else []
    com_site = [f_ for f_ in fichas if (f_.get("site") or {}).get("tem_site") and "erro" not in f_["site"]]

    def medido(f_):
        de = f_["site"].get("desempenho") or {}
        return de.get("carregamento_s") is not None or de.get("nota_celular") is not None

    linha = {
        "lote": p.stem, "leads": len(fichas),
        "instagram": pct(sum(1 for f_ in fichas if (f_.get("instagram") or {}).get("tem"))),
        "instagram_pela_web": sum(1 for f_ in fichas if (f_.get("instagram") or {}).get("fonte") == "busca na web"),
        "cnpj_confirmado": pct(sum(1 for f_ in fichas if (f_.get("receita") or {}).get("status") == "confirmado")),
        "cnpj_a_confirmar": pct(sum(1 for f_ in fichas if (f_.get("receita") or {}).get("status") == "a_confirmar")),
        "meta_ativos": sum(1 for f_ in fichas if (f_.get("anuncios") or {}).get("confirmados")
                           or (f_.get("anuncios") or {}).get("provaveis")),
        "meta_parados": sum(1 for f_ in fichas if (f_.get("anuncios_parados") or {}).get("anuncios")),
        "site_abriu": pct(len(com_site)),
        "google_ads": sum(1 for f_ in com_site if ((f_["site"].get("anuncios_google") or {}).get("anuncios") or 0) > 0),
        "site_medido": pct(sum(1 for f_ in com_site if medido(f_))),
        "mesmo_grupo": sum(1 for f_ in fichas if f_.get("grupo")),
        "sem_gancho": pct(sum(1 for e in escrita if e.get("sem_gancho"))) if escrita else "",
        "medido_em": dt.datetime.now().strftime("%d/%m/%Y %H:%M"),
    }
    log(f"\n▶ Cobertura do lote {p.stem}: "
        + " · ".join(f"{k} {v}" for k, v in linha.items() if k not in ("lote", "medido_em")))
    if salvar:
        salvar_csv(COBERTURA, [linha], list(linha), modo="a")
    return linha


def enriquecer_lote(arq_fichas, passos=PASSOS):
    """Completa as fichas de um lote já pesquisado (CNPJ, Instagram que faltava, anúncios parados, Google
    Ads e site no celular), recalcula a prioridade e atualiza o CSV do dia. Status e Observações da
    planilha ficam como estão."""
    p = Path(arq_fichas)
    fichas = json.loads(p.read_text(encoding="utf-8"))
    log(f"▶ Enriquecendo {len(fichas)} lead(s): {', '.join(passos)}")
    for f_ in fichas:
        s = f_.get("site") or {}
        if s.get("tem_site") and "erro" not in s and "telefones_no_site" not in s:
            novo = pesquisa.site_info(s.get("url"))   # ficha antiga: relê o site p/ CNPJ e telefones
            if "erro" not in novo:
                s.update({k: novo[k] for k in ("cnpjs_no_site", "telefones_no_site")})
                f_["site"] = s
    completar(fichas, passos)
    marcar_grupos(fichas)
    p.write_text(json.dumps(fichas, ensure_ascii=False, indent=1), encoding="utf-8")
    dia = LEADS / (p.stem + ".csv")
    leads = []
    if dia.exists():
        with open(dia, encoding="utf-8-sig", newline="") as f:
            leads = list(csv.DictReader(f))
        por_chave = {f_.get("chave"): f_ for f_ in fichas}
        for l in leads:
            if l.get("Chave") in por_chave:
                l.update(colunas_ficha(por_chave[l["Chave"]]))
        salvar_csv(dia, leads, COLUNAS)
    guardar_grupos(fichas, p.stem)
    cobertura(p)
    return leads


def cnpj_lote(arq_fichas):
    """Só CNPJ e telefones de um lote já pesquisado."""
    return enriquecer_lote(arq_fichas, passos=("receita",))


def pesquisar_lote(csv_dia, cfg, sem_anuncios=False):
    """Monta as fichas de um lote que já existe (sem buscar no Maps de novo)."""
    p = Path(csv_dia)
    with open(p, encoding="utf-8-sig", newline="") as f:
        leads = list(csv.DictReader(f))
    brutos = {}
    for b in BRUTOS.glob(f"{p.stem}-*.csv"):
        with open(b, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                brutos[r.get("phone", "")] = r
    fichas = []
    for frente in ("Local", "Nacional"):
        grupo = [l for l in leads if l["Frente"] == frente]
        if not grupo:
            continue
        bloco = cfg["local" if frente == "Local" else "nacional"]
        buscas = [(b, n) for n in bloco["nichos"] for b in n["buscas"]]
        rows = [dict(brutos.get(l["Telefone"]) or {"title": l["Empresa"], "phone": l["Telefone"], "website": l["Site"],
                                                    "instagram": l["Instagram"].replace("@", "https://instagram.com/")})
                for l in grupo]
        for f_ in pesquisar(rows, frente, grupo[0]["Cidade"], buscas, dt.date.today(), sem_anuncios):
            l = next(x for x in grupo if x["Telefone"] == f_["telefone"])
            f_["chave"] = l["Chave"]
            f_["pre_analise"] = {k: l[k] for k in ("Prioridade", "Nota", "Tem", "Falta", "Oportunidades", "Oferta")}
            fichas.append(f_)
    pesquisa.fechar_instagram()
    FICHAS.mkdir(parents=True, exist_ok=True)
    arq = FICHAS / f"{p.stem}.json"
    arq.write_text(json.dumps(fichas, ensure_ascii=False, indent=1), encoding="utf-8")
    log(f"✓ {len(fichas)} ficha(s) → {arq}")


def aplicar(arq_escrita):
    """Junta no lote do dia o que o Claude escreveu (resumo, gancho, oportunidades, oferta e mensagem)
    e atualiza a planilha. O arquivo é leads/fichas/AAAA-MM-DD-escrita.json."""
    p = Path(arq_escrita)
    escrita = {e["chave"]: e for e in json.loads(p.read_text(encoding="utf-8"))}
    dia = LEADS / (p.stem.replace("-escrita", "") + ".csv")
    with open(dia, encoding="utf-8-sig", newline="") as f:
        leads = list(csv.DictReader(f))
    arq_fichas = FICHAS / (p.stem.replace("-escrita", "") + ".json")
    todas = ({f_.get("chave"): f_ for f_ in json.loads(arq_fichas.read_text(encoding="utf-8"))}
             if arq_fichas.exists() else {})
    receitas = {k: v for k, v in todas.items() if v.get("receita")}
    n = 0
    for l in leads:
        e = escrita.get(l["Chave"])
        if not e:
            continue
        for campo, col in (("resumo", "Resumo"), ("oportunidades", "Oportunidades"), ("oferta", "Oferta"),
                           ("mensagem", "Mensagem")):
            if e.get(campo):
                l[col] = e[campo] if not isinstance(e[campo], list) else " ".join(f"• {x}" for x in e[campo])
        l["Gancho e fontes"] = e.get("gancho", "") + (f"\nFontes: {'; '.join(e['fontes'])}" if e.get("fontes") else "")
        if e.get("anuncios_meta"):
            l["Anúncios Meta"] = e["anuncios_meta"]
        for campo, col in (("follow_up_1", "Follow-up 1"), ("follow_up_2", "Follow-up 2")):
            if e.get(campo):
                l[col] = e[campo]
        if not l.get("Follow-up 1") or not l.get("Follow-up 2"):
            tipo = todas.get(l["Chave"], {}).get("tipo_nicho") or ("natal" if l["Frente"] == "Local" else "trafego")
            padrao = follow_ups_padrao(l["Empresa"], l["Frente"], tipo, dt.date.today())
            l["Follow-up 1"] = l.get("Follow-up 1") or padrao[0]
            l["Follow-up 2"] = l.get("Follow-up 2") or padrao[1]
        if l["Chave"] in receitas:
            l.update(colunas_ficha(receitas[l["Chave"]]))
        if e.get("sem_gancho"):   # vai no Gancho porque a planilha não sobrescreve as Observações
            l["Gancho e fontes"] = "Sem gancho: pesquisar à mão antes de enviar.\n" + l["Gancho e fontes"]
            l["Observações"] =("Sem gancho específico: pesquisar à mão antes de enviar. " + l.get("Observações", "")).strip()
        wa = celular(l.get("Telefone"))
        l["WhatsApp"] = f"https://wa.me/{wa}?text={urllib.parse.quote(l['Mensagem'])}" if wa else ""
        n += 1
    salvar_csv(dia, leads, COLUNAS)
    log(f"✓ {n} lead(s) com resumo e mensagem do Claude em {dia}")
    return leads


# ── Pós-envio ───────────────────────────────────────────────────────────────

ENTREGAS = LEADS / "entregas"
SERVICOS = AQUI.parent / "01-servicos-e-pacotes.md"
OBJECOES = AQUI.parent / "03-scripts-e-proposta.md"
# oferta escrita na planilha → títulos do 01-servicos-e-pacotes.md
PACOTES = [("express", "### 1. Campanha Express"), ("campanha de natal", "### 2. Campanha Completa de Natal"),
           ("temporada", "### 3. Temporada de Fim de Ano"), ("gestao de trafego", "## Fora de campanha"),
           ("oferta pronta", "## Entrada de baixo valor"), ("pagina de oferta", "## Extras")]


def planilha_post(corpo):
    url, token = PLANILHA.read_text(encoding="utf-8").split()[:2]
    req = urllib.request.Request(url, data=json.dumps({"token": token, **corpo}).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.loads(r.read().decode())


def ler_planilha():
    """Status, Observações e datas de cada lead, como estão na planilha agora (chave → linha)."""
    if not PLANILHA.exists():
        return {}
    try:
        resp = planilha_post({"acao": "ler"})
    except Exception as e:
        log(f"   ⚠ não deu para ler a planilha: {e}")
        return {}
    return {l["Chave"]: l for l in resp.get("linhas", [])} if resp.get("ok") else {}


def secao_md(arq, titulo):
    """Um trecho de um .md, do título até o próximo título do mesmo nível ou acima."""
    if not arq.exists():
        return ""
    out, nivel = [], 0
    for ln in arq.read_text(encoding="utf-8").splitlines():
        if nivel:
            m = re.match(r"(#+) ", ln)
            if (m and len(m.group(1)) <= nivel) or ln.strip() == "---":
                break
            out.append(ln)
        elif ln.startswith(titulo):
            nivel = len(re.match(r"#+", ln).group(0))
            out.append(ln)
    return "\n".join(out).strip()


def achar_lead(busca):
    """Procura em todos os lotes pelo nome (ou parte dele) ou pela chave. Devolve [(lead, data do lote)]."""
    achados, alvo = [], norm(busca)
    for arq in sorted(LEADS.glob("????-??-??.csv")):
        with open(arq, encoding="utf-8-sig", newline="") as f:
            for l in csv.DictReader(f):
                if busca == l.get("Chave") or (alvo and alvo in norm(l.get("Empresa"))):
                    achados.append((l, arq.stem))
    return achados


def entregar(busca):
    """Kit de resposta: quando o lead diz "pode mandar", junta num .md o que é preciso para entregar
    o que a mensagem prometeu (fatos com fonte, links para gravar a tela, a oferta e as objeções).
    A ideia de campanha e a resposta são escritas pelo Claude no mesmo arquivo, seguindo a seção
    "Entrega" do GUIA-DE-ESCRITA.md."""
    achados = achar_lead(busca)
    if not achados:
        log(f"✗ Nenhum lead com \"{busca}\" no nome. Confira em leads/*.csv.")
        return None
    if len(achados) > 1:
        log(f"⚠ {len(achados)} leads batem com \"{busca}\". Use um nome mais completo ou a chave:")
        for l, d in achados:
            log(f"   {l['Empresa']}  ·  {l['Frente']}  ·  chave {l['Chave']}  ·  lote {d}")
        return None
    l, data = achados[0]
    arq_f = FICHAS / f"{data}.json"
    ficha = next((f_ for f_ in (json.loads(arq_f.read_text(encoding="utf-8")) if arq_f.exists() else [])
                  if f_.get("chave") == l["Chave"]), {})
    arq_e = FICHAS / f"{data}-escrita.json"
    escrita = next((e for e in (json.loads(arq_e.read_text(encoding="utf-8")) if arq_e.exists() else [])
                    if e.get("chave") == l["Chave"]), {})
    na_planilha = ler_planilha().get(l["Chave"], {}) if destino() == "planilha" else {"Status": "veja na Central"}

    msg = l.get("Mensagem", "")
    pedido = ([p_.strip() for p_ in msg.split("\n") if p_.strip()] or [""])[-1]
    video = "vídeo" in pedido.lower()
    site, ig, an = ficha.get("site") or {}, ficha.get("instagram") or {}, ficha.get("anuncios") or {}
    links = []
    if ig.get("link"):
        links.append(f"- Instagram: {ig['link']}")
    for p_ in (ig.get("posts_recentes") or [])[:3]:
        if p_.get("link"):
            links.append(f"- Post de {p_.get('data', '')}: {p_['link']}")
    if site.get("url"):
        links.append(f"- Site: {site['url']} (pixel da Meta: {'sim' if site.get('pixel_meta') else 'não visível'}"
                     f"{', tem GTM' if site.get('gtm') else ''})")
    if an.get("busca"):
        links.append(f"- Biblioteca de Anúncios (a busca usada): {an['busca']}")
    for a in (an.get("confirmados") or [])[:3]:
        links.append(f"- Anúncio ativo desde {a.get('desde', '?')}: {' '.join((a.get('texto') or '').split())[:90]}…")
    if (site.get("anuncios_google") or {}).get("link"):
        links.append(f"- Google Ads (Central de Transparência): {site['anuncios_google']['link']}")
    if (ficha.get("maps") or {}).get("link"):
        links.append(f"- Google Maps: {ficha['maps']['link']}")

    oferta = l.get("Oferta", "")
    pacotes = [secao_md(SERVICOS, t) for k, t in PACOTES if k in norm(oferta)]
    objecoes = secao_md(OBJECOES, "## Objeções")
    hoje = dt.date.today()
    status = (f"**Status na planilha:** {na_planilha.get('Status', 'não lido')}"
              + (f" · enviado em {na_planilha['Enviado em']}" if na_planilha.get("Enviado em") else ""))
    if na_planilha.get("Observações"):
        status += f"\n\n**Observações da planilha:** {na_planilha['Observações']}"
    partes = [
        f"# Entrega · {l['Empresa']}",
        f"{l['Frente']} · {l.get('Nicho', '')} · {l.get('Cidade', '')} · lote de {data} · montado em {hoje:%d/%m/%Y}",
        status,
        "## O que a mensagem prometeu",
        f"> {pedido}",
        "Entrega: **" + ("vídeo curto gravando a tela, de 2 a 4 minutos" if video else
                         "ideia de campanha escrita, para mandar no WhatsApp") + "**.",
        "### Mensagem enviada",
        "\n".join(f"> {x}" if x.strip() else ">" for x in msg.split("\n")),
        "## Fatos com fonte",
        "\n".join(f"- {x}" for x in escrita.get("fontes", [])) or "- (sem escrita do Claude para este lead)",
        f"**Gancho:** {escrita['gancho']}" if escrita.get("gancho") else "",
        "## Oportunidades",
        "\n".join(f"- {x}" for x in escrita.get("oportunidades", [])) or l.get("Oportunidades", ""),
        "## Links" + (" para abrir e gravar a tela" if video else ""),
        "\n".join(links) or "- (nenhum link na ficha)",
        "## Oferta indicada",
        oferta,
        "\n\n".join(pacotes),
        "## Para o Claude escrever (seção \"Entrega\" do GUIA-DE-ESCRITA.md)",
        ("1. **O roteiro do vídeo**, tela a tela, usando só os fatos e os links acima.\n" if video else
         "1. **A ideia de campanha**, usando só os fatos acima.\n")
        + "2. **A resposta de WhatsApp** que acompanha a entrega, curta, terminando num próximo passo pequeno.\n"
          "3. **Se perguntar preço:** a frase com o pacote e o valor.\n"
          "4. **As 2 objeções mais prováveis** deste lead, adaptadas da lista abaixo.",
        ("<details><summary>Objeções (03-scripts-e-proposta.md)</summary>\n\n" + objecoes + "\n\n</details>")
        if objecoes else "",
    ]
    ENTREGAS.mkdir(parents=True, exist_ok=True)
    arq = ENTREGAS / f"{hoje:%Y-%m-%d}-{norm(l['Empresa']).replace(' ', '-')[:40]}.md"
    arq.write_text("\n\n".join(x for x in partes if x) + "\n", encoding="utf-8")
    log(f"✓ Kit de entrega de {l['Empresa']} → {arq}")
    return arq


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--so", choices=["Local", "Nacional"])
    ap.add_argument("--volume", type=int, help="leads por frente nesta rodada (no lugar do por_dia do config)")
    ap.add_argument("--buscas", type=int, help="buscas do Maps por frente nesta rodada (no lugar do buscas_por_dia)")
    ap.add_argument("--cidade-local", help='cidade da frente Local nesta rodada, ex.: "Macapá, AP"')
    ap.add_argument("--cidade-nacional", help='cidade da frente Nacional nesta rodada, ex.: "Manaus, AM"')
    ap.add_argument("--sem-planilha", action="store_true", help="não manda o lote para a Central nem para a planilha")
    ap.add_argument("--sem-anuncios", action="store_true")
    ap.add_argument("--reenviar", metavar="CSV")
    ap.add_argument("--atualizar", action="store_true", help="com --reenviar: reescreve as linhas que já existem (guarda Status e Observações)")
    ap.add_argument("--refazer", metavar="CSV", help="refaz análise e mensagens de um lote salvo e atualiza a planilha")
    ap.add_argument("--pesquisar", metavar="CSV", help="monta as fichas de pesquisa de um lote que já existe")
    ap.add_argument("--enriquecer", metavar="JSON", help="completa um lote já pesquisado: CNPJ, Instagram que faltava, Google Ads e site no celular")
    ap.add_argument("--cobertura", metavar="JSON", help="mostra quanto de cada dado um lote conseguiu")
    ap.add_argument("--cnpj", metavar="JSON", help="acha CNPJ e dono das fichas de um lote (leads/fichas/AAAA-MM-DD.json)")
    ap.add_argument("--entregar", metavar="NOME", help="kit de resposta de um lead que respondeu (parte do nome da empresa ou a chave)")
    ap.add_argument("--paineis", action="store_true", help="remonta as abas Fila do dia e Placar da planilha")
    ap.add_argument("--aplicar", metavar="JSON", help="junta a escrita do Claude (leads/fichas/AAAA-MM-DD-escrita.json) e atualiza a planilha")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    if a.reenviar:
        with open(a.reenviar, encoding="utf-8-sig", newline="") as f:
            publicar(list(csv.DictReader(f)), Path(a.reenviar).stem, atualizar=a.atualizar)
        return

    if a.cobertura:
        cobertura(a.cobertura, salvar=False)
        return

    if a.entregar:
        entregar(a.entregar)
        return

    if a.paineis:
        resp = planilha_post({"acao": "paineis"})
        log("✓ Fila do dia e Placar remontados." if resp.get("ok") else f"✗ A planilha recusou: {resp}")
        return

    if a.enriquecer or a.cnpj:
        linhas = enriquecer_lote(a.enriquecer) if a.enriquecer else cnpj_lote(a.cnpj)
        if linhas and not a.sem_planilha:
            publicar(linhas, Path(a.enriquecer or a.cnpj).stem, atualizar=True)
        return

    if a.aplicar:
        linhas = aplicar(a.aplicar)
        if not a.sem_planilha:
            publicar(linhas, Path(a.aplicar).stem.replace("-escrita", ""), atualizar=True)
        return

    cfg = json.loads((AQUI / "config.json").read_text(encoding="utf-8"))
    if a.pesquisar:
        pesquisar_lote(a.pesquisar, cfg, a.sem_anuncios)
        return
    if a.refazer:
        linhas = refazer(a.refazer, cfg)
        if not a.sem_planilha:
            publicar(linhas, Path(a.refazer).stem, atualizar=True)
        return
    estado = json.loads(ESTADO.read_text(encoding="utf-8")) if ESTADO.exists() else {}
    hoje = dt.date.today()
    BRUTOS.mkdir(parents=True, exist_ok=True)
    motor_ligado()

    frentes = [a.so] if a.so else ["Local", "Nacional"]
    resultado = []
    for frente in frentes:
        if a.buscas:
            cfg["buscas_por_dia"] = a.buscas
        if a.volume:
            cfg["por_dia"][frente] = a.volume
        cidade, buscas, depth = plano(cfg, estado, frente)
        cidade = (a.cidade_local if frente == "Local" else a.cidade_nacional) or cidade
        bruto = BRUTOS / f"{hoje:%Y-%m-%d}-{frente.lower()}.csv"
        rows = buscar(cidade, buscas, depth, bruto)
        antes = len(rows)
        vistos = ja_prospectado()
        rows = [r for r in rows if r.get("phone") and not eh_rede(r, cfg) and not (chaves_de(r) & vistos)]
        # a mesma empresa pode vir em duas buscas com perfis diferentes no Maps (mesmo telefone,
        # site ou nome): fica só a primeira, que é a de melhor posição
        unicas = []
        for r in rows:
            if not (chaves_de(r) & vistos):
                vistos |= chaves_de(r)
                unicas.append(r)
        rows = unicas
        log(f"   {antes - len(rows)} fora (sem telefone, rede nacional ou já prospectado); {len(rows)} para pesquisar.")

        # pré-ordena pelo que dá para saber sem pesquisar, e pesquisa a fundo só os melhores
        rows.sort(key=lambda r: (bool(celular(r.get("phone"))), num(r.get("review_count"), int) or 0), reverse=True)
        rows = rows[: cfg["por_dia"][frente] + 3]
        fichas = pesquisar(rows, frente, cidade, buscas, hoje, sem_anuncios=a.sem_anuncios)
        analisados = []
        for r, ficha in zip(rows, fichas):
            busca, nicho = busca_e_nicho(r, buscas)
            an = ficha.get("anuncios", {})
            ads = ({"erro": an["erro"]} if "erro" in an else
                   {"ativos": len(an.get("confirmados", [])) + len(an.get("provaveis", []))})
            linha = analisar(r, frente, nicho, cidade, ads, hoje, cfg, busca)
            ficha["chave"] = linha["Chave"]
            ficha["pre_analise"] = {k: linha[k] for k in ("Prioridade", "Nota", "Tem", "Falta", "Oportunidades", "Oferta")}
            linha["_ficha"] = ficha
            analisados.append(linha)
        marcar_grupos([l["_ficha"] for l in analisados])
        for linha in analisados:
            linha.update(colunas_ficha(linha["_ficha"]))
        analisados.sort(key=lambda x: x["Prioridade"], reverse=True)
        resultado += analisados[: cfg["por_dia"][frente]]
        estado[frente] = estado.get(frente, 0) + 1

    pesquisa.fechar_instagram()

    # fichas do dia: a matéria-prima que o Claude lê para escrever resumo, gancho e mensagem
    FICHAS.mkdir(parents=True, exist_ok=True)
    arq_fichas = FICHAS / f"{hoje:%Y-%m-%d}.json"
    antigas = json.loads(arq_fichas.read_text(encoding="utf-8")) if arq_fichas.exists() else []
    novas = [l.pop("_ficha") for l in resultado]
    arq_fichas.write_text(json.dumps(antigas + novas, ensure_ascii=False, indent=1), encoding="utf-8")
    log(f"   fichas de pesquisa → {arq_fichas}")
    guardar_grupos(novas, f"{hoje:%Y-%m-%d}")
    cobertura(arq_fichas)

    # histórico com os campos que o --exclude do scraper reconhece (nome, telefone, site)
    hist = [{"title": l["_titulo"], "phone": l["_phone"], "website": l["_website"],
             "frente": l["Frente"], "data": l["Data"]} for l in resultado]
    salvar_csv(HIST, hist, ["title", "phone", "website", "frente", "data"], modo="a")
    ESTADO.write_text(json.dumps(estado, indent=2), encoding="utf-8")

    dia = LEADS / f"{hoje:%Y-%m-%d}.csv"
    salvar_csv(dia, resultado, COLUNAS, modo="a")
    q = sum(1 for l in resultado if l["Nota"] == "Quente")
    log(f"\n✓ {len(resultado)} lead(s) novo(s) ({q} quente(s)) → {dia}")
    if not a.sem_planilha:
        publicar(resultado, f"{hoje:%Y-%m-%d}")


if __name__ == "__main__":
    main()
