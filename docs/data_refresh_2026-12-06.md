# Weekly data refresh: December 6, 2026

Completed results now include **all 14 bouts** from UFC Fight Night: Adesanya
vs Kopylov in Riyadh on December 5. Twelve scheduled rows were completed in
place and two final-card pairings were added. The existing event ID was retained
and its name was updated to reflect Roman Kopylov replacing Shara Magomedov.
Fighter records and division ratings were rebuilt as of December 6.

## Sources and coverage

The freshly downloaded Greco1899 export still ends at November 21, and direct
UFC Stats page access returns a browser challenge. The existing official-results
fallback was therefore used with UFC's published
[main-card results](https://www.ufc.com/news/ufc-saudi-arabia-results-adesanya-vs-kopylov),
[prelim results](https://www.ufc.com/news/ufc-saudi-arabia-prelim-results-adesanya-vs-kopylov),
and [final event card](https://www.ufc.com/event/ufc-fight-night-december-05-2026).
Reviewed factual outcomes and source URLs are saved in
[data/official_results/2026-12-05.json](../data/official_results/2026-12-05.json).

**Detailed striking, takedown and control statistics for December 5 are pending
upstream.** No statistics were invented; detailed-stat coverage remains through
November 21. The 14 new outcomes do update fighter records and ratings.

Two recap spelling aliases were reconciled against the final event card and
recorded in the reviewed file. The recap and official scorecards page disagree
on one Anvarbek Daniyalbekov judge total; winner, decision type and duration
agree, so exact judge totals were deferred and both reported values preserved.
The five-round main event and Garry-Amosov co-main are recorded accordingly.

## Fighter identity and delayed-export safety

This card includes Bruno Silva (flyweight, "Bulldog") and Mahammadali Osmanli,
whose names are duplicated in the existing dataset. Explicit verified UFC Stats
fighter IDs now disambiguate reviewed results without merging distinct fighters.
The importer rejects a source ID that does not match the reviewed name.

Delayed export reconciliation preserves the previously reviewed participant
when an ambiguous name appears on an existing card, rather than blindly picking
the first same-name source identity. Conflicting same-name participants require
review. This prevents the new Bruno Silva result from being attached to the
other fighter or duplicated when the export catches up; it is not a blanket
repair or audit of all historical same-name records.

Earlier withdrawn scheduling entries for Adesanya-Magomedov and Spivac-Pinto
are retained as scheduling history and excluded from the completed results and
rating replay. They are not presented as played bouts.

## Other refreshes and validation

- Official rankings refreshed across 13 divisions; the known Kavanagh apostrophe
  mismatch was linked to the unique existing profile with provenance.
- Seven future event listings refreshed. UFC 337 remains a shell awaiting bouts.
- 9,037 fights replayed; 17,894 rating-history rows and 3,667 current division
  ratings. Production prediction coefficients were not changed.
- All 14 new outcomes have two rating-history records each and no fabricated
  performance-stat rows. Re-importing the reviewed results changes zero outcomes.
- SQLite integrity and foreign-key checks passed; no past upcoming events;
  all current ratings dated December 6.
- Backend and rating checks: **22 passed**, with the existing TestClient
  dependency deprecation warning.
- Snapshot totals: 824 events, 4,645 fighters, 9,214 completed/scheduled fight
  rows, 17,987 per-fighter statistics rows, and 17,894 rating-history rows.
