# Plenum clash report: Demo corridor plenum (synthetic)

Input: `plenum_demo.csv` (15 elements). Hierarchy: **Thesis default (structure > gravity > ducts > fire protection > pressurized > electrical)** (status: PROPOSAL).
Flags: **9 errors, 4 warnings, 2 info.** Calc log: 31 entries.

All numbers come from `clash_checker` code; see the calc log ids in each row. Citation status `PROPOSAL`/`ASSUMPTION`/`UNVERIFIED` means the flag is not backed by a verified code value.

## Flags

| # | Severity | Check | Elements | Finding | Proposed action | Cites | Calc |
|---|---|---|---|---|---|---|---|
| F001 | ERROR | CEILING_ZONE | SP2 | SP2 drops 30.0 mm into the ceiling/fixture zone. | Raise SP2 (ceiling is tier 1 and holds), or RFI the ceiling height. | CEILING-ZONE (ASSUMPTION) | C0022 |
| F002 | ERROR | HARD_CLASH | D1, GD2 | D1 (duct) and GD2 (sanitary_drain) physically overlap; clearing needs 219.0 mm. | Move D1 (tier 3); GD2 holds (tier 2). | F-AABB (FORMULA), R1-HIERARCHY (PROPOSAL) | C0008, C0009 |
| F003 | ERROR | HARD_CLASH | GD2, PW1 | GD2 (sanitary_drain) and PW1 (pressurized_pipe) physically overlap; clearing needs 116.0 mm. | Move PW1 (tier 5); GD2 holds (tier 2). | F-AABB (FORMULA), R1-HIERARCHY (PROPOSAL) | C0010, C0011 |
| F004 | ERROR | HARD_CLASH | GD2, SP1 | GD2 (sanitary_drain) and SP1 (sprinkler) physically overlap; clearing needs 87.0 mm. | Move SP1 (tier 4); GD2 holds (tier 2). | F-AABB (FORMULA), R1-HIERARCHY (PROPOSAL) | C0012, C0013 |
| F005 | ERROR | HARD_CLASH | PW1, SP1 | PW1 (pressurized_pipe) and SP1 (sprinkler) physically overlap; clearing needs 38.0 mm. | Move PW1 (tier 5); SP1 holds (tier 4). | F-AABB (FORMULA), R1-HIERARCHY (PROPOSAL) | C0014, C0015 |
| F006 | ERROR | HARD_CLASH | T1, C1 | T1 (cable_tray) and C1 (conduit) physically overlap; clearing needs 23.0 mm. | Same tier 6: move C1 (smaller section); T1 holds. | F-AABB (FORMULA), R1-HIERARCHY (PROPOSAL), R1-TIEBREAK (ASSUMPTION) | C0016, C0017 |
| F007 | ERROR | NEC_DEDICATED_SPACE | EP1, PW2 | PW2 (pressurized_pipe, foreign to electrical) passes through the dedicated space above panel EP1. | Re-route PW2 outside the panel footprint, or provide protection per 110.26(E)(1)(b)/(c) of the adopted edition (engineer's call). | NEC-110.26(E)(1) (VERIFIED-2+), F-UNIT (FORMULA), F-AABB (FORMULA) | C0029, C0030 |
| F008 | ERROR | NFPA13_OBSTRUCTION | D1 | D1 is 1500.0 mm wide (> 4 ft) and no sprinkler head is modeled below it. | Add sprinklers below the duct (fire protection designer), per adopted NFPA 13 edition. | NFPA13-OBSTR-4FT (VERIFIED-2+), F-UNIT (FORMULA) | C0031 |
| F009 | ERROR | SLOPE_BELOW_MIN | GD1 | GD1 (4.00 in.) slope 1.000 % is below the code minimum 1.042 % (1/8 in./ft). | Increase fall or re-route; gravity line keeps tier priority. | IPC-704.1 (VERIFIED-2+), F-SLOPE (FORMULA), F-INFT (FORMULA) | C0023, C0024 |
| F010 | WARNING | ACCESS_ZONE | V1, C1 | C1 blocks the +x access/maintenance zone of V1 (33.0 mm). | Move C1 (tier 6); V1 holds (tier 3). | R3-INFLATION (PROPOSAL), NBIMS-5.5.4.8 (VERIFIED-2+), ACCESS-INPUT (ASSUMPTION), F-AABB (FORMULA), R1-HIERARCHY (PROPOSAL) | C0018, C0019 |
| F011 | WARNING | HANGER_ZONE | T1, GD2 | GD2 sits in the hanger/support path of T1 (219.0 mm). | Move T1 (tier 6); GD2 holds (tier 2). | R3-INFLATION (PROPOSAL), NBIMS-5.5.4.8 (VERIFIED-2+), F-AABB (FORMULA), R1-HIERARCHY (PROPOSAL) | C0020, C0021 |
| F012 | WARNING | SOFT_CLASH | B1, D1 | Insulation/flange envelopes of B1 and D1 overlap by 75.0 mm (raw geometry is clear). | Move D1 (tier 3); B1 holds (tier 1). | R3-INFLATION (PROPOSAL), NBIMS-5.5.4.8 (VERIFIED-2+), F-AABB (FORMULA), R1-HIERARCHY (PROPOSAL) | C0004, C0005 |
| F013 | WARNING | SOFT_CLASH | B2, D1 | Insulation/flange envelopes of B2 and D1 overlap by 75.0 mm (raw geometry is clear). | Move D1 (tier 3); B2 holds (tier 1). | R3-INFLATION (PROPOSAL), NBIMS-5.5.4.8 (VERIFIED-2+), F-AABB (FORMULA), R1-HIERARCHY (PROPOSAL) | C0006, C0007 |
| F014 | INFO | SLOPE_OUTSIDE_PREFERENCE | GD2 | GD2 slope 0.600 % is outside the thesis band 1-2 %. Information only; the code table governs. | - | R2-BAND (PROPOSAL) | C0025 |
| F015 | INFO | SLOPE_UNVERIFIED | CD1 | CD1 (condensate) slope = 1.000 %; no verified minimum configured. | - | SLOPE-UNVERIFIED (UNVERIFIED), F-SLOPE (FORMULA) | C0027 |

## Checks passed

- GD2: slope 0.600 % >= 0.521 % (IPC-704.1) [C0025, C0026]
- EP1: NEC working space clear [C0028]

## Ignored pairs (project triage rules)

- D1, V1: Connected: VAV inlet on supply main (triage rule)

## Routing hierarchy in use

| Tier | Label | Categories |
|---|---|---|
| 1 | Structure, ceiling, fixed equipment | beam, column, electrical_panel |
| 2 | Gravity drainage (slope-locked) | sanitary_drain, storm_drain, condensate |
| 3 | HVAC ducts and equipment | duct, hvac_equipment |
| 4 | Fire protection | sprinkler, sprinkler_head |
| 5 | Pressurized water | pressurized_pipe |
| 6 | Electrical trays and conduit | cable_tray, conduit |

## Citations

- **ACCESS-INPUT** [ASSUMPTION] Access/maintenance zone depth (VAV controls, filter pull, damper doors, valve wrench) is a manufacturer or project input, not a code value. *Edition:* n/a *Sources:* -
- **CEILING-ZONE** [ASSUMPTION] Nothing in the plenum may extend below the ceiling zone top (ceiling height + grid/fixture allowance) set in the project config. *Edition:* Working paper section 5 (ceiling height is the governing constraint). Value is a project input. *Sources:* https://www.manula.com/manuals/carter-carter-constructio/c-c-policy-procedure-manual/1/en/topic/3-9-3-coordination-drawing-guidelines
- **F-AABB** [FORMULA] Axis-aligned boxes A and B overlap iff A.min < B.max and B.min < A.max on x, y and z. Penetration on an axis = min(A.max, B.max) - max(A.min, B.min). *Edition:* n/a *Sources:* -
- **F-INFT** [FORMULA] slope % = (in. per ft) / 12 x 100 *Edition:* n/a *Sources:* -
- **F-SEGMENT** [FORMULA] Sloped runs are split into segments of the configured length; each segment's invert is linearly interpolated between upstream and downstream inverts. *Edition:* n/a *Sources:* -
- **F-SLOPE** [FORMULA] slope % = (upstream invert - downstream invert) / horizontal length x 100 *Edition:* n/a *Sources:* -
- **F-UNIT** [FORMULA] 1 in. = 25.4 mm and 1 ft = 304.8 mm (exact, NIST SP 811) *Edition:* n/a *Sources:* https://www.nist.gov/pml/special-publication-811
- **IPC-704.1** [VERIFIED-2+] Minimum slope of horizontal drainage piping: 2-1/2 in. or less = 1/4 in./ft; 3 to 6 in. = 1/8 in./ft; 8 in. or larger = 1/16 in./ft. *Edition:* IPC 2018 (ICC IPC Essentials p.61 names 2018). Other sources name no edition. Check the edition the project adopted. *Sources:* https://www.iccsafe.org/wp-content/uploads/2018_ipc_ess_p61.pdf; https://www.engineeringtoolbox.com/drainage-pipe-pitch-d_1105.html; https://open-exam-prep.com/study-guides/co-plumber/sanitary-drainage-sizing/slope-and-horizontal-drainage-installation; https://archtoolbox.com/pipe-slope
- **NBIMS-5.5.4.8** [VERIFIED-2+] Supports, hangers, seismic restraints, insulation, serviceability access and maintenance clearances shall be included in the coordination model. *Edition:* NBIMS-US V3 5.5 (primary document). *Sources:* https://www.nibs.org/files/pdfs/nbimsv3/NBIMS-US_V3_5.5_MEP_Spatial_Coordination_Requirements.pdf
- **NEC-110.26(A)** [VERIFIED-2+] Working space: depth per Table 110.26(A)(1) (0-150 V to ground: 3 ft for Conditions 1, 2 and 3); width = greater of 30 in. or equipment width; height = greater of 6.5 ft or equipment height. No equipment of any kind may occupy it. *Edition:* 0-150 V row confirmed for 2011, 2020 and 2023 NEC commentary. 151-600 V row (3 / 3.5 / 4 ft) is from IAEI 2013 only (SINGLE-SOURCE). *Sources:* https://iaeimagazine.org/2013/julyaugust-2013/working-space-for-electrical-equipment/; https://iaeimagazine.org/issue/july-august-2020/working-space-requirements-for-electrical-panelboards/; https://www.ecmweb.com/national-electrical-code/code-basics/article/21259374/nec-requirements-for-working-clearances
- **NEC-110.26(E)(1)** [VERIFIED-2+] Dedicated electrical space: equipment width x depth, from floor to 6 ft above the equipment or to the structural ceiling, whichever is lower. No piping, ducts or equipment foreign to the electrical installation. *Edition:* 110.26(E) in current editions; 110.26(F) in older editions. Sprinkler-pipe treatment: read 110.26(E)(1)(c) of the adopted edition (this tool flags it as foreign by default). *Sources:* https://www.ecmweb.com/national-electrical-code/code-basics/article/21259374/nec-requirements-for-working-clearances; https://www.ecmweb.com/code-basics/how-much-working-space-enough
- **NFPA13-OBSTR-4FT** [VERIFIED-2+] Sprinklers shall be installed below fixed obstructions (e.g. ducts) more than 4 ft (1.2 m) wide. *Edition:* NFPA 13-2016 8.5.5.3 (confirmed in 2 sources). NFPA 13-2022 moved it to Chapter 10; the 2022 section number is not verified. *Sources:* https://meyerfire.com/daily/when-is-the-4-ft-sprinkler-obstruction-rule-met; https://www.csemag.com/articles/sprinkler-installations-and-obstructions/; https://open-exam-prep.com/study-guides/nicet-water-based/sprinkler-obstruction-clearance/continuous-suspended-obstructions
- **R1-HIERARCHY** [PROPOSAL] Plenum routing hierarchy: the element in the lower-priority tier moves. Tier order comes from the project config and can be overridden; every override is logged. *Edition:* Working paper section 4, R1. Sources disagree on order (BIM Corner, Carter manual, Tatum & Korman 1999). *Sources:* https://bimcorner.com/the-one-bim-coordination-rule-nobody-ever-told-you/; https://www.manula.com/manuals/carter-carter-constructio/c-c-policy-procedure-manual/1/en/topic/3-9-3-coordination-drawing-guidelines; https://swap.stanford.edu/was/20150619185847mp_/http://cife.stanford.edu/sites/default/files/WP054.pdf
- **R1-TIEBREAK** [ASSUMPTION] Same tier: the element with the smaller cross-section moves (proxy for 'cost to move'). *Edition:* Working paper R1 tie-break; the area proxy is this tool's assumption. *Sources:* https://bimcorner.com/the-one-bim-coordination-rule-nobody-ever-told-you/
- **R2-BAND** [PROPOSAL] Thesis preference band for gravity drain slope, 1-2%. Reported as INFO only; the code table governs. *Edition:* Working paper R2 (original thesis, not adopted). *Sources:* -
- **R3-INFLATION** [PROPOSAL] Soft-clash envelope = element box inflated by its own insulation + flange allowance; plus hanger zone (up to structure) and access/maintenance zones as separate volumes. *Edition:* Working paper R3. Inflation values are per-element inputs. *Sources:* https://www.nibs.org/files/pdfs/nbimsv3/NBIMS-US_V3_5.5_MEP_Spatial_Coordination_Requirements.pdf
- **SLOPE-UNVERIFIED** [UNVERIFIED] No verified minimum slope configured for this system type (storm, condensate). Slope is computed and reported only. *Edition:* Open item in the working paper. *Sources:* -

## Calculation log

| Id | Step | Formula | Inputs | Result | Cite |
|---|---|---|---|---|---|
| C0001 | GD1 segmentation | n = ceil(run / segment_length); invert(s) = start - (start - end) * s / run | run_mm=5800.0; segment_length_mm=500.0; start_invert_mm=3300.0; end_invert_mm=3242.0; od_mm=114.0 | 12 segments | F-SEGMENT |
| C0002 | GD2 segmentation | n = ceil(run / segment_length); invert(s) = start - (start - end) * s / run | run_mm=3000.0; segment_length_mm=500.0; start_invert_mm=3080.0; end_invert_mm=3062.0; od_mm=219.0 | 6 segments | F-SEGMENT |
| C0003 | CD1 segmentation | n = ceil(run / segment_length); invert(s) = start - (start - end) * s / run | run_mm=3000.0; segment_length_mm=500.0; start_invert_mm=3150.0; end_invert_mm=3120.0; od_mm=33.0 | 6 segments | F-SEGMENT |
| C0004 | soft clash B1 vs D1 | envelope = box inflated by (insulation + flange); F-AABB on envelopes | B1.insulation+flange_mm=0.0; D1.insulation+flange_mm=75.0; B1.envelope=[2850.0, 0.0, 3400.0] -> [3150.0, 3000.0, 4000.0]; D1.envelope=[-75.0, 1075.0, 2825.0] -> [12075.0, 2625.0, 3475.0] | penetration xyz = 300.0, 1550.0, 75.0 mm; min move 75.0 mm | R3-INFLATION |
| C0005 | hierarchy B1 vs D1 | mover = element with the larger tier number | B1.tier=1 (Structure, ceiling, fixed equipment); D1.tier=3 (HVAC ducts and equipment) | D1 moves | R1-HIERARCHY |
| C0006 | soft clash B2 vs D1 | envelope = box inflated by (insulation + flange); F-AABB on envelopes | B2.insulation+flange_mm=0.0; D1.insulation+flange_mm=75.0; B2.envelope=[8850.0, 0.0, 3400.0] -> [9150.0, 3000.0, 4000.0]; D1.envelope=[-75.0, 1075.0, 2825.0] -> [12075.0, 2625.0, 3475.0] | penetration xyz = 300.0, 1550.0, 75.0 mm; min move 75.0 mm | R3-INFLATION |
| C0007 | hierarchy B2 vs D1 | mover = element with the larger tier number | B2.tier=1 (Structure, ceiling, fixed equipment); D1.tier=3 (HVAC ducts and equipment) | D1 moves | R1-HIERARCHY |
| C0008 | hard clash D1 vs GD2 | F-AABB on raw boxes; min move = min(penetration) | D1.box=[0.0, 1150.0, 2900.0] -> [12000.0, 2550.0, 3400.0]; GD2.box=[6000.0, 1000.0, 3071.0] -> [6219.0, 1500.0, 3293.0] | penetration xyz = 219.0, 350.0, 222.0 mm; min move 219.0 mm | F-AABB |
| C0009 | hierarchy D1 vs GD2 | mover = element with the larger tier number | D1.tier=3 (HVAC ducts and equipment); GD2.tier=2 (Gravity drainage (slope-locked)) | D1 moves | R1-HIERARCHY |
| C0010 | hard clash GD2 vs PW1 | F-AABB on raw boxes; min move = min(penetration) | GD2.box=[6000.0, 2500.0, 3062.0] -> [6219.0, 3000.0, 3284.0]; PW1.box=[0.0, 2650.0, 3010.0] -> [12000.0, 2818.0, 3178.0] | penetration xyz = 219.0, 168.0, 116.0 mm; min move 116.0 mm | F-AABB |
| C0011 | hierarchy GD2 vs PW1 | mover = element with the larger tier number | GD2.tier=2 (Gravity drainage (slope-locked)); PW1.tier=5 (Pressurized water) | PW1 moves | R1-HIERARCHY |
| C0012 | hard clash GD2 vs SP1 | F-AABB on raw boxes; min move = min(penetration) | GD2.box=[6000.0, 2500.0, 3062.0] -> [6219.0, 3000.0, 3284.0]; SP1.box=[0.0, 2780.0, 3060.0] -> [12000.0, 2869.0, 3149.0] | penetration xyz = 219.0, 89.0, 87.0 mm; min move 87.0 mm | F-AABB |
| C0013 | hierarchy GD2 vs SP1 | mover = element with the larger tier number | GD2.tier=2 (Gravity drainage (slope-locked)); SP1.tier=4 (Fire protection) | SP1 moves | R1-HIERARCHY |
| C0014 | hard clash PW1 vs SP1 | F-AABB on raw boxes; min move = min(penetration) | PW1.box=[0.0, 2650.0, 3010.0] -> [12000.0, 2818.0, 3178.0]; SP1.box=[0.0, 2780.0, 3060.0] -> [12000.0, 2869.0, 3149.0] | penetration xyz = 12000.0, 38.0, 89.0 mm; min move 38.0 mm | F-AABB |
| C0015 | hierarchy PW1 vs SP1 | mover = element with the larger tier number | PW1.tier=5 (Pressurized water); SP1.tier=4 (Fire protection) | PW1 moves | R1-HIERARCHY |
| C0016 | hard clash T1 vs C1 | F-AABB on raw boxes; min move = min(penetration) | T1.box=[0.0, 160.0, 2800.0] -> [12000.0, 460.0, 2900.0]; C1.box=[4700.0, 0.0, 2790.0] -> [4733.0, 3000.0, 2823.0] | penetration xyz = 33.0, 300.0, 23.0 mm; min move 23.0 mm | F-AABB |
| C0017 | tie-break T1 vs C1 | same tier: smaller cross-section moves | T1.area_mm2=30000; C1.area_mm2=1089 | C1 moves | R1-TIEBREAK |
| C0018 | access_zone V1 vs C1 | zone = +x face of envelope, depth access_depth_mm | V1.access_depth_mm=600.0; zone=[4600.0, 1300.0, 2760.0] -> [5200.0, 2200.0, 2880.0]; C1.envelope=[4700.0, 0.0, 2790.0] -> [4733.0, 3000.0, 2823.0] | penetration xyz = 33.0, 900.0, 33.0 mm | F-AABB |
| C0019 | hierarchy V1 vs C1 | mover = element with the larger tier number | V1.tier=3 (HVAC ducts and equipment); C1.tier=6 (Electrical trays and conduit) | C1 moves | R1-HIERARCHY |
| C0020 | hanger_zone T1 vs GD2 | zone = envelope footprint + hanger_zone_mm each side, from envelope top to structure | T1.hanger_zone_mm=50.0; structure_underside_mm=4000.0; zone=[-50.0, 110.0, 2900.0] -> [12050.0, 510.0, 4000.0]; GD2.envelope=[6000.0, 0.0, 3077.0] -> [6219.0, 500.0, 3299.0] | penetration xyz = 219.0, 390.0, 222.0 mm | F-AABB |
| C0021 | hierarchy T1 vs GD2 | mover = element with the larger tier number | T1.tier=6 (Electrical trays and conduit); GD2.tier=2 (Gravity drainage (slope-locked)) | T1 moves | R1-HIERARCHY |
| C0022 | ceiling SP2 | intrusion = ceiling_zone_top - min(envelope z_min) | ceiling_zone_top_mm=2750.0; SP2.envelope_z_min=2720.0 | 30.0 mm below ceiling zone | CEILING-ZONE |
| C0023 | slope GD1 | slope % = (start_invert - end_invert) / length * 100 | start_invert_mm=3300.0; end_invert_mm=3242.0; length_mm=5800.0 (plan extent) | 1.000 % | F-SLOPE |
| C0024 | min slope GD1 | min % = (in./ft) / 12 * 100; row = first with size <= max_size_in | nominal_size_in=4.00; row_max_size_in=6; min_in_per_ft=1/8 | 1.042 % | IPC-704.1 |
| C0025 | slope GD2 | slope % = (start_invert - end_invert) / length * 100 | start_invert_mm=3080.0; end_invert_mm=3062.0; length_mm=3000.0 (plan extent) | 0.600 % | F-SLOPE |
| C0026 | min slope GD2 | min % = (in./ft) / 12 * 100; row = first with size <= max_size_in | nominal_size_in=8.00; row_max_size_in=None; min_in_per_ft=1/16 | 0.521 % | IPC-704.1 |
| C0027 | slope CD1 | slope % = (start_invert - end_invert) / length * 100 | start_invert_mm=3150.0; end_invert_mm=3120.0; length_mm=3000.0 (plan extent) | 1.000 % | F-SLOPE |
| C0028 | NEC working space EP1 | depth = table ft x 304.8; width = max(30 in x 25.4, equip width); height = max(6.5 ft x 304.8, equip top - floor) | voltage_to_ground_v=120; condition=1; condition_source=input; table_depth_ft=3; equip_face_width_mm=500.0; equip_top_mm=2000.0; floor_mm=0.0 | depth 914.4 mm, width 762.0 mm, height 2000.0 mm; box [9869.0, 150.0, 0.0] -> [10631.0, 1064.4, 2000.0] | NEC-110.26(A) |
| C0029 | NEC dedicated space EP1 | footprint = equipment; top = min(equip top + 6 ft x 304.8, structure underside) | equip_top_mm=2000.0; structure_underside_mm=4000.0 | box [10000.0, 0.0, 0.0] -> [10500.0, 150.0, 3828.8] | NEC-110.26(E)(1) |
| C0030 | NEC dedicated space EP1 vs PW2 | F-AABB | element_envelope=[8987.0, 47.0, 3187.0] -> [11513.0, 106.0, 3246.0] | penetration 500.0, 59.0, 59.0 mm | F-AABB |
| C0031 | NFPA 13 width D1 | width = cross-run plan size + 2 x insulation; limit = 4 ft x 304.8 | cross_run_mm=1400.0; insulation_mm=50.0 | width 1500.0 mm vs limit 1219.2 mm | NFPA13-OBSTR-4FT |

*Not engineering advice. Code values come from secondary sources; verify against the adopted edition before use on a stamped document. Proposed moves are proposals only: no model is changed.*
