# Weekly data refresh: November 22, 2026

Completed results now include all 12 bouts from UFC Fight Night: Prochazka vs
Stirling in Doha on November 21. Nine existing scheduled bouts were completed
in place and three missing prelim pairings were added. Fighter W/L/D records and
Elo ratings were rebuilt as of November 22: 9,023 fights replayed, 17,866
rating-history records and 3,661 current division ratings.

## Sources and coverage

The regular Greco1899 historical export was freshly downloaded, but its latest
completed event remained UFC 334 on November 14. Direct UFC Stats requests still
returned a browser challenge. The latest results were therefore verified against
UFC's official [main-card results](https://www.ufc.com/news/ufc-qatar-results-prochazka-vs-stirling),
[prelim results](https://www.ufc.com/news/ufc-qatar-prelim-results-prochazka-vs-stirling),
and [event card](https://www.ufc.com/event/ufc-fight-night-november-21-2026).

The reviewed factual outcomes and source URLs are preserved in
[data/official_results/2026-11-21.json](../data/official_results/2026-11-21.json).
Import with `python -m data.ingest.ingest_official_results data/official_results/2026-11-21.json`.
Every changed result field has provenance. Unknown fighter identities,
ambiguous pairings, invalid durations and conflicts with existing completed
results are rejected before any writes.

**Detailed striking, takedown and control statistics for November 21 are still
pending upstream.** No fighter-performance statistics were invented. Detailed
stat coverage remains through November 14; profiles and ratings do include the
new outcomes. The experimental prediction model was not promoted or refitted.

Official rankings were refreshed across 13 divisions, and seven future cards
were refreshed. A known apostrophe mismatch in Lone'er Kavanagh's ranking was
linked to the sole existing Kavanagh profile with recorded provenance.

## Reliability fixes and validation

- Live page caches now expire after 24 hours, preventing weekly syncs from
  silently retaining old card and ranking pages indefinitely.
- The historical importer now attaches delayed UFC Stats IDs to the unique
  existing official event and fighter pairing, including reversed corners.
  This prevents duplicate results and double-counted ratings when the detailed
  export catches up. Ambiguity fails explicitly rather than creating duplicates.
- Re-importing the reviewed official results changes zero result rows.
- All 12 new results have two rating-history entries each; all 24 fighter stat
  entries remain absent rather than fabricated.
- SQLite integrity passed; no foreign-key violations; no past upcoming events;
  all current ratings dated November 22.
- Backend and rating checks: **19 passed**. The existing TestClient dependency
  emits one deprecation warning.

The scheduled update preserves the latest frontend analytics changes pulled
from main before this refresh.
