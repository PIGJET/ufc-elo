# Weekly data refresh: November 29, 2026

The latest completed card remains UFC Fight Night: Prochazka vs. Stirling on
November 21. There were **no new completed fights or events** to add this week.
The delayed historical export now includes that card, so this refresh adds the
previously missing **24 per-fighter statistics records for all 12 bouts**.
Detailed-stat coverage now reaches November 21, matching result coverage.

All 12 local fight IDs and the existing event ID were retained while attaching
their UFC Stats IDs. No completed results or rating histories were duplicated.
The result reconciliation fix shipped last week worked on the live export.

## Corrected heavyweight result

The updated official [UFC prelim recap](https://www.ufc.com/news/ufc-qatar-prelim-results-prochazka-vs-stirling)
and the freshly downloaded UFC Stats export both identify **Tallison Teixeira**
as the unanimous-decision winner over Shamil Gaziev. Last week's version of the
official recap incorrectly named Gaziev, which was reflected in the initial
results fallback. The winner is now corrected to Teixeira, and profile records
and ratings were rebuilt accordingly. The earlier source value remains in
provenance and in the reviewed result file's correction history.

The reviewed fallback file can still be replayed without changing any result
rows. It now agrees with all 12 detailed-export outcomes.

## Other refreshed data

- Official rankings refreshed across 13 divisions. The known apostrophe mismatch
  in Lone'er Kavanagh was linked to the unique existing profile with provenance.
- Eight upcoming event listings refreshed; 18 additional scheduled pairings,
  one upcoming fighter profile, and one event shell were added.
- UFC 337 currently has no published bouts; its event shell is intentionally
  retained without inventing a fight card.
- Ratings rebuilt as of November 29: 9,023 fights replayed, 17,866 history rows,
  and 3,661 current division ratings. Production prediction coefficients retained.

## Validation

- All 12 November 21 bouts have two detailed fighter-stat rows and two rating
  history rows, with one event and the original local fight IDs.
- SQLite integrity check passed; no foreign-key violations; no duplicate
  upcoming pairings or past upcoming events; all current ratings dated November 29.
- Backend and rating suite: **19 passed**, with the existing TestClient
  dependency deprecation warning.
- Snapshot totals: 824 events, 4,645 fighters, 9,209 completed/scheduled fight
  rows, 17,987 per-fighter statistics rows, 17,866 rating-history rows.

Direct UFC Stats page scraping still encounters its browser challenge. The
established Greco1899 export supplied the detailed statistics; fresh official UFC
pages supplied rankings, future cards, and confirmation of the outcome correction.
