"""Report writers: Markdown (for people), JSON (for tools), calc log CSV."""
import csv
import json
from collections import Counter
from dataclasses import asdict

from .citations import CITATIONS


def _used_citations(res):
    used = set()
    for f in res.flags:
        used.update(f.citations)
    for e in res.log.entries:
        used.add(e.citation)
    return [CITATIONS[c] for c in sorted(used) if c in CITATIONS]


def to_markdown(res, elems, config, input_name) -> str:
    sev = Counter(f.severity for f in res.flags)
    tiers = config["hierarchy"]
    L = [
        f"# Plenum clash report: {config.get('project', 'project')}",
        "",
        f"Input: `{input_name}` ({len(elems)} elements). Hierarchy: **{tiers['name']}** "
        f"(status: {CITATIONS['R1-HIERARCHY'].status}).",
        f"Flags: **{sev.get('ERROR', 0)} errors, {sev.get('WARNING', 0)} warnings, {sev.get('INFO', 0)} info.** "
        f"Calc log: {len(res.log.entries)} entries.",
        "",
        "All numbers come from `clash_checker` code; see the calc log ids in each row. "
        "Citation status `PROPOSAL`/`ASSUMPTION`/`UNVERIFIED` means the flag is not backed by a verified code value.",
        "",
        "## Flags",
        "",
        "| # | Severity | Check | Elements | Finding | Proposed action | Cites | Calc |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for f in res.flags:
        cites = ", ".join(f"{c} ({CITATIONS[c].status})" for c in f.citations)
        L.append(f"| {f.id} | {f.severity} | {f.kind} | {', '.join(f.elements)} | {f.message} | "
                 f"{f.proposal or '-'} | {cites} | {', '.join(f.calc_ids) or '-'} |")
    if res.passes:
        L += ["", "## Checks passed", ""] + [f"- {p}" for p in res.passes]
    if res.overrides_used:
        L += ["", "## Hierarchy overrides applied", ""]
        L += [f"- {', '.join(o['pair'])}: {o['mover']} moves. Reason: {o.get('reason', '-')}. By: {o.get('by', '-')}"
              for o in res.overrides_used]
    if res.ignored:
        L += ["", "## Ignored pairs (project triage rules)", ""]
        L += [f"- {', '.join(i['pair'])}: {i.get('reason', '-')}" for i in res.ignored]
    L += ["", "## Routing hierarchy in use", "", "| Tier | Label | Categories |", "|---|---|---|"]
    for t in tiers["tiers"]:
        size = ""
        if t.get("min_size_in") is not None:
            size += f" >= {t['min_size_in']} in."
        if t.get("max_size_in") is not None:
            size += f" <= {t['max_size_in']} in."
        L.append(f"| {t['tier']} | {t['label']} | {', '.join(t['categories'])}{size} |")
    L += ["", "## Citations", ""]
    for c in _used_citations(res):
        src = "; ".join(c.sources) if c.sources else "-"
        L.append(f"- **{c.id}** [{c.status}] {c.text} *Edition:* {c.edition} *Sources:* {src}")
    L += ["", "## Calculation log", "", "| Id | Step | Formula | Inputs | Result | Cite |", "|---|---|---|---|---|---|"]
    for e in res.log.entries:
        inputs = "; ".join(f"{k}={v}" for k, v in e.inputs.items())
        L.append(f"| {e.id} | {e.step} | {e.formula} | {inputs} | {e.result} | {e.citation} |")
    L += ["", "*Not engineering advice. Code values come from secondary sources; verify against the adopted "
          "edition before use on a stamped document. Proposed moves are proposals only: no model is changed.*", ""]
    return "\n".join(L)


def to_json(res, elems, config, input_name) -> str:
    return json.dumps({
        "project": config.get("project"),
        "input": input_name,
        "element_count": len(elems),
        "hierarchy": config["hierarchy"]["name"],
        "flags": [asdict(f) for f in res.flags],
        "passes": res.passes,
        "overrides_used": res.overrides_used,
        "ignored_pairs": res.ignored,
        "citations": {c.id: asdict(c) for c in _used_citations(res)},
        "calc_log": [asdict(e) for e in res.log.entries],
    }, indent=2, default=str)


def write_calc_csv(res, path):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "step", "formula", "inputs", "result", "citation"])
        for e in res.log.entries:
            w.writerow([e.id, e.step, e.formula, json.dumps(e.inputs, default=str), e.result, e.citation])
