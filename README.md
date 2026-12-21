# Road Plan History

[Compare Nova Scotia highway plans](https://coolcode.ca/roadplanhistory/) · By Jeffrey Dyer

<!-- coolcode:guide -->
Try Highway 103 at Argyle. The 2025–26 plan lists the interchange in its first year. The 2026–27 edition reports “Moved Out” for that year and lists the interchange for 2028–29 through 2030–31. Open a marker to check the original PDF page. Compare only the fiscal years the two editions share. A repeated listing may represent another phase, and the final listing gives no promised completion date.
Open the Tancook ferry timeline and check rows 2 and 8 of PDF page 35 in the 2027–28 plan. The same project has two status labels. A separate provincial notice explains the steps before the car ferry could enter service.
<!-- /coolcode:guide -->

## Use the archive

Search by route, community or exit, then filter by county or a status the province reported at least once. The status filter looks across all five editions. A project can have both “Started” and “Completed” reports for different years. “Section Completed” covers only part of the work.

- [Argyle](https://coolcode.ca/roadplanhistory/#project=argyle) appears in the 2025–26 edition on [PDF page 7](https://novascotia.ca/tran/highways/5yearplan/highway-plan-2025-26.pdf#page=7), in the next edition’s status table on [PDF page 33](https://novascotia.ca/tran/highways/5yearplan/highway-plan-2026-27.pdf#page=33), and under 2028–29 on [PDF page 24](https://novascotia.ca/tran/highways/5yearplan/highway-plan-2026-27.pdf#page=24).
- [Highway 103 twinning](https://coolcode.ca/roadplanhistory/#project=exits-6-8) uses separate records for the two earlier sections. Examine each section before drawing a conclusion about the combined listing.
- [Aerotech Connector](https://coolcode.ca/roadplanhistory/#project=aerotech) shows four years with a section completed, then a “Completed” report for 2025–26.
- [Seal Island Bridge](https://coolcode.ca/roadplanhistory/#project=seal-island) links to Highway Frame for visual context. Camera views cannot confirm construction progress.

The project link stores only a project key in the address fragment. It opens the latest comparison. Downloads include every listed year and status for that project, the PDF page and an expansion-row number counted from the top of the indexed entries on that page. The printable report includes page numbers in the matrix. The initial archive and aggregate CoolCode visit counter load from the site. Search, filtering, comparison and CSV generation run in this tab without storing user input. Following an external link takes you to the publisher.

## Four project timelines

The [Argyle interchange](https://coolcode.ca/roadplanhistory/projects/highway-103-argyle-interchange/), [Burnside Connector](https://coolcode.ca/roadplanhistory/projects/highway-107-burnside-connector/), [Tancook ferry infrastructure](https://coolcode.ca/roadplanhistory/projects/tancook-ferry-infrastructure/) and [Three Mile Plains to Falmouth](https://coolcode.ca/roadplanhistory/projects/highway-101-three-mile-plains-falmouth/) guides work without JavaScript. Each links to the matching comparison in the interactive archive.

The guides compare major construction tables from 2023–24 to 2026–27 and the separately checked [2027–28 plan](https://novascotia.ca/tran/highways/5yearplan/highway-plan-2027-28.pdf), retrieved December 21, 2026. The new plan reports two different statuses for the same Tancook project and year. The guides preserve both page-local rows. The five-edition explorer and its CSVs retain their earlier coverage. The 2022–23 provincial PDF returned 404 on December 21. Its recorded URL remains in the CSV for provenance. The explorer identifies the archived references and links to the Legislative Library citation.

## Scope and sources

[Department of Public Works, Province of Nova Scotia](https://novascotia.ca/tran/highways/hwyconstruction.asp). Source documents © Province of Nova Scotia. Retrieved 18 December 2026. This is a fixed historical series. For current traffic conditions, use [Nova Scotia 511](https://511.novascotia.ca/).

| Five-Year Highway Improvement Plan | Planned rows | Prior-year status rows |
| --- | ---: | ---: |
| [2022–23 catalogue citation](https://nslegislature.ca/sites/default/files/pdfs/checklists/2022-1.pdf#page=5) | 18 | 11 |
| [2023–24](https://novascotia.ca/tran/highways/5yearplan/highway-plan-2023-24.pdf) | 36 | 10 |
| [2024–25](https://novascotia.ca/tran/highways/5yearplan/highway-plan-2024-25.pdf) | 44 | 14 |
| [2025–26](https://novascotia.ca/tran/highways/5yearplan/highway-plan-2025-26.pdf) | 46 | 17 |
| [2026–27](https://novascotia.ca/tran/highways/5yearplan/highway-plan-2026-27.pdf) | 44 | 16 |

The index covers the **100 and 101 Series Expansion & Other Major Road Upgrades** entries in the major construction and prior-year status tables. It covers 31 named projects or corridors in 188 forward listings and 68 reports. It omits local maintenance, other construction types, paving tables and narrative mentions. The 2026–27 plan labels the Highway 111/118 lighting row “101 Series”. We include that variant. The 2024–25 Ingramport entry says Highway 10 in the forward table. The endpoints and status table match Highway 103. County names follow the publisher.

The province’s tables use descriptions. CoolCode assigns stable editorial project keys after comparing the location, route, county and scope. Exact segment changes remain separate. A changed scope within a broader grouping, such as the Three Mile Plains to Falmouth corridor, is flagged on the record. These matches cannot establish contract identity. The comparison uses set membership within the intersection of two five-year windows. “Earlier only” describes a missing later listing for that particular year. An empty cell cannot establish that work was cancelled. Each status belongs to the fiscal year before the edition year.

## Expand or customize

1. In `plans.json`, edit `start` and `shortcuts` to change the example and suggestions. Add entries under `projects` with a stable key, route, name, county and optional note and related keys. In `patterns`, supply one unambiguous expression per description group.
2. For another edition, download it from the provincial library into an external directory. Verify the file with `sha256sum`, then append an entry to `sources` with the edition’s starting year, URL, filename, actual retrieval date, SHA-256 and reviewed page map. Each page number counts from the cover and maps to [fiscal starting year, expected expansion row count]. Retain earlier captures. Check new PDF layout rules and the five-year plan horizon by hand.
3. Rebuild the index using the commands below. PyMuPDF is only needed for the offline source review or reimport. The importer uses the signed-off hashes, page counts, row boundaries and county labels. Missing cache files are downloaded from the configured provincial URLs. A changed checksum, ambiguous match or unmatched county stops the import before replacing the index. Use an empty directory for a fresh download. No API key, server or scheduled collector is required.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install PyMuPDF==1.26.6
.venv/bin/python scripts/extract.py /tmp/road-plan-pdfs
.venv/bin/python scripts/extract.py /tmp/road-plan-pdfs --check
```

Use a saved copy of the original 2022–23 PDF for the complete archive import. To verify the guides separately, run `.venv/bin/python scripts/check_guides.py /tmp/road-plan-pdfs`. The checker verifies the four available historical plans and the additional 2027–28 PDF against pinned SHA-256 hashes and checks the entries, counties and statuses. It leaves the explorer data untouched.

Update the reviewed readings under `GUIDES` and the separately transcribed entries under `SUPPLEMENT` in `scripts/project_guides.py`. Use the project keys in `plans.json`. For a new edition, review the page map, file hash and project matches in `scripts/check_guides.py` before changing any dates or interpretations. Retain earlier evidence and distinguish reported status from forward work. Rebuild, verify each guide in the browser and register any new route in the hub’s public use cases after deployment.

The browser loads `web/plans.json`. Each row stores project key, edition, fiscal year, PDF page, page-local expansion row and reported status. A blank status identifies a forward plan. The archive retrieval date is the oldest included download date. Review the diff and update the coverage table, test expectations, catalogue and first-visit text if the scope changes.

## Test and publish

```sh
node --test tests/*.test.mjs
python3 -m unittest discover -s tests -v
python3 scripts/build.py
.venv/bin/python -m pip install -r tests/browser-requirements.txt
.venv/bin/python -m playwright install chromium
.venv/bin/python tests/browser_smoke.py
python3 -m http.server 8000 --directory dist
```

Open the local preview and verify the worked examples and print view. The normal build works offline using the checked-in index. Push the reviewed changes to main with the configured noreply identity. The Pages workflow checks the release and deploys from the project subpath. Verify the live project and [catalogue lifecycle](https://github.com/jsdyer/jsdyer.github.io/blob/main/docs/tool-lifecycle.md), including the guide, edition information, visit registry, project links, sitemap and mobile visitor checks. Keep generated dist and screenshots out of Git.
