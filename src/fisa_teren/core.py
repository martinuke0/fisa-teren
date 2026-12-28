import json
from pathlib import Path


def load_config(explicit=None):
    candidates = []
    if explicit:
        candidates.append(Path(explicit))
    candidates.append(Path.cwd() / "config" / "default.json")
    candidates.append(Path(__file__).resolve().parents[2] / "config" / "default.json")
    for path in candidates:
        if path.is_file():
            return json.loads(path.read_text(encoding="utf-8"))
    raise SystemExit("Lipsește config/default.json")

AZ = {"s": 1.0, "se": 0.95, "e": 0.82, "w": 0.82}

def run(data, config):
    if data.get("material") == "eternit":
        return {"kwp": 0, "stop": True, "yield_factor": 0, "lines": ["Eternit. Oprește oferta de montaj până se schimbă învelitoarea."]}
    kwp = float(data.get("area_m2") or 0) * config["usable"] * config["watts_per_m2"] / 1000
    shade = data.get("shade") or "low"
    factor = AZ.get(data.get("azimuth"), 1) * (0.7 if shade == "high" else 0.85 if shade == "mid" else 1)
    lines = []
    if int(data.get("phases") or 1) == 1 and kwp > config["phase_limit_kw"]:
        lines.append(f"Ar încăpea cam {kwp:.1f} kW, dar pe o fază te oprești în jur de {config['phase_limit_kw']} kW. Ori trifazat, ori mai puține panouri.")
    else:
        lines.append(f"Loc orientativ: {kwp:.1f} kW, cu margini și obstacole deja scăzute.")
    if data.get("azimuth") in ("e", "w"):
        lines.append("Est sau vest: cam 80% dintr-un sud curat. Nu-l compara cu un pliant de sud.")
    if shade == "high":
        lines.append("Umbră mare. Cifra de kW nu e cifra de kWh.")
    if data.get("material") == "flat":
        lines.append("Terasă: lest, nu găuri în hidroizolație, și rânduri care nu se umbresc între ele.")
    return {"kwp": round(kwp, 2), "stop": False, "yield_factor": round(factor, 3), "lines": lines}
