"""Deterministic checks. Every number is computed here and written to the CalcLog.

Checks:
  1. Hard and soft clashes (R3 inflation) with a routing-hierarchy move proposal (R1)
  2. Hanger zones and access/maintenance zones (R3)
  3. Ceiling zone (plenum depth)
  4. Gravity drain slope vs the adopted code table (R2, IPC 704.1)
  5. NEC 110.26 working space and dedicated space for panels
  6. NFPA 13 obstruction > 4 ft (sprinklers required below wide ducts)
"""
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import combinations

from .model import Box, CalcLog, Element, MM_PER_FT, MM_PER_IN, F, fmt

ERROR, WARNING, INFO = "ERROR", "WARNING", "INFO"
_SEV_ORDER = {ERROR: 0, WARNING: 1, INFO: 2}


@dataclass
class Flag:
    kind: str
    severity: str
    elements: tuple
    message: str
    citations: list
    calc_ids: list
    proposal: str = ""
    id: str = ""


@dataclass
class Result:
    flags: list = field(default_factory=list)
    passes: list = field(default_factory=list)
    log: CalcLog = field(default_factory=CalcLog)
    overrides_used: list = field(default_factory=list)
    ignored: list = field(default_factory=list)


# --- helpers ----------------------------------------------------------------

def _cat(config, key):
    return set(config["categories"].get(key, []))


def tier_of(e: Element, config):
    """First matching hierarchy rule wins. Returns (tier, label)."""
    for rule in config["hierarchy"]["tiers"]:
        if e.category not in rule["categories"]:
            continue
        lo, hi = rule.get("min_size_in"), rule.get("max_size_in")
        size = e.nominal_size_in
        if lo is not None and (size is None or size < F(lo)):
            continue
        if hi is not None and (size is None or size > F(hi)):
            continue
        return F(rule["tier"]), rule["label"]
    raise ValueError(f"{e.id}: category '{e.category}' has no tier in the hierarchy config")


def envelope(e: Element, box: Box) -> Box:
    """R3: element box inflated by its own insulation + flange allowance."""
    return box.inflate(e.insulation_mm + e.flange_mm)


