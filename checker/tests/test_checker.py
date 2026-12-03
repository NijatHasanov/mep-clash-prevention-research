import json
from fractions import Fraction
from pathlib import Path

import pytest

from clash_checker import load_csv, run_all
from clash_checker.loaders import element_from_row
from clash_checker.model import Box

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config" / "default_project.json").read_text())
ALT = json.loads((ROOT / "config" / "readme_r1_proposal.json").read_text())
SAMPLE = ROOT / "samples" / "plenum_demo.csv"


def row(**kw):
    base = {k: "" for k in ("system", "name", "nominal_size_in", "od_mm", "insulation_mm", "flange_mm",
                            "hanger_zone_mm", "access_side", "access_depth_mm", "start_invert_mm", "end_invert_mm",
                            "length_mm", "flow_dir", "voltage_to_ground_v", "nec_condition")}
    base.update({k: str(v) for k, v in kw.items()})
    return element_from_row(base)


def flags(res, kind):
    return [f for f in res.flags if f.kind == kind]


def test_aabb_touching_is_not_overlap():
    a = Box((0, 0, 0), (10, 10, 10))
    assert a.penetration(Box((10, 0, 0), (20, 10, 10))) is None
    assert a.penetration(Box((9, 0, 0), (20, 10, 10))) == (1, 10, 10)


def test_slope_table_boundaries():
    # 1/8 in./ft = 1.041666...% exactly; 4 in. pipe at exactly that slope passes, just below fails.
    L = 12000
    ok = row(id="A", category="sanitary_drain", x_min=0, y_min=0, z_min=0, x_max=L, y_max=114, z_max=1,
             nominal_size_in=4, od_mm=114, start_invert_mm=3000, end_invert_mm=3000 - Fraction(125, 1), flow_dir="+x")
    bad = row(id="B", category="sanitary_drain", x_min=0, y_min=500, z_min=0, x_max=L, y_max=614, z_max=1,
              nominal_size_in=4, od_mm=114, start_invert_mm=3000, end_invert_mm=2876, flow_dir="+x")
    res = run_all([ok, bad], CFG)
    assert [f.elements for f in flags(res, "SLOPE_BELOW_MIN")] == [("B",)]


def test_8in_pipe_uses_1_16_in_per_ft_row():
    def pipe(drop):
        return row(id="P", category="sanitary_drain", x_min=0, y_min=0, z_min=0, x_max=10000, y_max=219, z_max=1,
                   nominal_size_in=8, od_mm=219, start_invert_mm=3000, end_invert_mm=3000 - drop, flow_dir="+x")
    res = run_all([pipe(53)], CFG)  # 0.53 %
    assert not flags(res, "SLOPE_BELOW_MIN")
    assert flags(res, "SLOPE_OUTSIDE_PREFERENCE")  # thesis 1-2 % band would have rejected it
    # 1/16 in./ft is 0.5208...%, so the rounded "0.52 %" is just below the minimum. Exact math catches it.
    assert flags(run_all([pipe(52)], CFG), "SLOPE_BELOW_MIN")


def test_reverse_slope():
    p = row(id="P", category="sanitary_drain", x_min=0, y_min=0, z_min=0, x_max=1000, y_max=114, z_max=1,
            nominal_size_in=4, od_mm=114, start_invert_mm=3000, end_invert_mm=3010, flow_dir="+x")
    assert flags(run_all([p], CFG), "SLOPE_REVERSE")


def test_insulation_turns_clear_into_soft_clash():
    beam = row(id="B", category="beam", x_min=0, y_min=0, z_min=3400, x_max=300, y_max=3000, z_max=4000)
    duct = row(id="D", category="duct", x_min=-1000, y_min=500, z_min=2900, x_max=1000, y_max=1000, z_max=3400)
    assert not run_all([beam, duct], CFG).flags
    duct.insulation_mm = Fraction(50)
    res = run_all([beam, duct], CFG)
    (f,) = flags(res, "SOFT_CLASH")
    assert "Move D" in f.proposal


def test_hierarchy_override_and_alt_config():
    pw = row(id="PW", category="pressurized_pipe", nominal_size_in=6, x_min=0, y_min=0, z_min=3000,
             x_max=5000, y_max=168, z_max=3168)
    sp = row(id="SP", category="sprinkler", nominal_size_in=3, x_min=0, y_min=100, z_min=3100,
             x_max=5000, y_max=189, z_max=3189)
    assert "Move PW" in run_all([pw, sp], CFG).flags[0].proposal  # thesis: pressurized below FP
    assert "Move SP" in run_all([pw, sp], ALT).flags[0].proposal  # R1 proposal: large mains above FP
    cfg = dict(CFG, overrides=[{"pair": ["PW", "SP"], "mover": "SP", "reason": "test", "by": "t"}])
    res = run_all([pw, sp], cfg)
    assert "Move SP" in res.flags[0].proposal and res.overrides_used


def test_nec_dedicated_space_exempts_electrical():
    panel = row(id="EP", category="electrical_panel", x_min=0, y_min=0, z_min=450, x_max=500, y_max=150,
                z_max=2000, access_side="+y", voltage_to_ground_v=120)
    tray = row(id="T", category="cable_tray", x_min=-1000, y_min=50, z_min=3000, x_max=1000, y_max=140, z_max=3100)
    pipe = row(id="W", category="pressurized_pipe", x_min=-1000, y_min=50, z_min=3200, x_max=1000, y_max=90, z_max=3240)
    res = run_all([panel, tray, pipe], CFG)
    assert [f.elements for f in flags(res, "NEC_DEDICATED_SPACE")] == [("EP", "W")]


