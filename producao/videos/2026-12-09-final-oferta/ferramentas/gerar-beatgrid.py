# Gera beatgrid.json e beatgrid.md a partir de uma fonte só, e confere se cada fala cabe na sua janela.
# Uso: python ferramentas/gerar-beatgrid.py   (rodar de dentro de vsl/)
import json

BPM, BEATS_PER_BAR, BARS = 120, 4, 22
B = 60 / BPM                      # 0,5s por batida
LENGTH = BARS * BEATS_PER_BAR * B + 1  # 45s (1s de cauda)
VO_REAL = {"s1": 2.654, "s2": 2.533, "s3": 2.595, "s4": 2.360, "s5": 3.118, "s6": 3.028, "s7": 7.926, "s7b": 1.852, "s8": 1.962, "s5b": 0}  # segundos dos locucao/f1-8.wav tratados
WPS = 3.2                          # palavras faladas por segundo: locução de anúncio rápida em pt-BR, como a referência

grid = {
    "title": "Pixel · VSL · oferta R$299 para os 10 primeiros",
    "bpm": BPM, "bars": BARS, "maxLength": 45, "beatsPerBar": BEATS_PER_BAR, "tail": 1, "length": LENGTH,
    "vibe": "clean minimal SaaS explainer", "key": "livre",
    "signature": "o R$499 é riscado e o R$299 carimba em dourado no 'por' da fala",
    "cues": {"preco": "B62.1", "vagas": "B76", "cta": "B83"},
    "sections": [
        {"name": "dor", "from": "B0", "to": "B12", "energy": 0.6},
        {"name": "solucao", "from": "B12", "to": "B24", "energy": 0.7},
        {"name": "prova", "from": "B24", "to": "B59", "energy": 0.8},
        {"name": "oferta", "from": "B59", "to": "B83", "energy": 0.9},
        {"name": "cta", "from": "B83", "to": "B88", "energy": 0.6},
    ],
    # fala: texto como deve ser falado (números por extenso) para medir a duração
    "shots": [
        {"id": "s1", "from": "B0", "to": "B6",
         "vo": "Precisa postar vídeo para vender, mas não gosta de gravar?",
         "screen": "quadro 0 já cheio: 'NÃO GOSTA' em preto e 'DE GRAVAR?' em dourado; atrás, a câmera frontal aberta com o botão REC",
         "motion": "texto já presente no quadro 0; REC pisca duas vezes no tempo, treme e encolhe até sumir (B4); câmera 3D inclina levemente",
         "sound": "bip do REC, pop quando some"},
        {"id": "s2", "from": "B6", "to": "B12",
         "vo": "Editor cobra caro, demora e ainda te faz gravar.",
         "screen": "cartão de orçamento 'Edição de vídeo' com valor borrado; calendário com dias passando; 'CARO.' e 'DEMORA.' batem por cima",
         "motion": "'CARO.' carimba em B7, 'DEMORA.' em B8.5; dias do calendário viram um por meia batida; whip para a esquerda em B11.5",
         "sound": "dois carimbos secos, ticks no calendário, whoosh na saída"},
        {"id": "s3", "from": "B12", "to": "B18",
         "vo": "Na Pixel, você manda sua logo, fotos e o que quer vender.",
         "screen": "conversa de WhatsApp com a Pixel; chegam 'logo.png', 3 fotos em grade e a mensagem 'quero divulgar a promoção'; texto 'VOCÊ MANDA.'",
         "motion": "bolhas entram junto com cada palavra da fala (logo B13.5, fotos B14.62, mensagem B15.75); câmera 3D desliza descendo a conversa",
         "sound": "pop do WhatsApp em cada bolha, digitação curta antes da mensagem"},
        {"id": "s4", "from": "B18", "to": "B24",
         "vo": "E a gente monta o vídeo inteiro em motion design.",
         "screen": "timeline da Pixel em 3D: faixas ROTEIRO · CENAS · TEXTO · TRILHA; agulha correndo; 'A GENTE MONTA.'; barra 'renderizando' até 100%",
         "motion": "faixas se preenchem uma por batida (B18.75, B19.5, B20.25, B21) com os blocos dourados; câmera recua e mostra a timeline inteira; barra enche B21.75 a B23.25",
         "sound": "ticks em cada faixa, cliques do cursor, ding no 100%"},
        {"id": "s5", "from": "B24", "to": "B34",
         "vo": "Olha o que sai pra imobiliária, clínica, loja e curso.",
         "screen": "4 cartões com vídeos reais do portfólio tocando (Vila Equinócio, Fisio em Casa, Maré, Pororoca), cada um com etiqueta: IMÓVEIS, SAÚDE, LOJA, CURSOS; no fim os 4 juntos em grade",
         "motion": "um cartão entra com giro 3D junto com cada nicho falado (B24.88, B26.19, B27.5, B28.81); em B30.12 recuam para a grade 2x2 e seguram até B34 (2s de grade)",
         "sound": "whoosh em cada cartão"},
        {"id": "s5b", "from": "B34", "to": "B52",
         "vo": "",
         "screen": "celular no centro mostrando mais 3 vídeos, um por vez (3s cada): Mapa no Topo, Ateliê Maré, Pixel Media; título no topo: Google. / Social media. / Tráfego.",
         "motion": "whip da grade para o celular em B34; cada vídeo novo entra empurrando o anterior (B40, B46) com punch no celular; celular gira de leve em 3D",
         "sound": "whoosh em cada troca, sem fala"},
        {"id": "s6", "from": "B52", "to": "B59",
         "vo": "Editado com inteligência artificial e dirigido por humanos.",
         "screen": "'EDITADO COM IA.' e 'DIRIGIDO POR HUMANOS.' (dourado em HUMANOS); checklist roteiro ✓ cenas ✓ revisão ✓",
         "motion": "linhas entram palavra por palavra no tempo da fala; checks em cascata B56.67, B57.25, B57.83",
         "sound": "pop em cada check"},
        {"id": "s7", "from": "B59", "to": "B76",
         "vo": "De quatrocentos e noventa e nove por duzentos e noventa e nove reais. Cinco vídeos em motion design, prontos em três dias úteis. Menos de sessenta reais por vídeo.",
         "screen": "fundo off-white; cartão de entrega 'Pixel · 5 vídeos' enche e vira R$499; faixa preta 'OFERTA DE LANÇAMENTO' no topo do cartão; o R$499 é riscado, encolhe e fica cinza, e o R$299 carimba grande em dourado; itens ✓ 5 vídeos em motion design ✓ pronto em 3 dias úteis ✓ 1 ajuste por vídeo; 'R$59,80 por vídeo'; 'em até 3x no cartão' (sem valor de parcela)",
         "motion": "barra enche B59 a B59.6; R$499 aparece em B59.6; traço risca o R$499 e R$299 carimba em B62.1 (no 'por', cue preco); faixa OFERTA cai em B62.6; itens em wipe B65.5, B68.9, B70.5; 'R$59,80 por vídeo' sobe em B72; parcelamento em B74",
         "sound": "ding no 100%, risco seco no traço, impacto no R$299, pop em cada item"},
        {"id": "s7b", "from": "B76", "to": "B83",
         "vo": "Mas é só para os dez primeiros clientes.",
         "screen": "tela nova: 'Só para os' + '10 primeiros' (dourado) + 'clientes' no topo; embaixo, grade 5x2 de quadradinhos no formato do pixel da marca, contorno cinza, e o número 10 grande ao lado; nenhum aparece como vendido",
         "motion": "o cartão sai para cima em B76; título palavra por palavra no tempo da fala (B76.2); os 10 pixels acendem em dourado um por meia batida de B77.5 a B82; punch na grade em B82",
         "sound": "tick grave em cada pixel, hit no décimo"},
        {"id": "s8", "from": "B83", "to": "B88",
         "vo": "Toca no botão e garante a sua vaga no WhatsApp.",
         "screen": "cartão volta: R$499 riscado pequeno + R$299 dourado; 'oferta para os 10 primeiros' acima do botão; botão 'Chama no WhatsApp' dourado com ícone; logo da Pixel acima",
         "motion": "cartão sobe em B83; botão vira com flip em B83.6; logo entra em B84; cursor entra e clica em B85.5, botão afunda; último segundo parado para servir de capa",
         "sound": "click no botão, brilho curto no sweep"},
    ],
    "sfx": [],
}