def pieces(e: Element, config, log: CalcLog):
    """Boxes used for geometric tests. Sloped runs are split into segments (F-SEGMENT)."""
    if e.start_invert_mm is None or e.end_invert_mm is None:
        return [e.box]
    axis = 0 if e.flow_dir.endswith("x") else 1
    sign = 1 if e.flow_dir.startswith("+") else -1
    lo, hi = e.box.min[axis], e.box.max[axis]
    run = hi - lo
    od = e.box.max[2] - max(e.start_invert_mm, e.end_invert_mm)
    seg = F(config.get("segment_length_mm", 500))
    n = max(1, -(-run // seg))  # ceiling division
    drop = e.start_invert_mm - e.end_invert_mm
    out = []
    for k in range(int(n)):
        s0, s1 = run * k / n, run * (k + 1) / n  # distance from upstream end
        inv0 = e.start_invert_mm - drop * s0 / run
        inv1 = e.start_invert_mm - drop * s1 / run
        a0, a1 = (lo + s0, lo + s1) if sign > 0 else (hi - s1, hi - s0)
        mn, mx = list(e.box.min), list(e.box.max)
        mn[axis], mx[axis] = a0, a1
        mn[2], mx[2] = min(inv0, inv1), max(inv0, inv1) + od
        out.append(Box(tuple(mn), tuple(mx)))
    log.add(f"{e.id} segmentation", "n = ceil(run / segment_length); invert(s) = start - (start - end) * s / run",
            {"run_mm": fmt(run), "segment_length_mm": fmt(seg), "start_invert_mm": fmt(e.start_invert_mm),
             "end_invert_mm": fmt(e.end_invert_mm), "od_mm": fmt(od)},
            f"{int(n)} segments", "F-SEGMENT")
    return out


def _worst(a_boxes, b_boxes, inflate_a=Fraction(0)):
    """Largest 'minimum move to clear' (= min axis penetration) over all box pairs."""
    best = None
    for ba in a_boxes:
        ba2 = ba.inflate(inflate_a) if inflate_a else ba
        for bb in b_boxes:
            pen = ba2.penetration(bb)
            if pen is None:
                continue
            move = min(pen)
            if best is None or move > best[0]:
                best = (move, pen, ba2, bb)
    return best


def _t(x):
    """Tier label: '3' not '3.0'; fractional tiers like 4.5 kept."""
    return str(x.numerator) if x.denominator == 1 else fmt(x)


def _box_str(b: Box):
    return f"[{', '.join(fmt(v) for v in b.min)}] -> [{', '.join(fmt(v) for v in b.max)}]"


def _ignored(config, a: Element, b: Element, res: "Result"):
    """Project triage rule (e.g. connected elements). Logged in the report, never silent."""
    for ig in config.get("ignore_pairs", []):
        if set(ig["pair"]) == {a.id, b.id}:
            if ig not in res.ignored:
                res.ignored.append(ig)
            return True
    return False


def _override(config, a: Element, b: Element):
    for o in config.get("overrides", []):
        if set(o["pair"]) == {a.id, b.id}:
            return o
    return None


def propose_move(a: Element, b: Element, config, log: CalcLog, result: Result):
    """R1: lower-priority tier (higher number) moves. Returns (proposal text, citations, calc id)."""
    ov = _override(config, a, b)
    if ov:
        mover = a if ov["mover"] == a.id else b
        holder = b if mover is a else a
        result.overrides_used.append(ov)
        cid = log.add(f"hierarchy {a.id} vs {b.id}", "project override",
                      {"override": ov}, f"{mover.id} moves", "R1-HIERARCHY")
        return (f"Move {mover.id}; {holder.id} holds (project override: {ov.get('reason', 'no reason given')}).",
                ["R1-HIERARCHY"], cid)
    ta, la = tier_of(a, config)
    tb, lb = tier_of(b, config)
    struct = _cat(config, "structure")
    if ta != tb:
        mover, holder = (a, b) if ta > tb else (b, a)
        tm, th = max(ta, tb), min(ta, tb)
        cid = log.add(f"hierarchy {a.id} vs {b.id}", "mover = element with the larger tier number",
                      {f"{a.id}.tier": f"{_t(ta)} ({la})", f"{b.id}.tier": f"{_t(tb)} ({lb})"},
                      f"{mover.id} moves", "R1-HIERARCHY")
        return (f"Move {mover.id} (tier {_t(tm)}); {holder.id} holds (tier {_t(th)}).", ["R1-HIERARCHY"], cid)
    if a.category in struct and b.category in struct:
        return ("Structure vs structure: out of MEP scope.", [], None)
    if a.category in _cat(config, "gravity") and b.category in _cat(config, "gravity"):
        cid = log.add(f"hierarchy {a.id} vs {b.id}", "same tier, both slope-locked",
                      {f"{a.id}.tier": _t(ta), f"{b.id}.tier": _t(tb)}, "escalate", "R1-HIERARCHY")
        return ("Both are slope-locked gravity lines in the same tier: escalate to the plumbing engineer.",
                ["R1-HIERARCHY"], cid)
    aa, ab = a.cross_section_area(), b.cross_section_area()
    mover, holder = (a, b) if aa <= ab else (b, a)
    cid = log.add(f"tie-break {a.id} vs {b.id}", "same tier: smaller cross-section moves",
                  {f"{a.id}.area_mm2": fmt(aa, 0), f"{b.id}.area_mm2": fmt(ab, 0)}, f"{mover.id} moves",
                  "R1-TIEBREAK")
    return (f"Same tier {_t(ta)}: move {mover.id} (smaller section); {holder.id} holds.",
            ["R1-HIERARCHY", "R1-TIEBREAK"], cid)


# --- checks -----------------------------------------------------------------

def check_clashes(elems, P, config, res: Result):
    struct = _cat(config, "structure")
    skip = _cat(config, "clash_exempt")
    clearance = F(config.get("min_clearance_mm", 0))
    hit_pairs = set()
    for a, b in combinations(elems, 2):
        if a.category in skip or b.category in skip:
            continue
        if a.category in struct and b.category in struct:
            continue
        if _ignored(config, a, b, res):
            continue
        hard = _worst(P[a.id], P[b.id])
        if hard:
            move, pen, ba, bb = hard
            cid = res.log.add(f"hard clash {a.id} vs {b.id}", "F-AABB on raw boxes; min move = min(penetration)",
                              {f"{a.id}.box": _box_str(ba), f"{b.id}.box": _box_str(bb)},
                              f"penetration xyz = {', '.join(fmt(p) for p in pen)} mm; min move {fmt(move)} mm",
                              "F-AABB")
            prop, pc, pcid = propose_move(a, b, config, res.log, res)
            res.flags.append(Flag("HARD_CLASH", ERROR, (a.id, b.id),
                                  f"{a.id} ({a.category}) and {b.id} ({b.category}) physically overlap; "
                                  f"clearing needs {fmt(move)} mm.",
                                  ["F-AABB"] + pc, [c for c in (cid, pcid) if c], prop))
            hit_pairs.add(frozenset((a.id, b.id)))
            continue
        ea, eb = [envelope(a, x) for x in P[a.id]], [envelope(b, x) for x in P[b.id]]
        soft = _worst(ea, eb, clearance)
        if soft:
            move, pen, ba, bb = soft
            cid = res.log.add(f"soft clash {a.id} vs {b.id}",
                              "envelope = box inflated by (insulation + flange); F-AABB on envelopes"
                              + (f" with {fmt(clearance)} mm clearance" if clearance else ""),
                              {f"{a.id}.insulation+flange_mm": fmt(a.insulation_mm + a.flange_mm),
                               f"{b.id}.insulation+flange_mm": fmt(b.insulation_mm + b.flange_mm),
                               f"{a.id}.envelope": _box_str(ba), f"{b.id}.envelope": _box_str(bb)},
                              f"penetration xyz = {', '.join(fmt(p) for p in pen)} mm; min move {fmt(move)} mm",
                              "R3-INFLATION")
            prop, pc, pcid = propose_move(a, b, config, res.log, res)
            res.flags.append(Flag("SOFT_CLASH", WARNING, (a.id, b.id),
                                  f"Insulation/flange envelopes of {a.id} and {b.id} overlap by {fmt(move)} mm "
                                  f"(raw geometry is clear).",
                                  ["R3-INFLATION", "NBIMS-5.5.4.8", "F-AABB"] + pc,
                                  [c for c in (cid, pcid) if c], prop))
            hit_pairs.add(frozenset((a.id, b.id)))
    return hit_pairs


def check_zones(elems, P, config, res: Result, hit_pairs):
    """Hanger zones (up to structure) and access/maintenance zones."""
    struct = _cat(config, "structure")
    skip = _cat(config, "clash_exempt") | _cat(config, "zone_exempt")
    underside = F(config["structure_underside_mm"])
    by_id = {e.id: e for e in elems}
    for e in elems:
        if e.category in struct or e.category in skip:
            continue
        zones = []
        if e.hanger_zone_mm > 0:
            h = e.hanger_zone_mm
            for p in P[e.id]:
                env = envelope(e, p)
                if env.max[2] < underside:
                    zones.append(("HANGER_ZONE", Box((env.min[0] - h, env.min[1] - h, env.max[2]),
                                                     (env.max[0] + h, env.max[1] + h, underside))))
        if e.access_side and e.access_depth_mm > 0:
            d, side = e.access_depth_mm, e.access_side
            env = envelope(e, e.box)
            ax = "xyz".index(side[1])
            mn, mx = list(env.min), list(env.max)
            if side[0] == "+":
                mn[ax], mx[ax] = env.max[ax], env.max[ax] + d
            else:
                mn[ax], mx[ax] = env.min[ax] - d, env.min[ax]
            zones.append(("ACCESS_ZONE", Box(tuple(mn), tuple(mx))))
        if not zones:
            continue
        for kind in ("HANGER_ZONE", "ACCESS_ZONE"):
            zb = [z for k, z in zones if k == kind]
            if not zb:
                continue
            for o in elems:
                if o.id == e.id or o.category in skip:
                    continue
                if kind == "HANGER_ZONE" and o.category in struct:
                    continue  # hangers attach to structure
                if frozenset((e.id, o.id)) in hit_pairs or _ignored(config, e, o, res):
                    continue
                hit = _worst(zb, [envelope(o, x) for x in P[o.id]])
                if not hit:
                    continue
                move, pen, bz, bo = hit
                if kind == "HANGER_ZONE":
                    formula = "zone = envelope footprint + hanger_zone_mm each side, from envelope top to structure"
                    inputs = {f"{e.id}.hanger_zone_mm": fmt(e.hanger_zone_mm), "structure_underside_mm": fmt(underside),
                              "zone": _box_str(bz), f"{o.id}.envelope": _box_str(bo)}
                    cits = ["R3-INFLATION", "NBIMS-5.5.4.8", "F-AABB"]
                    msg = f"{o.id} sits in the hanger/support path of {e.id} ({fmt(move)} mm)."
                else:
                    formula = f"zone = {e.access_side} face of envelope, depth access_depth_mm"
                    inputs = {f"{e.id}.access_depth_mm": fmt(e.access_depth_mm), "zone": _box_str(bz),
                              f"{o.id}.envelope": _box_str(bo)}
                    cits = ["R3-INFLATION", "NBIMS-5.5.4.8", "ACCESS-INPUT", "F-AABB"]
                    msg = f"{o.id} blocks the {e.access_side} access/maintenance zone of {e.id} ({fmt(move)} mm)."
                cid = res.log.add(f"{kind.lower()} {e.id} vs {o.id}", formula, inputs,
                                  f"penetration xyz = {', '.join(fmt(p) for p in pen)} mm", "F-AABB")
                prop, pc, pcid = propose_move(e, o, config, res.log, res)
                res.flags.append(Flag(kind, WARNING, (e.id, o.id), msg, cits + pc,
                                      [c for c in (cid, pcid) if c], prop))


def check_ceiling(elems, P, config, res: Result):
    top = F(config["ceiling_zone_top_mm"])
    exempt = _cat(config, "ceiling_exempt")
    for e in elems:
        if e.category in exempt:
            continue
        zmin = min(envelope(e, p).min[2] for p in P[e.id])
        if zmin < top:
            d = top - zmin
            cid = res.log.add(f"ceiling {e.id}", "intrusion = ceiling_zone_top - min(envelope z_min)",
                              {"ceiling_zone_top_mm": fmt(top), f"{e.id}.envelope_z_min": fmt(zmin)},
                              f"{fmt(d)} mm below ceiling zone", "CEILING-ZONE")
            res.flags.append(Flag("CEILING_ZONE", ERROR, (e.id,),
                                  f"{e.id} drops {fmt(d)} mm into the ceiling/fixture zone.",
                                  ["CEILING-ZONE"], [cid],
                                  f"Raise {e.id} (ceiling is tier 1 and holds), or RFI the ceiling height."))


def check_slopes(elems, config, res: Result):
    gravity = _cat(config, "gravity")
    tables = config.get("slope_tables", {})
    band = config.get("slope_preference_band_pct")
    for e in elems:
        if e.category not in gravity:
            continue
        if e.start_invert_mm is None or e.end_invert_mm is None:
            res.flags.append(Flag("SLOPE_NO_DATA", INFO, (e.id,), f"{e.id}: no inverts in the export; slope not checked.",
                                  ["F-SLOPE"], []))
            continue
        axis = 0 if e.flow_dir.endswith("x") else 1
        length = e.length_mm if e.length_mm is not None else e.box.size[axis]
        slope = (e.start_invert_mm - e.end_invert_mm) / length * 100
        cid = res.log.add(f"slope {e.id}", "slope % = (start_invert - end_invert) / length * 100",
                          {"start_invert_mm": fmt(e.start_invert_mm), "end_invert_mm": fmt(e.end_invert_mm),
                           "length_mm": fmt(length) + ("" if e.length_mm is not None else " (plan extent)")},
                          f"{fmt(slope, 3)} %", "F-SLOPE")
        if slope <= 0:
            res.flags.append(Flag("SLOPE_REVERSE", ERROR, (e.id,),
                                  f"{e.id} runs flat or uphill ({fmt(slope, 3)} %) in its flow direction.",
                                  ["F-SLOPE"], [cid], "Re-grade the run; check flow_dir and inverts."))
            continue
        table = tables.get(e.category)
        if table is None:
            res.flags.append(Flag("SLOPE_UNVERIFIED", INFO, (e.id,),
                                  f"{e.id} ({e.category}) slope = {fmt(slope, 3)} %; no verified minimum configured.",
                                  ["SLOPE-UNVERIFIED", "F-SLOPE"], [cid]))
        else:
            size = e.nominal_size_in
            if size is None:
                raise ValueError(f"{e.id}: nominal_size_in is required for the slope table")
            row = next(r for r in table["rows"] if r["max_size_in"] is None or size <= F(r["max_size_in"]))
            in_ft = F(row["min_in_per_ft"])
            min_pct = in_ft / 12 * 100
            cid2 = res.log.add(f"min slope {e.id}", "min % = (in./ft) / 12 * 100; row = first with size <= max_size_in",
                               {"nominal_size_in": fmt(size, 2), "row_max_size_in": row["max_size_in"],
                                "min_in_per_ft": row["min_in_per_ft"]},
                               f"{fmt(min_pct, 3)} %", table["citation"])
            cits = [table["citation"], "F-SLOPE", "F-INFT"]
            if slope < min_pct:
                res.flags.append(Flag("SLOPE_BELOW_MIN", ERROR, (e.id,),
                                      f"{e.id} ({fmt(size, 2)} in.) slope {fmt(slope, 3)} % is below the code minimum "
                                      f"{fmt(min_pct, 3)} % ({row['min_in_per_ft']} in./ft).",
                                      cits, [cid, cid2], "Increase fall or re-route; gravity line keeps tier priority."))
            else:
                res.passes.append(f"{e.id}: slope {fmt(slope, 3)} % >= {fmt(min_pct, 3)} % ({table['citation']}) [{cid}, {cid2}]")
        if band:
            lo, hi = F(band[0]), F(band[1])
            if slope < lo or slope > hi:
                res.flags.append(Flag("SLOPE_OUTSIDE_PREFERENCE", INFO, (e.id,),
                                      f"{e.id} slope {fmt(slope, 3)} % is outside the thesis band {band[0]}-{band[1]} %. "
                                      f"Information only; the code table governs.",
                                      ["R2-BAND"], [cid]))


def _face_box(panel: Element, side: str, depth, width_min, height, floor):
    ax = "xy".index(side[1])
    other = 1 - ax
    mn, mx = [None] * 3, [None] * 3
    if side[0] == "+":
        mn[ax], mx[ax] = panel.box.max[ax], panel.box.max[ax] + depth
    else:
        mn[ax], mx[ax] = panel.box.min[ax] - depth, panel.box.min[ax]
    w = max(width_min, panel.box.size[other])
    c = (panel.box.min[other] + panel.box.max[other]) / 2
    mn[other], mx[other] = c - w / 2, c + w / 2
    mn[2], mx[2] = floor, floor + height
    return Box(tuple(mn), tuple(mx)), w


def check_nec(elems, P, config, res: Result):
    nec = config["nec"]
    floor = F(config.get("floor_mm", 0))
    underside = F(config["structure_underside_mm"])
    electrical = _cat(config, "electrical")
    if not nec.get("sprinkler_is_foreign", True):
        electrical |= _cat(config, "sprinkler_pipe")
    for p in elems:
        if p.category != "electrical_panel":
            continue
        if p.access_side not in ("+x", "-x", "+y", "-y"):
            raise ValueError(f"{p.id}: access_side (+x/-x/+y/-y) is required for a panel's working-space face")
        v = p.voltage_to_ground_v
        if v is None:
            raise ValueError(f"{p.id}: voltage_to_ground_v is required")
        cond = p.nec_condition or 1
        row = next((r for r in nec["working_depth_ft"] if v <= F(r["max_v"])), None)
        if row is None:
            raise ValueError(f"{p.id}: no working-depth row for {v} V")
        depth = F(row["condition"][str(cond)]) * MM_PER_FT
        width_min = F(nec["min_width_in"]) * MM_PER_IN
        height = max(F(nec["min_height_ft"]) * MM_PER_FT, p.box.max[2] - floor)
        ws, w = _face_box(p, p.access_side, depth, width_min, height, floor)
        c1 = res.log.add(f"NEC working space {p.id}",
                         "depth = table ft x 304.8; width = max(30 in x 25.4, equip width); "
                         "height = max(6.5 ft x 304.8, equip top - floor)",
                         {"voltage_to_ground_v": fmt(v, 0), "condition": cond + 0,
                          "condition_source": "input" if p.nec_condition else "default 1 (assumption)",
                          "table_depth_ft": row["condition"][str(cond)],
                          "equip_face_width_mm": fmt(p.box.size[1 - "xy".index(p.access_side[1])]),
                          "equip_top_mm": fmt(p.box.max[2]), "floor_mm": fmt(floor)},
                         f"depth {fmt(depth)} mm, width {fmt(w)} mm, height {fmt(height)} mm; box {_box_str(ws)}",
                         "NEC-110.26(A)")
        top = min(p.box.max[2] + F(nec["dedicated_above_ft"]) * MM_PER_FT, underside)
        ds = Box((p.box.min[0], p.box.min[1], floor), (p.box.max[0], p.box.max[1], top))
        c2 = res.log.add(f"NEC dedicated space {p.id}",
                         "footprint = equipment; top = min(equip top + 6 ft x 304.8, structure underside)",
                         {"equip_top_mm": fmt(p.box.max[2]), "structure_underside_mm": fmt(underside)},
                         f"box {_box_str(ds)}", "NEC-110.26(E)(1)")
        bad_ws, bad_ds = [], []
        for o in elems:
            if o.id == p.id:
                continue
            env = [envelope(o, x) for x in P[o.id]]
            hit = _worst([ws], env)
            if hit:
                cid = res.log.add(f"NEC working space {p.id} vs {o.id}", "F-AABB", {"element_envelope": _box_str(hit[3])},
                                  f"penetration {', '.join(fmt(x) for x in hit[1])} mm", "F-AABB")
                bad_ws.append(o.id)
                res.flags.append(Flag("NEC_WORKING_SPACE", ERROR, (p.id, o.id),
                                      f"{o.id} intrudes into the working space of panel {p.id}.",
                                      ["NEC-110.26(A)", "F-UNIT", "F-AABB"], [c1, cid],
                                      f"Relocate {o.id}; code requirement, not negotiable by hierarchy."))
            if o.category in electrical:
                continue
            hit = _worst([ds], env)
            if hit:
                cid = res.log.add(f"NEC dedicated space {p.id} vs {o.id}", "F-AABB", {"element_envelope": _box_str(hit[3])},
                                  f"penetration {', '.join(fmt(x) for x in hit[1])} mm", "F-AABB")
                bad_ds.append(o.id)
                res.flags.append(Flag("NEC_DEDICATED_SPACE", ERROR, (p.id, o.id),
                                      f"{o.id} ({o.category}, foreign to electrical) passes through the dedicated "
                                      f"space above panel {p.id}.",
                                      ["NEC-110.26(E)(1)", "F-UNIT", "F-AABB"], [c2, cid],
                                      f"Re-route {o.id} outside the panel footprint, or provide protection per "
                                      f"110.26(E)(1)(b)/(c) of the adopted edition (engineer's call)."))
        if not bad_ws:
            res.passes.append(f"{p.id}: NEC working space clear [{c1}]")
        if not bad_ds:
            res.passes.append(f"{p.id}: NEC dedicated space clear of foreign systems [{c2}]")


def check_nfpa_obstruction(elems, config, res: Result):
    cfg = config["nfpa13"]
    limit = F(cfg["obstruction_width_ft"]) * MM_PER_FT
    ducts = [e for e in elems if e.category in set(cfg["obstruction_categories"])]
    heads = [e for e in elems if e.category in _cat(config, "sprinkler_head")]
    for d in ducts:
        cross = d.box.size[1 - d.run_axis()]
        width = cross + 2 * d.insulation_mm
        cid = res.log.add(f"NFPA 13 width {d.id}", "width = cross-run plan size + 2 x insulation; limit = 4 ft x 304.8",
                          {"cross_run_mm": fmt(cross), "insulation_mm": fmt(d.insulation_mm)},
                          f"width {fmt(width)} mm vs limit {fmt(limit)} mm", "NFPA13-OBSTR-4FT")
        if width <= limit:
            continue
        below = [h for h in heads
                 if h.box.max[2] <= d.box.min[2]
                 and h.box.min[0] < d.box.max[0] and d.box.min[0] < h.box.max[0]
                 and h.box.min[1] < d.box.max[1] and d.box.min[1] < h.box.max[1]]
        if below:
            res.passes.append(f"{d.id}: {len(below)} sprinkler head(s) modeled below (spacing not checked) [{cid}]")
            continue
        if not heads:
            msg = (f"{d.id} is {fmt(width)} mm wide (> 4 ft): sprinklers required below. The export has no "
                   f"sprinkler heads, so this cannot be verified.")
            sev = WARNING
        else:
            msg = f"{d.id} is {fmt(width)} mm wide (> 4 ft) and no sprinkler head is modeled below it."
            sev = ERROR
        res.flags.append(Flag("NFPA13_OBSTRUCTION", sev, (d.id,), msg,
                              ["NFPA13-OBSTR-4FT", "F-UNIT"], [cid],
                              "Add sprinklers below the duct (fire protection designer), per adopted NFPA 13 edition."))


def run_all(elems, config) -> Result:
    res = Result()
    P = {e.id: pieces(e, config, res.log) for e in elems}
    hit = check_clashes(elems, P, config, res)
    check_zones(elems, P, config, res, hit)
    check_ceiling(elems, P, config, res)
    check_slopes(elems, config, res)
    check_nec(elems, P, config, res)
    check_nfpa_obstruction(elems, config, res)
    res.flags.sort(key=lambda f: (_SEV_ORDER[f.severity], f.kind, f.elements))
    for i, f in enumerate(res.flags, 1):
        f.id = f"F{i:03d}"
    return res
