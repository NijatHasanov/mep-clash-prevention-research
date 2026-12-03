# Web app prototype (sample data)

Clickable, responsive prototype of the MEP drawing review product in [docs/PRODUCT_PLAN.md](../docs/PRODUCT_PLAN.md). Web app first; a mobile app that syncs with it comes in a later stage.

**Everything here is sample data.** No code calcs run in the UI. The clash screen only displays the PR #1 checker's own output (`data/checker_report.json`, input `data/plenum_demo.csv`, copied unchanged from `checker/samples/`).

## Screens
0. How to test (start screen with a numbered test script; every screen also has a What / Try tips box and button hints)
1. Projects
2. Drawings + revisions (upload, revision history, latest version; a new revision voids sign-off)
3. Region + standard (recommendation per region, adopted edition, client confirms)
4. Review results per discipline (cited flags, calc log, accept/reject with reason)
5. Sign-off package ("review aid, not approved" until a named engineer signs; send to client)
6. Clash check (plan view + flags from the PR #1 checker)
7. As-built markups (pin + note on a sheet; notes and revision log with date and name)
8. Paid modules (locked)

## Run
Open `index.html` in a browser. State is kept in the browser's local storage only.

## Rebuild
Edit `app.template.html`, then `python web/build.py`. It inlines the checker data into `index.html` (and `dist/artifact.html`, git-ignored, for publishing as a claude.ai artifact).
