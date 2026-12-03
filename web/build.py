"""Build the clickable prototype by inlining the PR #1 checker sample output.

Usage: python web/build.py
Writes web/index.html (standalone page) and web/dist/artifact.html (body-only, for claude.ai Artifact publish).
"""
import json
from pathlib import Path

HERE = Path(__file__).parent
tpl = (HERE / "app.template.html").read_text(encoding="utf-8")
report = json.loads((HERE / "data" / "checker_report.json").read_text(encoding="utf-8"))
csv = (HERE / "data" / "plenum_demo.csv").read_text(encoding="utf-8")


def js(value):
    return json.dumps(value, ensure_ascii=False).replace("</", "<\\/")


body = tpl.replace("__REPORT__", js(report)).replace("__ELEMENTS__", js(csv))
(HERE / "dist").mkdir(exist_ok=True)
(HERE / "dist" / "artifact.html").write_text(body, encoding="utf-8")
page = (
    '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
    '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
    "<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}"
    "body{margin:0}[hidden]{display:none!important}</style>\n</head>\n<body>\n"
    + body
    + "\n</body>\n</html>\n"
)
(HERE / "index.html").write_text(page, encoding="utf-8")
print("built", len(page), "bytes")
