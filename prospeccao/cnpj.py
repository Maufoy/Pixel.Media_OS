"""CNPJ e sócios de cada lead, só com fontes gratuitas e públicas.

Onde procura o CNPJ, nesta ordem:
1. no site da empresa (página inicial e páginas de contato, sobre e política de privacidade);
2. no registro do domínio .br (RDAP do registro.br, que mostra o CNPJ do titular);
3. pelo nome, na busca pública da Casa dos Dados (a mais fraca: só vale se cidade, telefone ou CEP baterem).

Os dados vêm da BrasilAPI (reserva: Minha Receita), que repassam a base aberta da Receita Federal.

Conferência (status):
- "confirmado": o telefone, o CEP ou o endereço batem com o Maps; ou o CNPJ está no site / no domínio da
  empresa e a cidade bate.
- "outra_unidade": achado no site ou no domínio, mas a sede está em outra cidade (grupo, matriz, franquia).
- "a_confirmar": achado só pelo nome e só a cidade bate. NÃO usar em mensagem.
- "nao_achado".

Guarda só o necessário (LGPD): nome e cargo dos sócios, sem CPF nem faixa de idade.
"""
import datetime as dt, json, re, time, unicodedata, urllib.parse, urllib.request
from html import unescape
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CACHE = AQUI / "leads" / "cnpj-cache.json"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/140 Safari/537.36", "Accept-Language": "pt-BR,pt;q=0.9"}
PAT = re.compile(r"(?<!\d)\d{2}\.?\d{3}\.?\d{3}\s?/?\s?\d{4}\s?-?\s?\d{2}(?!\d)")
LINKS_UTEIS = re.compile(r"contato|fale|sobre|quem-somos|empresa|institucional|privacidade|termos|politica", re.I)
# CNAEs de quem costuma registrar domínio ou assinar rodapé no lugar do cliente (agência, desenvolvedor, hospedagem)
CNAE_TERCEIRO = ("62", "63", "7311", "7319")
RUIDO = set("""de da do das dos e em a o clinica clinicas estetica esteticas salao beleza veiculos veiculo
loja lojas studio centro carros seminovos motos automoveis comercio ltda me eireli epp sa macapa santana
belem the and ao na no""".split())

_cache = None


# ── utilidades ──────────────────────────────────────────────────────────────

def _norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", s)).strip()


def _dig(s):
    return re.sub(r"\D", "", s or "")


def valido(c):
    c = _dig(c)
    if len(c) != 14 or len(set(c)) == 1:
        return False
    def dv(base, pesos):
        s = sum(int(x) * p for x, p in zip(base, pesos)) % 11
        return "0" if s < 2 else str(11 - s)
    p1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    return dv(c[:12], p1) == c[12] and dv(c[:13], [6] + p1) == c[13]


def formatar(c):
    c = _dig(c)
    return f"{c[:2]}.{c[2:5]}.{c[5:8]}/{c[8:12]}-{c[12:]}"


def achar_cnpjs(texto):
    """CNPJs válidos (dígito verificador) num texto/HTML, na ordem em que aparecem."""
    vistos = []
    for m in PAT.findall(texto or ""):
        c = _dig(m)
        if valido(c) and c not in vistos:
            vistos.append(c)
    return vistos


def _get(url, timeout=20, limite=800_000):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
        return r.read(limite).decode(r.headers.get_content_charset() or "utf-8", "replace"), r.geturl()


def _json(url, body=None, timeout=25):
    h = dict(UA, **({"Content-Type": "application/json"} if body is not None else {}))
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers=h, method="POST" if body is not None else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def _cache_get(chave, dias=30):
    global _cache
    if _cache is None:
        try:
            _cache = json.loads(CACHE.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            _cache = {}
    v = _cache.get(chave)
    if v and v.get("_em", "") >= (dt.date.today() - dt.timedelta(days=dias)).isoformat():
        return v.get("dado")
    return None


def _cache_set(chave, dado):
    _cache_get("")  # garante carregado
    _cache[chave] = {"_em": dt.date.today().isoformat(), "dado": dado}
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(_cache, ensure_ascii=False), encoding="utf-8")


