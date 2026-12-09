# Gera o beatgrid dos 3 anúncios da Série por nicho (clinica, loja, imobiliaria), um por pasta.
# Mesma estrutura nos três: só mudam a abertura, o ramo falado e o vídeo.
# Uso: python ferramentas/gerar-beatgrid.py   (rodar de dentro de serie-nicho/)
import json, os

BPM, BEATS_PER_BAR, BARS = 120, 4, 8
B = 60 / BPM
LENGTH = BARS * BEATS_PER_BAR * B + 1  # 17s (1s parado no fim = capa)
WPS = 3.5  # ritmo medido da voz clonada tratada
# shortcut: duração estimada por palavras; troca pelos segundos reais depois de gravar a voz
def est(txt): return round(len(txt.split()) / WPS, 2)
# durações reais das falas tratadas (locucao/*.wav)
REAL = {"abre-clinica": 1.92, "abre-loja": 2.23, "abre-imobiliaria": 2.05, "olha-clinica": 2.31, "olha-loja": 2.34,
        "olha-imobiliaria": 2.64, "oferta": 5.01, "cta": 0.75}

RAMOS = {
    "clinica": {"titulo": "Pixel · Série por nicho · Clínica", "abre": "Tem clínica e não tem tempo de gravar vídeo?", "tela": "Tem <gold>clínica?</gold>",
                "ramo": "clínica", "video": "Fisio em Casa, 20s a 26s do original: plano de tratamento, quiropraxia, RPG, pilates, dry needling"},
    "loja": {"titulo": "Pixel · Série por nicho · Loja", "abre": "Tem loja e só tem as fotos dos produtos?", "tela": "Tem <gold>loja?</gold>",
             "ramo": "loja", "video": "Maré Cosméticos, 5s a 11s do original: logo 'Seja uma revendedora' e 'kit completo' com os produtos"},
    "imobiliaria": {"titulo": "Pixel · Série por nicho · Imobiliária", "abre": "Tem imóvel pra vender e nenhum vídeo dele?", "tela": "Tem <gold>imóvel?</gold>",
                    "ramo": "imobiliária", "video": "Vila Equinócio, 28s a 34s do original: página do imóvel no celular, simulação e gráfico 'Seu patrimônio'"},
}
OFERTA = "Cinco vídeos em motion design por quatrocentos e noventa e nove reais, prontos em três dias úteis."

def beat(s): return float(s.lstrip("B"))
def ts(b): return f"0:{b * B:05.2f}"

for slug, r in RAMOS.items():
    fala2 = f"Olha o vídeo que sai pra {r['ramo']}, sem você gravar nada."
    grid = {
        "title": r["titulo"], "bpm": BPM, "bars": BARS, "maxLength": 17, "beatsPerBar": BEATS_PER_BAR, "tail": 1, "length": LENGTH,
        "vibe": "groove brasileiro: violão nylon em levada de bossa sobre house orgânico", "key": "livre",
        "rebuiltFromRealData": "anúncio de um nicho só: o material real é um vídeo do portfólio, mostrado 6s num cartão grande (formato aprovado nos styleframes)",
        "signature": "a pergunta gigante sai da frente e o vídeo do ramo sobe num cartão grande, com impacto",
        "cues": {"video": "B6", "preco": "B21.5", "cta": "B29"},
        "sections": [
            {"name": "abertura", "from": "B0", "to": "B6", "energy": 0.8},
            {"name": "video", "from": "B6", "to": "B18", "energy": 0.8},
            {"name": "oferta", "from": "B18", "to": "B29", "energy": 0.8},
            {"name": "cta", "from": "B29", "to": "B32", "energy": 0.6},
        ],
        "shots": [
            {"id": "s1", "from": "B0", "to": "B6", "vo": r["abre"],
             "screen": f"quadro 0 já cheio: '{r['tela']}' em texto gigante; fundo escuro da Pixel com grade fina e grão, filete dourado",
             "motion": "texto presente no quadro 0 com punch na batida; câmera aproxima devagar",
             "sound": "impacto grave no quadro 0, riser curto entrando em B6"},
            {"id": "s2", "from": "B6", "to": "B18", "vo": fala2,
             "screen": f"o vídeo vem para a frente num cartão grande e nítido: {r['video']}; no topo 'Olha o que sai.'",
             "motion": "em B6 (cue video) a pergunta voa para trás, o cartão do vídeo sobe nítido com impacto de trailer; 6s inteiros de vídeo, com pulsos leves na batida",
             "sound": "impacto de trailer em B6, whoosh na saída em B18"},
            {"id": "s3", "from": "B18", "to": "B29", "vo": OFERTA,
             "screen": "cartão de oferta: '5 vídeos em motion design', R$499, 'menos de R$100 por vídeo', 'prontos em 3 dias úteis', 'em até 3x no cartão'",
             "motion": "o vídeo encolhe e vira o cartão em B18; R$499 carimba junto com a fala (cue preco, ajustar ao tempo real da voz); itens entram acompanhando a fala",
             "sound": "riser e impacto grave no preço, pop em cada item"},
            {"id": "s4", "from": "B29", "to": "B32", "vo": "Chama no WhatsApp.",
             "screen": "botão dourado 'Chama no WhatsApp' no cartão; logo da Pixel acima",
             "motion": "botão entra com flip em B29; cursor clica em B30.5; último 1s parado (capa)",
             "sound": "pop no botão, click"},
        ],
        "sfx": [],
    }
    problems = []
    for s in grid["shots"]:
        s["voSeconds"] = REAL[{"s1": "abre-" + slug, "s2": "olha-" + slug, "s3": "oferta", "s4": "cta"}[s["id"]]]
        win = (beat(s["to"]) - beat(s["from"])) * B
        if s["voSeconds"] > win: problems.append(f"{slug}/{s['id']}: fala de {s['voSeconds']}s não cabe em {win}s")
    os.makedirs(slug, exist_ok=True)
    json.dump(grid, open(f"{slug}/beatgrid.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    L = [f"# Beat grid: {grid['title']}", "", f"**{LENGTH:.0f}s** · 9:16 · {BPM} BPM, {BARS} compassos + 1s de cauda · {grid['vibe']}", "",
         f"**Momento assinatura:** {grid['signature']}", "",
         "| # | tempo | batidas | fala (duração real) | na tela | movimento | som |", "|---|---|---|---|---|---|---|"]
    for i, s in enumerate(grid["shots"], 1):
        a, b = beat(s["from"]), beat(s["to"])
        L.append(f"| {i} | {ts(a)} a {ts(b)} ({(b-a)*B:.1f}s) | {s['from']} a {s['to']} | \"{s['vo']}\" ({s['voSeconds']}s) | {s['screen']} | {s['motion']} | {s['sound']} |")
    open(f"{slug}/beatgrid.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(slug, "ok" if not problems else problems)
