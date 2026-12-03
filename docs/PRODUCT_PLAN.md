# Product Plan: AI-Assisted MEP Drawing Review

Status: draft for Nijat's review (2026-12-03). Builds on the research in [README](../README.md) and the clash checker in PR #1.

## 1. What it is

A review tool for Electrical, Mechanical and Plumbing (E/M/P) drawings. It checks each drawing against the building standard the client chooses, and prepares a **"ready for sign-off" package**. The AI never approves. A design or senior engineer always gives the final sign-off.

**Principles (non-negotiable)**
- Zero LLM math: every number comes from a deterministic Python rule or calc, with a calc log.
- Every flag cites its source: standard, edition, clause, drawing sheet, spec page.
- Human-in-the-loop: the tool proposes; an engineer accepts, rejects or edits each flag.
- Real-world data: missing links, custom families and revision mismatches are reported, not assumed away.

## 2. Platform: web app first, mobile app later

- **Now:** a responsive **web app** (desktop and phone browser). Clickable prototype with sample data: [web/](../web/README.md).
- **Later stage:** a **mobile app** that syncs with the web app (same account, projects, revisions and logs). Site markups, photos and notes made on the phone sync back with date and name. Offline capture on site, sync when back online.

## 3. Stages

### Stage 1: Drawing review (MVP)
1. **Upload** E/M/P drawings (PDF first; DWG/RVT/IFC later).
2. **Revision capture**: every upload is kept. The tool tracks revision number, date, uploader, and which version is **latest**. Older versions stay read-only for audit.
3. **Standard selection**: the client picks the standard set, or picks a region and the tool **recommends** a set (see section 5). The client confirms before review starts.
4. **AI review**: rule checks run per discipline. Each flag has: severity, location (sheet + grid/zone), rule, citation, and the calc log if a number was involved.
5. **Engineer triage**: engineer accepts, rejects or edits each flag, with a reason.
6. **Output**: "ready for sign-off" package (PDF report + marked-up sheets + flag list + calc logs), sent to the client to speed up approval.
7. **Sign-off**: final approval by the design/senior engineer, recorded with name and date.

### Stage 2: Coordination and site
1. **Clash check**: extends the PR #1 checker (routing hierarchy, slope from code table, soft-clash zones).
2. **Phone markups** for as-built changes (web first; mobile app syncs later): photo + markup on the sheet, pinned to location.
3. **Notes and revision log**: every change, note and markup logged with date and name.

## 4. Tiers

| Feature | Free | Paid (optional modules) |
|---|---|---|
| Upload + revision tracking (latest version) | Yes | Yes |
| Standard selection / region recommendation | Yes | Yes |
| AI review per discipline + citations | Limited (e.g. 1 project, page cap) | Full |
| Ready-for-sign-off package | Yes (watermarked) | Yes |
| Engineer sign-off workflow + audit log | Yes | Yes |
| Clash check (Stage 2) | Basic | Full |
| Phone as-built markups + notes log | Yes | Yes |
| Cross-discipline checks (schedule vs plan, spec vs drawing) | | Module |
| Submittal log + submittal-vs-model check | | Module |
| RFI drafts from flags | | Module |
| Site photo vs drawing | | Module |
| Deterministic sizing calcs with logs | | Module |
| Issue dashboard by discipline / cost risk | | Module |
| BCF export to Revit / Navisworks | | Module |

Free limits are placeholders; pricing not yet researched.

## 5. Region to standard recommendation

The tool suggests, the client confirms. Each project stores the **adopted edition and local amendments**, because jurisdictions adopt different editions.

| Region | Electrical | Mechanical / Energy | Plumbing | Fire |
|---|---|---|---|---|
| USA | NEC (NFPA 70) | IMC, ASHRAE 90.1 / 62.1 | IPC or UPC (by state) | NFPA 13 / 72 / 101, IFC |
| Saudi Arabia | SBC electrical part | SBC mechanical + energy parts | SBC plumbing part | SBC fire part |
| IEC-based regions | IEC 60364 + national rules | Local code + ASHRAE where adopted | Local code | Local code + NFPA where adopted |