# ── fontes do CNPJ ──────────────────────────────────────────────────────────

def links_uteis(html, base):
    """Links internos de contato/sobre/privacidade (onde o rodapé costuma ter o CNPJ)."""
    host = urllib.parse.urlparse(base).netloc
    saida = []
    for href in re.findall(r'href=["\']([^"\'#]+)', html or "", re.I):
        u = urllib.parse.urljoin(base, unescape(href))
        if urllib.parse.urlparse(u).netloc == host and LINKS_UTEIS.search(u) and u not in saida:
            saida.append(u)
    return saida[:3]


def do_site(url, html=None):
    """CNPJs no site: página inicial e, se não achar, até 3 páginas de contato/sobre/privacidade."""
    if not url:
        return []
    try:
        if html is None:
            html, url = _get(url)
    except Exception:
        return []
    achados = achar_cnpjs(html)
    if achados:
        return achados
    for u in links_uteis(html, url):
        try:
            achados = achar_cnpjs(_get(u, timeout=12)[0])
        except Exception:
            continue
        if achados:
            return achados
    return []


def do_dominio(url):
    """CNPJ do titular do domínio .br (RDAP do registro.br). CPF de titular pessoa física não aparece."""
    host = urllib.parse.urlparse(url or "").netloc.lower().split(":")[0].removeprefix("www.")
    if not host.endswith(".br"):
        return []
    partes = host.split(".")
    dominio = ".".join(partes[-3:]) if len(partes) >= 3 else host  # loja.com.br (ignora subdomínio)
    em_cache = _cache_get("rdap:" + dominio, dias=90)
    if em_cache is not None:
        return em_cache
    try:
        d = _json(f"https://rdap.registro.br/domain/{dominio}")
    except Exception:
        return []
    achados = []
    for e in d.get("entities", []):
        if "registrant" in (e.get("roles") or []):
            achados += [_dig(p.get("identifier")) for p in e.get("publicIds", []) if valido(p.get("identifier"))]
    _cache_set("rdap:" + dominio, achados)
    return achados


def _termos(nome):
    """Variações do nome para a busca: as 3, 2 e 1 primeiras palavras que não são genéricas."""
    base = re.split(r"\s[-|–/]\s|[|(/]", nome or "")[0]
    ps = [p for p in _norm(base).split() if p not in RUIDO and len(p) > 1]
    termos = []
    for n in (3, 2, 1):
        t = " ".join(ps[:n])
        if t and t not in termos and (n > 1 or len(t) >= 4):
            termos.append(t)
    return termos


def pelo_nome(nome, uf):
    """Candidatos pela busca pública da Casa dos Dados (razão social, nome fantasia e nome de sócio)."""
    vistos = []
    for t in _termos(nome):
        for socio in (False, True):
            try:
                r = _json("https://api.casadosdados.com.br/v5/public/cnpj/pesquisa", {
                    "busca_textual": [{"texto": [t], "tipo_busca": "radical", "razao_social": not socio,
                                       "nome_fantasia": not socio, "nome_socio": socio}],
                    "uf": [uf.lower()], "situacao_cadastral": ["ATIVA"], "limite": 8, "pagina": 1})
            except Exception:
                return vistos
            time.sleep(0.8)
            for c in r.get("cnpjs", []):
                if c["cnpj"] not in vistos:
                    vistos.append(c["cnpj"])
            if len(vistos) >= 4:
                return vistos[:6]
    return vistos[:6]


# ── dados da Receita ────────────────────────────────────────────────────────

