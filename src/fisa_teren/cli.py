import json
import sys
from pathlib import Path

from fisa_teren.core import load_config, run


def main(argv=None) -> int:
    import argparse

    parser = argparse.ArgumentParser(prog="fisa-teren")
    parser.add_argument("input", nargs="?", default="-")
    parser.add_argument("--config")
    args = parser.parse_args(argv)
    raw = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
    payload = json.loads(raw)
    result = run(payload, load_config(args.config))
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
