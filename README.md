# fisa-teren

How many kW roughly fit, and whether a single-phase service will reject them.

## Pe scurt

Înainte să te duci la adresă, vezi câți kW încap pe acoperiș și dacă branșamentul îi primește.

Pui suprafața în metri pătrați, umbra, materialul, câte faze are casa și încotro e orientat acoperișul.

Calculul e suprafață × partea folosibilă × wați pe metru pătrat. Implicit rămâne 85% din suprafață, la 200 W/m².

Pe o singură fază te oprești în jur de 6 kW, chiar dacă acoperișul ar ține mai mult: ori trifazat, ori mai puține panouri.

Eternitul e stop. Nu faci ofertă de montaj până nu se schimbă învelitoarea.

Umbra mare nu micșorează kW-ul de pe acoperiș. Micșorează energia. Nu vinde kW-ul ca și cum ar fi kWh.

Estul și vestul dau cam 80% dintr-un sud curat. Nu le compara cu un pliant desenat pentru sud.

Cifra e de discuție la poartă. Nu e studiu de producție și nu e avizul distribuitorului.

## Cum îl arăți

```bash
PYTHONPATH=src python -m fisa_teren examples/sample.json
```

Îi dai 36 m², umbră mică, țiglă, o fază, sud.
Îți răspunde 6.12 kW, fără stop: „Ar încăpea cam 6.1 kW, dar pe o fază te oprești în jur de 6 kW. Ori trifazat, ori mai puține panouri.”
Firma schimbă plafonul de fază, wați pe metru și partea folosibilă în `config/default.json`.

## Problem

The kW number is roof geometry, not a production study. It is area × usable × W/m², brought back to kilowatts:

`kW = area_m2 × usable × watts_per_m2 / 1000`

`usable` (default 0.85) drops 15% for edges, parapets, chimneys, and a path, before any module is drawn. `watts_per_m2` (default 200) is a planning density, about one ordinary module spread over the gross square metre, not the flash number on a datasheet. A 36 m² roof is `36 × 0.85 × 200 / 1000 = 6.12 kW`. Shade and azimuth do not change this kW. They only scale `yield_factor`, so a shaded roof is not quoted as if nameplate were annual kWh. South is 1.00, south-east 0.95, east or west 0.82. High shade multiplies by 0.70, mid shade by 0.85, anything else (including `low`) by 1. Those factors are fixed in the program, not in config. Any azimuth other than `s`, `se`, `e`, or `w` — including north — stays at 1.00, the same as south. Do not use that as a north estimate.

A single-phase service will not take whatever the roof can hold. With `phases` = 1, geometry above `phase_limit_kw` (default 6 kW) is over the connection a distributor accepts on one phase. The tool still reports the geometric kW, so you can see how hard you are cutting, and the line tells you to stop near that limit: three-phase, or fewer modules. The check is exactly `phases == 1` and `kW > phase_limit_kw`. Any other phase count skips the cap. 6.12 kW on one phase is already over, which is why 36 m² is not a clean 6 kW sale.

Eternit is a hard stop. Asbestos-cement sheet is not a surface you screw rails into. The tool does not return a smaller kW and a warning. It returns `stop: true`, `kwp: 0`, `yield_factor: 0`, and one line: stop the install offer until the covering is replaced. No phase check and no yield run after that. Config cannot turn the stop off.

## What you get

| Field | Meaning |
| --- | --- |
| `kwp` | Rough kilowatts that fit the area. Two decimals. `0` when the material is eternit. |
| `stop` | `true` only for eternit. A single-phase overflow does not set this. |
| `yield_factor` | Azimuth times shade, three decimals. Not applied to `kwp`. `0` when stopped. |
| `lines` | Romanian sentences for the conversation at the gate. |

The first line is the fit. If `phases` is 1 and `kwp` is over `phase_limit_kw`, it says how much would fit and that one phase stops near the limit (three-phase, or fewer modules). Otherwise it states the rough kW with margins already removed. That sentence rounds to one decimal. The `kwp` field keeps two, so 6.12 kW is spoken as 6.1 kW.

East or west adds a line: about 80% of a clean south, do not compare it with a south brochure. The factor used in `yield_factor` is 0.82; the sentence says "cam 80%". High shade adds a line that the kW figure is not the kWh figure. `material` = `flat` adds a terrace line: ballast, no holes in the membrane, rows that do not shade each other. Any other material except `eternit` is a normal pitched roof.

Fixed factors, not config:

| Input | Factor |
| --- | --- |
| azimuth `s` | 1.00 |
| azimuth `se` | 0.95 |
| azimuth `e` or `w` | 0.82 |
| any other azimuth, including north | 1.00 |
| shade `high` | × 0.70 |
| shade `mid` | × 0.85 |
| shade `low` or anything else | × 1.00 |