def dados(cnpj):
    c = _dig(cnpj)
    em_cache = _cache_get("cnpj:" + c)
    if em_cache is not None:
        return em_cache
    for url in (f"https://brasilapi.com.br/api/cnpj/v1/{c}", f"https://minhareceita.org/{c}"):
        try:
            d = _json(url)
            if d.get("cnpj"):
                _cache_set("cnpj:" + c, d)
                time.sleep(0.4)
                return d
        except Exception:
            time.sleep(1)
    return None


EMPRESARIAL = set("""comercio comercial servicos servico representacoes representacao industria distribuidora
distribuicao veiculos motos auto ltda eireli me epp sa transportes construcoes consultoria clinica
estetica beleza moda confeccoes alimentos restaurante loja""".split())


def telefone_fmt(t):
    t = _dig(t)
    if t.startswith("55") and len(t) in (12, 13):
        t = t[2:]
    if len(t) == 10 and t[2] in "6789":
        t = t[:2] + "9" + t[2:]      # celular cadastrado antes do nono dígito
    if len(t) == 11:
        return f"({t[:2]}) {t[2:7]}-{t[7:]}"
    if len(t) == 10:
        return f"({t[:2]}) {t[2:6]}-{t[6:]}"
    return t


def _primeiro_nome(nome):
    p = _norm(nome).split()
    return p[0].title() if p else ""


def resumir(d):
    """Só o que serve para qualificar e personalizar."""
    hoje = dt.date.today()
    try:
        anos = hoje.year - int(d.get("data_inicio_atividade", "")[:4])
    except ValueError:
        anos = None
    socios = [{"nome": s.get("nome_socio", "").title(), "cargo": s.get("qualificacao_socio", ""),
               "desde": s.get("data_entrada_sociedade", "")} for s in d.get("qsa") or []]
    mei = bool(d.get("opcao_pelo_mei"))
    natureza = d.get("natureza_juridica", "") or ""
    # MEI e empresário individual não têm quadro de sócios: o dono é a pessoa da razão social
    dono = ""
    adm = [s for s in socios if "administrador" in s["cargo"].lower()]
    if len(adm) == 1:
        dono = adm[0]["nome"]
    elif len(socios) == 1:
        dono = socios[0]["nome"]
    elif not socios and ("individual" in natureza.lower() or mei):
        pessoa = re.sub(r"[\d.\-/]+", " ", d.get("razao_social", "")).strip()
        # "MARIA DA SILVA 0123..." é gente; "I. F. DA SILVA COMERCIO DE VEICULOS" é firma
        palavras = _norm(pessoa).split()
        if palavras and not (set(palavras) & EMPRESARIAL) and min(len(x) for x in palavras) > 1:
            dono = re.sub(r"\s+", " ", pessoa).title()
    return {
        "cnpj": formatar(d["cnpj"]), "razao_social": d.get("razao_social", ""),
        "nome_fantasia": d.get("nome_fantasia", ""), "situacao": d.get("descricao_situacao_cadastral", ""),
        "abertura": d.get("data_inicio_atividade", ""), "anos_de_empresa": anos,
        "porte": d.get("porte", ""), "mei": mei, "natureza_juridica": natureza,
        "filial": str(d.get("identificador_matriz_filial", "1")) == "2",
        "atividade": d.get("cnae_fiscal_descricao", ""), "cnae": str(d.get("cnae_fiscal", "")),
        "cidade": f"{(d.get('municipio') or '').title()}, {d.get('uf', '')}",
        "socios": socios[:6], "dono": dono, "dono_primeiro_nome": _primeiro_nome(dono),
        "varios_socios_adm": len(adm) > 1,
        "telefones_receita": [telefone_fmt(t) for t in (d.get("ddd_telefone_1"), d.get("ddd_telefone_2"))
                              if len(_dig(t)) >= 10 and _dig(t).strip("0")],
        "email_receita": (d.get("email") or "").lower(),
        "obs_email": "O e-mail da Receita costuma ser do contador: não usar como contato da empresa." if d.get("email") else "",
    }


# ── conferência ─────────────────────────────────────────────────────────────

