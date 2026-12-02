# Quest icons on top, low-level quests, Nearby services button (research, 2026-12-01)

Owner: "quest icons should also show up on top of everything other than our player icon if
possible on both minimap and big map"; "low level quests should be shown as well"; "the nearby
services button also doesn't need to be on the big map since it has the tab on the right side".
From source (Questie 12.17.0, Shortest Path 1.51.2/1.51.4, OpenMap 0.8.15, OneForAll 6.7.1, game
UI 1.60.1.71139); nothing run in game.

## Quest icons

- Minimap: Questie's icons (children of Minimap, fixed level 2016-2024) are already above every
  other mark. The player arrow and tracking blips are engine-drawn under all child frames, so
  icons also cover the arrow; no frame level can change that.
- World map: no setting in any addon changes order. Questie sets a fixed level 2016 + offset in
  `QuestieMap.utils.SetDrawOrder` on every draw; OpenMap hooks it and lifts quest icons to
  2101-2105 on its map. Above them today: Shortest Path services/hearth/docks (2110), goal pin
  (2112), journey stops (2855), flight masters (2103, above "!"), OneForAll landmarks and guild
  dots (3002-3007), game area POIs (2109), vignettes, quest offers, quest POI badges (2826+).
  Player arrow: 2770 without OpenMap; about 8500+ on OpenMap's map.
- Fix (Map marks, with its switch; no saved variable written):
  1. Once `Questie.started == true`: `QuestieLoader:ImportModule("QuestieMap")`, check
     `utils.SetDrawOrder` is a function, `hooksecurefunc(QuestieMap.utils, "SetDrawOrder", fn)`
     once per session.
  2. `fn(frame)`: do nothing when the switch is off, `frame.miniMapIcon` is set, or
     `frame.isManualIcon` is set.
  3. Else `SetFixedFrameLevel(false)`, `SetFrameLevel(level)`, `SetFixedFrameLevel(true)` with
     turn-in (`frame.data.Type == "complete"`) 3102, available 3101, anything else 3100.
  4. Guard without OpenMap: read the level P of the pin from
     `WorldMapFrame:EnumeratePinsByTemplate("GroupMembersPinTemplate")`; if P <= 3102 use P-3,
     P-2, P-1.
  5. On switch-on mid-session and to undo on switch-off: call Questie's `SetDrawOrder` again for
     `_G["QuestieFrame"..i]`, i = 1 up until nil, skipping minimap icons.
- Limits: the game's own quest POI badges cannot be re-levelled safely (taint) and stay under
  OneForAll's landmarks; in combat OpenMap's own view squeezes levels; fields used are Questie
  internals.

## Low-level quests

- Questie: `Questie.db.profile.lowLevelStyle` default 1 (`LOWLEVEL_NONE`), 2 = `LOWLEVEL_ALL`
  (grey "!"), 3 = offset (`manualLevelOffset`), 4 = range. Apply like Questie's own option:
  write, then `QuestieLoader:ImportModule("AvailableQuests")`,
  `ResetLevelRequirementCache()` and `CalculateAndDrawAll()` (each checked, in an error trap,
  only when `Questie.started == true` and out of combat; not needed if written before Questie
  starts). Profile reset puts it back to 1.
- Game: tracking kind `Enum.MinimapTrackingFilter.TrivialQuests` (default off; same switch as
  the world map filter's trivial quests). Add `{ "TrivialQuests", true, "low-level quests" }` to
  the `tracking` list in `MapMarksData.lua` (reverses the note that the kind is "not ours").
- Downside: grey "!" in every lower zone.

## Nearby services button

- Shortest Path's button under WorldMapFrame; setting `ShortestPathForeverDB.nearbyMapButton`
  (default true), game Setting `ShortestPathForever_nearbyMapButton`; its callback hides the
  button at once. Write `Settings.SetValue("ShortestPathForever_nearbyMapButton", false)` like
  `townServices`; fallback: write the saved variable and set `ns.reloadNeeded`. Leave `nearbyTab`
  (the tab on the right) alone. Lost: the button's right-click menu (same choices in the map's
  filter menu and Shortest Path's settings).