## Run

Python 3.11 or newer. Standard library only. No account and no server.

```bash
PYTHONPATH=src python -m fisa_teren examples/sample.json
make run
make test
```

```bash
PYTHONPATH=src python -m fisa_teren - < examples/sample.json
```

`--config path.json` replaces the firm file. Without it, the tool reads `config/default.json` from the current directory, then from the repo root next to this source tree.

All five fields are required, including when the material is eternit. Missing, null, blank text, or the wrong JSON type is exit 2. `area_m2` is a JSON number, not a string. `phases` is a JSON integer of at least 1, not `1.0` and not `"1"`.

| Field | JSON type | What the rules understand |
| --- | --- | --- |
| `area_m2` | number | Gross roof area in square metres, before `usable`. |
| `shade` | string | `low`, `mid`, `high`. Any other non-empty text has no shade penalty. |
| `material` | string | `eternit` is a hard stop. `flat` is a terrace. Anything else, such as `tile`, is a normal roof. |
| `phases` | integer ≥ 1 | `1` applies the single-phase cap. Any other integer does not. |
| `azimuth` | string | `s`, `se`, `e`, `w`. Anything else keeps factor 1.00. |

## Configure

One file, `config/default.json`. Change it for the firm. Do not fork the program per client. Shade and azimuth factors are not in this file.

| Key | Default | Effect |
| --- | --- | --- |
| `phase_limit_kw` | `6` | Single-phase ceiling in kW. Used only when `phases` is 1 and the rough kW is strictly above it. The Romanian line names this number. |
| `watts_per_m2` | `200` | Assumed module watts per square metre of gross roof. Multiplied after `usable`. This is W/m² in the kW formula. |
| `usable` | `0.85` | Share of `area_m2` that can hold modules. 0.85 means 15% is already gone to margins and obstacles. |

## Example

`examples/sample.json` is 36 m², low shade, tile, one phase, south.

`36 × 0.85 × 200 / 1000 = 6.12 kW`, which is over the 6 kW single-phase cap. South and low shade leave `yield_factor` at 1.0. The spoken line rounds 6.12 to 6.1. `stop` stays false: tile is not eternit.

Input (`examples/sample.json`):

```json
{
  "area_m2": 36,
  "shade": "low",
  "material": "tile",
  "phases": 1,
  "azimuth": "s"
}
```

Output (`examples/sample.out.json`), from `python -m fisa_teren examples/sample.json`:

```json
{
  "kwp": 6.12,
  "stop": false,
  "yield_factor": 1.0,
  "lines": [
    "Ar încăpea cam 6.1 kW, dar pe o fază te oprești în jur de 6 kW. Ori trifazat, ori mai puține panouri."
  ]
}
```

## Deploy

Deploying for a paying client needs a commercial license; evaluation and private edits are free. See LICENSE.

From a clone, with a virtual environment. Run it from the directory that contains `config/default.json`, or pass `--config`.

```bash
python -m venv .venv
source .venv/bin/activate
pip install .
fisa-teren examples/sample.json
```

Docker. The image working directory is `/app`, which already holds `config/default.json` and `examples/sample.json`.

```bash
docker build -t fisa-teren .
docker run --rm fisa-teren examples/sample.json
```

`Dockerfile`:

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir .
ENTRYPOINT ["fisa-teren"]
```

## Exit codes

| Code | When |
| --- | --- |
| 0 | Input accepted. The result JSON is on stdout, including when `stop` is true or the phase line says to cut modules. Stderr is empty. |
| 2 | Bad input. Stdout is empty. Stderr is one JSON object, `{"error":"..."}`. No traceback. |

Exit 2 covers an unreadable file, empty input, invalid JSON, a payload that is not an object, a missing required field, a wrong type, `phases` below 1, an unknown flag, a missing config, and a config that is not an object or has a bad `phase_limit_kw`, `watts_per_m2`, or `usable`.

## What this is not

Not a yield study, not a structural survey, and not permission to drill eternit. The kW figure is a gate conversation, not PVGIS and not a bankable production number. It does not replace the distributor's connection approval, ANRE, or a stamped layout. Eternit is a stop, not a method statement.

## Suită

https://github.com/martinuke0/fisa-apel
https://github.com/martinuke0/fisa-oferta
https://github.com/martinuke0/fisa-baterie
https://github.com/martinuke0/fisa-dosar
https://github.com/martinuke0/fisa-compat
https://github.com/martinuke0/fisa-teren
https://github.com/martinuke0/fisa-an
https://github.com/martinuke0/fisa-mesaj
https://github.com/martinuke0/fisa-service
https://github.com/martinuke0/fisa-lucrari