def _cep(endereco):
    m = re.search(r"\b(\d{5})-?(\d{3})\b", endereco or "")
    return m.group(1) + m.group(2) if m else ""


def conferir(d, cidade, telefone, endereco):
    """Sinais de que este CNPJ é desta empresa (e não um homônimo)."""
    sinais = []
    tel = _dig(telefone)[-8:]
    tels = {_dig(d.get("ddd_telefone_1"))[-8:], _dig(d.get("ddd_telefone_2"))[-8:]} - {""}
    if tel and tel in tels:
        sinais.append("telefone igual ao do Maps")
    cep = _cep(endereco)
    if cep and cep == _dig(d.get("cep")):
        sinais.append("CEP igual ao do Maps")
    end = _norm(endereco)
    num = _dig(d.get("numero"))
    rua = [p for p in _norm(d.get("logradouro")).split() if len(p) > 3]
    if num and rua and re.search(rf"\b{num}\b", end) and sum(p in end for p in rua) >= max(1, len(rua) // 2):
        sinais.append("endereço igual ao do Maps")
    mesma_cidade = _norm(d.get("municipio")) == _norm((cidade or "").split(",")[0])
    return sinais, mesma_cidade


# Palavras da categoria do Maps -> raízes que a atividade (CNAE) precisa ter
RAMOS = [
    (("beleza", "estetica", "salao", "barbearia", "sobrancelha", "cabelo", "trancas", "spa", "unhas", "depilacao"),
     ("beleza", "estet", "cabel", "manicur", "cosmet", "depil", "massag", "barb", "higiene", "dermat", "medic", "saude")),
    (("odontologia", "dentista"), ("odont",)),
    (("veiculos", "carros", "automoveis", "concessionaria", "seminovos", "motos", "motocicletas"),
     ("veicul", "automo", "motoc", "camionet", "utilit")),
    (("roupas", "moda", "calcados", "boutique", "infantil"), ("vestu", "roupa", "confec", "calcad", "acessor", "tecid")),
    (("restaurante", "hamburgueria", "pizzaria", "doceria", "lanchonete", "padaria", "confeitaria"),
     ("aliment", "restaur", "lanch", "refei", "pizz", "doce", "confeit", "padar", "bebid")),
    (("otica",), ("otic", "optic")),
    (("moveis", "eletrodomesticos", "colchoes"), ("movei", "mobil", "eletrodom", "domestic", "colch")),
    (("imobiliaria", "imoveis", "corretor"), ("imov", "imobil", "corret")),
    (("escola", "idiomas", "ingles", "colegio", "curso"), ("ensino", "educa", "idioma", "escola", "curso", "creche")),
]


def ramo_bate(categoria, d):
    """None = não dá para dizer; True/False = a atividade na Receita é (ou não) do ramo do Maps."""
    cat = set(_norm(categoria).split())
    raizes = [r for chaves, rs in RAMOS if cat & set(chaves) for r in rs]
    if not raizes:
        return None
    atividades = _norm(" ".join([d.get("cnae_fiscal_descricao") or ""] +
                                [c.get("descricao", "") for c in d.get("cnaes_secundarios") or []]))
    return any(r in atividades for r in raizes)


def _nome_bate(nome, d):
    """Alguma palavra própria do nome do Maps aparece na razão social ou no nome fantasia."""
    proprias = {p for p in _norm(nome).split() if p not in RUIDO and len(p) > 2}
    receita = set(_norm(f"{d.get('razao_social', '')} {d.get('nome_fantasia', '')}").split())
    return bool(proprias & receita)


def _avaliar(candidatos, forte, nome, cidade, telefone, endereco, categoria=""):
    melhor = None
    for c, origem in candidatos[:6]:
        d = dados(c)
        if not d:
            continue
        if forte and str(d.get("cnae_fiscal", "")).startswith(CNAE_TERCEIRO):
            continue  # CNPJ da agência ou do desenvolvedor do site, não do cliente
        if (d.get("descricao_situacao_cadastral") or "").upper() not in ("ATIVA", ""):
            continue
        sinais, mesma_cidade = conferir(d, cidade, telefone, endereco)
        if sinais:
            status, pontos = "confirmado", 3 + len(sinais)
        elif forte and mesma_cidade:
            status, pontos, sinais = "confirmado", 3, [f"{origem} e mesma cidade"]
        elif forte and _nome_bate(nome, d):
            status, pontos, sinais = "outra_unidade", 2, [f"{origem}, mas a sede é em {d.get('municipio', '').title()}"]
        elif forte:
            continue  # outra cidade e outro nome: plataforma ou hospedagem que registrou o site
        elif mesma_cidade and _nome_bate(nome, d) and ramo_bate(f"{categoria} {nome}", d) is not False:
            status, pontos, sinais = "a_confirmar", 1, ["nome, cidade e ramo batem; telefone e endereço não"]
        else:
            continue
        if not melhor or pontos > melhor[0]:
            melhor = (pontos, status, origem, sinais, d)
        if pontos >= 4:
            break
    return melhor


def identificar(nome, cidade, telefone="", endereco="", site="", cnpjs_site=None, categoria=""):
    """Acha e confere o CNPJ de um lead. Devolve o bloco 'receita' da ficha.
    cnpjs_site: os que o pesquisa.site_info já achou (None = abrir o site aqui)."""
    uf = (cidade or "").split(",")[-1].strip()
    fortes = [(c, "site da empresa") for c in (do_site(site) if cnpjs_site is None else cnpjs_site)]
    for c in do_dominio(site):
        if c not in [x for x, _ in fortes]:
            fortes.append((c, "registro do domínio"))
    melhor = _avaliar(fortes, True, nome, cidade, telefone, endereco, categoria)
    procurado = {o for _, o in fortes}
    if (not melhor or melhor[1] != "confirmado") and uf:
        procurado.add("busca pelo nome")
        pelo = _avaliar([(c, "busca pelo nome") for c in pelo_nome(nome, uf)], False, nome, cidade, telefone,
                        endereco, categoria)
        if pelo and (not melhor or pelo[0] > melhor[0]):
            melhor = pelo
    if not melhor:
        return {"status": "nao_achado", "procurado_em": sorted(procurado)}
    _, status, origem, sinais, d = melhor
    return {"status": status, "origem": origem, "como_conferiu": sinais, **resumir(d)}


def para_planilha(rec):
    """Colunas da planilha: CNPJ, Dono e Empresa na Receita."""
    rec = rec or {}
    st = rec.get("status", "")
    if st in ("", "nao_achado"):
        return {"CNPJ": "não achado" if st else "", "Dono": "", "Empresa na Receita": ""}
    rotulo = {"confirmado": "", "outra_unidade": " (outra unidade)", "a_confirmar": " (a confirmar)"}[st]
    dono = rec.get("dono", "")
    if rec.get("varios_socios_adm"):
        dono = "; ".join(s["nome"] for s in rec.get("socios", []) if "administrador" in s["cargo"].lower())
    porte = "MEI" if rec.get("mei") else rec.get("porte", "").title()
    anos = rec.get("anos_de_empresa")
    idade = "" if anos is None else "menos de 1 ano" if anos < 1 else "1 ano" if anos == 1 else f"{anos} anos"
    return {"CNPJ": rec["cnpj"] + rotulo,
            "Dono": dono + (rotulo if dono else ""),
            "Empresa na Receita": " · ".join(x for x in (
                porte, idade, rec.get("atividade", "")[:60]) if x)}


if __name__ == "__main__":  # teste rápido: py cnpj.py "Nome" "Cidade, UF" "(91) 9999-9999" "endereço" "https://site"
    import sys
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(identificar(*sys.argv[1:]), ensure_ascii=False, indent=1))
