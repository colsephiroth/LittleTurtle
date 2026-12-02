# OneForAll

- What is here: its licence, how its namespace and profiles work and how
  `Modules/OneForAllSetup.lua` mirrors its profile switch, the owner's decision to leave its
  look alone, and its map landmarks and welcome setup (which Map marks and the Other addons
  feature deal with).
- Moved here from `CLAUDE.md` on 2026-12-01. The wording is the old file's.
- Where the bundled profile came from: `bundled-data.md`.
- Its setup window and news popup as the Other addons feature handles them:
  `first-run-windows.md`.
- Its quest marks on nameplates: `questie.md`.
- `Core/OneForAll.lua` has `ns:OneForAllHandles(key)`: true when `OneForAllDB.qol[key]` is on.

## The addon and its profiles

- **OneForAll** (GPL-3.0, by Smoergi).
  - Do not copy its code into this MIT project.
  - It has no documented API, but its namespace is reachable: 6.5.0 exposes the whole addon as the
    global table `OneForAll` (`_G[ADDON] = FLT` in its `Data.lua`), for example
    `OneForAll:ToggleUI()`, `OneForAll:OpenPanel(key)` and the global function
    `OneForAll_Binding("window")`.
  - None of it is versioned, so anything that leans on it needs rechecking when OneForAll updates.
  - OneForAll keeps one set of live tables: it copies the character's profile into them when it
    loads (`P.Load` at `ADDON_LOADED`) and copies them back into that profile at `PLAYER_LOGOUT`,
    which a `/reload` fires too (`P.Save`).
  - `Modules/OneForAllSetup.lua` mirrors what its own profile switch does (`UI/Profiles.lua`,
    functions `snapshot`, `apply`, `P.Save` and `P.Switch`): save the live tables into the profile
    being left, store `OneForAllDB.profiles[name]`, set `OneForAllCharDB.profile`, and set the live
    tables (`qol`, the SCALARS list, `dungeonBrowse`, `window.alpha`, char `tabs`/`tabOrder`) so its
    logout save writes the same thing.
  - Switching the feature off does the same in the other direction, with the profile the character
    was on before as OneForAll has it stored now; if that profile has been deleted since, with the
    live settings saved at the time.
  - Checked against 6.4.0 and 6.5.0 (that part of `UI/Profiles.lua` is the same in both).
  - Recheck that file when OneForAll's major version changes.

## Its look is left alone

- **OneForAll's look is left alone** (the owner's decision, 2026-11-30).
  - LittleTurtle does not restyle OneForAll in any way: no runtime skin module, no fork or
    relicensing to GPL to build its code in, and no theming through OneForAll's own appearance
    settings (background colour, text colour).
  - The owner: "i'm not interested in doing our own theming, being blizzlike is an explicit goal".
  - Its window stays as its author ships it, and the bundled profile is not changed for looks.
  - The only acceptable route to a native look is the author adding one (he takes requests on his
    Discord; he removed skins on purpose in 5.7.3), and asking him is the owner's call.

## Its minimap button collector is not used

- LittleTurtle has its own collector (the owner's decision, 2026-12-01; `minimap-buttons.md`).
  OneForAll's stays off in the bundled profile (`mmCollect = false`), as before.
- Why not OneForAll's: its collector button floats on the screen and its right-click opens
  OneForAll's window. The owner: "i would like it to be on the minimap border and for right click
  to open our settings".
- Nothing of OneForAll's is restyled or hooked for this. Its own rim button
  (`OneForAllMinimapButton`) is collected like any other addon's.
- When a player switches OneForAll's collector on (`OneForAllDB.qol.mmCollect`, or its button
  `OneForAllMinimapCollector` shown), LittleTurtle's stands back and says so. Its "Recommended
  settings" button switches it on, among other things.
- To LittleTurtle's OneForAll feature that is the player changing a setting by hand: it stays
  until `/lt oneforall`.

## Its own notes in a profile (node glow)

- OneForAll keeps notes of its own in `qol`, and a profile carries them: for its node glow,
  `nodeGlowCVars` (what six game settings were before) and `nodeGlow621` (its first-time
  switch-on is done). Read in `UI/NodeGlow.lua` and `UI/Profiles.lua`, 6.7.1.
- The bundled profile carried the owner's until 2026-12-02. They are out of it, and
  `Modules/OneForAllSetup.lua` never writes, changes or removes them in a profile (`NOTES`).
- Game settings sets the two game settings the glow needs to the values OneForAll sets.
- The whole story, case by case: "The interact key and OneForAll's node glow" in
  `bundled-data.md`.

## The first run (2026-12-02)

- A stored profile called "LittleTurtle" that LittleTurtle has no note of (no ledger, and no
  v1 or v2 record) is replaced by the bundled one on a first run, also for a character that is
  on it. It is saved whole first (`LittleTurtleDB.account.oneforall.stored`) and put back by
  the switch; Map marks then forgets what it kept for that name. On an account an earlier
  version set up it is taken as it is, as before. `setup-framework.md`.
- Its welcome window: marked as seen only while it is due. An id of another window the player
  saw is OneForAll's own note and is not written over.
- A character on a profile of its own is told once when the bundled profile changes, and
  `/lt reconcile` puts it on LittleTurtle's.

## Landmarks, and the welcome setup

- OneForAll: `lmFlight`, `lmTransport` and `lmDungeons` are on unless saved as false (`DEFAULTS` in
  its `QoL.lua`), and the bundled profile does not mention them, so applying that profile switches
  them on.
  - `lmDungeons` ("Dungeon & raid entrances" in its settings) is the one switch for both kinds of
    entrance: in its `MapLandmarks.lua` the `dungeon` and the `raid` icon both carry
    `key = "lmDungeons"`, an entrance shared by a raid is drawn as a raid, and nothing else reads
    the key.
  - Checked at 6.5.0 on 2026-12-01.
  - With it off, two things of OneForAll's go with the icon: the click that opens the dungeon in
    OneForAll's window, and the guild banner on an entrance while a guild member is inside
    (`MapGuild.lua` draws it on the entrance's pin).
  - `OneForAll.QoL.Get(key)` reads with the defaults, `OneForAll.QoL.Set(key, value)` writes and
    applies at once (after combat, if in combat).
  - Handled since 2026-12-01 for new players, by the Other addons feature marking the window as
    seen: OneForAll's own welcome setup (`UI/Welcome.lua`; shown once per account, 4 seconds after a
    login, until `OneForAllDB.welcomeSeen` is set) has a "Recommended settings" button that switches
    every recommended option on, `lmFlight`, `lmTransport` and `lmDungeons` among them, as well as
    options the bundled profile has off (`mmCollect`, `mapFog`).
  - A player who clicks it after LittleTurtle's pass has the landmarks, and so the duplicates, back
    until `/lt mapmarks`: to LittleTurtle that click is the player changing three settings by hand,
    which keeping up to date leaves alone and shows on the help page.
  - This touches the OneForAll feature as much as Map marks.
  - A player who opens the window with `/ofa setup` and clicks the button is still in that position.
