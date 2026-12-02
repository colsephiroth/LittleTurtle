# OpenMap, Shortest Path Forever, Spoken: the owner's settings (research, 2026-12-02)

From source only (OpenMap 0.8.15, Shortest Path Forever 1.51.4, Spoken 3.13.2 / SpokenAll 3.1.0,
all the newest builds on that date); nothing run in game. Spoken's CurseForge slug is
`spoken-player` (id 1700375); SpokenAll is project 1721569.

## Owner's decisions (2026-12-02)

- "Only my professions" stays off: LittleTurtle does not set it.
- Spoken subtitle goes at the second position, `{ top = 528, x = 0 }`, above the cast bar.
- OpenMap group pins are on (send and auto-add), with a notice to players.

## OpenMap

All keys are in `OpenMapDB.worldmap.<key>` (one flat table for the account, no game Settings).

| Owner's item | Label | Key | Default | Write |
|---|---|---|---|---|
| arrow over everything: on | "Your arrow over everything" | `playerArrowOnTop` | false | `true` |
| quests from every zone: off | "Quests from every zone" | `allQuests` | true | `false` |
| say when OpenMap has an update: off | "Say when OpenMap has an update" | `updateNotice` | true | `false` |
| send pins to group: on | "Send new pins to group" | `pinsShareGroup` | false | `true` |
| auto-add group's pins: on | "Auto-add group's pins" | `pinsGroupAdd` | false | `true` |
| coordinates: off | "Coordinates" | `coords` | true | `false` |
| other addons' icons rest while zooming: on | same / menu "Fade icons while zooming" | `zoomHidePins` | false | `true`, plus `zoomHidePinsOff = true` |
| fade while moving: 80% | "Fade while moving" | `moveFade` | 0 (0 to 0.9, step 0.05) | `0.8` |
| soften and add paper grain: on | same / menu "Soften and paper grain" | `soften` | false | `true`, plus `softenOff = true` |
| when reopening: center on player, keep zoom | "When reopening the map" | `reopenView` | nil (read as "player") | `"zoom"` |
| show places to explore: on | "Show places to explore" | `explore` | false | `true` |
| minimap button: on | "Minimap button" | `minimapButton` | false | `true` |
| responsive ocean & border: on | "Responsive ocean & border" | `chart` | false | `true` |

Evidence (paths under `OpenMap/`): `Map/WorldMap.lua:34,44,48,62,65,2044-2048,2103,2263-2271,
2295,2322,2330`; `Map/Quests.lua:25`; `Map/News.lua:14,400-420`; `Map/Pins.lua:28,29,204-258,
333-373,448-463,645,842,844`; `Map/Extras.lua:18,20,23,221-244,483,823,1297,1301,1307`;
`Map/Close.lua:31,951`; `Map/Nav.lua:79-89,1358`; `Map/Panel.lua:234,366-372`;
`Map/Explore.lua:1-9,18,22,38`; `Map/Launcher.lua:14,96-104,123`; `Core.lua:203-213`.

How it applies:
- Writing at LittleTurtle's ADDON_LOADED is enough for all thirteen (OpenMap fills defaults at
  its own ADDON_LOADED and reads the table at PLAYER_LOGIN).
- For a later pass, `mod:Refresh()` covers `playerArrowOnTop`, `allQuests`, `coords`,
  `moveFade`, `explore`, `chart`. `updateNotice`, `pinsShareGroup`, `pinsGroupAdd`,
  `zoomHidePins`, `soften`, `reopenView` are read live. `minimapButton` needs
  `mod.RefreshLauncher()`.

Trap: `soften` and `zoomHidePins` are undone at the second login on a new install. `mod.Migrate`
forces each to false once, behind the markers `zoomHidePinsOff` and `softenOff`; Migrate is
skipped on a fresh install, so the markers are still nil at the next login. Write both markers
as `true` together with the values.

"Show places to explore" and `unexplored = "hide"` are separate settings and do not conflict:
`unexplored` is how unexplored areas are drawn ("show", "dim", "hide" = blank parchment);
`explore` is an overlay of gold outlines and a pin for each piece of a zone still missing for
its Explore achievement, with a count per zone when zoomed out.

Coordinates: while `coords` is on, OpenMap holds the game's `worldMapShowPlayerCoords` and
`worldMapShowCursorCoords` at 0 and keeps the player's values in `OpenMapCharDB.worldmap.cvars`;
it puts them back when `coords` goes off and at every logout (`Map/Extras.lua:32-80,238-243,
1286-1289`). So the game's coordinates must be switched off after OpenMap lets go (see
`settings-game-and-loose-items.md`).

## Shortest Path Forever

