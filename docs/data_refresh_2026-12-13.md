# Weekly data refresh: December 13, 2026

Results now include **all 13 UFC 335 bouts** from December 12: **12 decisive
outcomes and one no contest**. Eleven scheduled rows were completed in place
and two final-card pairings were added, retaining the existing event ID.
Reviewed factual outcomes and official source URLs are stored in
[data/official_results/2026-12-12.json](../data/official_results/2026-12-12.json).

Sources: UFC's [main-card recap](https://www.ufc.com/news/ufc-335-oliveira-vs-lopes-results),
[prelim recap](https://www.ufc.com/news/ufc-335-oliveira-vs-lopes-prelim-results),
and [final event card](https://www.ufc.com/event/ufc-335).

Chase Hooper vs Chris Padilla is correctly recorded as a no contest following
an accidental low blow, with no winner and no rating-point update. It advances
activity dates under the existing engine rules but creates no rated-history
entries. Michelle Montague's technical submission is normalized to SUB.

**Detailed performance statistics for December 12 remain pending upstream.**
The daily historical export now reaches December 5. The official-results
fallback supplies UFC 335 outcomes only; no striking, takedown or control values
were invented.

## Detailed-stat enrichment and reconciliation

- Added all **28 per-fighter stat records for the 14 December 5 bouts**, retaining
  every reviewed fight ID and winner. This resolves last week's delayed coverage.
- Added **16 previously missing stat records for eight UFC 1 bouts**. Existing
  legacy event and fight IDs were reused when attaching the newly available
  source IDs; no historical fights were added or double-rated.
- Matched the already reviewed Matthieu Letho-Duclos / Matthieu Duclos spelling
  alias to the existing fighter profile, avoiding a duplicate result/profile.
- Ingestion now accepts exact event-name/date matches for legacy rows without
  source slugs and loads reviewed spelling aliases with conflict checks.
- The official-results importer now handles no contests idempotently, rejects
  a claimed winner for an NC, and leaves both profile win/loss counters unchanged.

## Rankings, future cards and ratings

Official rankings refreshed across 13 divisions, with the known Kavanagh
apostrophe mismatch linked to the unique existing profile and logged in
provenance. Eight future event listings were refreshed. Three announced events
currently have no published bouts; their shells are retained without fabricated
cards.

Ratings were rebuilt as of December 13: **9,050 completed-fight rows replayed**,
**17,918 rated-history entries**, and **3,672 current division ratings**.
The 12 decisive UFC 335 bouts add 24 rated-history entries; its NC adds none.
Production prediction coefficients were not changed.

## Validation

- Backend and rating suite: **26 passed**, with the existing TestClient
  dependency deprecation warning.
- SQLite integrity passed; no foreign-key violations; one event for each
  refreshed card; no past upcoming events; all ratings dated December 13.
- All December 5 bouts have two detailed-stat records. UFC 335 has 12 winners
  plus one winner-less NC, the expected rated-history coverage, and zero
  fabricated performance-stat records.
- Re-importing the reviewed UFC 335 results changes zero outcome rows.
- Existing tournament same-day rematches were preserved rather than treated as
  duplicates simply because the same two fighters meet twice on one card.
- Snapshot totals: 826 events, 4,645 fighters, 9,223 completed/scheduled fight
  rows, 18,031 per-fighter stat records, and 17,918 rated-history entries.

Result coverage: December 12. Detailed-stat coverage: December 5.
