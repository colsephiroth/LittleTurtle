# Map marks

- What is here: the owner's rule (one source per kind of mark), who draws what, what the
  feature sets in each addon, when and for whom, the game's minimap tracking, what is lost,
  the feature's record, and what is easy to break.
- Moved here from `CLAUDE.md` on 2026-12-01. The wording is the old file's.
- Code: `Modules/MapMarks.lua`, data in `Modules/MapMarksData.lua`.
- The facts about each addon it sets:
  - Shortest Path's town-services layer, and how it reacts to OpenMap: `shortest-path.md`.
  - Questie's townsfolk pins and nameplate icons: `questie.md`.
  - OneForAll's landmarks: `oneforall.md`.
  - OpenMap, and the two decisions about entrances and unexplored areas: `openmap.md`.
- Unverified in the game: `unverified.md`, under `Modules/MapMarks.lua`.
- Still to do in game, and the decisions left with the owner: `open-items.md`, item 6.
- Tests: `MARKS OK` and the Map marks part of `UPDATE OK` (`testing.md`).
- Since 2026-12-01 also the order of the marks: "Quest icons on top", below.

## The rule, and who draws what

- **Map and minimap marks** (owner's rule, 2026-11-30: each kind of mark on the world map and the
  minimap comes from one source, managed by LittleTurtle's apply step).
  - Built on 2026-11-30 as the fifth setup feature, "Map marks": `Modules/MapMarks.lua`, with what
    it sets in `Modules/MapMarksData.lua`, the command `/lt mapmarks`, a switch under Setup and a
    page in the help window.
  - Harness only, not seen in game (see `unverified.md`).
  - No single addon covers everything: only Questie draws quest marks, only Shortest Path draws
    routes and the arrow, only OneForAll draws zone transitions and library books.
  - At their defaults, flight masters are drawn by all three on the world map, and boats and
    zeppelins by Shortest Path and OneForAll; town marks can come from Shortest Path's town-services
    layer (off by default), from Questie's townsfolk pins (innkeepers and mailboxes on by default)
    and from the game's minimap tracking.
  - OpenMap (added the same day) draws flight masters, boats, zeppelins, dungeon entrances and guild
    members as well, all on by default.
- The split, as the owner chose it:

| Mark | Source |
| --- | --- |
| Town marks (innkeepers, repair, banks, mailboxes, auction house, class and profession trainers, weapon masters) | Shortest Path's town-services layer, on the map and the minimap |
| Flight masters | Shortest Path on the world map (`mapFlightMasters`, its default); the game's own tracking on the minimap, because Shortest Path draws them on the world map only |
| Quest marks (givers, turn-ins, objectives), on the map and the minimap | Questie. The objectives also by the game's own areas, since 2026-12-02 on purpose (the owner: "i like the blizzard ones + the questie ones"). The turn-ins by the game alone since 2026-12-03 (Questie's `enableTurnins` off) |
| Quest marks on nameplates | OneForAll (`qol.questMarks`: a sword or a bag with the progress), with Questie's nameplate icons off. Questie where OneForAll's are off (the owner, 2026-12-01: "yeah i like oneforall's nameplate marks better") |
| Routes and the arrow, boats and zeppelins | Shortest Path |
| Dungeon and raid entrances | OpenMap when it is loaded (its `icons` on, OneForAll's `lmDungeons` off); OneForAll otherwise |
| Zone transitions, library books, guild dots | OneForAll |
| The map itself (every zone joined into one map that zooms) | OpenMap, with its duplicate icons off and unexplored areas hidden |

- The owner's reason for addon-drawn town marks instead of the game's tracking: one Shortest Path
  setting covers both the world map and the minimap.
- The owner had liked the first, smaller split (2026-11-30) and then asked about the remaining town
  marks (class and profession trainers, vendors, repair, bank, auction house, stables), which
  nothing showed: they are off by default both in Shortest Path's layer and in Questie's pins, and
  OneForAll draws none of them (its windows only drop a temporary pin on request).

## What the feature sets

- What the feature sets (each line is in the data file, where the owner can change which kinds are
  on; a line taken out is left as the player has it):
  - Shortest Path: `townServiceRepair = true`; `townServiceBattlemaster`, `townServiceTransmog`,
    `townServiceStable` = false; the other kinds that are on by default kept on (Innkeeper, Bank,
    Mailbox, Auction, Class, Professions, Weapon); the six vendor kinds kept off; an entry of
    `townServiceKinds` that says the opposite of its kind is cleared (only those: one that agrees,
    or one for a group not in the data, stays); then `townServices = "all"` (`"important"` would be
    the quieter map).
    - `mapFlightMasters` and `minimapPins` are not set: both are on by default, and a player who has
      switched one off in Shortest Path keeps that.
    - Since 2026-12-01 also `nearbyMapButton = false` ("The Nearby services button" below).
  - The game's minimap tracking: off for Repair, Innkeeper, TrainerClass, TrainerProfession,
    Auctioneer, Banker and Mailbox (the kinds Shortest Path now draws), on for TaxiNode, and
    since 2026-12-01 on for TrivialQuests ("Low-level quests" below).
    Stablemaster, Battlemaster and the tracking spells are not touched.
  - Questie: `townsfolkConfig["Flight Master"]`, `["Innkeeper"]`, `["Mailbox"]` = false.
    - Since 2026-12-01 also `lowLevelStyle = 2` (the `questieSettings` list; "Low-level quests"
      below).
    - Since 2026-12-03 also `enableTurnins = false` (the same list; "The journey key and the
      turn-in icons" below).
    - No other Questie setting; `global.tutorialObjectiveTypeChosen` in particular is left alone (an
      earlier note here feared the chooser could undo the three keys; it does not write
      `townsfolkConfig`).
    - Since 2026-12-01 also `nameplateEnabled = false`, only while OneForAll's quest marks are on
      for the character (the `questieWithOneForAll` list); `nameplateTargetFrameEnabled`, its icon
      on the target frame, is left alone.
  - OneForAll: `OneForAll.QoL.Set("lmFlight", false)` and `("lmTransport", false)`. While OpenMap
    draws the entrances, also `("lmDungeons", false)`: the `oneForAllWithOpenMap` list in the data
    file, whose one line names OpenMap's switch (`openMap = "icons"`). Without OpenMap that key is
    never touched.
  - OpenMap, when it is loaded: `OpenMapDB.worldmap.flight`, `.boats`, `.zeppelins` and `.guild` =
    false, `.icons` (dungeon and raid entrances, one switch for both) = true, `.unexplored` =
    `"hide"`, then `OpenMap:GetModule("worldmap"):Refresh()` once if anything changed.
    - Its boat and zeppelin routes go with their icons; `dungeonLevels` and `routes` are not
      written.
    - A key that is nil is not written and is named in a remark ("not in this version of it"):
      OpenMap fills in every setting it has, so nil means that version has no such setting.
    - Only the account's `unexplored` is written.
    - A character with its own choice keeps it, and where that is in force and is not "hide" the
      part's remark says so ("this character's own choice keeps unexplored areas shown" or
      "darkened"), which puts it in the status, the chat line and the help page.

## The Nearby services button

- The owner, 2026-12-01: "the nearby services button also doesn't need to be on the big map
  since it has the tab on the right side". Built the same day, harness only. Shortest Path's
  side is in `shortest-path.md`.
- A new key in the `shortestpath` part: `shortestPath.settings` in the data file,
  `{ "nearbyMapButton", false, ... }`, ledger id `sps.nearbyMapButton`.
  - Set with `Settings.SetValue("ShortestPathForever_nearbyMapButton", false)`, the way the
    level is set (`SetShortestPath` now does both): its callback hides the button at once.
  - The fallback, when there is no such Setting, it raises an error, or the table does not
    hold the value afterwards: the saved variable is written and a reload asked for
    (`ns.reloadNeeded`).
  - Its backup is apart from the kinds' switches, `account.mapmarks.shortestpath.settings =
    { nearbyMapButton = true }`: those are put back by writing the table and repainting the
    layer, this one through its Setting, and only when it is not what it was already.
  - A missing key counts as on, as Shortest Path reads it.
- `nearbyTab` is not listed and never written.
- Lost: the button's right-click menu. The same choices are in the map's filter menu and in
  Shortest Path's settings. Said in the README.
- Existing installs get it at the next login like the low-level quests below, for the same two
  reasons (v2's frozen data does not have it; a ledger without the id takes it as new).
- The help page has "- Nearby services: the tab on the map's right side" under the town
  services line while the button is off, and no line while it is on (the player's choice) or
  Shortest Path is not loaded.

## Low-level quests

- The owner, 2026-12-01: "low level quests should be shown as well". Built the same day,
  harness only. The facts about Questie's side are in `questie.md` ("Low-level quests").
- Two settings, both new keys in parts that existed:
  - Questie, the `questie` part: `Questie.db.profile.lowLevelStyle = 2` (the `questieSettings`
    list in the data file; ledger id `qs.lowLevelStyle`). Its backup is apart from the pins':
    `account.mapmarks.questie.settings = { lowLevelStyle = 1 }`, and `RestoreQuestie` passes
    over a table when it puts the pins back.
  - The game, the `tracking` part: `{ "TrivialQuests", true, "low-level quests" }`, through
    the existing path (ledger id `t.TrivialQuests`, backup in the character's record).
- Telling Questie: after the write, `AvailableQuests.ResetLevelRequirementCache()` and
  `AvailableQuests.CalculateAndDrawAll()`, as its options and its "Trivial Quest" menu entry do.
  Each is checked and runs in `pcall`; when Questie cannot be told, a reload is asked for
  (`ns.reloadNeeded`), and it is never LittleTurtle's error.
  - The moment: `ApplyQuestie` and `RestoreQuestie` call `M:QuestieChanged()` when the value
    was really written; that sets a flag and `M:FollowQuestie()` acts on it. Apply and restore
    never run in combat, and Questie has usually started by the pass after login, so this is
    normally at once.
  - Questie still starting: nothing is called and no reload is asked for. It reads the setting
    when it draws its quests for the first time. The same timer that waits for the draw-order
    hook (two seconds, thirty times) tells it once when it has started, in case it had read
    the setting just before the write.
  - Questie finishing its start during a fight: told at `PLAYER_REGEN_ENABLED`.
  - A Questie that never starts: nothing is called; the setting is written.
- A Questie without the setting (it reads nil; AceDB gives every setting it has a value) is not
  given it, and the part's remark says "not in this version of it: low-level quests".
- Existing installs: both keys reach them at the next login, without a command.
  - A record with a ledger (the v3 betas): an id the ledger does not know is new to
    LittleTurtle, so `Judge` answers "set": saved first, then set.
  - A record of v1 or v2 (`How` answers "adopt"): `Modules/BaselineData.lua`, which is frozen,
    has neither key, and a thing v2 did not set is new: saved first, then set. That holds also
    where the player had picked another `lowLevelStyle`: v2 never set it, so there is no telling
    a choice from a default, and the value from before is in the backup.
  - Nothing else is needed: the data file changed, so the signature did. No revision bump.
  - One line in chat ("brought up to date: Map marks"), also for a v2 player who had heard
    nothing before.
- Downside, said in the README: a grey "!" in every lower zone.
- The help page has one fixed line, "- Low-level quests are shown too".

## The journey key and the turn-in icons (2026-12-03)

- The owner approved both on 2026-12-03. Turn-ins: "we can turn off the questie turn in icons
  since we have the blizzard ones enabled". Harness only, nothing seen in game.
- **Shortest Path's journey key**: `guidance.journeyKey = "alt"` in the data file, ledger id
  `guide.journeyKey`, backup `account.mapmarks.guidance.journeyKey`. Set through its game
  Setting `ShortestPathForever_journeyKey` (`SetShortestPath`, like the arrow's label); without
  the Setting the table is written and a reload is wanted. A Shortest Path whose table has no
  `journeyKey` is not given one (it fills in its defaults at ADDON_LOADED, so nil means a
  version without it). Shortest Path's side: `shortest-path.md`, "The journey key".
- **Questie's turn-in icons**: `{ "enableTurnins", false, "turn-in icons" }` in
  `questieSettings`, ledger id `qs.enableTurnins`, backup in `questie.settings` with
  `lowLevelStyle`. Read in Questie 12.18.0:
  - `enableTurnins` is read in one place, `_QuestieFrame.ShouldBeHidden`
    (`Modules/FramePool/QuestieFrame.lua`): `(not profile.enableTurnins) and iconType ==
    "complete"`. It hides the "?" of a finished quest on the map and the minimap, nothing else:
    not the "!" of available quests, not objectives, not townsfolk.
  - Its option is "Completed Quests" on the Icons tab ("the quest turn-in locations will be
    shown on the map/minimap"), default on.
  - The icons stay drawn while hidden (`QuestieMap` draws them and calls `FakeHide`), so
    telling Questie is enough both ways: `MapIconVisibility.Refresh()`, what its own
    world-map and minimap switches run, applies `ShouldBeHidden` to every quest icon again.
    `ShowQuestIcons` in `Modules/MapMarks.lua` calls it next to `ShowQuestLevels` whenever a
    `questieSettings` value was written; missing or raising an error: a reload is wanted.
- **The game's turn-ins** (Forever UI source, `Gethe/wow-ui-source` branch `forever`, build
  1.60.1.71139): the world map has `QuestDataProviderMixin` (`Blizzard_WorldMap.lua`,
  `AddStandardDataProviders`), which draws a pin per quest on the map only while
  `questPOI` is on, styled `QuestComplete` for a complete quest (`POIButtonUtil.GetStyle`).
  The minimap's quest markers are drawn by the client itself (its frame API has the quest blob
  functions); no Lua shows them. The owner sees the game's turn-in markers in game. The Other
  addons feature keeps `questPOI` at "1".
- Both are new keys in parts that existed, so every record gets them at its next login, saved
  first, as with the low-level quests above. Map marks' `revision` went to 2 for the code that
  came with them (the Setting, `MapIconVisibility.Refresh`). `Modules/BaselineData.lua` is not
  touched: v2 set neither, so for a v1 or v2 record both are new.
- The help page: the quests line says who draws the turn-ins ("- Quests: Questie, with the
  game's own turn-ins and objectives" for the owner's setup, the other three cases likewise).
  While Shortest Path's key is Alt, two more lines at the end of the list: "- Plan a journey:
  Alt-click a quest icon or any spot on the map" and "- On the minimap: Ctrl-click a quest
  icon". Not a block of its own: the fullest page has no room for a heading and a blank line.
- What the keys do, read in Shortest Path 1.51.5, Questie 12.18.0 and OpenMap 0.8.16:
  - With the key on Alt, Alt-click plans a journey on any spot of the world map, on the game's
    own pins and on Questie's icons (a `GLOBAL_MOUSE_DOWN` frame of its own reads the Questie
    icon under the mouse, because the icon's Button takes the click). Shift-click no longer
    plans; on a Questie "!" it stays Questie's (its hide-quest popup).
  - The minimap: Shortest Path's `Minimap` `OnMouseUp` hook plans on Alt-click on the minimap
    itself, but a Questie icon there is a Button of its own and takes the click. Questie's
    Ctrl-click on it calls `TomTom:AddWaypoint`, which reaches Shortest Path through its TomTom
    stand-in.
  - OpenMap's own map pins are Buttons on its stitched map (`S.AddPin` in `Map/Stitch.lua`)
    with their own `OnMouseUp`; Alt-click or Ctrl-click deletes one (`PinClick` in
    `Map/Pins.lua`). Shortest Path's handlers do not reach them: its canvas handler (priority
    1001, before OpenMap's 1000) runs only for a click on the canvas, its pin handler only for
    the map's own pins, and its Questie frame only over a Questie icon. So Alt-click on an
    OpenMap pin still deletes the pin. A Questie icon under the same spot would get both.

## Quest icons on top

- The owner, 2026-12-01: "quest icons should also show up on top of everything other than our
  player icon if possible on both minimap and big map". Built the same day, harness only.
  Research: `quest-icons-on-top.md` in the research folder of that session; the facts are in
  `questie.md` ("Draw order on the world map").
- The minimap needs nothing: Questie's icons are children of the Minimap at fixed levels 2016 to
  2024, over every other mark.
  - Known limit: the player's arrow (and the tracking blips) on the minimap are drawn by the game
    under all child frames, so icons also cover the arrow, and no frame level changes that.
- The world map: no setting of any addon decides the order. Questie sets a fixed level, 2016 and
  up, in `QuestieMap.utils.SetDrawOrder` each time it draws an icon; OpenMap hooks that function
  and lifts the icons to about 2101 to 2105 on its map.
  - Above them before this: Shortest Path's services, hearth and docks (2110), goal pin (2112),
    journey stops (2855) and flight masters (2103), OneForAll's landmarks and guild dots (3002 to
    3007), the game's area POIs, vignettes, quest offers and quest POI badges (to about 2830).
  - The player's arrow: about 2770 on the game's own map, about 8500 on OpenMap's (OpenMap sets
    the game's `GroupMembersPinTemplate` pin to its view's level plus 8500).
- What Map marks does (`Modules/MapMarks.lua`, "Questie: its quest icons over the other marks"):
  - Once per session, when `Questie.started == true`: `hooksecurefunc(QuestieMap.utils,
    "SetDrawOrder", ...)`, the module through `QuestieLoader:ImportModule("QuestieMap")`.
  - The hook does nothing while Map marks is off or not applied on the character, for a frame
    whose `miniMapIcon` is not exactly `false` (a minimap icon, or a frame that does not say) and
    for one with `isManualIcon` (a townsfolk pin).
  - Otherwise `SetFixedFrameLevel(false)`, `SetFrameLevel(level)`, `SetFixedFrameLevel(true)`:
    turn-in (`data.Type == "complete"`) 3102, available 3101, anything else 3100. The numbers
    are `questIcons` in `Modules/MapMarksData.lua`.
  - The guard for the map without OpenMap: the arrow's level P is read from
    `WorldMapFrame:EnumeratePinsByTemplate("GroupMembersPinTemplate")` each time. With P at or
    under 3102 the levels are P-3, P-2, P-1. Only ever up: a level that is not above the one
    Questie (or OpenMap) gave is not set.
  - Without OpenMap that leaves OneForAll's landmarks (3002 to 3007), Shortest Path's journey
    stops (2855) and the game's quest badges over the quest icons: under the arrow comes first.
  - OpenMap's lift only moves an icon that is under its own top level, so whichever of the two
    hooks was installed first, the icon ends at ours.
- Not in the research note, found while building: the arrow's pin is only there once the map
  has been opened, and OpenMap moves it as its map opens, while Questie draws at login with the
  map closed. So the icons are levelled again when the map opens (looked at once at the next
  frame and once half a second later) and the arrow is not where they were last levelled
  against. "Again" is Questie's own `SetDrawOrder` run over `QuestieFrame1`, `2`, ... for the
  quest icons on the map, which ends in OpenMap's hook and ours.
- The same run is how the icons are raised when Map marks comes on in the middle of a session,
  and how they go back when it goes off: the hook stays for the session and does nothing.
  - Off is the module's `OnDisable`, so it also happens at once in combat, where the settings
    wait for the fight to end. Nothing protected is touched.
- Questie still starting when Map marks is applied (or enabled at a later login, which is where
  an applied character gets the hook: `OnEnable`, before the pass): looked at again every two
  seconds, thirty times, then given up for the session without a word. `/lt mapmarks` looks
  again.
- Nothing is saved: no backup, no ledger entry, no part in the record, no surroundings. The
  levels are in the data file, so a change of them changes the feature's signature and nothing
  else.
- The help page has "- Quests draw on top of other marks" under the quests line while the icons
  are being raised, and not otherwise. That is all it says when a piece of Questie is missing.
- Everything guarded: no loader, no module, no `utils`, no function, no `hooksecurefunc`, no
  `WorldMapFrame` or pin function, or an error in any of them leaves the piece doing nothing, or
  doing its job without the guard where only the map is missing. The hook body and each call of
  Questie's function run in `pcall`.
- Limits: the game's own quest POI badges cannot be re-levelled safely (taint) and stay where
  they are; in combat OpenMap's own view squeezes levels; the fields used are Questie's
  internals; an arrow that moves while the map stays open is only noticed for icons Questie
  draws after that.
- **Questie 12.21.0 and OpenMap 0.8.19.2** (read 2026-12-20, harness only). Questie's
  `SetDrawOrder` takes the base to count from, `SetDrawOrder(frame, base, manualBase)`, and
  `Questie.API.SetWorldMapIconBaseFrameLevel(level, manualLevel)` lets another addon move the
  whole range of its world map icons. OpenMap 0.8.19.2 does that to keep them over its art and
  no longer hooks the function. The hook still works as it did (same table, the frame first, the
  same fields); what changed is the run of Questie's function from Map marks: called without a
  base it would drop the icons to Questie's default range, under OpenMap's art, until Questie
  next drew them. So the hook notes the base each world map icon's draw carries (a minimap
  icon's never carries one) and Map marks hands the same back. A base set before the hook was
  there is only known from Questie's next world map draw; the icons are raised all the same.
  Moving Map marks itself onto the new call was not done in that change: OpenMap sets the same
  base, so the two would take it from each other. It was done the same day, with Map marks
  listening to the call so that the two don't take it from each other (the next section). Where
  Questie has the call, the hook and its noted base are no longer used; they stay for a Questie
  without it.

### With Questie 12.21.0 and later (2026-12-20)

- Questie 12.21.0 has a public call for the draw order:
  `Questie.API.SetWorldMapIconBaseFrameLevel(level, manualLevel)` (`questie.md`, "The public
  call of 12.21.0"). Where Questie has it, Map marks uses it and nothing else: no hook on
  `SetDrawOrder`, no `QuestieFrame<n>` read or levelled. The older way above stays for a Questie
  without the call.
- The request: turn-ins at the data file's `turnIn` (3102), so the base is 3094 and the quest
  icons are 3098 to 3101, in Questie's own order. Under the arrow as before: an arrow at or under
  3102 puts the turn-ins at the arrow's level minus 1. `available` and `other` in the data file
  are only used by the older way. The data file did not change.
- Only once Questie has started and `Questie.API.isReady` is true; until then the same wait as
  before (every two seconds, thirty times).
- The call holds one request for every addon, and OpenMap 0.8.19 asks through it too. So:
  - Map marks hooks the call (`hooksecurefunc` on `Questie.API`) as soon as its file loads,
    whether it is on or not. The hook changes nothing; it keeps what another addon asked for
    last, once Questie is ready. OpenMap asks as soon as Questie is ready, which can be before
    Map marks is applied.
  - While the icons are raised, Map marks asks again right after each such request, and only
    where its base is above the other addon's (or above 2016 when none asked): only ever up.
  - The townsfolk level stays what the other addon asked for, or Questie's 2016.
  - Switched off, Map marks asks for the other addon's request again, or clears the call when
    no other addon used it.
  - A request that is already in force is not made again: applying again, the map opening with
    the arrow where it was, and the like cost nothing.
- Nothing saved, no part, no surroundings, no new revision, as before: this piece writes no
  saved variable, and the help page line is the same.
- Limits: an addon that kept its own copy of the function before Map marks' file loaded is not
  heard; a request another addon made before Questie was ready is not kept (it changed nothing
  either).
- Tested in `MARKS OK` with a Questie that has the call (`questieApi` in the harness).

## When, and for whom

- When: nothing at all unless Shortest Path Forever and QuestieDB are both loaded (the feature's
  `needs`), because switching the other sources off with nothing in their place would only remove
  marks.
  - Then the status is "Needs Shortest Path and QuestieDB" (or the one that is missing) and it is
    applied at the first login that has both.
  - With those there, Questie's part needs Questie, the tracking part needs the `C_Minimap`
    functions and the enum, OneForAll's part needs `OneForAllDB`, OpenMap's part needs OpenMap
    loaded with `OpenMapDB.worldmap`; a part whose addon or API is missing is skipped with a remark
    (OpenMap's without one: it is optional, and its absence leaves the feature exactly as it was
    before the part existed).
  - Since 2026-12-01 such a part follows by itself: which of them are there is the feature's
    surroundings, and the pass after the next login sets a part whose addon has arrived
    (`/lt mapmarks` does it at once).
  - That matters most for OpenMap, which arrived as a new dependency on accounts whose characters
    were already set up: each of those gets OpenMap's part, and OneForAll's entrances switched off
    with it, at its first login with this version.
  - If Shortest Path is switched off in the addon list after the setup, the town marks are gone
    until it is back or Map marks is switched off; the help page says so, and nothing is put back by
    itself.
- Scope: Shortest Path's table, Questie's profile and OpenMap's table are one for the account, so
  they are set and backed up once (`LittleTurtleDB.account.mapmarks`), and switching the feature off
  puts them back at once from whichever character does it.
  - The minimap tracking is per character: each character's own values are saved in its record and
    put back by that character, the others at their next login.
  - OneForAll's switches (two, or three with the entrances) are saved per OneForAll profile (see
    "Easy to break" below).

## The game's minimap tracking

- The game's minimap tracking (from the game's own UI code for Forever, `Minimap.lua`,
  `MinimapUtil.lua`, `Camelot_MinimapConstants.lua`): `C_Minimap.GetNumTrackingTypes()`,
  `C_Minimap.GetTrackingInfo(i)` (a table with `name`, `active`, `type`, ...),
  `C_Minimap.GetTrackingFilter(i)` (a table with `filterID`, an `Enum.MinimapTrackingFilter` value,
  and `spellID` for a tracking spell), `C_Minimap.SetTracking(i, bool)`.
  - A kind is identified by `filterID`, never by name or position.
  - Forever's optional filters (the ones on the tracking menu): Repair, Innkeeper, TaxiNode,
    Stablemaster, Battlemaster, TrainerClass, TrainerProfession, Auctioneer, Banker, TrivialQuests,
    Mailbox.
  - TrivialQuests and AccountCompletedQuests have game Settings of their own. This note used to
    say they "are not ours to set". For TrivialQuests the owner decided otherwise on 2026-12-01
    ("low level quests should be shown as well"): it is in the `tracking` list, on, set through
    `C_Minimap.SetTracking` like the others and backed up per character. The game's own Setting
    for it reads the same filter, so it follows. AccountCompletedQuests is still not touched.
  - The values are unavailable until one of `VARIABLES_LOADED`, `SPELLS_CHANGED`,
    `MINIMAP_UPDATE_TRACKING` has fired (the game's tracking button listens to those and to
    `CVAR_UPDATE` for `minimapTrackedInfov4`); the state is saved per character.
  - When the feature finds no list (`GetNumTrackingTypes()` is 0, or none of its kinds is listed),
    it applies the other parts, records the tracking as `waiting`, and finishes it at
    `MINIMAP_UPDATE_TRACKING`, out of combat; a later session keeps waiting for the same event.

## Lost under the rule

- Lost under the rule, because only Questie can draw them and its pins for them stay off: riding
  trainers, hunter pet and warlock demon trainers, spirit healers, profession stations (anvil,
  forge, alchemy lab). A player can switch those on in Questie's menu; LittleTurtle does not.

## The first run (2026-12-02)

- The parts for Shortest Path, Questie, OneForAll's landmarks, OpenMap's settings and the
  game's tracking already saved and set every thing that is new to LittleTurtle, whatever it
  held: nothing to change for the owner's "trample" rule (`setup-framework.md`).
- The one place that held back: a character's own choice for unexplored areas in OpenMap
  ("Only for this character"). On that character's first run it is switched off
  (`ApplyOwnUnexplored`), so that the account's value shows; that it was on is saved in the
  character's backup (`unexploredOwn`) and written in its ledger (`omc.unexploredOwn`), and the
  switch puts the flag back. OpenMap keeps the choice's value beside the flag, so nothing else
  has to be saved. A choice made after the first run is the player's and is named on the page
  as before; on a character an earlier version set up it is never written.
- `OpenMapDB.worldmap.pinsShareGroup` and the sharing exception: on a first run it is switched
  on like the other twelve (OpenMap never asks about it and off is its default, so there is no
  earlier "no" to find). `/lt defaults` leaves it off where LittleTurtle had set it and the
  player switched it off (`SHARING` in `Modules/MapMarks.lua`, `ns.keepEarlierNo`).
  `/lt mapmarks` is unchanged: it sets all of the part again.
- When the OneForAll feature puts back a stored profile its first run had replaced, Map marks
  forgets what it kept for that profile's name (`OneForAllProfileRestored`), so that nothing of
  it is written into the player's profile later.

## The record

- A map marks record has `parts`: for each of `shortestpath`, `tracking`, `questie` and `oneforall`
  a pair `{ kind, remark }`, the kind being `applied`, `kept` (set from another character and left
  as it is now), `absent` (addon or API not there), `waiting` (the game had no tracking list yet) or
  `failed`.
- `parts.nameplates` (Questie's quest icons on nameplates) is the same kind of pair, and is only
  there when Questie was loaded at the time.
- `parts.openmap` is the same kind of pair, and is only there when OpenMap was loaded at the time:
  OpenMap is optional, and without it nothing is recorded or said about it.
- Its remark can also come with `kept`: a character's own choice for unexplored areas in OpenMap is
  mentioned on every character that has one.
- A part that was there already when the feature was applied or looked at is `kept` only when
  another character set it: one this character set itself stays `applied`, and `made[part] = true`
  in the record remembers that while the part is away (its addon disabled, or an error).

## Easy to break

- Map marks: a part's table in `account.mapmarks` (empty when nothing had to change) is also the
  mark that the part was set for the account; such a part is looked over through the ledger instead
  of set in full (`was`), which is what makes a second character's first apply leave Shortest Path,
  Questie, the OneForAll profile and OpenMap as the player has them by now, with the kind `kept`
  (one exception, further down: the entrances' switch in OneForAll when OpenMap's part is new).
  - Restoring removes the tables, and `account.mapmarks` with the last one.
- Map marks: Shortest Path's part runs first, and the other four only after it worked.
  - If it raises an error the feature counts as failed and the other sources are left alone, because
    switching them off with no replacement would only remove marks.
  - On a first try, what it had already changed in Shortest Path is put back; when it fails while
    being applied again, the layer that is on and the backup of the first time are left as they are.
  - An error in one of the other parts is recorded in `parts` and the rest still runs.
- Map marks has no `reload = true`.
  - It sets `ns.reloadNeeded` itself, and only when an addon could not be told about a change
    (Shortest Path's level not found as a game Setting, or unchanged while kinds changed; Questie
    not started or its redraw failing; OneForAll without its setter; OpenMap with its map built but
    its refresh out of reach or raising an error, or running in a way the feature does not know).
  - An OpenMap that has not built its map yet, or whose map is switched off, needs no telling.
  - Questie's nameplate icons never ask for one: Questie reads that setting each time a nameplate
    appears.
- Map marks: OneForAll's landmark switches (two always, a third for the entrances while OpenMap
  draws them) live in OneForAll's live settings, which belong to the profile in use, so their backup
  is kept per profile name.
  - `Modules/OneForAllSetup.lua` calls `MapMarks:OneForAllReplaced()` right after each `SetLive`
    (apply, `/lt oneforall`, and going back to the earlier profile): while Map marks is on and
    applied on the character, the switches are set again on top of the profile that just came in,
    and that profile's own values are saved under its name.
  - Switching Map marks off puts every saved profile back at once: the one in use through
    `OneForAll.QoL.Set`, the others where OneForAll stores them (`OneForAllDB.profiles[name].qol`).
  - Take the call out of `OneForAllSetup.lua` and `/lt oneforall` switches the landmarks back on.
- Map marks: every value it saves is a boolean except Shortest Path's level and OpenMap's
  `unexplored` (a text: "show", "dim" or "hide"), so "the backup is never overwritten" can only be
  seen going wrong on those two.
  - OpenMap's part reads a switch as on or off whatever is stored for it and a text as it is
    (`OpenMapValue`, by the type of the value it is compared with), both when it applies and when it
    puts back: read the text as a switch and "show" is saved as `true`.
- Map marks: dungeon and raid entrances are the one kind with two lines in the data file,
  `{ "icons", true }` under `openMap` and `{ "lmDungeons", false, openMap = "icons" }` under
  `oneForAllWithOpenMap`.
  - OneForAll's switch is only set while OpenMap draws the entrances (`OpenMapDraws`: OpenMap
    loaded, its part set for the account and not failed, its map not switched off in its own
    options, `icons` on).
  - So: OpenMap's part runs before OneForAll's in `M:Apply`; without OpenMap `lmDungeons` is never
    read or written (the whole block of tests without OpenMap asserts that); a part of OpenMap's
    that failed switches nothing off in OneForAll; and when the feature is applied again while
    OpenMap does not draw them (disabled, removed, its map or its `icons` switched off),
    `lmDungeons` goes back to what the profile had and its backup entry is dropped.
  - That last step happens whenever the feature is applied or looked at: with `/lt mapmarks` or
    `/lt oneforall`, and since 2026-12-01 in the pass after the next login, because whether OpenMap
    draws the entrances is part of the feature's surroundings.
  - Until then nobody draws them, and the help page says so (`NobodyDraws`).
  - When it is the player who switched OpenMap's entrances off, that switch counts as theirs and
    stays off: OneForAll draws the entrances from the next login on, and `/lt mapmarks` hands them
    back to OpenMap.
- Map marks: the entrances' switch follows OpenMap's part, not OneForAll's.
  - When OpenMap's part is set for the account for the first time by a character whose OneForAll
    profile is otherwise left as it is ("kept"), `lmDungeons` is still switched off in that profile,
    saved first (`fresh` in `ApplyOneForAll`); the profile's other two landmarks are not set again.
- Map marks: OpenMap's part is the one optional part.
  - `ApplyOpenMap` answers "absent" while OpenMap is not loaded and `M:Apply` then leaves
    `parts.openmap` out, which is what keeps the feature exactly as it was for players without
    OpenMap (status, chat line, record, and OneForAll's entrances untouched).
  - Like Questie's part it follows by itself since 2026-12-01: OpenMap being there is part of the
    feature's surroundings, so a character that was set up before OpenMap gets the part in the pass
    after its next login (as `applied` when it is the first on the account, as `kept` when another
    character was).
  - Until that pass has run, the help page says "OpenMap: follows at your next login, or with /lt
    mapmarks."
- Map marks: a choice on Shortest Path's filter menu is only cleared when its part is set in full
  (new to the account, or `/lt mapmarks`), never when it is brought up to date: made after the
  setup, it is the player's.
- Map marks: Questie's nameplate icons (the `nameplates` part, the `questieWithOneForAll` list in
  the data file) follow OneForAll's quest marks the way OneForAll's entrances follow OpenMap.
  - Set only while `OneForAll.QoL.Get("questMarks")` is on for the character; given back, and the
    backup entry dropped, when the feature is next applied or looked at while it is not; judged
    again, not forced, from `OneForAllReplaced` after a profile switch; and whether OneForAll draws
    them is part of the surroundings (`ofa:questMarks`).
  - No part is recorded while Questie is not loaded.
  - Questie's setting is one for the account and OneForAll's is per profile: a character whose
    OneForAll draws none gives Questie's icons back for everyone, and another character then shows
    both until `/lt mapmarks`.
  - Not handled, like the entrances on a shared profile.

## The settings of 2026-12-02

- The owner's list of 2026-12-02 added three things to this feature. None changes the rule.
  - **OpenMap's own settings**: thirteen more lines of `openMap`, two of which send pins to the
    player's group and are disclosed like location sharing. `openmap.md`, "The owner's own
    settings".
  - **The game's coordinates**: `coordinates` in the data file, written after OpenMap's part.
    `openmap.md`, "The game's coordinates".
  - **Shortest Path's guidance**: the arrow's label and the journey tracker's place and lock.
    `shortest-path.md`, "Guidance".
- The coordinates and the guidance are not parts with a name: they have no line in
  `state.parts`, and nothing is said of them unless the coordinates wait for OpenMap ("the
  game's map coordinates follow after OpenMap releases them", in chat).
- The record gained `coordinates`, `guidance` and `questieProfile`
  (`LittleTurtleDB.account.mapmarks`), and the ledger `coords.*` and `guide.*`.
- **Questie's parts and its profile.** While Other addons' setup is on, the two Questie parts
  are written into Questie's LittleTurtle profile only. `questie.md`, "Map marks and the
  profile". Two new kinds of part: "profile" (the character is not on it yet) and
  "ownprofile" (the player moved the character to another profile).
- Switching off: the account's ledger is forgotten only when everything is back, because the
  guidance is given back through the ledger and a second try needs it.
