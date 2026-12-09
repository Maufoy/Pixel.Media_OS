"""Lê os leads do Vendômetro na planilha e devolve os documentos para a Central.

Uso:  python -I quiz-natal/importar-leads.py [--testes] [--saida PASTA]

Imprime um JSON com a lista de documentos da coleção "quiz" da Central
Pixel Media: [{"id": <ID do evento>, "data": {...}}]. Quem importa (Claude,
na tarefa agendada) grava só os ids que ainda não existem na coleção, para
não apagar a etapa e as anotações que você já fez no funil.

O token de leitura fica em quiz-natal/.token-leitura (não publique esse arquivo).
"""
import json
import os
import sys
import urllib.parse
import urllib.request

URL = "https://script.google.com/macros/s/AKfycbx16p12iCrn-ywwHOpuiqEHN2qwm5k5cXeWqYJLSm0izM0euAdq_d3GqoUCRBdW9Qs6rg/exec"
AQUI = os.path.dirname(os.path.abspath(__file__))
PERGUNTAS = ["Maior problema", "Como te encontram", "Tempo de resposta", "De 10, quantos compram",
             "Fotos e vídeos", "Quem cuida do Instagram", "Verba mensal"]
ORIGEM = ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term"]


def main():
    token = open(os.path.join(AQUI, ".token-leitura"), encoding="utf-8").read().strip()
    qs = {"token": token}
    if "--testes" in sys.argv:
        qs["testes"] = "1"
    with urllib.request.urlopen(URL + "?" + urllib.parse.urlencode(qs), timeout=60) as r:
        dados = json.loads(r.read().decode("utf-8"))
    if not dados.get("ok"):
        raise SystemExit("A planilha não respondeu com os leads: " + json.dumps(dados)[:200])
    docs = []
    for l in dados["leads"]:
        nota = l.get("Nota")
        try:
            nota = int(nota)
        except (TypeError, ValueError):
            nota = 0
        docs.append({
            "id": str(l["ID do evento"]),
            "data": {
                "nome": str(l.get("Nome", "")).strip(),
                "email": str(l.get("E-mail", "")).strip().lower(),
                "whatsapp": "".join(ch for ch in str(l.get("WhatsApp", "")) if ch.isdigit()),
                "instagram": str(l.get("Instagram", "")).strip(),
                "nicho": str(l.get("Nicho", "")).strip(),
                "nota": nota,
                "faixa": str(l.get("Faixa", "")).strip(),
                "respostas": {k: str(l.get(k, "")) for k in PERGUNTAS},
                "origem": {k: str(l.get(k, "")) for k in ORIGEM if l.get(k)},
                "chegouEm": str(l.get("Data", "")),
                "teste": str(l.get("Teste", "")) == "sim",
                "etapa": 1, "perdido": False, "motivo": "", "obs": "", "proximoPasso": "", "ultimoContato": "",
                "importadoEm": __import__("time").time() * 1000,
            },
        })
    # --saida PASTA: grava um arquivo por lead (<id>.json, só os campos) e imprime os ids
    if "--saida" in sys.argv:
        pasta = sys.argv[sys.argv.index("--saida") + 1]
        os.makedirs(pasta, exist_ok=True)
        for f in os.listdir(pasta):
            if f.endswith(".json"):
                os.remove(os.path.join(pasta, f))
        for d in docs:
            with open(os.path.join(pasta, d["id"] + ".json"), "w", encoding="utf-8") as fh:
                json.dump(d["data"], fh, ensure_ascii=True)
        print(json.dumps({"pasta": os.path.abspath(pasta), "ids": [d["id"] for d in docs]}))
        return
    # ASCII puro: o terminal do Windows não estraga os acentos
    print(json.dumps(docs, ensure_ascii=True))


if __name__ == "__main__":
    main()