def test_nec_working_space_depth_is_3ft():
    panel = row(id="EP", category="electrical_panel", x_min=0, y_min=0, z_min=450, x_max=500, y_max=150,
                z_max=2000, access_side="+y", voltage_to_ground_v=120)
    near = row(id="N", category="duct", x_min=0, y_min=1060, z_min=1000, x_max=500, y_max=1200, z_max=1500)
    far = row(id="N", category="duct", x_min=0, y_min=1065, z_min=1000, x_max=500, y_max=1200, z_max=1500)
    # 150 + 914.4 = 1064.4 mm
    assert flags(run_all([panel, near], CFG), "NEC_WORKING_SPACE")
    assert not flags(run_all([panel, far], CFG), "NEC_WORKING_SPACE")


def test_nfpa_wide_duct():
    duct = row(id="D", category="duct", x_min=0, y_min=0, z_min=2900, x_max=5000, y_max=1220, z_max=3300)
    head = row(id="H", category="sprinkler_head", x_min=8000, y_min=0, z_min=2700, x_max=8050, y_max=50, z_max=2760)
    res = run_all([duct, head], CFG)
    assert flags(res, "NFPA13_OBSTRUCTION")[0].severity == "ERROR"
    head2 = row(id="H2", category="sprinkler_head", x_min=1000, y_min=500, z_min=2700, x_max=1050, y_max=550, z_max=2760)
    assert not flags(run_all([duct, head, head2], CFG), "NFPA13_OBSTRUCTION")


def test_sample_dataset_expected_flags():
    res = run_all(load_csv(SAMPLE), CFG)
    got = sorted((f.kind, f.elements) for f in res.flags)
    assert got == sorted([
        ("CEILING_ZONE", ("SP2",)),
        ("HARD_CLASH", ("D1", "GD2")), ("HARD_CLASH", ("GD2", "PW1")), ("HARD_CLASH", ("GD2", "SP1")),
        ("HARD_CLASH", ("PW1", "SP1")), ("HARD_CLASH", ("T1", "C1")),
        ("NEC_DEDICATED_SPACE", ("EP1", "PW2")), ("NFPA13_OBSTRUCTION", ("D1",)),
        ("SLOPE_BELOW_MIN", ("GD1",)), ("ACCESS_ZONE", ("V1", "C1")), ("HANGER_ZONE", ("T1", "GD2")),
        ("SOFT_CLASH", ("B1", "D1")), ("SOFT_CLASH", ("B2", "D1")),
        ("SLOPE_OUTSIDE_PREFERENCE", ("GD2",)), ("SLOPE_UNVERIFIED", ("CD1",)),
    ])
    for f in res.flags:
        assert f.citations, f"{f.id} has no citation"
        assert f.calc_ids, f"{f.id} has no calc log entry"


def test_ifc_loader_smoke(tmp_path):
    ifcopenshell = pytest.importorskip("ifcopenshell")
    import ifcopenshell.api
    from clash_checker.loaders import load_ifc

    f = ifcopenshell.api.run("project.create_file", version="IFC4")
    proj = ifcopenshell.api.run("root.create_entity", f, ifc_class="IfcProject", name="t")
    ifcopenshell.api.run("unit.assign_unit", f)  # SI metres
    ctx = ifcopenshell.api.run("context.add_context", f, context_type="Model")
    body = ifcopenshell.api.run("context.add_context", f, context_type="Model", context_identifier="Body",
                                target_view="MODEL_VIEW", parent=ctx)
    site = ifcopenshell.api.run("root.create_entity", f, ifc_class="IfcSite", name="s")
    ifcopenshell.api.run("aggregate.assign_object", f, relating_object=proj, products=[site])

    def box(cls, name, x, y, z, w, d, h):
        el = ifcopenshell.api.run("root.create_entity", f, ifc_class=cls, name=name)
        ifcopenshell.api.run("spatial.assign_container", f, relating_structure=site, products=[el])
        import numpy as np
        m = np.eye(4); m[:3, 3] = (x, y, z)
        ifcopenshell.api.run("geometry.edit_object_placement", f, product=el, matrix=m)
        rep = ifcopenshell.api.run("geometry.add_wall_representation", f, context=body, length=w, height=h,
                                   thickness=d)
        ifcopenshell.api.run("geometry.assign_representation", f, product=el, representation=rep)
        return el

    box("IfcBeam", "beam", 0, 0, 3.4, 0.3, 3.0, 0.6)
    box("IfcDuctSegment", "duct", -1.0, 1.0, 3.2, 2.0, 0.5, 0.4)
    p = tmp_path / "t.ifc"
    f.write(str(p))
    elems = load_ifc(p, CFG)
    cats = sorted(e.category for e in elems)
    assert cats == ["beam", "duct"]
    duct = next(e for e in elems if e.category == "duct")
    assert duct.box.min[2] == 3200 and duct.insulation_mm == 50  # metres -> mm; config default inflation
    res = run_all(elems, CFG)
    assert [f.kind for f in res.flags] == ["HARD_CLASH"]
