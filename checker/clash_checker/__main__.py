"""CLI: python -m clash_checker <elements.csv|model.ifc> [--config cfg.json] [--out dir]"""
import argparse
import json
import sys
from pathlib import Path

from .checks import run_all
from .loaders import load_csv, load_ifc
from .report import to_json, to_markdown, write_calc_csv

DEFAULT_CONFIG = Path(__file__).resolve().parent.parent / "config" / "default_project.json"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="clash_checker", description="Deterministic plenum clash checker (demo).")
    ap.add_argument("input", help="elements CSV, or .ifc (needs ifcopenshell)")
    ap.add_argument("--config", default=str(DEFAULT_CONFIG), help="project config JSON")
    ap.add_argument("--out", default="out", help="output folder")
    a = ap.parse_args(argv)

    config = json.loads(Path(a.config).read_text(encoding="utf-8"))
    src = Path(a.input)
    elems = load_ifc(src, config) if src.suffix.lower() == ".ifc" else load_csv(src)
    res = run_all(elems, config)

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.md").write_text(to_markdown(res, elems, config, src.name), encoding="utf-8")
    (out / "report.json").write_text(to_json(res, elems, config, src.name), encoding="utf-8")
    write_calc_csv(res, out / "calc_log.csv")

    errors = sum(f.severity == "ERROR" for f in res.flags)
    print(f"{len(elems)} elements, {len(res.flags)} flags ({errors} errors). Report: {out / 'report.md'}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
