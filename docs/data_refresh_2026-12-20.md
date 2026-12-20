# Weekly data refresh: December 20, 2026

Detailed UFC Stats coverage now includes all 13 UFC 335 bouts from December 12.
The regular Greco1899 export supplied **26 new per-fighter statistics records**,
including the Hooper-Padilla no contest. Existing event and fight IDs were
retained; the 12 winners, one no contest, methods, rounds and times agree with
last week's reviewed official outcomes. No duplicate completed bouts were added.

There are no newer completed UFC events to import. Both result and detailed-stat
coverage now end on December 12; the source lag reported last week is resolved.
Direct UFC Stats scraping remains challenged, so the established export path
provided the detailed statistics.

Official rankings refreshed across 13 divisions and eight future event listings
were refreshed, adding 16 scheduled pairings and one upcoming fighter profile.
Two announced cards remain shells awaiting published bouts. The known Kavanagh
apostrophe mismatch was linked to the unique existing profile with provenance.

Ratings rebuilt as of December 20: 9,050 completed rows replayed, 17,918 rated
history entries and 3,671 current division ratings. The no contest retains no
winner and no rated-history update. Production prediction coefficients retained.

Validation: **26 backend/rating tests passed**, with the existing TestClient
dependency deprecation warning. SQLite integrity and foreign-key checks passed;
all 13 UFC 335 outcomes have two detailed-stat rows and their original local IDs;
no past upcoming events; every current rating dated December 20.

Snapshot totals: 826 events, 4,646 fighters, 9,239 completed/scheduled fight rows,
18,057 per-fighter stat records and 17,918 rated-history entries.
