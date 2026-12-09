"""Busca anúncios ativos na Biblioteca de Anúncios da Meta usando o facebook-ads-library-mcp
(mesmo renderizador e parser do MCP), com um navegador só para várias buscas.

Roda com o Python do venv do MCP:
    C:/Users/aalfa/.pixel-media/venv-fbads/Scripts/python.exe anuncios_fb.py consultas.json saida.json
consultas.json: ["RT Veículos", "Suelem Lago Hair", ...]
saida.json: {"RT Veículos": {"ads": [...]} | {"erro": "..."}, ...}
3º argumento opcional: "inactive" para os anúncios que já pararam de rodar.
"""
import asyncio, json, re, sys
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent / "facebook-ads-library-mcp"))
from facebook_ads_mcp_complete import _parse_ad_library_markdown, AD_LIBRARY_BASE  # noqa: E402
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode  # noqa: E402


STATUS = "active"   # 3º argumento: "inactive" busca os anúncios que já pararam


def url_de(q):
    # frase exata: a busca solta por "RT Veículos" traz ~300 anúncios de qualquer revenda
    p = {"active_status": STATUS, "ad_type": "all", "country": "BR", "media_type": "all",
         "search_type": "keyword_exact_phrase", "q": f'"{q}"'}
    return AD_LIBRARY_BASE + "?" + "&".join(f"{k}={quote(str(v))}" for k, v in p.items())


MESES_PT = {"jan": "Jan", "fev": "Feb", "mar": "Mar", "abr": "Apr", "mai": "May", "jun": "Jun",
            "jul": "Jul", "ago": "Aug", "set": "Sep", "out": "Oct", "nov": "Nov", "dez": "Dec"}
CTA_PT = {"Saiba mais": "Learn more", "Enviar mensagem do WhatsApp": "Send WhatsApp message",
          "Enviar mensagem": "Send message", "Comprar agora": "Shop now", "Cadastre-se": "Sign up",
          "Reservar agora": "Book now", "Fale conosco": "Contact us", "Obter oferta": "Get offer",
          "Solicitar orçamento": "Get quote", "Ligar agora": "Call now", "Ver cardápio": "See menu",
          "Pedir agora": "Order now", "Candidatar-se agora": "Apply now", "Baixar": "Download",
          "Assistir mais": "Watch more", "Inscrever-se": "Subscribe", "Abrir link": "Open link",
          "Como chegar": "Get directions", "Seguir página": "Follow page", "Instalar agora": "Install now"}


DEBUG = ""


def periodos(md):
    """Períodos de veiculação dos anúncios inativos ("15 de set de 2026 - 30 de out de 2026"), em ISO."""
    rx = r"(\d{1,2}) de (\w{3})\.? de (\d{4})\s*(?:[-–]|a)\s*(\d{1,2}) de (\w{3})\.? de (\d{4})"
    rx_en = r"(\w{3}) (\d{1,2}), (\d{4})\s*[-–]\s*(\w{3}) (\d{1,2}), (\d{4})"
    num = {m: i for i, m in enumerate("jan fev mar abr mai jun jul ago set out nov dez".split(), 1)}
    num_en = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}
    saida = []
    for d1, m1, a1, d2, m2, a2 in re.findall(rx, md):
        if m1.lower() in num and m2.lower() in num:
            saida.append([f"{a1}-{num[m1.lower()]:02d}-{int(d1):02d}", f"{a2}-{num[m2.lower()]:02d}-{int(d2):02d}"])
    for m1, d1, a1, m2, d2, a2 in re.findall(rx_en, md):
        if m1.lower() in num_en and m2.lower() in num_en:
            saida.append([f"{a1}-{num_en[m1.lower()]:02d}-{int(d1):02d}", f"{a2}-{num_en[m2.lower()]:02d}-{int(d2):02d}"])
    return saida


def pt_para_en(md):
    """A Biblioteca abre em português neste PC; o parser do MCP lê os marcadores em inglês."""
    md = md.replace("Identificação da biblioteca:", "Library ID:").replace("**Patrocinado**", "**Sponsored**")
    md = re.sub(r"\nAtivo\n", "\nActive\n", md)
    md = re.sub(r"\nInativo\n", "\nInactive\n", md)
    md = re.sub(r"Veiculação iniciada em (\d{1,2}) de (\w{3}) de (\d{4})",
                lambda m: f"Started running on {MESES_PT.get(m.group(2).lower(), m.group(2))} {m.group(1)}, {m.group(3)}", md)
    md = re.sub(r"\*\*(\d+)\s+anúncios?\*\*\s+usam? esse criativo", r"**\1 ads** use this creative", md)
    for pt, en in CTA_PT.items():
        md = re.sub(r"(\s)" + re.escape(pt) + r"(\s+\]\(https://l\.facebook\.com)", r"\1" + en + r"\2", md)
    return md


async def rodar(consultas):
    bc = BrowserConfig(headless=True, browser_type="chromium", viewport_width=1400, viewport_height=1600)
    js = ("await new Promise(r=>setTimeout(r,5000));"
          "window.scrollTo(0, document.body.scrollHeight);await new Promise(r=>setTimeout(r,2500));")
    cfg = CrawlerRunConfig(cache_mode=CacheMode.BYPASS, delay_before_return_html=3, page_timeout=90000, js_code=[js])
    saida = {}
    async with AsyncWebCrawler(config=bc) as crawler:
        for q in consultas:
            try:
                r = await crawler.arun(url=url_de(q), config=cfg)
                md = r.markdown.raw_markdown if hasattr(r.markdown, "raw_markdown") else str(r.markdown)
                md = pt_para_en(md or "")
                ads = _parse_ad_library_markdown(md)
                for a in ads:  # o parser corta o texto no CTA em inglês; devolve o botão em português
                    a["cta"] = next((pt for pt, en in CTA_PT.items() if en == a.get("cta")), a.get("cta"))
                vazio = bool(re.search(r"(Nenhum anúncio|No ads match|~?0 resultados|~?0 results)", md))
                saida[q] = {"ads": ads, "url": url_de(q), "sem_resultado": vazio and not ads,
                            "periodos": periodos(md)}
                if DEBUG:
                    Path(DEBUG).write_text(md, encoding="utf-8")
            except Exception as e:  # rede, timeout
                saida[q] = {"erro": str(e)[:200], "url": url_de(q)}
            await asyncio.sleep(2)
    return saida


if __name__ == "__main__":
    consultas = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if len(sys.argv) > 3 and sys.argv[3] in ("active", "inactive", "all"):
        STATUS = sys.argv[3]
    if len(sys.argv) > 4:
        DEBUG = sys.argv[4]
    res = asyncio.run(rodar(consultas))
    Path(sys.argv[2]).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
