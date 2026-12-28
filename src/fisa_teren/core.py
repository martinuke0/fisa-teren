import json
import math
from pathlib import Path


class InputError(Exception):
    """Input sau config nefolosibil. CLI îl raportează cu codul 2."""


_TEXT = "text"
_NUMBER = "number"
_INT = "int"

_FIELDS = (
    ("area_m2", _NUMBER),
    ("shade", _TEXT),
    ("material", _TEXT),
    ("phases", _INT),
    ("azimuth", _TEXT),
)

_CONFIG_KEYS = ("phase_limit_kw", "watts_per_m2", "usable")

AZ = {"s": 1.0, "se": 0.95, "e": 0.82, "w": 0.82}


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _read_object(path, label):
    try:
        raw = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise InputError(f"{label} nu e text UTF-8 ({path}).") from exc
    except OSError as exc:
        raise InputError(f"Nu pot citi {label} ({path}): {exc.strerror or exc}") from exc
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise InputError(f"JSON invalid în {label} ({path}): {exc.msg}") from exc
    if not isinstance(data, dict):
        raise InputError(f"{label} trebuie să fie un obiect JSON.")
    return data


def load_config(explicit=None):
    if explicit:
        path = Path(explicit)
        if not path.is_file():
            raise InputError(f"Lipsește config: {explicit}")
        data = _read_object(path, "configul")
    else:
        candidates = [
            Path.cwd() / "config" / "default.json",
            Path(__file__).resolve().parents[2] / "config" / "default.json",
        ]
        path = next((item for item in candidates if item.is_file()), None)
        if path is None:
            raise InputError("Lipsește config/default.json")
        data = _read_object(path, "configul")
    for key in _CONFIG_KEYS:
        if key not in data:
            raise InputError(f"Lipsește cheia de config «{key}».")
        if not _is_number(data[key]):
            raise InputError(f"Cheia de config «{key}» trebuie să fie un număr.")
    return data


def validate_input(data):
    if not isinstance(data, dict):
        raise InputError("Intrarea trebuie să fie un obiect JSON.")
    for key, kind in _FIELDS:
        if key not in data:
            raise InputError(f"Lipsește câmpul «{key}».")
        value = data[key]
        if kind == _TEXT:
            if not isinstance(value, str) or not value.strip():
                raise InputError(f"Câmpul «{key}» trebuie să fie text.")
        elif kind == _NUMBER:
            if not _is_number(value):
                raise InputError(f"Câmpul «{key}» trebuie să fie un număr.")
        elif kind == _INT:
            if isinstance(value, bool) or not isinstance(value, int):
                raise InputError(f"Câmpul «{key}» trebuie să fie un număr întreg.")
            if key == "phases" and value < 1:
                raise InputError("Câmpul «phases» trebuie să fie cel puțin 1.")
    return data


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
