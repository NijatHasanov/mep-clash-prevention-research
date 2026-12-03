"""Citation registry. Every flag and every calc-log entry points at one of these ids.

Status values:
  VERIFIED-2+   value matched in 2-3 independent secondary sources (not the code text itself)
  SINGLE-SOURCE value seen in one source only
  PROPOSAL      project rule from the working paper, not yet adopted by the engineer of record
  ASSUMPTION    project/manufacturer input, not a code value
  FORMULA       deterministic math, no external source needed
  UNVERIFIED    no verified source; result is informational only
"""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Citation:
    id: str
    text: str
    edition: str
    status: str
    sources: tuple = field(default_factory=tuple)


_C = [
    Citation(
        "IPC-704.1",
        "Minimum slope of horizontal drainage piping: 2-1/2 in. or less = 1/4 in./ft; "
        "3 to 6 in. = 1/8 in./ft; 8 in. or larger = 1/16 in./ft.",
        "IPC 2018 (ICC IPC Essentials p.61 names 2018). Other sources name no edition. "
        "Check the edition the project adopted.",
        "VERIFIED-2+",
        (
            "https://www.iccsafe.org/wp-content/uploads/2018_ipc_ess_p61.pdf",
            "https://www.engineeringtoolbox.com/drainage-pipe-pitch-d_1105.html",
            "https://open-exam-prep.com/study-guides/co-plumber/sanitary-drainage-sizing/slope-and-horizontal-drainage-installation",
            "https://archtoolbox.com/pipe-slope",
        ),
    ),
    Citation(
        "NEC-110.26(A)",
        "Working space: depth per Table 110.26(A)(1) (0-150 V to ground: 3 ft for Conditions 1, 2 and 3); "
        "width = greater of 30 in. or equipment width; height = greater of 6.5 ft or equipment height. "
        "No equipment of any kind may occupy it.",
        "0-150 V row confirmed for 2011, 2020 and 2023 NEC commentary. "
        "151-600 V row (3 / 3.5 / 4 ft) is from IAEI 2013 only (SINGLE-SOURCE).",
        "VERIFIED-2+",
        (
            "https://iaeimagazine.org/2013/julyaugust-2013/working-space-for-electrical-equipment/",
            "https://iaeimagazine.org/issue/july-august-2020/working-space-requirements-for-electrical-panelboards/",
            "https://www.ecmweb.com/national-electrical-code/code-basics/article/21259374/nec-requirements-for-working-clearances",
        ),
    ),
    Citation(
        "NEC-110.26(E)(1)",
        "Dedicated electrical space: equipment width x depth, from floor to 6 ft above the equipment or to the "
        "structural ceiling, whichever is lower. No piping, ducts or equipment foreign to the electrical "
        "installation.",
        "110.26(E) in current editions; 110.26(F) in older editions. Sprinkler-pipe treatment: read "
        "110.26(E)(1)(c) of the adopted edition (this tool flags it as foreign by default).",
        "VERIFIED-2+",
        (
            "https://www.ecmweb.com/national-electrical-code/code-basics/article/21259374/nec-requirements-for-working-clearances",
            "https://www.ecmweb.com/code-basics/how-much-working-space-enough",
        ),
    ),
    Citation(
        "NFPA13-OBSTR-4FT",
        "Sprinklers shall be installed below fixed obstructions (e.g. ducts) more than 4 ft (1.2 m) wide.",
        "NFPA 13-2016 8.5.5.3 (confirmed in 2 sources). NFPA 13-2022 moved it to Chapter 10; the 2022 "
        "section number is not verified.",
        "VERIFIED-2+",
        (
            "https://meyerfire.com/daily/when-is-the-4-ft-sprinkler-obstruction-rule-met",
            "https://www.csemag.com/articles/sprinkler-installations-and-obstructions/",
            "https://open-exam-prep.com/study-guides/nicet-water-based/sprinkler-obstruction-clearance/continuous-suspended-obstructions",
        ),
    ),
    Citation(
        "NBIMS-5.5.4.8",
        "Supports, hangers, seismic restraints, insulation, serviceability access and maintenance clearances "
        "shall be included in the coordination model.",
        "NBIMS-US V3 5.5 (primary document).",
        "VERIFIED-2+",
        ("https://www.nibs.org/files/pdfs/nbimsv3/NBIMS-US_V3_5.5_MEP_Spatial_Coordination_Requirements.pdf",),
    ),
    Citation(
        "R1-HIERARCHY",
        "Plenum routing hierarchy: the element in the lower-priority tier moves. Tier order comes from the "
        "project config and can be overridden; every override is logged.",
        "Working paper section 4, R1. Sources disagree on order (BIM Corner, Carter manual, Tatum & Korman 1999).",
        "PROPOSAL",
        (
            "https://bimcorner.com/the-one-bim-coordination-rule-nobody-ever-told-you/",
            "https://www.manula.com/manuals/carter-carter-constructio/c-c-policy-procedure-manual/1/en/topic/3-9-3-coordination-drawing-guidelines",
            "https://swap.stanford.edu/was/20150619185847mp_/http://cife.stanford.edu/sites/default/files/WP054.pdf",
        ),
    ),
    Citation(
        "R1-TIEBREAK",
        "Same tier: the element with the smaller cross-section moves (proxy for 'cost to move').",
        "Working paper R1 tie-break; the area proxy is this tool's assumption.",
        "ASSUMPTION",
        ("https://bimcorner.com/the-one-bim-coordination-rule-nobody-ever-told-you/",),
    ),
    Citation(
        "R2-BAND",
        "Thesis preference band for gravity drain slope, 1-2%. Reported as INFO only; the code table governs.",
        "Working paper R2 (original thesis, not adopted).",
        "PROPOSAL",
        (),
    ),
    Citation(
        "R3-INFLATION",
        "Soft-clash envelope = element box inflated by its own insulation + flange allowance; plus hanger "
        "zone (up to structure) and access/maintenance zones as separate volumes.",
        "Working paper R3. Inflation values are per-element inputs.",
        "PROPOSAL",
        ("https://www.nibs.org/files/pdfs/nbimsv3/NBIMS-US_V3_5.5_MEP_Spatial_Coordination_Requirements.pdf",),
    ),
    Citation(
        "ACCESS-INPUT",
        "Access/maintenance zone depth (VAV controls, filter pull, damper doors, valve wrench) is a "
        "manufacturer or project input, not a code value.",
        "n/a",
        "ASSUMPTION",
        (),
    ),
    Citation(
        "CEILING-ZONE",
        "Nothing in the plenum may extend below the ceiling zone top (ceiling height + grid/fixture allowance) "
        "set in the project config.",
        "Working paper section 5 (ceiling height is the governing constraint). Value is a project input.",
        "ASSUMPTION",
        ("https://www.manula.com/manuals/carter-carter-constructio/c-c-policy-procedure-manual/1/en/topic/3-9-3-coordination-drawing-guidelines",),
    ),
    Citation(
        "SLOPE-UNVERIFIED",
        "No verified minimum slope configured for this system type (storm, condensate). Slope is computed "
        "and reported only.",
        "Open item in the working paper.",
        "UNVERIFIED",
        (),
    ),
    Citation("F-AABB", "Axis-aligned boxes A and B overlap iff A.min < B.max and B.min < A.max on x, y and z. "
             "Penetration on an axis = min(A.max, B.max) - max(A.min, B.min).", "n/a", "FORMULA"),
    Citation("F-SLOPE", "slope % = (upstream invert - downstream invert) / horizontal length x 100", "n/a", "FORMULA"),
    Citation("F-INFT", "slope % = (in. per ft) / 12 x 100", "n/a", "FORMULA"),
    Citation("F-UNIT", "1 in. = 25.4 mm and 1 ft = 304.8 mm (exact, NIST SP 811)", "n/a", "FORMULA",
             ("https://www.nist.gov/pml/special-publication-811",)),
    Citation("F-SEGMENT", "Sloped runs are split into segments of the configured length; each segment's invert "
             "is linearly interpolated between upstream and downstream inverts.", "n/a", "FORMULA"),
]

CITATIONS = {c.id: c for c in _C}


def get(cid: str) -> Citation:
    return CITATIONS[cid]
