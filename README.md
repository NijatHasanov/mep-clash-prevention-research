# Root Causes of MEP Clashes and Rules for an Auditable Coordination Agent

**Author:** Nijat Hasanov
**Status:** Working paper, v0.1 (2026-12-02). Proposed rules are not yet adopted; see [Open items](#7-open-items).
**Scope:** Ceiling-plenum MEP coordination in building projects, as input to a neuro-symbolic MEP engineering agent.

---

## Abstract

Clash detection tools find geometric conflicts, but they do not explain why MEP models keep producing them. This paper states five root causes of MEP clashes, checks each against published studies, standards and practitioner sources, and derives rules for an AI coordination agent that proposes, but never silently applies, model changes. The sources support all five causes in direction. None of them ranks the causes by frequency or cost, so the rules are framed as configurable defaults rather than fixed truths. Two proposed rules need correction: the routing hierarchy, where sources disagree on order, and a 1-2% drain slope band, which leaves out pipes 8 in. and larger under IPC 704.1. No surveyed tool enforces a routing hierarchy or compares approved submittals with placed Revit families. Those two gaps are where the agent adds value.

## 1. Problem

Raw clash reports are large and noisy. In one office model, Navisworks reported 2,757 clashes [1]. In 415 structure vs pipe clashes from a mall model, about 43% were tolerable "pseudo conflicts", and two experts disagreed on about 20% of the labels [2]. Counting clashes therefore says little about cost. The useful question is which upstream decisions create the clashes that cause rework, and which rules would prevent them before fabrication.

Constraints on any answer:

- Engineers of record carry legal liability, so every flag must cite its source (code section and edition, standard clause, or specification page).
- All numeric checks run in deterministic code with calculation logs, never in free-text model output.
- Model changes are proposals that a human approves.

## 2. Method

A literature and tool review (2026-12-02) covering peer-reviewed clash and rework studies, NBIMS-US V3 5.5, code commentary for NEC, NFPA 13 and IPC, contractor coordination manuals, and vendor documentation for clash and Revit MCP tools. Code values were accepted only when 2-3 independent sources matched. Full evidence review: [MEP Clash Root Causes: Evidence Review](https://claude.ai/artifact/8c8Wyayb9xk3ukhQCRisJ5).

**Limits.** Figures from Yu et al. 2026 and the Tatum & Korman routing order come from partial text plus a summary. Code values come from secondary commentary, not the code text. Check both against primary sources before citing them in a stamped document.

## 3. Five root causes and the evidence

| # | Root cause | Verdict | Strongest evidence | Weak spot |
|---|---|---|---|---|
| 1 | Gravity drainage vs beams and main ducts is the top geometric conflict | Partly supported | Practitioner guides rank drainage as the hardest service to move [9][10] | No study counts it as most frequent. In one model, wall vs pipe was 51.9% of 1,279 arch/structure vs MEP clashes [1] |
| 2 | Soft clashes from missing insulation, access and maintenance clearance | Supported | NBIMS-US V3 5.5.4.8 requires insulation, hangers, seismic restraints and maintenance clearances in the model [5] | No share-of-clashes figure found |
| 3 | Late design changes and unsynced revisions vs prefabrication | Supported in direction | Rework from client changes and document errors was 2.4-3.15% of contract value on two projects [6] | No MEP-prefab figure. A 2026 study of one contractor found 0.38-0.76% [8] |
| 4 | Late electrical and fire protection coordination (NEC working space, NFPA 13 obstructions) | Code basis confirmed | NEC 110.26 and the NFPA 13 over-4-ft obstruction rule verified in 2-3 sources [12-17] | No data shows these are the costliest. They come late because they sit last in every routing order |
| 5 | Approved-equal submittals differ from the basis of design | Supported by one case | AHU submittal about 5 ft longer, 2 ft wider and 1 ft taller, with ports no drawing showed [11] | One anecdote. No statistics found |

### 3.1 Gravity drainage

The evidence supports "hardest to move", not "most frequent". BIM Corner states that in a clash with a drainage pipe, "95% of the time, the other system has to move" [9]. That is practitioner opinion. Measured clash counts point elsewhere: wall vs pipe 51.9%, wall vs duct 28.0%, floor vs pipe 6.8% (beams excluded from that study) [1]. The classic Stanford study lists HVAC dry first because of its size ("commonly used as a base") and places gravity plumbing third, calling its slope "essential for system performance" [3].

### 3.2 Soft clashes

Best supported of the five. NBIMS-US V3 5.5.4.8: "Supports, hangers, seismic restraints" and "insulation, structural zones of influence, serviceability access, and maintenance clearances shall be included" [5]. BIM Corner calls missing insulation "one of the most common sources of on-site clashes"; a 1200x500 mm duct with 50 mm insulation becomes 1300x600 mm [9]. Solibri defines a soft clash as missing space "for installation, access, or maintenance" [18]; Resolve gives the same reasoning [19].

### 3.3 Late changes and revision drift

Rework is well measured, but no study isolates MEP prefabrication. Two Australian projects: rework 3.15% and 2.4% of contract value, mainly from client changes and contract document errors [6]. Across 346 projects of one contractor, 0.45% of rework events caused 34% of rework cost, and rework cut mean yearly profit by 28% [7]. A 2026 study found field rework of 0.38% of contract value before completion and 0.76% including post-completion, with costs underreported by 300% [8]. A 2022 review notes that the "virtual representation of components is different from the actual components installed on site" [4].

### 3.4 Electrical and fire protection code zones

Section numbers change between editions, so the agent must cite the edition the project has adopted.

| Rule | Requirement | Edition notes | Sources |
|---|---|---|---|
| NEC 110.26(A)(1) working depth | 3 ft (900 mm) for 0-150 V, all three conditions | Table 110.26(A)(1) | [12][13] |
| NEC 110.26(A)(2)-(3) width, height | 30 in. or equipment width, whichever is greater; 6.5 ft or equipment height, whichever is greater | Same in both sources | [12][13] |
| NEC 110.26(E)(1) dedicated space | Equipment footprint, floor to 6 ft above equipment or to structural ceiling. No foreign piping or ducts; sprinkler piping not allowed | Was 110.26(F) in older editions | [13][14] |
| NFPA 13 obstruction over 4 ft wide | Sprinklers required below it | 8.5.5.3 (2016); Chapter 10 (2022) | [15][16][17] |
| NFPA 13 three-times rule | Sprinkler at least 3x the obstruction dimension away, up to 24 in. | 2022 numbering from a summary, not verbatim | [15][17] |

Tatum & Korman add an electrical limit: conduit bends must total "less than 360 total degrees" between pull points [3]. Electrical is flexible, but not free.

### 3.5 Approved-equal submittals

The weakest claim by evidence count. AUGI states that the approved submittal "ultimately dictates what is going to be installed and, thus, what is to be modeled" [11]. Its example AHU arrived about 5 ft longer, 2 ft wider and 1 ft taller than designed. No study measures how often this happens.

## 4. Proposed agent rules

Each rule is a default that the project can override, and every override is logged.

### R1. Plenum routing hierarchy (configurable)

No two sources give the same order. All put electrical last; they disagree on ducts, fire protection and the ceiling.

| Rank | Original thesis | BIM Corner [9] | Carter manual [10] | Tatum & Korman 1999 [3] |
|---|---|---|---|---|
| 1 | Structure + ceiling | Gravity drainage | Structure, partitions | HVAC dry (ducts) |
| 2 | Gravity drainage | HVAC mains | Equipment locations + access | HVAC wet |
| 3 | HVAC mains | Pressurized pipe + fire protection | Ceiling + recessed lights | Plumbing, gravity |
| 4 | Fire protection | Electrical | Gravity drains | Plumbing, pressure |
| 5 | Pressurized water | | High-pressure duct, then large pipe mains | Process piping, then fire protection |
| 6 | Electrical | | Low-pressure duct, fire protection, small pipe + conduit | Electrical, controls, telecom |

Proposed default:

1. Structure, fixed ceiling heights, **equipment access zones and ceiling/light fixture layout** (per Carter [10]).
2. Gravity drainage, storm and condensate (slope-locked, see R2).
3. Main HVAC ducts and risers.
4. Large pressurized pipe mains, then fire protection mains and branches (split pipe **by size**, per Carter [10]).
5. Small pressurized pipe.
6. Electrical trays and conduit, respecting bend limits [3] and panel working space (R3).

Tie-break by **cost to move** (BIM Corner: "how hard is it for you to move?" [9]). The project can reorder tiers, for example duct-first on duct-dominated floors as in Tatum & Korman [3].

### R2. Drain slope from the adopted code table, not a flat band

The thesis band of 1-2% misses large pipe. IPC 704.1 minimum slopes, per two secondary sources [20][21] (see also ICC commentary [29]):

| Pipe size | Minimum slope |
|---|---|
| 2-1/2 in. and smaller | 1/4 in./ft (2.08%) |
| 3 to 6 in. | 1/8 in./ft (1.04%) |
| 8 in. and larger | 1/16 in./ft (0.52%) |

Neither source names the IPC edition. The agent reads values from the adopted code's text and logs the edition. Storm and condensate slopes are not yet verified.

### R3. Soft-clash inflation per element and per code volume

- Inflate each element by its own insulation parameter, not one flat offset. Navisworks already has an Insulation Thickness ignore rule usable with Clearance tests [23].
- Add hanger rod zones, damper access doors, VAV filter pull, coil pull and valve wrench clearance.
- Model the NEC volumes separately: working space excludes everything, dedicated space excludes only foreign systems. One merged box over-flags electrical work.
- Pair inflation with ignore and triage rules, because larger boxes raise false positives on reports that already hold about 43% noise [2].

### R4. Revision sync

Flag any structural or architectural revision issued after an MEP fabrication revision that touches the same zone, before spools are released.

### R5. Submittal-to-BIM delta audit

Before fabrication, compare approved submittal dimensions, connection locations and service clearances with the placed Revit family. The Revit MCP server can read family parameters [24][25]; the submittal side needs a separate parser. Deltas are reported, not auto-fixed.

### R6. Human-in-the-loop execution

All model edits are proposals with a summary, assumptions and missing inputs. Autodesk's own guidance for its Revit MCP server is to "review the proposed changes before accepting them" [25].

## 5. Gaps in the original thesis

- **Ceiling height and plenum depth.** The governing constraint. Carter ranks the ceiling system above gravity drains [10]. The agent must check available depth against stacked services, not assume it.
- **Wall and floor penetrations.** 89% of counted arch/structure vs MEP clashes in Yu et al. (wall 88.5%, floor 10.9%) [1]. Sleeves, firestopping and openings matter as much as plenum routing.
- **Hangers, supports and seismic restraints.** Required by NBIMS 5.5.4.8 [5]. ASCE 7 Chapter 13 bracing not yet verified.
- **Noise and labelling.** Triage rules are needed before ranking anything [2].
- **LOD.** NBIMS 5.5 sets no numeric LOD. LOD 350 is often cited, but the only source found was an exam-prep page. AUGI calls the AIA LOD definitions "so vague I consider it useless" [11].
- **Coordination scope.** NBIMS treats one to three rounds of clash resolution as standard and says coordination does not include adding pipe, ductwork or fittings [5], which bears on who pays for a reroute.
- **Code edition and jurisdiction.** NFPA 13 moved from Chapter 8 (2016) to Chapter 10 (2022); NEC dedicated space moved from 110.26(F) to (E).

## 6. Tool gap analysis

| Tool | Clearance / soft clash | Rules and filtering | Automation and write access |
|---|---|---|---|
| Navisworks Clash Detective [22][23] | Clearance test with distance tolerance. Autodesk: "Clearance clashes are not the same as 'soft' clashes" | Ignore rules, including Insulation Thickness | Not covered on pages read |
| ACC Model Coordination [26] | None. Fixed 0.5 mm tolerance, "not currently configurable" | Search sets, object exclusions (e.g. hangers). No clashes within one model | Runs automatically on new models |
| Solibri [18] | Clearance zones, tolerance-based checks | Rule-based checking, exclusions, priority-based management | Runs on new model versions. No API described |
| Revizto [27] | Not covered by the 2020 blog read | Issue tracking, BCF import | Not covered |
| Autodesk Revit Public MCP [24][25] | None | Query Model filters by category, level, bounding box, parameters | Read server in Revit 2027; help page lists separate Write and Experimental servers |
| Community Revit MCP (pyRevit Routes) [28] | None | Read model, levels, parameters | Write tools incl. arbitrary IronPython; changes shown for review in Revit. MIT, not certified |

**Gap:** no surveyed tool enforces a routing hierarchy (R1), applies code-specific clearance volumes (R3), or audits submittals against the model (R5). Those are the agent's contribution. The Autodesk blog (June 2026) says write access is planned while the help page already lists a Write server, so check the current tool list before relying on write access.

## 7. Open items

- [ ] Map SBC (Saudi Building Code) sections to IPC, NEC and NFPA 13 equivalents, verified against SBC text.
- [ ] Verify ASCE 7 Chapter 13 seismic bracing requirements (HCAI OPM-0403 could not be loaded).
- [ ] Verify storm and condensate minimum slopes for R2.
- [ ] Confirm Yu et al. 2026 figures and the Tatum & Korman order against full texts.
- [ ] Check Revizto's current clash engine docs and a pyRevit clearance tool.
- [ ] Unread sources: ASCE COENG-17676 (clash risk and relevance), University of Alberta clash ML thesis.
- [ ] Nijat to accept or reject the R1 and R2 refinements before they become agent defaults.

## 8. Demo: deterministic plenum clash checker

`checker/` is a small Python tool that runs rules R1-R3 plus three code checks on exported element data. It is a demo on synthetic data, not a production tool. All numbers are computed in code with exact fractions; nothing is estimated by a language model. It proposes moves and never edits a model.

**Checks**

| Check | Rule / source | Citation status |
|---|---|---|
| Hard clash (raw boxes) and soft clash (box + insulation + flange) | R3, NBIMS-US V3 5.5.4.8 [5] | R3 proposal; NBIMS verified |
| Hanger zone (element top to structure) and access zones (VAV, filter pull, valves) | R3; zone depths are project inputs | Proposal / assumption |
| Who moves: lower-priority tier moves; ties go to the smaller section | R1, from `config/*.json`, overridable per pair | Proposal |
| Ceiling zone intrusion | Section 5; ceiling height is a project input | Assumption |
| Gravity drain minimum slope by pipe size | IPC Table 704.1 (2018) [20][21][29] | Verified, 3 secondary sources |
| Thesis 1-2% slope band | Original R2 | INFO only; the code table governs |
| Panel working space (depth, 30 in. width, 6.5 ft height) | NEC 110.26(A) [12][13] | 0-150 V row verified; 151-600 V row single source |
| Panel dedicated space, no foreign pipe or duct | NEC 110.26(E)(1) [13][14] | Verified, 2 sources |
| Ducts over 4 ft wide need sprinklers below | NFPA 13-2016 8.5.5.3 [15][16] | Verified, 2 sources; 2022 section number not verified |
| Storm and condensate slope | None configured | UNVERIFIED, reported as INFO |

**Run it** (Python 3.9+, no dependencies for CSV input):

```bash
cd checker
python -m clash_checker samples/plenum_demo.csv --out out                 # thesis hierarchy
python -m clash_checker samples/plenum_demo.csv --config config/readme_r1_proposal.json --out out
python -m pytest -q                                                       # 11 tests
pip install ifcopenshell && python -m clash_checker model.ifc --out out   # optional IFC input
```

Output: `out/report.md` (flags table, cited sources, calc log), `report.json`, `calc_log.csv`. Exit code 1 if any ERROR. A pre-run report is in [`checker/samples/output/report.md`](checker/samples/output/report.md).

**Sample result.** The 15-element corridor (`checker/samples/plenum_demo.csv`) gives 9 errors, 4 warnings and 2 info flags. Examples:

- The 8 in. building drain crosses the duct main, chilled water and sprinkler main. Each of those moves, because gravity is tier 2.
- A 4 in. drain at 1.00% fails IPC (1/8 in./ft = 1.042%), although it sits inside the thesis 1-2% band. An 8 in. drain at 0.60% passes IPC but falls outside that band. Both show why R2 uses the code table.
- 50 mm insulation plus 25 mm flanges turn a duct that touches two beams into soft clashes.
- A domestic water pipe runs through the dedicated space above a panel. A 1,500 mm duct has no sprinkler head below it.
- Switching to `readme_r1_proposal.json` flips one decision: the 6 in. chilled water main now holds and the sprinkler main moves.

**Input format.** One row per element, in mm: `id, category, x/y/z_min, x/y/z_max`, plus optional `nominal_size_in, od_mm, insulation_mm, flange_mm, hanger_zone_mm, access_side, access_depth_mm`. Gravity lines add `start_invert_mm, end_invert_mm, flow_dir` and are split into 500 mm segments so a sloped run is not one oversized box. Panels add `voltage_to_ground_v, nec_condition` and the front face as `access_side`. Categories: `beam, column, duct, hvac_equipment, sanitary_drain, storm_drain, condensate, sprinkler, sprinkler_head, pressurized_pipe, cable_tray, conduit, electrical_panel`.

**Limits.**

- Axis-aligned boxes only. Round and diagonal elements are over-sized.
- The invert is treated as the outside bottom of the pipe (wall thickness ignored).
- IFC input reads boxes only. It has no inverts, so slope is skipped, uses default insulation per category, and classes pipes by system-name keywords.
- Hanger zones are continuous, not placed at the actual hanger spacing.
- NEC working space is centred on the panel, and the condition defaults to 1 when it is not given.
- The NFPA check only tests whether a head exists below the duct. Spacing is not checked.
- Connected elements need an `ignore_pairs` entry in the config. Each one is listed in the report.

## References

1. Yu, Lee, Lee & Koo. Transformer-based multi-view learning for BIM clash classification. *J. Computational Design & Engineering* 13(4), 2026. https://academic.oup.com/jcde/article/13/4/227/8537782
2. Huang & Lin. Automatic Classification of Design Conflicts. ISARC 2019. https://www.iaarc.org/publications/fulltext/ISARC_2019_Paper_82.pdf
3. Tatum & Korman. MEP Coordination in Building and Industrial Projects. Stanford CIFE WP054, 1999. https://swap.stanford.edu/was/20150619185847mp_/http://cife.stanford.edu/sites/default/files/WP054.pdf
4. Teo et al. Enhancing the MEP Coordination Process with BIM. *Sensors* 22(13), 2022. https://pmc.ncbi.nlm.nih.gov/articles/PMC9269687/
5. NBIMS-US V3 5.5, MEP Spatial Coordination Requirements. https://www.nibs.org/files/pdfs/nbimsv3/NBIMS-US_V3_5.5_MEP_Spatial_Coordination_Requirements.pdf
6. Love & Sohal. Capturing rework costs in projects. *Managerial Auditing Journal*, 2003. https://ro.ecu.edu.au/ecuworks/3143/
7. Love et al. The Costs of Rework. *Production Planning & Control*, 2018. https://www.researchgate.net/publication/326837736_The_Costs_of_Rework_Insights_from_Construction_and_Opportunities_for_Learning
8. ASCE. How much does field rework in construction actually cost? Jan 2026. https://www.asce.org/publications-and-news/civil-engineering-source/article/2026/01/22/how-much-does-field-rework-in-construction-actually-cost
9. BIM Corner. The one BIM coordination rule nobody ever told you. https://bimcorner.com/the-one-bim-coordination-rule-nobody-ever-told-you/
10. Carter & Carter. Coordination Drawing Guidelines (policy manual 3.9.3). https://www.manula.com/manuals/carter-carter-constructio/c-c-policy-procedure-manual/1/en/topic/3-9-3-coordination-drawing-guidelines
11. AUGI. The ABCs of MEP Construction Modeling, Part 2. https://www.augi.com/articles/detail/the-abcs-of-mep-construction-modeling-part-2
12. IAEI Magazine, Jul-Aug 2020. Working space requirements for electrical panelboards. https://iaeimagazine.org/issue/july-august-2020/working-space-requirements-for-electrical-panelboards/
13. EC&M, 2023. NEC requirements for working clearances. https://www.ecmweb.com/national-electrical-code/code-basics/article/21259374/nec-requirements-for-working-clearances
14. EC&M, 2009. How much working space is enough? https://www.ecmweb.com/code-basics/how-much-working-space-enough
15. CSE. Sprinkler installations and obstructions. https://www.csemag.com/articles/sprinkler-installations-and-obstructions/
16. MeyerFire. When is the 4 ft sprinkler obstruction rule met? https://meyerfire.com/daily/when-is-the-4-ft-sprinkler-obstruction-rule-met
17. QRFS. Fire sprinkler obstructions: the rules for nonstructural objects. https://blog.qrfs.com/427-fire-sprinkler-obstructions-the-rules-for-nonstructural-objects/
18. Solibri. Clash detection. https://www.solibri.com/solutions/clash-detection
19. Resolve. MEP coordination process in BIM. https://www.resolvebim.com/blog/mep-coordination-process-bim
20. archtoolbox. Pipe slope. https://archtoolbox.com/pipe-slope
21. open-exam-prep. Drainage installation slopes. https://open-exam-prep.com/study-guides/icc-commercial-plumbing/sanitary-drainage-systems/drainage-installation-slopes
22. Autodesk Navisworks 2019 help, Clash Detective. https://help.autodesk.com/cloudhelp/2019/ENU/Navisworks/files/GUID-B13377D4-8AFA-4E95-8435-C6DC4DF26AF4.htm
23. Autodesk Navisworks 2022 help, ignore rules. https://help.autodesk.com/cloudhelp/2022/ENU/Navisworks/files/GUID-5A4502DF-75DF-4BA2-A649-35A921E3BBCD.htm
24. Autodesk blog, Revit public MCP server, 17 Jun 2026. https://www.autodesk.com/blogs/aec/2026/06/17/revit-public-mcp-server/
25. Autodesk help, Revit MCP server. https://help.autodesk.com/cloudhelp/ENU/ADSKMCP-RevitMcp/files/ADSKMCP_RevitMcp_revit_mcp_server_html.html
26. Autodesk ACC Model Coordination clash FAQs. https://help.autodesk.com/cloudhelp/ENU/Coord-Clashes/files/Model_Coord_Clash_FAQs.html
27. Revizto. There is more than one way to clash check a model. https://revizto.com/en/there-is-more-than-one-way-to-clash-check-a-model
28. mcp-servers-for-revit / mcp-server-for-revit-python. https://github.com/mcp-servers-for-revit/mcp-server-for-revit-python
29. ICC Building Safety Journal. Plumbing code essentials: installation. https://iccsafe.org/building-safety-journal/bsj-technical/plumbing-code-essentials-installation/

---

*Not engineering advice. Code values are from secondary commentary; verify against the adopted edition before use on a stamped document.*
