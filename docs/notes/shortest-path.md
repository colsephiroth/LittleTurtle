# Shortest Path Forever

- What is here: what the addon is, its weight, look, settings, defaults and risks, its
  town-services layer (which Map marks sets), and how it reacts to OpenMap.
- Moved here from `CLAUDE.md` on 2026-12-01. The wording is the old file's.
- Read at 1.51.2 on 2026-11-30. Not seen in game.
- Its "what's new" line as the Other addons feature silences it: `first-run-windows.md`.
- What Map marks sets in it: `map-marks.md`.

## The addon

- **Shortest Path Forever** (CurseForge project 1708599, slug `shortest-path-forever`, by cjber;
  GPL-3.0-or-later, source at github.com/cjber/shortest-path-forever; read at 1.51.2 on 2026-11-30).
  - Added 2026-11-30 at the owner's request as a CurseForge dependency; since Map marks it is also
    an `OptionalDeps` entry in the `.toc`, and LittleTurtle writes its town-services settings (see
    `map-marks.md`) and nothing else.
  - It plans journeys (walking, flights, boats, lifts, tram, portals) and its "Nearby services"
    finder reads installed QuestieDB.
  - Depend on it, never copy its code or art.
  - Facts from reading the source, not seen in game:
  - Weight: 25.5 MB zip, 37.5 MiB installed, about 91% prebuilt walking maps that all load at login
    (the author measured about 29 MiB of memory). Route searches are time-sliced and wait out
    combat.
  - Look: its journey steps go in its own column (`ForeverTrackerCompanion`, from its embedded
    ForeverCore library) built from the game's objective-tracker templates and fonts and placed
    under the quest tracker.
    - It does not need the game's tracker to be shown: it detects Questie's tracker by the frame
      `Questie_BaseFrame` and sits under that.
    - Options are in the game's Settings panel; map and minimap icons are mostly the game's own art.
  - Settings: one flat account-wide table, `ShortestPathForeverDB`, no profiles.
    - The options on its settings pages are also game Settings named `ShortestPathForever_<key>`, so
      `Settings.SetValue` should apply a change live (unverified); what only its map filter menu
      writes is not (the town-service kind switches, see below).
    - Its saved table is made, and its defaults filled in, at its own ADDON_LOADED (corrected
      2026-12-01: this note used to say PLAYER_LOGIN); what it does with them mostly starts at
      PLAYER_LOGIN.
    - Its defaults only fill missing keys.
  - Defaults worth knowing: no first-login popup; three bindings with no default keys; Shift-click
    on the map plans a journey; near docks it shows boat alerts (raid-warning text, a sound, a
    taskbar flash; setting `alerts`); it defines a global `TomTom` stand-in (setting `tomtom`),
    which makes Questie's Ctrl-click on an icon start a journey; flights are only planned once the
    character has opened a flight master's map.
  - Risks: about 2.9 releases a day with no beta channel, and CurseForge dependencies cannot be
    pinned, so every player gets the newest build. Open reports on 2026-11-30: a hang on character
    load (#1431), route calculation taking minutes (#1330), blocked target marking blamed on it
    (#1257).

## The town-services layer

- Shortest Path's layer: `ShortestPathForeverDB.townServices` is `"off"` (default), `"capitals"`
  (only NPCs inside the six capitals), `"important"` (capitals, plus trainers, innkeepers, banks,
  mailboxes elsewhere; repair, stables and the auction house stay capital-only) or `"all"`.
  - It draws on zone and city maps and on the minimap (`minimapPins`, one switch for the whole
    minimap layer).
  - Kinds have plain switches `townService<Kind>` (on by default: Innkeeper, Stable, Bank, Mailbox,
    Transmog, Auction, Battlemaster, Weapon, Class, Professions; off: Repair and the vendor kinds
    Food, Ammunition, Bags, Reagents, Books, Gear; a missing switch counts as on).
  - `townServiceKinds[<group>]`, written by its map filter menu, overrides a switch when present;
    the group keys are innkeeper, stable, repair, bank, mailbox, transmog, auction, battlemaster,
    weapon, class and portal (both under the Class switch), `profession:<skill line>`, food and
    drink, arrows and bullets, bags and trade, reagents, books, gear.
  - Of all these only `townServices` and `onlyMyProfessions` are game Settings (of the layer's
    keys; its other options, such as `nearbyTab` and `nearbyMapButton` below, are too): write the
    kind switches first, then set `townServices` with
    `Settings.SetValue("ShortestPathForever_townServices", value)`, whose callback
    (`RefreshTownServices`) repaints map and minimap.
  - Whether that callback runs when the value does not change is unknown.
  - All of it needs QuestieDB, which Shortest Path finds by the global `LibQuestieDB`: without it
    nothing is drawn.
  - Class trainers are the player's own class (not hunter pet or warlock demon trainers); profession
    trainers are all thirteen, no riding; stable masters are shown to every class; everything is
    faction-filtered.
  - Flight masters are a separate layer (`mapFlightMasters`, world map only, on by default).

## Nearby services: the tab and the map button

- Read at 1.51.2 on 2026-12-01 (`UI/MapButton.lua`, `UI/SettingsMapMarks.lua`,
  `UI/Settings.lua`, `Core/Core.lua`). Not seen in game.
  - Two ways into its Nearby services list on the world map: a tab in the map's quest log
    (`nearbyTab`, default true) and a button on the map itself (`nearbyMapButton`, default
    true). Each is a checkbox on its settings page and so a game Setting,
    `ShortestPathForever_<key>`, registered on its saved table with a callback.
  - The button's callback (`ns.RefreshMapButton`) shows or hides it at once and reads
    `ns.db.nearbyMapButton ~= false`, so a missing key is on.
  - The button: left-click opens Nearby services, right-click a menu of which services show on
    the map.
  - Map marks switches the button off since 2026-12-01 (the owner: "it has the tab on the right
    side") and leaves the tab alone: `map-marks.md`.

## How it reacts to OpenMap

- How Shortest Path reacts to OpenMap (its `UI/OpenMap.lua` and `UI/CompanionMaps.lua`, 1.51.2),
  which is why the first three keys matter.
  - It only reads: `OpenMapAPI` (major 1, version 2 or later) tells it whether the stitched map is
    showing and where a world point sits on the canvas.
  - While it is showing, Shortest Path draws its route line and stops across the whole stitched map,
    lifts its pins above OpenMap's art, and draws its flight masters for every zone in view; its
    docks, portals and town marks stay on the map the window is on underneath.
  - Four times a second it walks OpenMap's frames and notes every visible OpenMap pin that is a
    flight master (`pin.node`), a boat or a zeppelin (`pin.kind`); its own flight-master or dock pin
    is not drawn within 0.008 of the canvas of such a pin, unless that place is on the rest of a
    journey being followed.
  - It reads what is visible, not OpenMap's settings ("coverage, faction and zoom rules belong to
    their producer"), so with OpenMap's icons on the result changes with the zoom: OpenMap's icon
    where OpenMap shows one (from zoom 2.5 in), Shortest Path's elsewhere.
  - With the three keys off OpenMap shows none, and Shortest Path's pins are back within a quarter
    of a second.
  - Not affected by OpenMap's icons at all: its portals (OpenMap draws none), the tram and lifts,
    its town marks, the minimap.
  - Its goal pin steps aside only for a waypoint OpenMap itself is following (a pin dropped in
    OpenMap, which Shortest Path then routes to); Shift-click on OpenMap's map plans a Shortest Path
    journey, by Shortest Path's own click on the map underneath and through
    `ShortestPathForever.API.Navigate` beyond its edge.

## Guidance: the arrow's label and the journey tracker (2026-12-02)

- The owner's list of 2026-12-02, under "shortest path forever settings": "lock the tracker ->
  enabled", "only my professions -> enabled", "arrow label -> both" (reversed, see below). And under "layout":
  "questie current area at top left + lock".
- **"Only my professions" is not set.** The owner took it back the same day, after hearing
  what it does: profession trainers and profession-only vendors of professions the character
  has not learned are hidden, on the map and in Nearby services, so a character without
  professions would see no profession trainer anywhere.
- **"At top left + lock"** was taken as the journey tracker, not Questie's: the owner's saved
  file has Questie's tracker in its usual place on the right, and the Forever tracker loose at
  x 0, y 0 and locked.
- Set by Map marks (`ApplyGuidance` in `Modules/MapMarks.lua`, `guidance` in the data file),
  read at 1.51.4. 1.51.5 came out on 2026-12-02 and was not read. Nothing seen in game.
- **The arrow's label is "distance" since 2026-12-02.** v3 set "both", from the list (v4
  still did: this change was not in it). The owner reversed it the same day, after v3: "turn
  off the journey time, that shit is depressing to see when walking somewhere". Asked what was meant, the owner narrowed it to
  the label under the arrow. The journey tracker's header ("Journey 3:58 · 1.7k yd"), the
  time after each step and the boat countdown stay.
  - `arrowLabel` is read by the arrow alone (`UI/Arrow.lua`, at its repository's c7a1e42 of
    2026-12-02). The tracker's header is always time and distance; no setting was looked for.
  - "distance" is also Shortest Path's default. A character v3 or v4 set up moves from "both"
    to "distance" at its next login where the value is still LittleTurtle's. A label the player
    chose since is left. What was there before v3 stays saved for the switch.
  - Where it is "distance" already nothing is written and nothing saved.
- **The arrow's label**: `ShortestPathForeverDB.arrowLabel`, "distance" by default, also
  "time" and "both" ("time · distance" under the arrow). Its game Setting is
  `ShortestPathForever_arrowLabel`; set through it like the town-services level, which runs
  its callback. Without the Setting the value goes into the table and a reload is wanted.
- **The journey tracker** is ForeverCore's `TrackerHost` (`Libs/ForeverCore/UI/TrackerHost.lua`),
  one column that every Forever addon shares. Reached as `ForeverCore.TrackerHost`, or the
  global `ForeverTrackerHost`.
  - Its settings are `trackerHost` in ForeverCore's shared store, which is mirrored into each
    Forever addon's saved table and reconciled between the copies at PLAYER_LOGIN. A value
    written into one copy does not last. So only its own functions are used, at the pass.
  - `GetSettings()` gives `placement` ("under" the quest tracker, or "left"), `x`, `y` (a
    dragged place; from the top left corner, y downward negative), `attached`, `locked`.
  - `SavePosition(0, 0)`: loose, at the top left of the screen. `SetLocked(true)`: a drag on a
    section's header no longer moves it. `SetPlacement(place)` drops a dragged place.
  - What comes back when Map marks is switched off: a dragged place through `SavePosition`,
    otherwise the placement through `SetPlacement`, and the lock as it was.
  - It is one switch for every Forever addon that uses the column.
- Three things in the account's ledger: `guide.arrow`, `guide.position`, `guide.locked`. A
  place the player drags the tracker to, or a lock they take off, is theirs. A fourth since
  2026-12-03: `guide.journeyKey` (below).
- Not verified: that the lock and the place set this way last through ForeverCore's reconcile,
  how early the functions can be called, and whether anything of LittleTurtle's layout sits at
  the top left at the player's UI scale.

## The journey key (2026-12-03)

- Read at 1.51.5. `ShortestPathForeverDB.journeyKey`, "shift" (its default, filled in at
  ADDON_LOADED) or "alt"; anything else plans with Shift. Its game Setting is
  `ShortestPathForever_journeyKey`, "Key to plan a journey" under Guidance
  (`UI/Settings.lua`); the key is read at each click (`Journey/JourneyInput.lua`).
- Map marks sets it to "alt" through the Setting (the owner, 2026-12-03). With Shift,
  Shortest Path leaves Shift-click on Questie's icons to Questie and plans to them on Alt-click
  only; with Alt, Alt-click plans everywhere on the world map, Questie's icons included, and
  Shift-click plans nothing.
- On the minimap it plans on a click of the minimap itself; Questie's icons there are not its
  own, and Questie's Ctrl-click reaches it through its TomTom stand-in.
- OpenMap: its pins keep their own Alt-click (delete). `map-marks.md`, "The journey key and the
  turn-in icons".

## The first run (2026-12-02)

- Nothing changed for Shortest Path. Map marks already saved and set its level, its switches,
  its Nearby button, the arrow's label and the journey tracker whatever they held, and cleared
  a filter choice that said otherwise; its "what's new" notice has only on and off.
  `setup-framework.md`, "The first run".
