# Reescala todas as batidas (B12, "B44.6"...) de um arquivo quando as cenas mudam de tamanho.
# Cada batida é levada, dentro da sua cena, da faixa antiga para a nova (linear por cena).
# Uso: python ferramentas/remapear-tempos.py <arquivo> [<arquivo> ...]
import re, sys

# cenas: (início antigo, fim antigo) -> (início novo, fim novo), em batidas
OLD = [0, 6, 12, 20, 28, 36, 42, 60, 68]
NEW = [0, 6, 12, 18, 24, 31, 38, 54, 60]

def remap(b):
    for i in range(len(OLD) - 1):
        a0, a1, n0, n1 = OLD[i], OLD[i + 1], NEW[i], NEW[i + 1]
        if a0 <= b <= a1:
            return n0 + (b - a0) * (n1 - n0) / (a1 - a0)
    raise ValueError(f"batida fora da grade: B{b}")

def fmt(x):
    return f"{round(x, 2):g}"

pat = re.compile(r"(?<![A-Za-z0-9_#])B(\d+(?:\.\d+)?)(?![\d])")
assert fmt(remap(44)) == "39.78" and fmt(remap(60)) == "54" and fmt(remap(68)) == "60"
for path in sys.argv[1:]:
    s = open(path, encoding="utf-8").read()
    n = len(pat.findall(s))
    s = pat.sub(lambda m: "B" + fmt(remap(float(m.group(1)))), s)
    open(path, "w", encoding="utf-8").write(s)
    print(f"{path}: {n} batidas remapeadas")
