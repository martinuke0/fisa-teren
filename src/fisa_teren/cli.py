import argparse
import json
import sys
from pathlib import Path

from fisa_teren.core import InputError, load_config, run, validate_input


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise InputError(message)


def _write_error(message):
    sys.stderr.write(json.dumps({"error": message}, ensure_ascii=False, separators=(",", ":")) + "\n")


def _read_input(source):
    if source == "-":
        raw = sys.stdin.read()
        label = "stdin"
    else:
        path = Path(source)
        try:
            raw = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            raise InputError(f"Intrarea nu e text UTF-8 ({source}).") from exc
        except OSError as exc:
            raise InputError(f"Nu pot citi intrarea ({source}): {exc.strerror or exc}") from exc
        label = source
    if not raw.strip():
        raise InputError(f"Intrarea ({label}) este goală.")
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise InputError(f"JSON invalid în {label}: {exc.msg}") from exc
    return payload


def main(argv=None) -> int:
    parser = _Parser(
        prog="fisa-teren",
        description="Estimează câți kW încap pe acoperiș și dacă faza îi lasă.",
    )
    parser.add_argument("input", nargs="?", default="-", help="fișier JSON, sau - pentru stdin")
    parser.add_argument("--config", help="config JSON; implicit config/default.json")
    try:
        args = parser.parse_args(argv)
        payload = validate_input(_read_input(args.input))
        result = run(payload, load_config(args.config))
    except InputError as exc:
        _write_error(str(exc))
        return 2
    except Exception as exc:
        _write_error(str(exc) or exc.__class__.__name__)
        return 2
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
