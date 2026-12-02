# OpenMap

- What is here: what OpenMap is, its licence, weight, settings and first-run questions, what
  it draws, and the OpenMap part of Map marks with the owner's two decisions (entrances from
  OpenMap, unexplored areas hidden).
- Moved here from `CLAUDE.md` on 2026-12-01. The wording is the old file's.
- Every fact comes from reading 0.8.15. Nothing of OpenMap has been seen in game.
- Its first-run questions as the Other addons feature answers them: `first-run-windows.md`.
- How Shortest Path reacts to OpenMap: `shortest-path.md`.
- Unverified in the game: `unverified.md`, "The OpenMap part" under `Modules/MapMarks.lua`.

## The addon

- **OpenMap** (CurseForge project 1735937, slug `openmap`, folder `OpenMap`, by jigrobbulus /
  jiforever; source at github.com/openmap-world/openmap; read at 0.8.15, file
  `OpenMap-v0.8.15-forever.zip`, on 2026-11-30).
  - Added 2026-11-30 because the owner asked for it ("i really like the icons we have now, but i
    want to add [OpenMap]"): a CurseForge dependency, an `OptionalDeps` entry, and a part of Map
    marks that switches its duplicate icons off, keeps its dungeon and raid entrances on and hides
    unexplored areas (the last two by the owner's decisions later that day, see "The OpenMap part of
    Map marks" below).
  - It was "map (Leatrix Maps)" on the candidate list; the owner picked OpenMap.
  - It joins every zone map into one map inside the game's own world map window (zoom from the whole
    world to street level, pan across zones), so the quest log, the map's buttons and other addons'
    pins stay.
  - Depend on it; do not copy its code or art.
  - Facts from reading the source, nothing seen in game:
  - Licence: its code and data tables are MIT (`LICENSE.txt`,
    `## X-License: MIT (code); map art is Blizzard's`).
    - The textures are cut from Blizzard's map art, plus a few paintings and the icon by named
      players used with permission; none of that is under the MIT licence
      (`Media/Textures/Forever/NOTICE.md`).
    - It embeds LibStub, CallbackHandler, AceGUI and AceConfig.
  - Weight: the heaviest dependency by far. 227 MiB zip (it was 126 MiB at 0.8.4 on 2026-11-11), 605
    MiB installed, 99.6% of it 3,705 texture files (298 MiB of baked zone tiles alone); 2.7 MB of
    Lua, of which nine locale files are not read.
    - Textures only load when shown.
    - At login it sets itself up on the world map, then builds the stitched map 3 seconds after the
      loading screen, a few milliseconds a frame, out of combat (all at once if the map is opened
      first).
    - Memory use is not known; `/openmap status` prints it.
  - Releases: 13 in the 19 days before 2026-11-29 (0.8.3 to 0.8.15), each as a `-forever` and a
    `-retail` zip in the same project; the Forever one is tagged 1.60.1. As with Shortest Path,
    CurseForge dependencies cannot be pinned.
  - No required dependencies. `OptionalDeps`: Questie and six other map addons (Leatrix_Maps,
    BetterMaps, HighFidelityWorldMap, HiddenMaps, Mapster, Magnify), which it works around or warns
    about in chat.
  - Settings: `OpenMapDB` (account) and `OpenMapCharDB` (per character), each holding one table per
    module, and there is one module, `worldmap`.
    - So `OpenMapDB.worldmap` is one flat table for the account, no profiles; it fills in missing
      keys from its defaults at its ADDON_LOADED (`ns:InitDB` in `Core.lua`), and its migration of
      old saves (`mod.Migrate` in `Map/WorldMap.lua`) only touches `boats`, `zeppelins` and `guild`
      while they are nil.
    - The per-character table (`OpenMapCharDB.worldmap`, which its module reaches as `mod.char`)
      holds what it remembers (the CVars it holds, known flight masters) and one choice: a
      character's own setting for unexplored areas, `unexploredOwn = true` with
      `unexplored = "show"`, `"dim"` or `"hide"` ("Only for this character" in its menu;
      `mod.Unexplored()` in `Map/WorldMap.lua` returns the character's value while both are set,
      else the account's, and `mod.SetUnexploredOwn` starts it from the account's value and clears
      only the flag when it is switched off).
    - Its options are a menu on the map itself (`Map/Panel.lua`, also `/openmap`); the game's
      Settings panel only gets a page with a button, so there are no game Settings to set.
  - No setter for other addons.
    - `OpenMapAPI` (major 1, version 5; `API.lua`) says so itself: it answers questions about the
      stitched map (is it showing, where a world point sits on its canvas, the view) and lets addons
      add menu switches, dungeon-card sections and a townsfolk database; "nothing here lets another
      addon change OpenMap's own settings or state".
    - The addon's namespace is the global `OpenMap` (`_G.OpenMap = ns`):
      `OpenMap:GetModule("worldmap")` is the module, with `db` (the saved table), `enabled` (true
      once it runs on the map; false while it stands back for the Gamepad UI) and `Refresh()`, which
      is what every row of its menu calls after writing `db[key]`; `OpenMap.MapStitch.IsBuilt()`
      says whether the stitched map exists yet.
    - None of that is promised to stay.
  - What it draws on the world map, with its setting in `OpenMapDB.worldmap` and the default:
    dungeon and raid entrances (`icons`, on; click one for its own map of the dungeon) with level
    ranges under them (`dungeonLevels`, on); boat docks (`boats`, on) and zeppelin towers
    (`zeppelins`, on), click for the other end; their routes as dotted lines (`routes`, off, and
    only while the kind's icons are on); flight masters, learned ones in colour, click two for the
    route and its time (`flight`, on); your own arrow (`playerArrow`, on); party and raid members
    across the whole map (`group`, on); friends (`friends`, on) and guild members (`guild`, on) as a
    badge on the zone they are in, or as a class-coloured dot when they share their place through
    OpenMap (`friendsShare`, off, asked once); coordinates in a bar at the map's foot (`coords`, on;
    it holds the game's own two coordinate CVars at 0 meanwhile and puts them back at logout); the
    zone's level range, and the fishing skill, in the hover text (`zoneLevels`, on); the quest-log
    badges of every zone, not only the one shown (`allQuests`, on, and only while the game's
    `questPOI` is on); townsfolk and rare mobs from Questie's database (`townsfolk.<kind>`, eleven
    kinds, all off); the places still to explore (`explore`, off); your own map pins and drawings.
    - Unexplored areas are shown, darkened or hidden (`unexplored`: `"show"`, the default, `"dim"`
      or `"hide"`; a text, not a switch).
    - Its entrance, boat, zeppelin and flight-master icons start at a zoom of their own (entrances
      at 1.5 times the whole-world view, flight masters at 2.5) unless "Icons from zoom"
      (`iconsFrom`) says otherwise, and `foundOnly` (off) limits them to places the player has
      found.
    - `enabled = false` switches its whole map off in its own options.
    - It draws nothing on the minimap (a minimap button, off).
  - First-run questions, both on the map when it first opens: "Choose your map" on a new install
    (`Map/Welcome.lua`, `presetAsked`): "Classic" writes `unexplored = "hide"` and `icons`, `boats`,
    `zeppelins`, `flight`, `routes`, `zoneLevels`, `dungeonLevels`, `trayOpen` = false; "OpenMap"
    writes nothing.
    - **"Classic" undoes one thing Map marks set**: OpenMap's entrances (`icons`) go off again, and
      since OneForAll's are off for them, nobody draws dungeon and raid entrances for the rest of
      that session (the help page says "Dungeon entrances: nobody until your next login or /lt
      mapmarks" meanwhile).
    - Since 2026-12-01 the pass after the next login settles it by itself: OpenMap's switch was
      changed by the player, so it is left off and counts as theirs, and OneForAll gets its
      entrances back.
    - `/lt mapmarks` switches OpenMap's on again instead.
    - Since 2026-12-01 the Other addons feature answers the question for the player with "OpenMap"
      (the owner's decision), so a player only sees it with that feature off.
    - The "OpenMap" button's text promises flight masters, which stay off.
    - Then "Friends and guild": share where you are, or not now (`shareAsked`, `friendsShare`),
      which the same feature answers with sharing on.
  - With the others: Shortest Path and OpenMap know each other (see `shortest-path.md`); OpenMap
    places Questie's pins on its map itself (also the neighbouring zones', over its art; Questie
    12.8 and later are handled by name) and Questie does nothing special; OneForAll knows nothing of
    OpenMap's map and only listens to its guild-location messages.
    - See `unverified.md` for what that leaves open.
  - **Map marks writes six of its settings**:
    - `flight`, `boats`, `zeppelins` and `guild` to false, `icons` to true, `unexplored` to
      `"hide"`.
    - **The Other addons feature writes four more**: `presetAsked`, `friendsShare`, `shareAsked` and
      `newsSeen`.
    - All in the account's table; nothing in `OpenMapCharDB`.
    - `dungeonLevels` (the level ranges, on by default) and `routes` are left as the player has
      them.

## The OpenMap part of Map marks

- OpenMap's part (the owner, 2026-11-30: keep the icons as they are, OpenMap for the map itself).
  - The rule used where "keep today's icons" meets something only OpenMap does: today's icon wins,
    and an OpenMap mark stays only where nothing else draws that kind.
  - Off: flight masters, boats, zeppelins (Shortest Path draws them), guild members (OneForAll draws
    those who run OneForAll, and those who share through OpenMap, as dots; OpenMap would add the
    same people again as a badge on their zone, or as a second dot).
  - Kept, because nothing else draws them: friends on the map, the party across the whole stitched
    map, your own arrow, the coordinates, its map pins and drawings. (Since 2026-12-02 the
    coordinates are off and the arrow is drawn over everything: "The owner's own settings" below.)
  - Left alone although something overlaps: the zone level in the hover text (`zoneLevels`:
    OneForAll adds its own range behind the zone name only when the label is exactly a zone's name,
    and OpenMap's label already carries the range, so exactly one shows either way; OneForAll's
    "Level 10 - 20" at the map's top right is a different place), the quest-log badges of every zone
    (`allQuests`: the game's own quest marks carried to the other zones, under the game's
    `questPOI`, which Questie's first question manages), `routes`, `townsfolk.*` and `explore` (off
    by default; a player who switches OpenMap's townsfolk on gets them on top of Shortest Path's
    town marks).
- **Two decisions of the owner's changed that part later the same day (2026-11-30); built the day
  after, harness only.**
  - **Dungeon and raid entrances come from OpenMap when it is installed.**
    - The first version switched OpenMap's entrances off with its other icons, because OneForAll
      drew them.
    - The cost was put to the owner (OpenMap's level range under each entrance, and the click that
      opens its own map of the dungeon, which was then only reached through its search or from
      inside the dungeon), and the answer was "openmap's sounds better".
    - So with OpenMap loaded its `icons` is enforced on (target true, the earlier value saved like
      any other) and OneForAll's `lmDungeons` goes off, so that entrances are not drawn twice.
    - Without OpenMap loaded nothing changes for OneForAll: its key is not read or written.
    - The rule that was bent: here an OpenMap mark wins over today's icon.
    - What it costs the other way is in `oneforall.md` (its click-to-open and the guild banner on an
      entrance).
  - **Unexplored areas are hidden in OpenMap.**
    - The owner answered "yes" to: OpenMap reveals unexplored areas by default while the bundled
      OneForAll profile has them hidden (`mapFog = false`); should Map marks hide them in OpenMap to
      match?
    - So `unexplored = "hide"`, in the account's table only.
    - A character's own choice in OpenMap is the player's and stays.
  - How the entrances' switch in OneForAll behaves: like the other two (per-profile backup, first
    write wins, put back by the switch, set again after `/lt oneforall` while Map marks is on), but
    only while OpenMap draws the entrances: loaded, its part set for the account and not failed, its
    map not switched off in its own options (`enabled`), `icons` on.
    - When OpenMap is disabled or removed after the setup, the pass after the next login puts
      `lmDungeons` back from its backup and drops that entry (since 2026-12-01; before, nothing was
      set at a later login).
    - Until that pass has run nobody draws them, and the help page says "Dungeon entrances: nobody
      until your next login or /lt mapmarks".
    - `/lt mapmarks` (or `/lt oneforall`) without OpenMap does the same at once; OpenMap's own
      backup waits until OpenMap is there again, as before, and when it is, the next login hands the
      entrances back to OpenMap.
    - Switching Map marks off puts `lmDungeons` back whether or not OpenMap is there.
    - The same applies when the player switches OpenMap's own entrances off in its menu (or picks
      "Classic" in its first question): nobody draws them until the next login, when OneForAll gets
      them back and OpenMap's switch is left as the player's choice; `/lt mapmarks` switches
      OpenMap's on again instead.
    - Addons can be enabled per character while a OneForAll profile is usually shared: a character
      that runs without OpenMap on a profile another character set up with OpenMap gets
      `lmDungeons = false` with the profile, and has the entrances back in OneForAll after its next
      login like any character whose OpenMap went away.
    - Two characters on one profile, one with OpenMap and one without, will then switch that
      landmark back and forth at each other's logins; not handled.
  - An account on which the first version of the part was applied (it was never released: only the
    owner's account can be in that state) has `icons = false` with `true` in the backup,
    `unexplored` untouched and `lmDungeons` on.
    - Nothing moves by itself (at its first login with the ledgers, `icons` off and `unexplored`
      shown differ from the targets and so count as the player's own), and that state is consistent
      (OneForAll draws the entrances; `/lt oneforall` leaves them on, because OpenMap's `icons` is
      off).
    - `/lt mapmarks` moves it to the new targets.
    - The backup keeps the value from before LittleTurtle (first write wins), `unexplored` joins it,
      and switching off returns all of it.
    - A second character on such an account leaves the part as it is, like any part that is set
      already.

## The owner's own settings (2026-12-02)

- The owner's list of 2026-12-02, under "openmap settings": thirteen choices the owner made in
  OpenMap's menu by hand and asked for as the setup. The research, with file and line:
  `research/settings-openmap-spf-spoken.md`. Read at 0.8.15; nothing seen in game.
- All are keys of `OpenMapDB.worldmap`, lines of `openMap` in `Modules/MapMarksData.lua`, and
  things of the ledger like the six before them (`om.<key>`).

| The owner's item | Key | OpenMap's own | Set to |
| --- | --- | --- | --- |
| your arrow over everything | `playerArrowOnTop` | false | true |
| quests from every zone | `allQuests` | true | false |
| say when openmap has an update | `updateNotice` | true | false |
| send pins to group | `pinsShareGroup` | false | true |
| auto-add group's pins | `pinsGroupAdd` | false | true |
| coordinates | `coords` | true | false |
| other addon's icons rest while zooming | `zoomHidePins` | false | true |
| fade while moving, 80% | `moveFade` | 0 | 0.8 |
| soften and add paper grain | `soften` | false | true |
| when reopening the map: center on player, keep zoom | `reopenView` | nothing saved, read as "player" | "zoom" |
| show places to explore | `explore` | false | true |
| minimap button | `minimapButton` | false | true |
| responsive ocean & border | `chart` | false | true |

- Four of these change what this file said before: `playerArrowOnTop`, `allQuests` and `coords`
  were "left as the player has them", and `updateNotice` was deliberately left alone.
- **The markers.** OpenMap's `mod.Migrate` (`Map/WorldMap.lua:62-65`) forces `zoomHidePins` and
  `soften` to false once for every save that is not new, and notes that it did in
  `zoomHidePinsOff` and `softenOff`. A new install skips `Migrate`, so it has neither marker,
  and its second login would undo both values. Map marks writes the marker as true with the
  value (`marker` on the line in the data file). The markers are OpenMap's own bookkeeping:
  nothing is saved for them and they are not taken back.
- **`reopenView`** has no default in OpenMap. A line with `unset` in the data file is judged as
  that value while nothing is stored; a line without `unset` whose setting is missing is one
  this version of OpenMap does not have, and is skipped.
- **When it shows.** The values are written at the pass. `mod:Refresh()`, which Map marks
  calls once OpenMap's map is built, covers the arrow, the quests, the coordinates, the fade,
  the places to explore and the chart; the others are read live. The minimap button needs
  `mod.RefreshLauncher()` (a plain function), which is called whether or not the map is built.
- OpenMap's minimap button is collected by the turtle like any other.
- "Show places to explore" and unexplored areas hidden do not clash: one is an overlay of
  outlines and pins for what is still to find, the other is how unfound areas are drawn.

### The first run and sharing (2026-12-02)

- On a first run LittleTurtle's settings go over what the player had in OpenMap, saved first
  (`setup-framework.md`). Three things of OpenMap's are special:
  - "Share where you are": where OpenMap has asked (`shareAsked`) and the player is not
    sharing, it stays off. The sharing exception, the assistant's rule pending the owner's word
    (open item 17).
  - "Send new pins to group" (`pinsShareGroup`): switched on. OpenMap has no question for it
    and off is its default, so an earlier "no" can't be told from "never looked". `/lt
    defaults` leaves it off once the player has switched it off after LittleTurtle.
  - A character's own choice for unexplored areas: switched off on that character's first run,
    back with the switch (`map-marks.md`).

### Pins shared with the group: disclosed

- `pinsShareGroup`: a pin the player drops is sent, when its card is closed (Enter, Done, the X,
  or the map closing), to every member of the party or raid: map, x, y, colour and the note
  the player typed. OpenMap tells the sender in chat each time.
- `pinsGroupAdd`: pins that arrive from party or raid are added to the player's pins without
  the question, up to 100 per sender per share.
- This sends something the player typed to other players. Like "Share where you are" it has to
  stay disclosed, with the way out: the help window's Map marks page, the Map marks switch's
  tooltip, the README ("Pins shared with your group") and the CurseForge description. The
  harness asserts all four.
- The way out: OpenMap's menu > More > Sharing, where both settings are, beside "Share where
  you are" (`Map/Panel.lua:374-378`). The first build of this named a "Pins and quill" menu,
  which OpenMap does not have.
- With `updateNotice` off OpenMap shares less: it no longer adds its version to what it sends
  to group, guild and friends.

### The game's coordinates

- While `coords` is on, OpenMap holds the game's `worldMapShowPlayerCoords` and
  `worldMapShowCursorCoords` at "0" and keeps the player's values in
  `OpenMapCharDB.worldmap.cvars`. It gives them back when `coords` goes off and at every logout
  (`Map/Extras.lua:32-80, 238-243, 1286-1289`). A value that was "0" already is not kept.
- So Map marks writes the game's three coordinate settings after OpenMap's part
  (`ApplyCoordinates` in `Modules/MapMarks.lua`), and leaves a setting OpenMap still holds for
  the next login. The feature's surroundings name each held setting.
- What is saved is then the player's own value. Written the other way round, OpenMap's "0"
  would be saved, and OpenMap's giving back would read as the player's change.
- Switching off: a setting OpenMap holds at that moment gets its saved value put into OpenMap's
  kept table; the others are written back while they still hold "0".