Open item: exact SBC part numbers and edition mapping to US codes still need verification before the rule library uses them (see README section 7).

## 6. Architecture sketch

```
Upload (web app now; mobile app syncs later)
   │
   ▼
Document store ── revision tracker (version, date, name, latest flag)
   │
   ▼
Parser: PDF text + title block + schedules  │  IFC/RVT geometry (later)
   │
   ▼
LLM layer: reads drawings, extracts entities, maps to rules, drafts text
   │  (no numbers produced here)
   ▼
Rule + calc engine (Python, deterministic)
   ├─ rule library per standard + edition (citation registry, as in PR #1)
   └─ calc log for every numeric result
   │
   ▼
Flag store ── engineer triage UI (accept / reject / edit + reason)
   │
   ▼
Outputs: sign-off package (PDF) │ BCF │ RFI drafts │ dashboard
   │
   ▼
Audit log: who, what, when, which revision, which rule edition
```

## 7. Liability and sign-off workflow

1. AI output is labelled **"review aid, not approved"** on every page.
2. Every flag must be triaged by a named engineer before the package can be issued.
3. Sign-off records: engineer name, licence/registration no. (if given), date, revision reviewed.
4. If the drawing changes after sign-off, the sign-off is voided and the new revision must be reviewed again.
5. Audit trail is exportable and cannot be edited.

Licensing boards are starting to publish AI guidance that keeps responsibility with the licensed engineer (e.g. [NCBELS 2025 guidelines](https://www.ncbels.org/wp-content/uploads/2025/07/Guidelines-on-the-Use-of-Artificial-Intelligence-in-Engineering-and-Surveying-Services-FINAL.pdf), [Idaho IPELS 2026 guidance](https://dopl.idaho.gov/wp-content/uploads/2026/07/IPELS-Professional-Engineering-Guidance-Document-2026-01-23.pdf)). Legal review per target market is still needed.

## 8. Phases

| Phase | Scope | Exit criterion |
|---|---|---|
| 0 Research | README + PR #1 checker | Done / in review |
| 1 MVP (web app) | PDF upload, revision tracking, 1 region, 1 discipline (start with plumbing or electrical), triage, sign-off package | Pilot engineer uses it on a real project |
| 2 Multi-discipline | All E/M/P, 2-3 regions, region recommendation | Flag precision accepted by pilot engineers |
| 3 Stage 2 | Clash check, phone markups (mobile browser), notes/revision log | As-built loop used on site |
| 3b Mobile app | Native mobile app synced with the web app (offline capture, photo markups) | Site team uses it daily |
| 4 Paid modules | Modules from section 4, BCF first | First paying customers |

## 9. Risks

| Risk | Mitigation |
|---|---|
| False flags waste engineer time | Start with narrow, high-precision rules; track accept/reject rate per rule |
| Missed issues read as "approved" | "Not approved" label; engineer sign-off required; scope of checks listed in package |
| Code editions and local amendments differ | Store adopted edition per project; rule library versioned per edition |
| Code text copyright (NFPA, ICC, ASHRAE) | Cite clause numbers; do not reproduce full code text |
| Poor PDF quality / scanned sheets | Flag unreadable areas instead of guessing |
| Client data confidentiality | Per-project access control; no training on client drawings without consent |
| Liability exposure | Terms state tool is a review aid; legal review per market |

## References
- BCF: [buildingSMART](https://www.buildingsmart.org/standards/bsi-standards/bim-collaboration-format-bcf), [NIBS NBIMS-US V3 2.6](https://www.nibs.org/files/pdfs/nbimsv3/NBIMS-US_V3_2.6_BIM_Collaboration_Format_(BCF)_V1.0.pdf), [Wikipedia](https://en.wikipedia.org/wiki/BIM_Collaboration_Format)
- AI and engineer responsibility: NCBELS and Idaho IPELS links in section 7.
