# First-run windows of the other addons, and Forever Fishing's sound mix

Notes for the "Other addons" feature (`Modules/OtherAddons.lua`, answers in
`Modules/OtherAddonsData.lua`). Everything here comes from reading the other addons' source on
2026-12-01. Nothing was run in the game. The harness (`ADDONS OK`) mocks each addon from these
notes, so it proves the logic and not the notes.

Versions read: OneForAll 6.5.0 and 6.7.0, Questie 12.16.0 with QuestieTrace 1.15.0, OpenMap 0.8.15,
Spoken 3.13.2 (SpokenAll 3.1.0), Shortest Path Forever 1.51.2 and 1.51.4, Forever Fishing 0.9.300,
Baganator 871. They are GPL or all rights reserved: depend on them, never copy from them.

## Moments

- **A**: LittleTurtle's own `ADDON_LOADED`. `LittleTurtleDB` and the switches are there. The
  character is not (the realm's name can be nil), so only account things.
- **L**: `PLAYER_LOGIN`. Before any addon's `PLAYER_ENTERING_WORLD`.
- **P**: the normal pass, 3 seconds after the world has loaded, out of combat. Later when Edit Mode
  is slow or the login is in combat.

In the code A is `early("loaded")`, L is `early("login")` (`Core/Setup.lua`, "Early"), and P is the
feature's `apply`, which runs every prompt again.

## Load order

`.toc`: `## Dependencies: OneForAll, SpokenAll`,
`## OptionalDeps: ShortestPathForever, Questie, QuestieDB, OpenMap, QuestieTrace`.

- OneForAll, Shortest Path, Questie, OpenMap and QuestieTrace load before LittleTurtle, so their
  own `ADDON_LOADED` has run by A. QuestieTrace was added for this feature: its answer is written
  at A, into a saved table that has to be loaded (or known to be absent) by then.
- Spoken loads after LittleTurtle. `SpokenAll` is a required dependency, but it is a meta addon
  whose `.toc` names no dependency, so it does not pull `Spoken` in. Not needed: Spoken's answers
  are written at L, when every addon has loaded.
- Forever Fishing and Baganator sort before LittleTurtle by name. Neither is in the `.toc`:
  Forever Fishing is written at P, Baganator not at all.
- That OptionalDeps and the alphabet give this order on Forever is assumed, not seen.

## Per prompt

| Prompt | Decided | Saved setting | LittleTurtle writes | At |
| --- | --- | --- | --- | --- |
| OneForAll setup window | its `PLAYER_LOGIN`, then a 4 s timer | `OneForAllDB.welcomeSeen ~= "6.0.0"` (account, not in a profile); `OneForAll.WelcomeDue()` | `welcomeSeen = "6.0.0"` | A |
| OneForAll "Noteworthy changes" | its `PLAYER_LOGIN`, then a 6 s timer | none (`newsSeen` against a file-local id) | nothing saved; see below | A |
| Questie chooser | end of its start-up, which begins at `PLAYER_LOGIN` | `Questie.db.global.tutorialObjectiveTypeChosen` | flag, `profile.iconTheme = "blizzard"`, `profile.enableObjectives = false`, CVar `questPOI = "1"` | L |
| Questie's Journey bubble (12.22.0) | end of its start-up, and each opening of the world map | `Questie.db.global.journeyHintsSeen.entry` | `true` | L |
| QuestieTrace consent | its `PLAYER_LOGIN` | `QuestieTrace.settings.dataCollectionConsent == nil` | `false` | A |
| OpenMap "Choose your map" | first map opening | `OpenMapDB.worldmap.presetAsked` | `true` | A |
| OpenMap "Share where you are" | 0.2 s after a map opening | `shareAsked`, `friendsShare` | both `true` | A |
| OpenMap what's new | its map setup; a 6 s timer for the chat line | `newsSeen` against its newest notes | `newsSeen = OpenMap.MapChangelog[1].version` | A, every login |
| Spoken welcome | first `PLAYER_ENTERING_WORLD`, then a 2 s timer | `SpokenEnv.Addon.db.global.Welcomed` | `true` | L |
| Spoken invitation | 10 s after `PLAYER_ENTERING_WORLD` | `db.profile.Contribute.HideFeedback` | `true` | L |
| Spoken voice pack notice (3.15.0) | when another player's voice pack is newer | `db.profile.Contribute.HidePackUpdates` | `true` | L |
| Spoken greeting question (3.17.0) | 4 s timers after its load and after its voice packs load | `db.global.SuggestedOptions.barks` | `true` | L |
| Spoken slow reload warning (3.17.0) | first `PLAYER_ENTERING_WORLD` after a reload, then a 5 s timer | `db.global.SlowReload.hide` | `true` | L |
| Shortest Path what's new | its `PLAYER_LOGIN` | `ShortestPathForeverDB.whatsNew` | `false` | A |
| Forever Fishing levels | each time its fishing bar opens | `ForeverFishingDB.soundFocusVolumes[cvar]` | 0.2 or the player's level | P |
| Questie's tracker (not a window; see `questie.md`, "The tracker") | each time the tracker is drawn, first in stage 3 of its start-up | `Questie.db.profile.trackerFontSize*`, `trackerQuestPadding`, `trackerWidthRatio`, `trackerHeightRatio`, `trackerShowPlayButtons` | 12, 12, 14, 8, 0.16, 0.66, `false` | L |

### OneForAll

- `UI/Welcome.lua`: `WELCOME_ID = "6.0.0"`; `FLT.WelcomeDue()` is
  `type(OneForAllDB) == "table" and OneForAllDB.welcomeSeen ~= WELCOME_ID`; at `PLAYER_LOGIN`,
  `C_Timer.After(4, FLT.ShowWelcome)` while due. `ShowWelcome` sets the flag itself. The global
  `OneForAll` is that namespace (`_G[ADDON] = FLT` in `Data.lua`). `OneForAllDB` is made at its
  own `ADDON_LOADED` (`Core.lua`), so it is a table at A on a new install too.
- LittleTurtle marks the window as seen and then asks `WelcomeDue()`. If it is still due (a later
  OneForAll with another id), the write is undone and the window shows itself.
- Its "Recommended settings" button switches on `lmFlight`, `lmTransport`, `lmDungeons`,
  `mmCollect`, `mapFog` and more (first research pass), which undoes parts of LittleTurtle's
  setup. That is why the window is skipped and nothing in it is switched on. `/ofa setup` opens
  it.
- `UI/WhatsNew.lua`: at `PLAYER_LOGIN`, when the welcome is not due and `OneForAllDB.newsSeen` is
  not the file-local `NEWS_ID` (which does not follow the version: 6.6.0 kept 6.5.0's), it runs
  `C_Timer.After(6, FLT.ShowNews)`. The timer gets the function as the field holds it at that
  moment. `/ofa news` (`Core.lua`) and the button in its settings look the field up when used.
- So LittleTurtle replaces `OneForAll.ShowNews` at A, at every login, with a function that does
  nothing while "quiet", and puts OneForAll's own back 10 seconds after L. The 6 second timer
  finds the quiet one. If another addon has put its own function on top by then, LittleTurtle's
  stays underneath and passes every call on.
- Chosen over the first idea (let the call run, then hide the frame `OneForAllWhatsNew`): this way
  does not depend on the frame's name, does not build the frame at login, and leaves
  `newsSeen` alone, so there is nothing to put back when the feature is switched off. The news
  then simply show at the next login.
- Known cost: `/ofa news` typed in the first 10 seconds after login does nothing.
- Marking the welcome as seen moves the news popup's first attempt from the second login to the
  first. It is kept quiet there as well.
- Left alone: `versionNotice` (a profile field, "a newer version is available").
- OneForAll sends the player's position to the guild by default without asking
  (`qol.guildMap = true`, prefix `OFAGuildPos`). The bundled profile leaves that on. Not part of
  this feature.

### Questie

- `Modules/Tutorial/Tutorial.lua`: the chooser is queued from `Tutorial.Initialize()`, the last
  step of the start-up coroutine (`QuestieInit.lua`), while
  `not Questie.db.global.tutorialObjectiveTypeChosen` and `GetCVar("questPOI") ~= nil`. The
  coroutine is started from `PLAYER_LOGIN` and runs over many frames; `Questie.started` is false
  while it runs and true after.
- `Questie.db` is a real AceDB from Questie's own `ADDON_LOADED` (`Questie.lua`). Before that it
  is a placeholder without `global`.
- The buttons call `QuestieOptionsUtils.ExecuteTheme(nil, theme)` (not a method;
  `NativeOptionsIcons.lua`). For `"blizzard"`: `profile.iconTheme = "blizzard"`, `SetCVar("questPOI",
  "1")` unless it is "1", `profile.enableObjectives = false`, six `ICON_*` keys and five colour,
  glow and distance keys set to Questie's defaults, then `Questie:SetIcons()` and
  `QuestieQuest:SmoothReset()`. `"questie"` and `"pfquest"` set `questPOI` to 0.
- LittleTurtle writes the flag, the theme, `enableObjectives` and `questPOI`. It does not write
  the eleven icon and colour keys: on a profile that has not been through the chooser they are
  unset, which Questie reads as its defaults.
- Written at L, Questie reads all of it as it starts. Written after it has started (the feature
  switched on in mid-session), LittleTurtle calls `ExecuteTheme` in an error trap so that Questie
  redraws; that call also writes the eleven keys. Putting the values back uses
  `QuestieQuest:SmoothReset()`. If either is missing or raises an error, a reload is asked for.
- Written while Questie is still starting, half of it would have read the old values: that waits
  for the next login. So does a login in combat when `questPOI` would have to change (a game
  setting is not changed in combat).
- With "Blizzard Objectives" the game draws the objective areas and Questie the quest givers and
  turn-ins. The Map marks help page reads `enableObjectives` and `questPOI` and says which.
- `questPOI` is recorded with the account. Whether the game keeps it per character was not
  checked.
- Questie also binds `;` to "Toggle My Journey" once per account if the key is free. Not handled.

### Questie's Journey bubble (12.22.0, 2026-12-24)

- Read at Questie 12.22.0 (tag commit 4375f4d) against 12.21.0. Nothing run in game.
- `Modules/Journey/JourneyHints.lua`: eight hints in a fixed order, one at a time, each with
  the game's `HelpTip`. A hint is only shown while the frame it points at is visible.
  - The first, `entry`, is the only one that comes unasked: "The Journey has been rebuilt!". It
    points at Questie's minimap button, or else at its Journey button on the world map.
    `JourneyHints.Update()` runs right after `Questie.started = true` (`QuestieInit.lua`) and at
    each `OnShow` of the world map's button (`WorldMapButton.lua`).
  - The other seven point at things inside the Journey window.
- Seen: `Questie.db.global.journeyHintsSeen[key] = true`, one for the account, `{}` in the
  defaults. "Got it" writes it, and so does opening the Journey (`entry`).
- With the turtle's bar, Questie's minimap button is on a hidden frame, so the bubble would come
  at the first opening of the world map.
- LittleTurtle: the prompt `q.journey`, thing `q.journeyEntry`, `questie.journeyHint` in the
  data file. Written at L, before Questie's start-up looks. Only `entry`: the tour inside the
  Journey stays. No `journeyHintsSeen` table (an older Questie): "absent", nothing is written.
- Written after Questie has started (switched on in mid-session), it first calls
  `JourneyHints.Acknowledge("entry")` in an error trap, which takes down a bubble that is up.
  The mark has to come after it: with `entry` already seen, `Acknowledge` returns at once.
- QuestieTrace 1.16.0, which comes with 12.22.0: the consent's words, moment and saved field
  are as in 1.15.0, and `schemaVersion` is still 22.

### QuestieTrace

- Ships inside Questie's download, folder `QuestieTrace`, saved variables `QuestieTrace` (the
  global is nil on a new install), `QuestieTraceDumps`, `QuestieTraceCharacter`. Its code's own
  table is `QuestieTraceCore`.
- `QuestieTrace.lua`: at `PLAYER_LOGIN`, `EnsureSavedVariables()` reads
  `QuestieTrace.settings.dataCollectionConsent` from whatever table it finds, replaces the table
  when its `schemaVersion` is not the current one (22), and writes the consent back into the new
  one. Then `Core.HandleConsentOnLogin()`: nil shows the prompt, true starts collecting, false
  prints "Data collection is disabled (previously declined)..." at every login.
- So at A LittleTurtle makes `QuestieTrace = { settings = { dataCollectionConsent = false } }`
  when the global is nil, or sets the field in the table that is there. Confirmed in the source:
  the made-up table is adopted.
- No setting hides the "disabled" chat line. `/qlt consent` asks again.

### OpenMap

- One table for the account, `OpenMapDB.worldmap`, filled with defaults at its `ADDON_LOADED`
  (`ns:InitDB`, `Core.lua`). `mod.fresh` is true when there was no saved table.
- `Map/Welcome.lua`: `presetAsked` is not a default. At `PLAYER_LOGIN`:
  `if presetAsked == nil then presetAsked = not mod.fresh end`, and the question is hooked to the
  map's `OnShow` while it is false. So at A it is **nil** on a new install, not false. LittleTurtle
  treats nil with `fresh == true` as the open question, records it as false, and puts false back:
  nil after a first login would read as "an install with settings, never ask".
- Without `fresh` (a version that drops it) the question can't be told at A. OpenMap makes the
  flag false at its login and the pass answers it 3 seconds into the session.
- "OpenMap" writes nothing else. "Classic" would write `unexplored = "hide"` and switch `icons`,
  `boats`, `zeppelins`, `flight`, `routes`, `zoneLevels`, `dungeonLevels`, `trayOpen` off.
- `Map/Friends.lua`: the sharing question shows while
  `not (shareAsked or friendsShare) and presetAsked ~= false`. "Share where I am" writes
  `shareAsked = true`, `friendsShare = true`. A ticker looks at `friendsShare` every 2 seconds, so
  the value alone starts and stops the sending.
- What is sent: `L1 <uiMapID> <x> <y> <CLASS> <level>` on addon prefix `OpenMapLoc`, to the guild
  and to online friends who use OpenMap, every 10 seconds while moving and every 60 while
  standing; `L0` when it stops; never from an instance or while appearing offline. Others see a
  class-coloured dot. Off switch: its menu (map button or `/openmap`) > More > Sharing > "Share
  where you are".
- Map marks' `guild = false` only changes what is drawn locally.
- `Map/News.lua`: `newsSeen` defaults to false (a new install: OpenMap sets it to the newest
  version itself and says nothing). Otherwise, when it is not `MapChangelog[1].version`, a chat
  line after 6 seconds and a pulsing button until the news window is opened. LittleTurtle writes
  the newest version at A, every login, only while it is not false.
- Left alone: `updateNotice` ("OpenMap x is out").

### Spoken

- Settings: `SpokenEnv.Addon.db`, an AceDB object made at Spoken's own `ADDON_LOADED`
  (`Core.lua`). `SpokenEnv` is the environment its files run in, a global table.
- `UI/Welcome.lua`: at the first `PLAYER_ENTERING_WORLD`, when `db.global.Welcomed` is not set,
  a 2 second timer opens the welcome. The flag is checked at the event, not in the timer, so the
  write has to be there before the world loads.
- `Feedback.lua`: 10 seconds after `PLAYER_ENTERING_WORLD` it prints the invitation unless
  `db.profile.Contribute.HideFeedback`. The profile is the character's own by default; a player
  can pick a shared one. LittleTurtle records it with the character.
- Side effect: while the welcome is not seen, Spoken holds back its "narrator offer" window
  (`Welcome:Covers()`, `UI/Narrators.lua`), which other addons can ask for with
  `Spoken:SuggestNarrator`. With the welcome marked as seen that window is no longer held back.
  No addon of the Spoken family calls it at 3.13.2.

### Shortest Path Forever

- `Core/Core.lua`: at its own `ADDON_LOADED` it makes `ShortestPathForeverDB` and fills in every
  missing default (`whatsNew = true`). So the table is there at A, also on a new install.
- `UI/WhatsNew.lua`: at `PLAYER_LOGIN`, `CheckWhatsNew()` shows "updated to x. headline" once
  when the saved version differs, the version is the one with a headline, and `db.whatsNew`. Never
  on a first install. It goes to `UIErrorsFrame` (the yellow text in the middle of the screen),
  not to chat.
- LittleTurtle writes `whatsNew = false` at A, which also covers the login at which the feature
  first runs on an existing install. The setting is also the game Setting
  `ShortestPathForever_whatsNew`, bound to the same table.

### Baganator

- Left alone by the owner's decision: no hiding, no pre-seeding, no view chosen. LittleTurtle does
  not read `BAGANATOR_CONFIG` either. The help page says that it still asks once.
- For later, from the first research pass and not re-read: the flag is
  `BAGANATOR_CONFIG.Profiles[<profile>].seen_welcome` (a number, default 0, in its
  `Core/Config.lua`), read once in Baganator's own `ADDON_LOADED`, which comes before
  LittleTurtle's. A write only helps from the next login. Each "Choose" writes `bag_view_type` and
  `bank_view_type`.

### Nothing unprompted

Auctionator, Syndicator, QuestieDB, the Spoken audio packs (first research pass, not re-read).
Auto Potion (read at 4.2.1 on 2026-12-03): no window, no popup, no line in chat, no minimap
button. It only makes its macros at login; see `auto-potion.md`.
GatherMate2 (read at 1.52.8 on 2026-12-13): no window, no popup, no line in chat, no minimap
button of its own. See `gathermate2.md`.

## Forever Fishing

- Folder and global `ForeverFishing`, one account-wide saved variable `ForeverFishingDB`. All
  rights reserved (`COPYRIGHT.txt`).
- No first-run window. Unasked at first login: the macro "ForeverFish Cast", a minimap button, and
  its fishing bar opening whenever a pole is equipped (`autoOpenFishingBar`).
- `Core.lua`, `InitializeFishingAtLogin` (its `PLAYER_LOGIN`): `FF.db = ForeverFishingDB`, then
  `InitializeSavedVariableSchemaVersions`: when `uiSchemaVersion` is not a number at least the
  current one (6) and the table was not empty, every key in `UI_SCHEMA_RESET_KEYS` is cleared,
  `soundFocus` and `soundFocusVolumes` among them. A table made before its login therefore loses
  the levels at once, and so does every install when the author raises the number.
- While the bar is open and `soundFocus` is on (`FocusSplashSound`): `Sound_SFXVolume` to at least
  0.9; `Sound_MusicVolume`, `Sound_AmbienceVolume`, `Sound_DialogVolume` to
  `soundFocusVolumes[name]` clamped to 0..1, or 0 when none is saved; `Sound_MasterVolume` only
  when a level is saved for it. The levels are read each time the bar opens.
- What it changed is in `db.soundRestore[name] = { old = <the player's>, applied = <its own> }`,
  put back when the bar closes, at login and at logout, where the variable still holds `applied`.
- Read again on 2026-12-02 (0.9.300, `Core.lua`, `AudioCompatibility.lua`, `Audio.lua`,
  `Settings.lua`), after the owner's effects and ambience went silent. It was not Forever
  Fishing: it was the game's sound toggle on Ctrl-S (`keybindings.md`). What the read adds:
  - The mix also sets `Sound_EnableAllSound`, `Sound_EnableSFX` and, where readable,
    `Sound_EnableSound` to 1, and records and puts those back like the volumes. So with
    effects switched off, they sound while the bar is open and are off again when it closes.
  - It never writes `Sound_EnableAmbience`, and mutes no sound file. `mutePets` (off by
    default) switches `Sound_EnablePetSounds` the same way, in `petSoundRestore`.
  - A record is dropped without anything being put back when the variable no longer holds
    `applied`: at the restore, at a `CVAR_UPDATE` for it, and when a new mix starts ("a later
    change wins"). Unticking "Focus splash sound" runs the same restore.
  - The mix is on whenever the bar is shown, and the bar opens whenever a pole is equipped,
    not only while fishing.
  - Spoken (3.13.2, `OtherSounds.lua`) turns music, ambience and effects down to 30%, 40%
    and 60% of their level while a line is spoken, with a record of the same kind. Each
    addon's write makes the other drop its record. By the source a line that starts during
    the mix can leave the mix's levels in place after the bar closes, and a mix that starts
    during a line can put back Spoken's lowered levels. Not seen in game, and not what
    happened on 2026-12-02.
- LittleTurtle writes the three levels at P, only into a table whose `uiSchemaVersion` is a
  number. The level is 0.2, or the player's own where that is lower, in whole percent rounded
  down. The player's own is the game's variable, except while Forever Fishing has something in
  `soundRestore` (or `soundFocusSession` is set): then it is `soundRestore[name].old`, and when
  that is missing the channel waits for a login that finds the mix released.
- A level that is absent is written (again): the default, or its reset. A level that differs from
  what LittleTurtle wrote is the player's and is left.
- LittleTurtle does not call into Forever Fishing. With the bar open at that moment, the levels
  apply from the next time it opens. (`ForeverFishing:RetryFocusSoundRecovery()` would apply them
  at once. Not used.)
- Not touched: `soundFocus`, `Sound_MasterVolume`, `mutePets`, `voiceVolume`,
  `enableAlertSounds`.
- The next three points are from the first research pass and were not re-read.
- Keys: no `Bindings.xml`; temporary overrides while its bar is open (Space casts and reels in,
  Ctrl-Space, Shift-Space). No clash with LittleTurtle's scheme. With the bar open, plain Space
  does not jump.
- Map: one temporary pin when a Journal location is clicked. It does not double Shortest Path's
  trainer marks.
- Temporary game changes while the bar is open, all restored: the sound mix, soft-target
  interact (3, arc at least 2, range at least 30 during a cast), `autoLootDefault`,
  `autoLootRate`, `maxFPSBk`, fishing gear, the cast bar for fishing and cooking.

## Rules the feature follows

- Since 2026-12-02 the first rule below ("only while open") gives way on a first run: see "The
  first run" in `other-addons.md` and in `setup-framework.md`. The research in this file is
  unchanged by it.

- Only while open. A question the player (or an earlier install) answered is left, and nothing is
  recorded for it.
- Before a write, what the thing held is saved once, nil included:
  `LittleTurtleDB.account.addons[id] = { was = ... }`, or the character's record for Spoken's
  invitation. What was written goes into the feature's ledger.
- Switched off: a thing gets back what it held where it still holds what LittleTurtle wrote. The
  keys of one answer (Questie's four, OpenMap's two for sharing) go back together or not at all.
- `/lt addons` sets the settings again (fishing levels, Spoken's invitation, Shortest Path's
  notice, Questie's tracker). It never answers a question a second time.
- Every prompt runs in an error trap, and a prompt whose addon, table or function is missing does
  nothing and shows under "Not set" on the help page.

## Where the first research pass was corrected

- Shortest Path's saved table is not "the raw saved table, nil on a new install" at A: the addon
  makes and fills it at its own `ADDON_LOADED`. Its notice is on-screen text, not a chat line.
- OpenMap's `presetAsked` is nil at A on a new install, not false.
- OneForAll's news: a function that does nothing, not "run, then hide the frame".
- Spoken needs no OptionalDep. Marking its welcome as seen frees the narrator offer window.
- Questie's answer also resets eleven icon and colour keys, which LittleTurtle leaves alone.

## Not verified (only the live game can)

- The load order, and that each addon's `PLAYER_LOGIN` handler sees what was written at A.
- That OneForAll's timer really gets the replaced function, and that nothing else calls
  `ShowNews` in the first 10 seconds.
- That Questie starts cleanly with the three values written at L, with no chooser, and that
  `ExecuteTheme` and `SmoothReset` are safe to call from another addon.
- QuestieTrace adopting the made-up table.
- OpenMap asking nothing on the first map openings, and sending within seconds.
- Spoken's welcome and invitation staying away.
- Forever Fishing reading the levels at the next bar opening, and what its sliders show.
- `GetNormalizedRealmName()` being usable at `PLAYER_LOGIN`.

## Owner's decisions (2026-12-01)

- OneForAll setup window: mark as seen, switch nothing on.
- OneForAll news: no popup by itself; `/ofa news` must still work.
- Questie chooser: "Blizzard Objectives".
- QuestieTrace: no.
- OpenMap "Choose your map": "OpenMap".
- OpenMap "Share where you are": on ("openmap should default to sharing location as the preselect
  if possible"). Disclosed in the help window, the options tooltip, the README and the CurseForge
  description.
- Spoken welcome: seen, defaults kept. Its invitation: hidden.
- Shortest Path's and OpenMap's "what's new": silenced.
- Baganator: "for baganator just leave it's popup for now".
- "A newer version is available" notices: left alone.
- Forever Fishing: "preconfigure it to have the other sounds at like 20%ish rather than muted".

## Download sizes

From the first research pass (a CurseForge mirror), not re-measured. Spoken 73 MB. Audio packs: Places 379 MB, Readables 575 MB, quests 469 + 456 + 589 + 531 MB.
About 3.1 GB without the bosses pack, which was not on the mirror. OpenMap about 230 MB.
