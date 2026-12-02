# Questie tracker sized like the default tracker (research, 2026-12-01)

From Questie 12.16.0 / 12.17.0 source and the Forever UI source; nothing run in game.
Owner: "font size/style wise can we make the sizing more like the default tracker?" and
"i want questies tracker" (do not switch it off).

- Default tracker on Forever: modern ObjectiveTracker; Friz Quadrata (`Fonts\FRIZQT__.TTF`),
  header 14 pt gold, quest titles and objectives 12 pt, shadow 1,-1, no outline; 4 px between
  lines, 10 px between quests; no background in the bundled layout.
- Questie's tracker: on by default, hides the default one; same typeface and shadow already;
  titles and objectives 10 pt, header 12 pt.
- Values to set in `Questie.db.profile` (one profile for all characters):
  `trackerFontSizeQuest = 12`, `trackerFontSizeObjective = 12`, `trackerFontSizeHeader = 14`,
  `trackerQuestPadding = 8` (gap is this + 2). Leave `trackerFontSizeZone` (12), fonts, outline,
  colours, level prefix, backdrop, width.
- Redraw: `QuestieLoader:ImportModule("QuestieTracker"):Update()` (what Questie's own sliders
  call); check `type(tracker.Update) == "function"`, call in pcall. It returns silently in combat
  or before the tracker started; the values are read at the next draw anyway. No reload.
- Leave `TrackerWidth`/`TrackerHeight` alone (manual size).
- Cannot match: objective grey, the dash, 1 px vs 4 px line spacing, zone lines, the header text
  "Questie Tracker: n/25", title colours and tags; buttons grow with the title size.
- Optional, not decided: `trackerShowPlayButtons = false` removes Spoken's play-button slot.
- Unverified: shadow surviving SetFont, looks at 12 pt, taint of Update from another addon.
