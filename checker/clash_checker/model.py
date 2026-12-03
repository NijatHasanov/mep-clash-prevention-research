"""Element, box geometry and the calculation log. All lengths are millimetres.

Numbers are held as fractions.Fraction so comparisons are exact and repeatable.
"""
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Optional

MM_PER_IN = Fraction(254, 10)   # exact, F-UNIT
MM_PER_FT = Fraction(3048, 10)  # exact, F-UNIT


def F(value) -> Optional[Fraction]:
    """Parse a CSV/JSON value into an exact Fraction (None for blanks)."""
    if value is None:
        return None
    s = str(value).strip()
    if s == "":
        return None
    return Fraction(s)


def fmt(x, nd=1) -> str:
    if x is None:
        return "-"
    return f"{float(x):.{nd}f}"


@dataclass(frozen=True)
class Box:
    min: tuple  # (x, y, z) Fractions
    max: tuple

    def inflate(self, d: Fraction) -> "Box":
        return Box(tuple(v - d for v in self.min), tuple(v + d for v in self.max))

    def penetration(self, other: "Box"):
        """Per-axis overlap depth if the boxes overlap (strict), else None. Formula F-AABB."""
        pen = []
        for i in range(3):
            p = min(self.max[i], other.max[i]) - max(self.min[i], other.min[i])
            if p <= 0:
                return None
            pen.append(p)
        return tuple(pen)

    @property
    def size(self):
        return tuple(self.max[i] - self.min[i] for i in range(3))


@dataclass
class Element:
    id: str
    category: str
    system: str
    name: str
    box: Box
    nominal_size_in: Optional[Fraction] = None
    insulation_mm: Fraction = Fraction(0)
    flange_mm: Fraction = Fraction(0)
    hanger_zone_mm: Fraction = Fraction(0)
    access_side: str = ""
    access_depth_mm: Fraction = Fraction(0)
    start_invert_mm: Optional[Fraction] = None
    end_invert_mm: Optional[Fraction] = None
    length_mm: Optional[Fraction] = None
    flow_dir: str = ""
    voltage_to_ground_v: Optional[Fraction] = None
    nec_condition: Optional[int] = None
    source: str = "csv"

    def run_axis(self) -> int:
        """Horizontal axis along which a linear element runs (longer plan extent)."""
        sx, sy, _ = self.box.size
        return 0 if sx >= sy else 1

    def cross_section_area(self) -> Fraction:
        sx, sy, sz = self.box.size
        return (sy if self.run_axis() == 0 else sx) * sz


@dataclass
class CalcEntry:
    id: str
    step: str
    formula: str
    inputs: dict
    result: str
    citation: str


@dataclass
class CalcLog:
    entries: list = field(default_factory=list)

    def add(self, step, formula, inputs, result, citation) -> str:
        cid = f"C{len(self.entries) + 1:04d}"
        self.entries.append(CalcEntry(cid, step, formula, inputs, result, citation))
        return cid