| Owner's item | Label, page | Game Setting | Saved path | Default | Write |
|---|---|---|---|---|---|
| lock the tracker: on | "Lock the tracker", Guidance > Tracker | `ShortestPathForever_trackerLocked` (proxy) | ForeverCore's shared store `trackerHost.locked`, mirrored into `ShortestPathForeverDB.ForeverCoreStore` and every other Forever addon's table | false | `Settings.SetValue(name, true)` |
| only my professions | "Only my professions", Map marks | `ShortestPathForever_onlyMyProfessions` | `ShortestPathForeverDB.onlyMyProfessions` | false | NOT SET (owner's decision) |
| arrow label: both | "Arrow label" | `ShortestPathForever_arrowLabel` | `ShortestPathForeverDB.arrowLabel` | "distance" | `Settings.SetValue(name, "both")` |

- The lock: a drag on a section header no longer moves the shared Forever tracker column. Do not
  write it raw; the store is reconciled between mirrors at PLAYER_LOGIN. Use the Setting, or
  `ForeverCore.TrackerHost.SetLocked(true)`, at or after PLAYER_LOGIN. It is one switch for every
  Forever addon that shares the tracker column.
- "Only my professions" would hide profession trainers and profession-only vendors for
  professions the character has not learned, on the map and in Nearby services; with Map marks'
  settings a character without professions would see no profession trainer anywhere.
- Arrow label "both": "time · distance" under the direction arrow.
- Evidence: `UI/Settings.lua:124-139,235-256,773-787`; `UI/SettingsMapMarks.lua:116-129`;
  `Core/Core.lua:76,162`; `UI/Arrow.lua:261-273,1060-1068`; `UI/NearbyProfessions.lua:66-73`;
  `Libs/ForeverCore/Core.lua:58-96,907-931,989-995`; `Libs/ForeverCore/UI/TrackerHost.lua:1740,
  1936-1938`; `Libs/ForeverCore/UI/TrackerLock.lua:33`.

## Spoken

| Owner's item | Label, page | Scope and path | Default | Write |
|---|---|---|---|---|
| read quest lines once per account: on | "Read Quest Lines Once per Account", Spoken Quests | global of the other AceDB: `SpokenQuestsSettings.global.SkipHeardQuestLines` (live `VoiceOver.Addon.db.global`) | nil | `true`; setter `VoiceOver.Addon:SetSkipsHeardQuestLines(true)` |
| show story beside map: off | "Show Story Beside Map", Spoken Places | profile: `SpokenEnv.Addon.db.profile.Modules.Places.showMapPanel` (same table as `SpokenPlacesSettings`) | true | `false`; setter `SpokenPlaces:SetMapPanelShown(false)` |
| include places found before: off | "Include Places Found Before", Spoken Places | profile: `...Modules.Places.autoplayExplored` | true | `false` |
| stop when book closes: on | "Stop When Book Closes", Spoken Readables | profile: `...Modules.Readables.stopOnClose` (same table as `SpokenReadablesSettings`) | false | `true` |
| lock | "Lock Position", Spoken | profile: `SpokenEnv.Addon.db.profile.Frame.LockFrame` | false | `true` |
| placement | set by dragging | global, account-wide: `SpokenEnv.Addon.db.global.Layout.Subtitle = { top, x }` | nil = top 336, x 0 | `{ top = 528, x = 0 }` (owner's choice) |

- The profile is the character's own by default, so the "profile" rows need a write per
  character, like `HideFeedback`.
- Write at PLAYER_LOGIN: Spoken and its modules have made their tables at their own
  ADDON_LOADED, and its frames are built at its PLAYER_LOGIN, which runs after LittleTurtle's
  (assumed). The module tables exist only when Spoken_Quests, Spoken_Places and
  Spoken_Readables are loaded; check each.
- `autoplayExplored`: Spoken Places forces it true once per profile behind the marker
  `autoplayExploredTurnedOn`; at PLAYER_LOGIN the marker is already set, so `false` sticks.
- Subtitle frame (`SpokenSubtitleFrame`): `top` is the top edge's height above the screen
  bottom, `x` the centre's offset from the screen centre, in UIParent units; up to 512 wide,
  grows downward, about 164 high at most. The default (top 336) spans about y 744 to 908 from
  the top on a 1080-high UI and covers the party row (x 660 to 1250, y 787 to 859).
  `{ top = 528, x = 0 }` spans about y 552 to 716, ending above the cast bar (y 724 to 744).
  The other candidate was `{ top = 860, x = 0 }` (y 220 to 384). Mid-session call
  `SpokenEnv.Subtitle:Place()` when `Subtitle.frame` exists. Only write when `Layout.Subtitle`
  is nil or equals the last value LittleTurtle wrote, so a player's drag is kept.
- Other narrator styles (`profile.Frame.Style`: "subtitle" default, "dialogueui" with DialogueUI,
  small and large windows saved in `Layout.Minimal` / `Layout.Player`) also default to the bottom
  centre; not covered.
- Evidence (under the Spoken download): `Spoken/Core.lua:24,30,182,260-291,359-387`;
  `Spoken/UI/Subtitle.lua:25,35,485-507`; `Spoken/UI/Options.lua:588-589`;
  `Spoken_Quests/VoiceOver.lua:162-169,741`; `Spoken_Places/Core.lua:39,60,104-113,163-166`;
  `Spoken_Readables/Core.lua:49,94-110`.

## To disclose to players

- Send new pins to group: a pin the player drops is sent, once its card is closed with Enter,
  Done or the X or the map is closed, to every member of the party or raid: map id, x, y, colour
  and the note the player typed. A chat line tells the sender each time.
- Auto-add group's pins: receives only. Pins arriving from party or raid are added to the
  player's pin list without the popup, up to 100 per sender per share.
- Update notice off shares less: with it on, OpenMap adds its version to messages to group,
  guild and friends.

## Conflicts with what LittleTurtle set before

- `updateNotice` was deliberately left alone; now false.
- `allQuests`, `coords`, `playerArrowOnTop` were "left as the player has them"; now set.
- OpenMap's minimap button will be collected into the turtle's bar.
- `docs/notes/spoken.md` said "its settings are per character"; the layout, the welcome flag and
  the quests switch are account-wide and the rest per profile.

## Not verified

- OpenMap's two migration markers on a real second login.
- That `Settings.SetValue("ShortestPathForever_trackerLocked", true)` persists through
  ForeverCore's login reconcile, and how early it can be called.
- The subtitle's real height and the position against the live layout and other UI scales.
- That `VoiceOver` and `SpokenPlacesSettings` / `SpokenReadablesSettings` are the bound profile
  tables at LittleTurtle's PLAYER_LOGIN.
- How "places to explore" looks over hidden fog.
