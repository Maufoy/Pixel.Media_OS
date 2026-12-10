# Gera sound/beats.json e film/assets/beats.js a partir do beatgrid.json aprovado.
import json
from pathlib import Path
R = Path(__file__).resolve().parent.parent
g = json.loads((R / "beatgrid.json").read_text(encoding="utf-8"))
B = 60 / g["bpm"]; L = g["length"]
t = lambda s: round(float(s[1:]) * B, 3)
d = {"bpm": g["bpm"], "beatsPerBar": 4, "bars": g["bars"], "spb": B, "music": L, "tail": g["tail"], "length": L,
     "vibe": "groove brasileiro", "key": "livre", "seed": 7,
     "cues": {k: t(v) for k, v in g["cues"].items()},
     "beats": [round(i * B, 3) for i in range(int(L / B) + 1)], "sfx": [],
     "sections": [{"name": s["name"], "a": t(s["from"]), "b": t(s["to"]), "energy": s["energy"], "riser": False, "drop": False} for s in g["sections"]],
     "shots": [{"id": s["id"], "a": t(s["from"]), "b": t(s["to"]), "from": s["from"], "to": s["to"]} for s in g["shots"]]}
d["shots"][-1].update(b=L, to=f"B{int(L / B)}")
assert d["shots"][0]["a"] == 0 and all(a["b"] == b["a"] for a, b in zip(d["shots"], d["shots"][1:]))
(R / "sound").mkdir(exist_ok=True)
(R / "sound" / "beats.json").write_text(json.dumps(d, indent=2), encoding="utf-8")
(R / "film" / "assets" / "beats.js").write_text("window.MD_BEATS = " + json.dumps(d) + ";\n", encoding="utf-8")
print(d["cues"], [(s["id"], s["a"], s["b"]) for s in d["shots"]])
