"""Input loaders: CSV (primary) and IFC via ifcopenshell (optional, bounding boxes only)."""
import csv
from fractions import Fraction

from .model import Box, Element, F

CSV_COLUMNS = [
    "id", "category", "system", "name",
    "x_min", "y_min", "z_min", "x_max", "y_max", "z_max",
    "nominal_size_in", "od_mm", "insulation_mm", "flange_mm", "hanger_zone_mm",
    "access_side", "access_depth_mm",
    "start_invert_mm", "end_invert_mm", "length_mm", "flow_dir",
    "voltage_to_ground_v", "nec_condition",
]


def _z(v):
    f = F(v)
    return Fraction(0) if f is None else f


def element_from_row(row: dict, source="csv") -> Element:
    box = Box(
        (F(row["x_min"]), F(row["y_min"]), F(row["z_min"])),
        (F(row["x_max"]), F(row["y_max"]), F(row["z_max"])),
    )
    for i in range(3):
        if box.max[i] <= box.min[i]:
            raise ValueError(f"{row['id']}: max must be greater than min on axis {'xyz'[i]}")
    start, end = F(row.get("start_invert_mm")), F(row.get("end_invert_mm"))
    if start is not None and end is not None:
        od = F(row.get("od_mm"))
        if od is None:
            raise ValueError(f"{row['id']}: od_mm is required when inverts are given")
        if row.get("flow_dir", "") not in ("+x", "-x", "+y", "-y"):
            raise ValueError(f"{row['id']}: flow_dir must be +x, -x, +y or -y when inverts are given")
        # The box z-range of a sloped run is rebuilt from the inverts (bottom = lowest invert,
        # top = highest invert + OD). Assumption: invert ~ outside bottom (wall thickness ignored).
        box = Box((box.min[0], box.min[1], min(start, end)), (box.max[0], box.max[1], max(start, end) + od))
    nec = row.get("nec_condition", "")
    return Element(
        id=row["id"].strip(),
        category=row["category"].strip(),
        system=row.get("system", "").strip(),
        name=row.get("name", "").strip(),
        box=box,
        nominal_size_in=F(row.get("nominal_size_in")),
        insulation_mm=_z(row.get("insulation_mm")),
        flange_mm=_z(row.get("flange_mm")),
        hanger_zone_mm=_z(row.get("hanger_zone_mm")),
        access_side=(row.get("access_side") or "").strip(),
        access_depth_mm=_z(row.get("access_depth_mm")),
        start_invert_mm=start,
        end_invert_mm=end,
        length_mm=F(row.get("length_mm")),
        flow_dir=(row.get("flow_dir") or "").strip(),
        voltage_to_ground_v=F(row.get("voltage_to_ground_v")),
        nec_condition=int(nec) if str(nec).strip() else None,
        source=source,
    )


def load_csv(path) -> list:
    with open(path, newline="", encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if r.get("id", "").strip() and not r["id"].startswith("#")]
    elements = [element_from_row(r) for r in rows]
    ids = [e.id for e in elements]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        raise ValueError(f"duplicate element ids: {sorted(dup)}")
    return elements


# --- IFC (optional) ---------------------------------------------------------

IFC_CLASS_MAP = {
    "IfcBeam": "beam",
    "IfcDuctSegment": "duct",
    "IfcDuctFitting": "duct",
    "IfcAirTerminalBox": "hvac_equipment",
    "IfcCableCarrierSegment": "cable_tray",
    "IfcCableCarrierFitting": "cable_tray",
    "IfcFireSuppressionTerminal": "sprinkler_head",
    "IfcElectricDistributionBoard": "electrical_panel",
}


def _pipe_category(name: str, keywords: dict) -> str:
    low = name.lower()
    for cat, words in keywords.items():
        if any(w.lower() in low for w in words):
            return cat
    return "pressurized_pipe"


def load_ifc(path, config) -> list:
    """Read element bounding boxes from IFC. Pipes are classed by system/name keywords from the config.

    Limits: boxes only (no inverts, insulation or access data), so slope checks are skipped and soft
    clashes use the config's per-category default inflation. Pipe segments are classified by keyword,
    which is a heuristic: review the 'source' column of the report.
    """
    import ifcopenshell
    import ifcopenshell.geom
    import ifcopenshell.util.element as uel

    model = ifcopenshell.open(str(path))
    settings = ifcopenshell.geom.settings()
    settings.set("use-world-coords", True)
    keywords = config.get("ifc_pipe_keywords", {})
    defaults = config.get("ifc_default_inflation_mm", {})
    out = []
    targets = list(IFC_CLASS_MAP) + ["IfcPipeSegment", "IfcPipeFitting"]
    for cls in targets:
        try:
            products = model.by_type(cls)
        except RuntimeError:  # class absent from this schema
            continue
        for p in products:
            try:
                shape = ifcopenshell.geom.create_shape(settings, p)
            except Exception:
                continue
            v = shape.geometry.verts
            xs, ys, zs = v[0::3], v[1::3], v[2::3]
            # IfcOpenShell world coords are in metres -> mm. Fraction(str()) keeps the printed value exact.
            mm = lambda a: Fraction(str(round(a, 6))) * 1000
            box = Box((mm(min(xs)), mm(min(ys)), mm(min(zs))), (mm(max(xs)), mm(max(ys)), mm(max(zs))))
            if cls in IFC_CLASS_MAP:
                cat = IFC_CLASS_MAP[cls]
            else:
                sysname = " ".join(s.Name or "" for s in (uel.get_systems(p) or []))
                cat = _pipe_category(f"{sysname} {p.Name or ''}", keywords)
            out.append(Element(
                id=p.GlobalId, category=cat, system="", name=p.Name or cls, box=box,
                insulation_mm=Fraction(str(defaults.get(cat, 0))), source=f"ifc:{cls}",
            ))
    return out