def beat(s): return float(s.lstrip("B"))
def ts(b):
    t = b * B
    return f"0:{t:05.2f}"

problems = []
for s in grid["shots"]:
    need = VO_REAL[s["id"]]
    window = (beat(s["to"]) - beat(s["from"])) * B
    s["voSeconds"] = round(need, 2)
    if need > window:
        problems.append(f"{s['id']}: fala de {need:.1f}s não cabe em {window:.1f}s")

json.dump(grid, open("beatgrid.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)

L = [f"# Beat grid: {grid['title']}", "",
     f"**{LENGTH:.0f}s** · 9:16 1080x1920 · {BPM} BPM, {BARS} compassos de 4 (1 batida = {B}s, 1 compasso = {B*4:.0f}s) · {grid['vibe']}", "",
     f"**Momento assinatura:** {grid['signature']}", "",
     "| # | tempo | batidas | fala (duração real) | na tela | movimento | som |", "|---|---|---|---|---|---|---|"]
for i, s in enumerate(grid["shots"], 1):
    a, b = beat(s["from"]), beat(s["to"])
    L.append(f"| {i} | {ts(a)} a {ts(b)} ({(b-a)*B:.1f}s) | {s['from']} a {s['to']} | \"{s['vo']}\" ({s['voSeconds']}s) | {s['screen']} | {s['motion']} | {s['sound']} |")
L += ["", "**Blocos:** " + " · ".join(f"{x['name']} {ts(beat(x['from']))}-{ts(beat(x['to']))}" for x in grid["sections"]),
      "", f"**Marcas:** preço {ts(beat(grid['cues']['preco']))} · CTA {ts(beat(grid['cues']['cta']))}"]
open("beatgrid.md", "w", encoding="utf-8").write("\n".join(L) + "\n")

print("\n".join(problems) if problems else "todas as falas cabem")
