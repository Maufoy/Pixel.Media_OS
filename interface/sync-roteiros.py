"""Leva o texto dos roteiros para a Central (campo roteiroTexto de cada post do calendário).

Uso: python sync-roteiros.py <pasta com os JSON da coleção calendario> <pasta de saída>
- A entrada é o que o ArtifactData "list" salva com out_dir (um JSON por post).
- A saída tem um JSON por post com {"roteiroTexto": ...}, pronto para um "batch" de update.
O campo "roteiro" do post diz de onde vem o texto: "arquivo.md" (o arquivo todo) ou
"arquivo.md · CHAVE" (só a seção cujo título começa com a CHAVE, por exemplo "L1" ou "4").
"""
import json, pathlib, re, sys, unicodedata

RAIZ = pathlib.Path(__file__).resolve().parent.parent  # pasta do projeto Pixel Media
LIMITE = 60_000  # um post nunca precisa de mais que isso; evita estourar o documento


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^a-z0-9 ]", " ", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def secao(texto, chave):
    """A seção cujo título começa com a chave (ou contém todas as palavras dela), até o próximo título de mesmo nível ou maior."""
    linhas = texto.splitlines()
    k = norm(chave).split()
    for i, l in enumerate(linhas):
        m = re.match(r"^(#+)\s+(.*)", l)
        if not m:
            continue
        t = norm(m.group(2)).split()
        if t[: len(k)] == k or (len(k) > 1 and all(w in t for w in k if len(w) > 2)):
            nivel = len(m.group(1))
            fim = next((j for j in range(i + 1, len(linhas)) if (mm := re.match(r"^(#+)\s", linhas[j])) and len(mm.group(1)) <= nivel), len(linhas))
            return "\n".join(linhas[i:fim]).strip()
    return None


def texto_do(roteiro):
    if not roteiro or roteiro.startswith("http"):
        return None
    arq, _, chave = roteiro.partition(" · ")
    chave = re.sub(r"\s*\(.*\)\s*$", "", chave).strip()
    p = RAIZ / arq.strip()
    if not p.is_file():
        return None
    t = p.read_text(encoding="utf-8")
    t = secao(t, chave) if chave else t.strip()
    return t[:LIMITE] if t else None


if __name__ == "__main__":
    ent, sai = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    sai.mkdir(parents=True, exist_ok=True)
    assert secao("# A\nx\n## L1 · Oi\nlinha\n## L2 · B\ny", "L1") == "## L1 · Oi\nlinha"  # autoteste da busca de seção
    for f in sorted(ent.glob("*.json")):
        doc = json.loads(f.read_text(encoding="utf-8"))
        tx = texto_do(doc.get("roteiro", ""))
        print(f"{f.stem}\t{'ok ' + str(len(tx)) if tx else 'sem texto'}\t{doc.get('roteiro', '')}")
        if tx:
            (sai / f.name).write_text(json.dumps({"roteiroTexto": tx}, ensure_ascii=False), encoding="utf-8")
