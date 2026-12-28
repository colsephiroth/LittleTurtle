# Not yet verified in the live client

- What is here: every point that only the game can confirm, by source file, with what to
  look at first.
- Moved here from `CLAUDE.md` on 2026-12-01. The wording is the old file's.
- What to do in game, step by step, and the decisions left with the owner: `open-items.md`.
- The other addons' first-run windows have their own list at the end of
  `first-run-windows.md`.

- **Confirmed in game by the owner on 2026-12-03.** The owner reports that everything is good
  in game as of `v4` (open items 1, 6, 8 to 10, 12 and 14 to 17). It is the owner's report on
  the whole, not a check of each point one by one.
  - Each section below that `v4` covers starts with a line that says so. Its points are kept
    as written: they are the research, and where to look first if something turns out wrong.
  - Not covered: what came after `v4`. That is the sound toggle off Ctrl-S (under
    `Modules/Keybinds.lua`) and the arrow's label "distance" (under "The settings of
    2026-12-02"), open item 20.

- Everything passes the stubbed harness in `tests/`.
- Until 2026-12-03 almost nothing had been confirmed in game.
- The owner's AddOns copy had stale files until the very end of the first session, so earlier
  in-game observations do not count; the one thing seen since is how the action bar keys sit on
  screen (the key order, see `keybindings.md`).
- The on-by-default flow (2026-11-30) has only ever run in the harness.
- First job in the new session: have the owner restart the client (files were added and renamed, so
  `/reload` is not enough), log in on a character, read chat and the help window, switch each step
  off and on in the options, and fix what breaks. (Done: the owner's report of 2026-12-03, above.)

- Least certain parts, most likely to need fixes:

## `Core/Setup.lua`

- **Confirmed in game by the owner on 2026-12-03** (as of `v4`).
- `Core/Setup.lua` (new 2026-11-30, harness only):
  - **Auto-apply timing at login.**
    - The pass runs 3 seconds after the first `PLAYER_ENTERING_WORLD`, or at `PLAYER_REGEN_ENABLED`
      when that moment is in combat.
    - Whether bindings, CVars, the action bar settings and Edit Mode all take changes that early,
      and from a timer rather than a click, is untested.
    - For Edit Mode it also waits, up to 10 more seconds, for `EDIT_MODE_LAYOUTS_UPDATED` (or for
      `EditModeManagerFrame.layoutInfo` / `.accountSettings` to exist), because saving the layout
      list before it has arrived could lose the player's layouts.
    - If the event does not exist on Forever nothing waits; if it exists but does not fire at login
      or after `/reload`, the layout step ends as "Edit Mode had not loaded its layouts yet"; it is
      then tried again at the first login that finds the layouts there when the pass runs (not
      waited for a second time), or with `/lt layout`.
  - **The restore paths.**
    - None has run in game.
    - Layout: `C_EditMode.SetActiveLayout(index)` alone, the earlier layout found again by name.
    - Keybindings: for every key written down as changed, `SetBinding(key, action)` with what the
      snapshot has for it or `SetBinding(key)` when it had nothing, then
      `SetModifiedClick("SELFCAST", ...)` and `SaveBindings`; no set is loaded.
    - Those keys are then read back with `GetBindingAction`, and the restore only counts as done
      when all of them match (see `Modules/Keybinds.lua` below).
    - Settings: `SetCVar` with the saved text, and
      `Settings.SetValue("PROXY_SHOW_ACTIONBAR_n", false)` to hide a bar again.
    - OneForAll: its tables written back (see `oneforall.md`).
  - **Per-character state.**
    - `LittleTurtleDB.chars["Name-Realm"]`, from `UnitName("player")` and `GetNormalizedRealmName()`
      at `PLAYER_LOGIN`.
    - What the game shares between characters is backed up in `LittleTurtleDB.account` instead.
    - That split rests on `GetCurrentBindingSet()` (1 the account's bindings, 2 the character's
      own), on the fourth value of `C_CVar.GetCVarInfo(name)` (true when a CVar is kept per
      character), and on the assumption that the active Edit Mode layout and OneForAll's `profile`
      are per character.
    - Where one of these is wrong, a second character saves the first one's result as "before", or
      puts back the wrong value.
  - A backup is in SavedVariables, which the game writes at logout or `/reload`.
    - If the client crashes after the first apply and before either, the new bindings are saved but
      the backup is not, and the next login saves LittleTurtle's own keys as "before".
    - The help window offers the reload.
    - For the keybindings the loss is what was on the keys LittleTurtle changed (the default-bound
      keys the player had bound to something else or unbound, and whatever sat on LittleTurtle's own
      keys): that is only in the snapshot, so a crash in that window loses it for good.
    - Every other key is untouched and so not at risk, which is less than under the full reset of
      earlier on 2026-11-30.
    - The list of changed keys is lost with the snapshot, so nothing would be put back wrongly.
    - The keybinding feature by itself asks for no reload (`reload = false`); whether it should, to
      get the snapshot written at once, is the owner's call.
  - Errors: `xpcall` with a handler that calls `geterrorhandler()`. Untested that the game's error
    popup shows them with a usable stack.

## Keeping the features up to date

- **Confirmed in game by the owner on 2026-12-03** (as of `v4`).
- Keeping the features up to date (new 2026-12-01, harness only; the mechanism is in
  `setup-framework.md`). Nothing of it has run in game. Unverified, most likely to need fixes first:
  - **The layout's measure of "still exactly what LittleTurtle installed".**
    - It is a signature of the installed layout: of the text
      `C_EditMode.ConvertLayoutInfoToString(layout)` gives for it where the client has that function
      (the text of Edit Mode > Share; assumed to exist on Forever, to leave out the name and type,
      and to give the same text for the same layout in every session), otherwise of the layout's
      table with numbers rounded to one decimal.
    - It is taken from what `C_EditMode.GetLayouts()` gives back right after `SaveLayouts` (assumed
      to be the saved layout already).
    - If the game changes a saved layout by itself (adds systems or settings after a patch, rounds
      positions further), or the two functions do not behave as assumed, an untouched layout looks
      edited.
    - That is the safe direction: the layout is then never replaced by itself, and the help page
      lists it under "Left as you have it" ("The layout: you changed or removed it in Edit Mode.").
    - It would show that sentence to every player, so check it first: after a first apply and a
      `/reload`, `/dump LittleTurtleDB.account.ours.layout` must have `layout` and `bundle`, and
      after the next version with another bundled layout the layout must be replaced without a
      command.
    - The same measure decides what a v1 or v2 install starts from (the installed layout against the
      bundled one).
  - **Keys bound one by one at login.**
    - An update binds or unbinds single keys with `SetBinding`, sets the self-cast modifier, and
      calls `SaveBindings` once, from the timer 3 seconds after the world has loaded (or when combat
      ends).
    - No binding set is loaded for it: the default keys of the last lookup are used, also after a
      patch of the game.
    - `GetBindingAction` is asked for every key of the scheme and every default key (about 150).
  - **Single OneForAll values written into its live settings.**
    - While the character is on the LittleTurtle profile, a changed value is written into
      `OneForAllDB.profiles.LittleTurtle` and into the live table (`OneForAllDB.qol[key]`,
      `.dungeonBrowse[key]`, `.window.alpha`, the scalars), not through `OneForAll.QoL.Set`: like
      the profile switch itself it takes effect after a reload, and OneForAll's logout save is
      assumed to write the same thing back.
    - Values OneForAll rewrites by itself in the profile (`cameraOrig`, `sparkleOrig` and the
      like) will count as changed by the player; the help page only counts those. Its two notes
      for the node glow are no longer LittleTurtle's values at all (2026-12-02).
  - **The surroundings read 3 seconds after the world has loaded.**
    - Whether Questie's real settings, OpenMap's saved table and OneForAll's data are all there at
      that moment at every login.
    - If one of them is sometimes late, the feature is looked at again at each such login: its part
      shows as "not loaded" until the next login.
    - Nothing is put back for that (a part whose addon is missing is left alone), with one
      exception: OneForAll gets its entrances back when OpenMap is not there, and loses them again
      at the next login that has it.
  - **The chat line** and that the help window stays shut: one line, printed from the same timer.

## `Core/IntroWindow.lua`

- **Confirmed in game by the owner on 2026-12-03** (as of `v4`).
- `Core/IntroWindow.lua` (the help window; was `Core/SetupWindow.lua`): appearance (template
  `BasicFrameTemplateWithInset`, spacing, five buttons in the bottom row at 480 wide), the height
  fitted to the longest page from `FontString:GetStringHeight()` after `SetWidth` (text fit), the
  title bar's `CloseButton`, and the secure reload button, which is only made when a reload is first
  wanted.
  - With that button on it the window is assumed to count as protected in combat: it then refuses to
    open, and Close waits for combat to end.
  - Escape in combat is not handled.
  - The text of every page was rewritten on 2026-12-01 (short pages with `-` lists; harness only).
  - Unseen in game: how the lists and the three indented key rows look, and whether the pages really
    fit.
  - The mock measures 72 characters to a line and 15 pixels a line; by that the longest page
    (Keybindings) is 20 lines, and 31 with the worst statuses on top, which is all the window has
    room for at a UI height of 768.

## `Core/Settings.lua`

- **Confirmed in game by the owner on 2026-12-03** (as of `v4`).
- `Core/Settings.lua`: `Settings.RegisterAddOnSetting` signature (category, variable, key, table,
  type, name, default).
  - The section headers (added 2026-11-30, harness only):
    `CreateSettingsListSectionHeaderInitializer(name)` added with `layout:AddInitializer(...)`,
    where the layout is the second value `Settings.RegisterVerticalLayoutCategory` returns, and the
    assumption that `Settings.CreateCheckbox` adds its row to that same layout, so headers and
    controls show in the order the code adds them.
  - Without the function or the layout the panel is built as a flat list; a function that exists but
    draws nothing or errors is not caught.
  - **The dropdowns and the button** (2026-11-30, harness only):
    - `Settings.RegisterProxySetting(category, variable, Settings.VarType.String, name, default, getValue, setValue)`
      (the argument order since 11.0.2), `Settings.CreateControlTextContainer()` with
      `:Add(value, label)` and `:GetData()`,
      `Settings.CreateDropdown(category, setting, optionsFunction, tooltip)`, and
      `CreateSettingsButtonInitializer(name, buttonText, onClick, tooltip, addSearchTags)` added
      with `layout:AddInitializer`.
    - Each is only checked for existence: a missing one leaves the dropdowns or the button out
      (`/lt keybinds bar1=...` and `/lt help` remain), a different signature is not caught.
    - After a swap the other dropdown is told with `setting:NotifyUpdate()`, or `SetValue` with the
      value it has; whether an open panel redraws from that is untested.
  - **The two pages, the child rows and the greying** (2026-12-01, harness only; each call was
    read in the Forever client's `Blizzard_Settings_Shared`, none was run in game):
    - `Settings.RegisterVerticalLayoutSubcategory(category, "Keybindings")` for an addon's
      category: that it returns a category and a layout, that the sub-page shows under
      LittleTurtle in the AddOns list (behind an arrow until expanded), and that registering the
      main category with `Settings.RegisterAddOnCategory` is enough for it.
    - `Settings.OpenToCategory(subcategory:GetID())` from the "Change" button: that it opens the
      sub-page (and expands the list), also while the Settings window is already open on the main
      page.
    - `initializer:SetParentInitializer(parent, predicate)` on what `Settings.CreateCheckbox` and
      `Settings.CreateDropdown` return, for an addon: the indent, the smaller font the game gives
      a child row, and the grey look while the predicate says no.
    - A child that is a button row (`CreateSettingsButtonInitializer`, "Modifier keys [Change]"):
      the game's code disables the button while the predicate says no, and by its reading leaves
      the row's label in the normal colour. How that looks next to the grey checkbox rows.
    - The dropdowns on the sub-page having a parent that is on another page: by the code they
      are not indented and still follow the parent's setting. Not seen in game.
    - A parent that is itself an option (Turtle button) with a module's switch under it.
    - Greying when the parent is flipped from outside the page while it is open (`/lt disable
      keybinds`, the question mark's right-click): `setting:NotifyUpdate()` is meant to make the
      checkbox follow and the rows under it look again. Whether the checkbox's own sound plays
      then, and whether anything flickers.
    - The header tooltips (`CreateSettingsListSectionHeaderInitializer(name, tooltip)`): where
      the tooltip shows.
    - The Defaults button: on the sub-page it should set the four dropdowns back to None, Ctrl,
      Shift, Alt through their setters, each of which swaps and binds again; on the main page it
      ticks every switch. What the game asks first, whether "all settings" also covers the
      sub-page, and whether the keys end up right after four swaps in a row.
    - Searching the Settings window for "Modifier" or "Action bar 1": which page the hit is on.

## `Modules/Layout.lua`

- **Confirmed in game by the owner on 2026-12-03** (as of `v4`).
- `Modules/Layout.lua`: Edit Mode calls (`C_EditMode.ConvertStringToLayoutInfo`, `GetLayouts`,
  `SaveLayouts`, `SetActiveLayout`), written from the retail API. Active layout index is assumed to
  be preset count + position in the saved list, and `GetLayouts().activeLayout` to be this
  character's.

- The swing timer's visibility (2026-12-01, harness only): the bundled layout sets Edit Mode's
  "Visibility" of the three swing bars to In Combat (system 29, setting 2, value 1). Not seen:
  that the game converts the text, and that the bars come and go with combat. On an existing
  install it only arrives where the installed layout still compares as untouched. See "The swing
  timer" in `bundled-data.md`.
  - Check in game: `/dump SwingTimerMainHandFrame.visibility` should be 1 after the update and a
    `/reload`. 0 means the old layout is still installed.
- **The cast bar and Spoken's subtitles** (2026-12-02, harness only; "The cast bar" in
  `bundled-data.md`, "The place" in `spoken.md`). Every number is from source, for a UI 1080
  high; none was seen. `/dump UIParent:GetHeight()` should say 1080 on the owner's screen.
  - The layout arrived: `/dump PlayerCastingBarFrame:GetPoint()` gives CENTER, UIParent,
    CENTER, 0, -225.5 (it was -5 for a few hours on `main`: "The party row and the cast bar
    in the middle" below). With -6, -194 or -5, -225.5 an older layout is still installed
    (edited: `/lt reconcile`).
  - The cast bar's edges: `/dump PlayerCastingBarFrame:GetTop(), PlayerCastingBarFrame:GetBottom()`
    should be 320 and 309 (heights above the screen's bottom), and
    `/dump PlayerCastingBarFrame.TextBorder:GetBottom()` 297.
  - The party frames' top: in a party (or in Edit Mode) `/dump PartyFrame:GetTop()`
    should be 293, 4 under the name box. That is the top of the title "Party";
    `/dump CompactPartyFrameMember1:GetTop()` should be 279 (the frames start 14 lower).
    Look: the cast bar's name box does not touch the title, and a buff or debuff icon of
    the party frames does not stand up into it.
  - The cast bar's middle: `/dump PlayerCastingBarFrame:GetCenter()` gives x 960 (below).
- **The party row and the cast bar in the middle** (2026-12-02, harness only; the section
  of that name in `bundled-data.md`). From source, for a UI 1920 wide
  (`/dump UIParent:GetWidth()`); none of it was seen.
  - The anchor arrived: `/dump PartyFrame:GetPoint()` gives TOP, UIParent, TOP, -1, -787.
    TOPLEFT, 660, -787 is the older layout. TOPLEFT with another number: the layout was
    saved in Edit Mode since, and the game wrote the corner anchor again.
  - That the game takes a TOP anchor for the party frames from an imported layout at all.
    The source sets what the layout says, but every layout the game writes itself has
    TOPLEFT for them. If it does not, the row is somewhere else entirely: then the entry
    goes back to `0 0`, with 659 for a full party.
  - The row's middle, in a party of any size:
    `/dump CompactPartyFrameMember1:GetLeft(), CompactPartyFrameMember5:GetRight()` for a
    full party gives 665 and 1255; for fewer, the left of the first and the right of the
    last shown frame add up to 1920. Another sum: the padding is not 6 and 0 or the border
    not 4, and the -1 is to be set again.
  - The system's width: `/dump PartyFrame:GetWidth()` gives 118 for each member and 10
    (600 for five). `/dump PartyFrame:GetScale()` gives 1; another number means this
    client forces a party frame scale (`Enum.GameRule.ForcedPartyFrameScale`), and offsets
    and widths are multiplied by it.
  - Look: two or three players stand in the middle over the action bars, and the row grows
    to both sides when a player joins. Pet frames, if shown, start at the row's left end.
  - Look: is there a title "Party" over the frames? The cast bar is 4 above it. Without a
    title the cast bar is 18 above the frames: the owner decides whether it comes down
    ("Left with the owner" in `bundled-data.md`).
  - That an installed layout that was never edited still compares as untouched with the
    TOP anchor in it (the layout's measure, the first point under "Check first" in
    `CLAUDE.md`): the game must give the anchor back as it was written.
  - Spoken's place: `/dump SpokenEnv.Addon.db.global.Layout.Subtitle` gives top 452, x 0, and
    once a line has been spoken `/dump SpokenSubtitleFrame:GetTop()` gives 452.
  - Spoken's heights: while a page of four lines shows, `/dump SpokenEnv.Subtitle.rowsHeight`
    should be 126 and `/dump SpokenEnv.Subtitle.lineStep` 15. A larger step means the quest
    font is taller on this client than the source says, and `top` goes up by four times the
    difference.
  - Look, with a long quest text and a cast running: the subtitles' shade ends just above the
    cast bar and does not lie on it; one short line ends about 49 higher. With the mouse on
    the subtitles the buttons lie over the cast bar and stop above the party frames.
  - Look: nothing else comes up between the subtitles and the party row. Not known for this
    client: the encounter bar, the extra ability button and the talking head (in their
    default place at the bottom in the layout), the cooldown viewer (the layout has it in
    its default place, BOTTOM 0, 310, which is this spot, if the client shows it), a voice
    with its own font, and a loot roll's right end beside a subtitle of full width.
  - Other screens: `top` counts from the bottom and the cast bar from the middle, the party
    row from the top. On a UI that is not 1080 high the three do not move together. Across
    they do, since the party frames hang from the top centre: any width.

## `Modules/GameSettings.lua`

- **Confirmed in game by the owner on 2026-12-03** (as of `v4`).
- `Modules/GameSettings.lua`: showing action bars 2 and 3 through
  `Settings.SetValue("PROXY_SHOW_ACTIONBAR_n", true)` (and `Settings.GetValue` to know whether one
  was shown), with a CVar fallback.
  - Some CVar names may not exist on Forever; `C_CVar.GetCVar` is expected to return nil for those,
    and the feature's note lists them.
  - `xpBarText` (the numbers on the experience bar, added 2026-11-30 at the owner's request) is the
    retail name and has not been checked on Forever.
  - The power bars (2026-12-01, harness only): `raidFramesDisplayPowerBars` = 1 and
    `raidFramesDisplayOnlyHealerPowerBars` = 0.
  - By the research (Forever's UI source, `Gethe/wow-ui-source` branch `forever`, and a dump of the
    client's variables; nothing run in game) both exist, default to 0, are kept per character like
    `raidFramesDisplayClassColor`, and redraw the frames at once through `CVAR_UPDATE`.
  - One setting covers party and raid frames.
  - `CompactUnitFrameProfiles_ApplyCurrentSettings` does not exist on Forever and is not called.
  - The tutorials (2026-12-01, harness only): `showTutorials` and `showNPETutorials` are no longer
    set, and a character that v1, v2 or v3-beta1 set up gets its saved value back.
    - Not known: whether both names exist on Forever, and whether the game keeps them with the
      account or per character. Check with `/dump C_CVar.GetCVarInfo("showTutorials")` and the same
      for `showNPETutorials` (the fourth value is true for per character).
    - Not known: whether writing `1` back makes the game show tutorials again. The game may keep
      its own note of the tutorials a character has closed.
    - To check after the update on a character v2 set up: both read `1` after the first login, and
      `/dump LittleTurtleDB.account.cvars` has neither name.

## `Modules/OneForAllSetup.lua`

- **Confirmed in game by the owner on 2026-12-03** (as of `v4`).
- `Modules/OneForAllSetup.lua`: writes OneForAll's saved data directly, both ways (see
  `oneforall.md`).

## `Modules/MapMarks.lua`

- **Confirmed in game by the owner on 2026-12-03** (as of `v4`).
- `Modules/MapMarks.lua` (new 2026-11-30, harness only; the facts are in `map-marks.md`). Every
  outside call is guarded, so a wrong guess skips a part or asks for a reload instead of raising an
  error, but none of these has run in game:
  - **`Settings.SetValue("ShortestPathForever_townServices", "all")` from another addon.**
    - That `Settings.GetSetting` finds Shortest Path's setting by that name 3 seconds after the
      world has loaded, that setting it from LittleTurtle's code writes
      `ShortestPathForeverDB.townServices` and runs Shortest Path's callback (the repaint of map and
      minimap), and that this taints nothing.
    - When the level already has the wanted value but kind switches were changed, the callback may
      not run, so the feature asks for a reload then.
    - When the setting is not found, the level is written into the table and a reload is asked for.
  - **`C_Minimap.SetTracking(index, boolean)` from addon code**:
    - that it is allowed, takes effect, and is saved for the character.
    - The names in `Enum.MinimapTrackingFilter` (`Repair`, `Innkeeper`, `TaxiNode`, `TrainerClass`,
      `TrainerProfession`, `Auctioneer`, `Banker`, `Mailbox`) and that
      `GetTrackingFilter(i).filterID` holds one of them.
    - Whether the tracking list is there when the pass runs; when it is not, the part waits for
      `MINIMAP_UPDATE_TRACKING`, and whether that event fires at login (a character left waiting by
      an earlier session relies on it) is unknown.
    - `/lt mapmarks` sets it in any case.
  - **Questie's redraw**, `QuestieLoader:ImportModule("QuestieMenu"):OnLogin(true)`: an internal
    function, called in an error trap and only when `Questie.started == true`. Otherwise the three
    keys are only written: a Questie that is still starting reads them when it gets to its menu, and
    the help window offers a reload either way.
  - **Questie's nameplate icons** (2026-12-01, harness only; the facts are in `questie.md`).
    - That writing `Questie.db.profile.nameplateEnabled = false` from another addon is all it takes
      for new nameplates; that `QuestieLoader:ImportModule("QuestieNameplate"):HideCurrentFrames()`
      (an internal function, called in an error trap) takes the icons that are up down at once and
      taints nothing; that the icons come back by themselves when the setting goes on again.
    - Also the timing at a first login: LittleTurtle's OneForAll profile is switched in just before
      Map marks runs, and OneForAll only starts drawing its quest marks after the reload the help
      window offers, so until that reload nobody draws them.
  - `OneForAll.QoL.Set("lmFlight", false)` applying at once (the same for `lmTransport`, and for
    `lmDungeons` while OpenMap draws the entrances), and OneForAll saving those keys into the
    profile at logout like any other.
  - The presence checks: `C_AddOns.IsAddOnLoaded("ShortestPathForever")` with the
    `ShortestPathForeverDB` table, and the global `LibQuestieDB` being a table.
  - `## OptionalDeps: ShortestPathForever, Questie, QuestieDB, OpenMap` making those load before
    LittleTurtle.
  - **The OpenMap part** (added 2026-11-30, harness only; the facts are in `openmap.md` and
    `map-marks.md`). Nothing of OpenMap has been seen in game by anyone here: every fact comes from
    reading 0.8.15.
    - That writing `OpenMapDB.worldmap.flight`, `.boats`, `.zeppelins`, `.guild`, `.icons` and
      `.unexplored` from another addon is all it takes: OpenMap reads those keys each time it shows
      its icon sets and grades its map, and nothing of its own writes them back, with one exception:
      the "Classic" answer to its "Choose your map" question writes `icons = false` (see
      `openmap.md` for what that costs).
    - **Telling it live**, `OpenMap:GetModule("worldmap"):Refresh()`: an internal function (the one
      its own menu runs after a change), called in an error trap, only when the module's `db` is the
      saved table, `enabled == true` and `OpenMap.MapStitch.IsBuilt()` says the map is built.
      - Untested: that it hides the icons at once with the map open or closed, that it is harmless
        when run from LittleTurtle's code 3 seconds after the world has loaded (it touches the world
        map's frames and CVars, so taint is the worry; it is never run in combat), and that an
        OpenMap whose map is not built yet really applies the saved values when it builds it (its
        `BuildExtra` ends in the same `Refresh`).
      - OpenMap starts building 3 seconds after the loading screen, the same moment LittleTurtle's
        pass runs, so which comes first will vary.
    - **Shortest Path's pins coming back.** With OpenMap's flight masters, boats and zeppelins off,
      Shortest Path should draw its own across the stitched map (it scans for OpenMap's visible pins
      four times a second). Not seen. Also unseen: its town marks, route line and goal pin over
      OpenMap's art, and the icons at every zoom level.
    - **OneForAll on OpenMap's map.**
      - OneForAll knows nothing of OpenMap.
      - Its landmarks (zone transitions, books, guild dots, and its dungeon entrances wherever
        OpenMap does not draw them) are frames on the map canvas at the exploration pin's level +
        1000, placed in fractions of the map the window is on.
      - By the code that is above OpenMap's art and in the right place, only for the zone the map
        "is on" underneath (OpenMap moves that to the zone in view once the view settles), and
        resized on `OnCanvasScaleChanged`.
      - Whether they show, sit right and keep their size while OpenMap zooms is unknown.
      - OpenMap lifts some addons' pins over its art by name (Leatrix Maps, RareScanner, Books on
        Map Forever, Forever City Labels); OneForAll is not among them.
    - **Two addons moving the map window.**
      - OneForAll's "Move Blizzard windows" (`moveWindows`, on in the bundled profile, which also
        carries a saved place for `WorldMapFrame`) puts the windowed map back at its place every
        time it opens; OpenMap moves and sizes the same window itself and only stands back for Move
        Any and ClassicUI Forever.
      - Which one wins, and whether OpenMap's title-bar drag and corner grips work, is unknown.
      - Not a mark, so Map marks does nothing about it.
    - **In a dungeon.** OneForAll's "Smaller dungeon map" (`miniDungeonMap`, on by default) and
      OpenMap's dungeon maps (`dungeonMaps`, `dungeonInside`, on by default) both act when the map
      is opened inside a dungeon. Unseen.
    - **Unexplored areas hidden** (`unexplored = "hide"`, set since the owner's decision of
      2026-11-30; harness only).
      - OpenMap shows the whole map by default (`"show"`) and hides the game's exploration layer
        while its map is up, which is also where OneForAll draws its Remove Fog and fog tint; the
        bundled OneForAll profile has `mapFog = false`.
      - Unseen: that the written value shows at once through the same `Refresh()` (it ends in
        `S.ApplyGrade(..., mod.Unexplored())`), what "hide" looks like on the stitched map next to
        the minimap detail up close, and that it really matches what the game's own map hides.
      - A character with its own choice (`OpenMapCharDB.worldmap.unexploredOwn` with `.unexplored`)
        is read from the saved table by those two names; that OpenMap has loaded its per-character
        table by the time the pass runs is assumed.
    - **Entrances from OpenMap** (`icons = true`, and OneForAll's `lmDungeons` off; the owner's
      decision of 2026-11-30, harness only).
      - Unseen: OpenMap's entrance pins on the map at all (they start at 1.5 times the whole-world
        zoom, later with its "Icons from" slider), their level ranges, the click that opens its
        dungeon map, and OneForAll's entrances gone at the same moment without a reload.
      - What decides whether OpenMap "draws" is its saved settings (`icons` on, `enabled` not
        false), not what is on screen: while OpenMap stands back at run time (the Gamepad UI, a map
        that failed to start) or on a map it does not stitch, OneForAll's entrances are off all the
        same and nobody draws them there.
      - With its "Only places you've found" (`foundOnly`, off by default, left alone) an entrance
        shows only once the player has explored there or been inside.
    - **The Nearby services button** (2026-12-01, harness only; from source, nothing run in
      game).
      - Unseen: the button gone from the map at once after a first login, the tab still there,
        the button back with the switch.
      - Assumed: `Settings.SetValue` on Shortest Path's checkbox Setting from outside its
        settings page runs its callback, as assumed for the level; the Setting is registered
        by the time the pass after login runs.
    - **Low-level quests** (2026-12-01, harness only; from source, nothing run in game).
      - Unseen: the grey "!" of quests below the player's level on the map and the minimap after
        a first login without a reload, and gone again with the switch.
      - Assumed: Questie's two functions can be called from outside its options with nothing
        else set up; a `lowLevelStyle` written while Questie is starting is read by its first
        draw; `C_Minimap.SetTracking` on the TrivialQuests entry does what the game's own
        Setting does, and the game's tracking list has that entry on Forever.
    - **The journey key and Questie's turn-in icons** (2026-12-03, harness only; from source,
      nothing run in game).
      - Unseen: Alt-click planning a journey on a Questie icon and on an empty spot of the map
        (also on OpenMap's map), Ctrl-click on a Questie icon on the minimap planning one,
        Shift-click on a "!" opening Questie's hide-quest popup and planning nothing, Alt-click
        on an OpenMap pin deleting it and planning nothing.
      - Unseen: Questie's "?" gone from the map and the minimap at once after the update, the
        game's own turn-in markers there in its place (on the minimap too: drawn by the client,
        no Lua to read), both back with the switch.
      - Assumed: `Settings.SetValue` on the journey key's Setting from outside the settings
        page writes the table, as for the arrow's label; `MapIconVisibility.Refresh()` can be
        called from outside Questie's options.
    - **Quest icons on top** (2026-12-01, harness only; from source, nothing run in game).
      - Unseen: Questie's quest icons over Shortest Path's, OneForAll's and the game's marks on
        OpenMap's map and under the arrow there; just under the arrow on the game's own map;
        back in Questie's order the moment Map marks goes off.
      - Every level quoted in `map-marks.md` is read from code, none measured (`/fstack`).
      - Assumed: `hooksecurefunc` on `QuestieMap.utils` is reached by every draw; the arrow's
        pin answers `GetFrameLevel` with the level it is drawn at; OpenMap has moved the arrow
        within half a second of the map opening; running Questie's `SetDrawOrder` over all its
        map icons at once costs nothing a player notices; setting a level on Questie's pins in
        combat is not blocked.
      - Not verifiable from source: the game's quest POI badges (taint if re-levelled, left
        alone); what OpenMap's own view does to levels in combat; whether the minimap's arrow
        really sits under every child frame on Forever.
      - With Questie 12.21.0 and its public call (2026-12-20, harness only): unseen that the
        icons go over the other marks through the call, with and without OpenMap 0.8.19.2;
        that OpenMap's request and Map marks' follow each other as built when the map changes
        between stitched and plain maps; and that switching Map marks off gives OpenMap's
        levels back. `/fstack` over a quest icon shows its level.
      - The hook's base, for a Questie whose `SetDrawOrder` takes one and that has no public call
        (2026-12-20, harness only; Questie 12.21.0 has the call, see above): unseen, the quest
        icons staying over OpenMap's art when Map marks goes off; assumed, that OpenMap sets its
        base before the player first switches Map marks off in a session, and that Questie
        draws a world map icon (which carries the base) between the two.

## `Modules/OtherAddons.lua` and the early phase

- **Confirmed in game by the owner on 2026-12-03** (as of `v4`).
- `Modules/OtherAddons.lua` and the early phase in `Core/Setup.lua` and `Core/Boot.lua` (new
  2026-12-01, harness only).
  - Every write rests on reading the other addons' source, and every timing on the order the game
    loads addons and runs their handlers in.
  - What is unverified, addon by addon, is at the end of `docs/notes/first-run-windows.md`.
  - Questie's tracker (2026-12-01): that the seven values written at PLAYER_LOGIN are what its
    first draw uses, and that `QuestieTracker:Update()` can be called from another addon. The
    list is at the end of "The tracker" in `questie.md`.
  - The tracker's width (2026-12-01), all from reading the source and two screenshots:
    - That `GetScreenWidth()` is in UI units and was 1920 on the owner's screen.
    - That 0.16 makes an objective wrap at about 231, where the game's wraps at about 230.
    - The dash's width in the game's tracker (taken as about 10).
    - What the game uses as UI scale on other screens (0.64 at 1440p and above is from
      memory), and so how wide the tracker is there.
    - The sums are in "The tracker's width" in `questie.md`.
  - The tracker's height (2026-12-01), all from reading the source and two screenshots:
    - That the game's tracker is in its default place in LittleTurtle's layout, so that Edit
      Mode's Height (800) is not used and the tracker runs to 96 above the bottom of the screen.
    - `MinimapCluster:GetHeight()`, taken as 256 from its XML. The game sizes that frame from
      its parts. Every unit it is off moves the game's bottom edge by one.
    - That nothing else sits in the right-hand container above the tracker.
    - That Questie's tracker starts where the game's would (275 from the top) while the player
      has not moved it.
    - That the mouse wheel scrolls Questie's tracker when the quests do not fit.
    - What 0.60 does at UI scale 1, where it is taller than the room under the minimap.
    - That a v3-beta4 install's 0.66 becomes 0.60 at the next login (2026-12-01): it needs the
      saved value to read exactly as LittleTurtle wrote it. Seen in game: 0.66 ends at about
      985 px, as the sums say.
    - Check in game: `/dump ObjectiveTrackerFrame:GetHeight(), MinimapCluster:GetHeight(),
      GetScreenHeight()` with Questie's tracker switched off. The sums expect 709, 256, 1080.
    - The sums are in "The tracker's height" in `questie.md`.
  - Check first in game: a new install's first login with no window but Baganator's,
    `/dump LittleTurtleDB.account.addons` after a `/reload`, and that no `LittleTurtleDB.chars`
    entry has a name without its realm.

## `Modules/MinimapButtons.lua` and `Core/RimButton.lua`

- **Confirmed in game by the owner on 2026-12-03** (as of `v4`).
- New 2026-12-01, harness only. Nothing was run in the game and nothing visual was judged.
- Finding buttons:
  - That the other addons' buttons are children of `Minimap`, `MinimapBackdrop` or
    `MinimapCluster` on Forever, and that `frame:GetChildren()` gives them.
  - The names: `OpenMapMinimapButton`, `OneForAllMinimapButton` (read in their source),
    `LibDBIcon10_<name>` for Questie, Spoken and Forever Fishing.
  - LibDBIcon as used: `LibStub("LibDBIcon-1.0", true)`, `GetButtonList()`,
    `GetMinimapButton(name)`, `RegisterCallback(target, "LibDBIcon_IconCreated", fn)`. Written
    from its public interface, not checked against the copy on Forever.
  - The skip lists: the game's part names were taken from the Forever UI source
    (`Blizzard_Minimap`) and from the older clients' names; whether any of the game's own parts
    on Forever is a named, roughly square Button that the lists miss. `/lt buttons` shows it.
  - Whether a real addon button is wrongly skipped by a pin word.
- Holding buttons:
  - `hooksecurefunc(frame, "SetPoint", ...)` and the like on another addon's frame.
  - `HasFixedFrameStrata`, `HasFixedFrameLevel`, `SetFixedFrameStrata`, `SetFixedFrameLevel`
    (the names are in the Forever widget list).
  - That a button's clicks, tooltip and menu work as a child of the bar; where a tooltip that
    anchors itself to the minimap ends up.
  - LibDBIcon's `fadeOut` being the animation of a "show on mouseover" button, and `Stop()` with
    `SetAlpha(1)` being enough to keep it solid.
  - `GetScript`/`SetScript` for `OnDragStart` and `OnDragStop`: that a button without them can't
    be dragged, and that LibDBIcon does not set them again on its own.
  - `GetPoint(i)` giving back what `SetPoint` takes on this client (it can refuse for a
    restricted frame; such a button is then left alone).
- The bar:
  - How it looks: `BackdropTemplate` with the tooltip border and background, strata `HIGH`.
  - `SetClampedToScreen(true)` keeping a frame on the screen that is anchored to another frame.
  - The direction it opens in, measured with `GetCenter()` and `GetEffectiveScale()`; the bar
    taking the minimap's scale.
  - Escape through `UISpecialFrames`; `IsMouseOver()` for the auto-close.
  - Whether five seconds is a good time.
- Protected frames: that `IsProtected()` is true for a frame with a protected child, which is
  the reason protected buttons are never collected.
- Other collectors: the addon folder names in the data file, and Leatrix Plus's
  `LeaPlusDB.CombineAddonButtons == "On"`, are from memory. Whether any of them exists for
  Forever was not checked.
- The turtle and the question mark: `Media\LogoRound` (opaque, full-bleed) under the ring, as
  the old button had it; `Interface\GossipFrame\ActiveQuestIcon` at 16 pixels under the ring
  (the file is used by the game's own code on Forever; how it looks there was not seen).

## `Modules/PartyQuests.lua`

- **Confirmed in game by the owner on 2026-12-03** (as of `v4`).
- `Modules/PartyQuests.lua`: `QUEST_ACCEPTED` argument shape, minimap button placement and texture
  (since 2026-12-01 the yellow question mark, see above; the button is made by
  `Core/RimButton.lua`).
  - The right-click toggle (2026-12-01, harness only): the click arriving as `"RightButton"`; the
    dimmed icon (`SetDesaturated(true)` and `SetVertexColor(0.6, 0.6, 0.6)` on the icon's texture);
    the button made at `PLAYER_LOGIN` while the module is switched off (`OnInitialize`); the tooltip
    redrawn after a click (`GameTooltip:IsOwned`); and `setting:NotifyUpdate()` on what
    `Settings.RegisterAddOnSetting` returned, which is meant to make the checkbox of an open
    options page ("Share quests with my party" since 2026-12-01) follow a right-click, and the
    row under it go grey.
  - That checkbox reads the same saved value, so a panel opened later is right in any case; if
    `NotifyUpdate` runs the value-changed callback, the switch is set to the value it has, which
    does nothing.

- The turtle's default place (2026-12-01): 247 degrees, beside the Group Finder eye's place at
  the bottom left. Not seen: either of them on the real minimap. See "Where the turtle sits" in
  `minimap-buttons.md`.
- Only the quests for this area (2026-12-01, harness only): the quest log's headers being zone
  names, `GetRealZoneText`, the map chain and `C_QuestLog.GetQuestsOnMap`. The list and the
  commands to check with are under "Only the quests for this area" in `party-quest-sharing.md`.
- The art beside the Party quest sharing page's title in the help window (2026-12-01):
  `C_Texture.GetAtlasInfo("QuestTurnin")` and `SetAtlas` on a texture that had a file, and how
  the question mark looks at 40 pixels (the file is 16). See `party-quest-sharing.md`.

## `Modules/Tooltip.lua`

- **Confirmed in game by the owner on 2026-12-03** (as of `v4`).
- All of it (2026-12-01, harness only). The list is at the end of `tooltip.md`: the hook being
  reached from both callers, what `GetPoint(1)` returns for the corner, no taint in combat.

## `Modules/Keybinds.lua`

- **Confirmed in game by the owner on 2026-12-03** (as of `v4`), all but the first point,
  the sound toggle off Ctrl-S, which came after `v4` (open item 20).
- **The game's sound toggle off Ctrl-S** (2026-12-02, harness only):
  - That the game's default set on Forever binds `CTRL-S`, and to which command. The mock
    says `TOGGLESOUND`, as in the retail game; the name is not used by the code, only the key.
    Seen in game: Ctrl+S switched effects and ambience back on.
  - That the lookup of the defaults has that key (`/dump
    LittleTurtleDB.modules.Keybinds.defaultKeys.keys["CTRL-S"]`). Without it nothing is
    unbound.
  - That with Ctrl-S unbound the game falls back to S, so the character still moves backward
    with Ctrl held. If it does not, Ctrl+S does nothing, which is worse while moving.
  - That the game binds nothing else by default on W, A, S, D or Space with Ctrl, Shift or
    Alt. Whatever it binds there is unbound too.

- `Modules/Keybinds.lua` (reworked 2026-11-30, again that day for save, reset, apply, and a third
  time that day for the default keys only; harness only):
  - **The lookup of the game's defaults** (`Probe`, called through `M:DefaultKeys`):
    - `LoadBindings(Enum.BindingSet.Default)` (or `DEFAULT_BINDINGS` where the client only has the
      older constant, or 0 where it has neither name), a read of every key, then `LoadBindings(set)`
      with the player's own set (1 or 2, read from `GetCurrentBindingSet()` before the first load),
      in one frame, from addon code, out of combat, with no `SaveBindings` between the two.
    - None of it has run in game.
    - Unverified:
    - That an addon may call `LoadBindings` at all, with either set.
    - That each load is in force at once and not after an event.
      - If the first one is not, what is read as "the defaults" is the player's own keys, the check
        afterwards still passes, and the default pass does nothing.
      - To see: after a first apply and a `/reload`,
        `/dump LittleTurtleDB.modules.Keybinds.defaultKeys.keys.Q` should be `STRAFELEFT` (the
        game's default), not an action button or the player's own binding.
    - That the second load brings back exactly the saved bindings, and that `GetCurrentBindingSet()`
      still names the player's set afterwards. The self-cast modifier is set back by hand after it,
      whatever the loads do to it.
    - **Whether the two loads fire events that other addons react to** (`UPDATE_BINDINGS` at least,
      twice in one frame).
      - An addon that re-applies, re-reads or saves its bindings on that event would do so once with
        the defaults in force; one that calls `SaveBindings` from it would save the game's defaults
        over the player's keys, which is the one way the lookup could do lasting harm (the check
        after the lookup would find the keys changed and stop with its error, but could not bring
        them back).
      - Also unseen: whether the action bars' hotkey texts flicker.
    - **Whether bindings that are in force and not saved are lost by the reload** (set by an addon
      with `SetBinding` and never saved, or changed in the Key Bindings panel and not yet
      confirmed).
      - By the API's description they are: the second load is the saved set.
      - The lookup then finds keys that differ from before and stops with an error that names them,
        with the saved bindings in force and nothing bound or saved.
      - That is deliberate (nothing is built on a state that is not understood), and it has a cost:
        for a player with such an addon the first login ends in an error, the addon's key is gone
        until `/reload`, and `/lt keybinds` then goes through because nothing unsaved is left.
      - If this turns out to be common, see open item 8 in `open-items.md`.
    - How often it runs: once per build of the game for the account (the first apply, or the first
      switch-off or apply over a full-reset snapshot), and again after a patch.
  - **`GetBuildInfo()`**:
    - the first two values (version and build number) are what the looked-up defaults are kept
      under.
    - If Forever returns nothing there, the defaults are looked up at every apply; if it returns the
      same after a patch that changed the defaults, the old ones are used until
      `LittleTurtleDB.modules.Keybinds.defaultKeys` is deleted by hand.
  - **The shape of `GetBinding(i)`**:
    - expected to return the command, its category and then its keys.
    - Everything after the command is tried as a key name through `GetBindingAction`, and
      `GetBindingKey(command)` is asked as well, so a client that leaves the category out, or gives
      no keys there, still yields a complete snapshot, and a complete map of the defaults (the
      lookup reads the same way).
    - A client with neither source loses the keys of commands that are outside the key universe:
      from the snapshot, which does no harm unless the game binds such a key by default, and from
      the default map, in which case that key is simply not put back to its default.
  - **`SetBinding(key, action)` for actions that are not commands**, as `GetBindingAction` reports
    them (`SPELL ...`, `MACRO ...`, `ITEM ...`, `CLICK button:mouse`).
    - It is needed in two places: when the feature is switched off, for a touched key that held such
      an action, and at an apply, for the keys of a modifier layer a bar has left.
    - The default pass and the scheme only ever bind commands.
    - If the client only takes those actions through `SetBindingSpell`, `SetBindingMacro`,
      `SetBindingItem` and `SetBindingClick`, switching off names those keys as not put back, keeps
      the snapshot and keeps exactly those keys in `touched`, and saves the rest: nothing is lost,
      and the fix is to call those functions for such actions.
    - At an apply nothing is reported: the key keeps what it has, stays in `touched`, and is tried
      again at the next apply or when the feature is switched off.
    - The same would show for a command of an addon that is no longer loaded, if `SetBinding`
      refuses it.
    - What `SetBinding` returns is not relied on: whether a key changed, and whether it took its
      action, is read back with `GetBindingAction`.
  - **The key universe** (`snapshotKeys` and `snapshotModifiers` in `KeybindData.lua`):
    - letters, digits, punctuation, F1 to F24, the numpad, navigation and editing keys, the bare
      modifier keys, mouse buttons 1 to 31 and the wheel, each bare and with Alt, Ctrl, Shift and
      their combinations in the game's order (`ALT-CTRL-SHIFT-`).
    - The snapshot also asks for every key the game binds by default, by name.
    - A key outside both (a gamepad button the game leaves unbound, a combination with the Mac's
      Command key, a key Forever names differently) that holds a spell, macro, item or click is not
      in the snapshot.
    - Since only default-bound keys and LittleTurtle's own keys are ever changed, such a key is left
      alone, and nothing is lost by its absence.
    - What remains: the check after the lookup can't see such a key either, so it would not notice
      if the second load failed to bring it back.
    - Keys of binding commands are found whatever they are called.
  - After an apply or restore that stops on an error, `LoadBindings(set)` with the player's own set
    (1 or 2) to bring the saved keybindings back into force, as the game's own Cancel button does.
  - Which of a command's keys the game lists first is not kept. The snapshot is key to action, so
    two keys of one command both come back, possibly in the other order in the Key Bindings panel.
  - The binding command names on Forever: `INTERACTTARGET`, `STRAFELEFT`, `STRAFERIGHT`, `REPLY`,
    `TOGGLECHARACTER0`, `SITORSTAND`, `NAMEPLATES`, `TOGGLEUI`, `TARGETLASTHOSTILE`, `ACTIONPAGEn`,
    `PREVIOUSACTIONPAGE`, `NEXTACTIONPAGE`, `SHAPESHIFTBUTTONn`, `BONUSACTIONBUTTONn` (pet bar),
    `MULTICASTACTIONBUTTONn` (totem bar, probably absent).
    - `SetBinding` may accept a name the client doesn't know, so check each key in the game's Key
      Bindings panel.
  - The override bindings: `SetOverrideBinding(owner, false, key, command)` with an ordinary binding
    command, set at `PLAYER_LOGIN` while the feature is applied on the character (deferred to
    `PLAYER_REGEN_ENABLED` in combat), and whether they win over the keys' defaults.
  - Totem detection walks `GetNumBindings()`/`GetBinding(i)` looking for `MULTICASTACTIONBUTTON1`.
  - The key order of the action bars depends on the bundled layout (see "The scheme" in
    `keybindings.md`).


## The settings of 2026-12-02

- **Confirmed in game by the owner on 2026-12-03** (as of `v4`), all but the arrow's label
  "distance" under "Shortest Path's guidance": `v4` still set "both" (open item 20).
- All of it is harness only. Read from source at Questie 12.16.0 and 12.17.0, Baganator 871,
  OpenMap 0.8.15, Shortest Path Forever 1.51.4, Spoken 3.13.2 and OneForAll 6.7.1. The client's
  UI source and its settings dump were read for the research and were not at hand for the
  review: what the research says of the game's own functions was taken as written.
- **Questie's profile** (`Modules/OtherAddonsQuestie.lua`)
  - `Questie.db:SetProfile` from another addon: taint, the redraw, how long it takes.
  - That `Questie.started` is true only once its tracker frame exists. If not, the switch
    reloads the UI: the first thing to look for.
  - That the copied `migrationVersion` keeps the migrations off the profile at the next login.
  - `Questie.db.sv` as the saved table, and that AceDB adopts a plain table put into
    `sv.profiles`.
  - How long Questie's start-up takes on a new install (the look lasts ten minutes).
  - `Questie:RefreshConfig()`, `QuestieTracker:Update()` and `:UpdateFormatting()` called from
    outside after single values changed.
  - Whether the coordinates text lingers on an open map (`QuestieCoords:ResetMapText`).
  - `questPOI = "1"` with Questie's objective icons: both drawn, and super tracking following a
    click on the game's markers.
  - That `C_SuperTrack` exists on Forever (Questie hides the option without it).
- **Baganator's profile** (`Modules/OtherAddonsBaganator.lua`)
  - `Baganator.API.ImportString` with JSON from outside: `C_EncodingUtil.DeserializeJSON`, the
    skin's rebuild, the thanks line.
  - The welcome window when the profile changes under it, and the view types set back once at
    the next login.
  - That `BAGANATOR_CURRENT_PROFILE` written by another addon is saved and read at the next
    load.
  - The game's sort with sort-on-open in the category view, and how 200% spacing looks.
  - That Baganator loads before LittleTurtle (it is in `OptionalDeps` now).
- **OpenMap's settings, the coordinates** (`Modules/MapMarks.lua`)
  - The two markers on a real second login of a new install.
  - `mod.RefreshLauncher()` called from outside, and the button's place in the turtle's bar.
  - OpenMap's giving back of the two coordinate settings as read from its code: when it starts
    to hold them (at its login, or when its map is first built), and that a refresh lets go.
  - How "places to explore" looks over hidden fog.
  - Pins really sent to a group, and where the two switches are in its menu (More > Sharing,
    by its `Map/Panel.lua`).
- **Shortest Path's guidance**
  - That `TrackerHost.SavePosition(0, 0)` and `SetLocked(true)` last through ForeverCore's
    reconcile at the next login, and how early they can be called.
  - What sits at the top left at the player's UI scale, and the column with another Forever
    addon installed.
  - `Settings.SetValue("ShortestPathForever_arrowLabel", "distance")` ("both" until
    2026-12-02), and that the label under the arrow then shows no time.
- **Questie's Journey bubble** (12.22.0, 2026-12-24, harness only): unseen that no "The Journey
  has been rebuilt!" comes at login or at the first opening of the world map, on a new install
  and after Questie's update, and that opening the Journey still starts its own hints.
  `/dump Questie.db.global.journeyHintsSeen` gives `entry = true`.
- **Spoken's voice pack notices** (3.15.0, 2026-12-20, harness only): unseen that the chat
  line stays away with `HidePackUpdates` written at PLAYER_LOGIN. Seeing it needs a guildmate
  or group member with a newer voice pack. `/dump SpokenEnv.Addon.db.profile.Contribute.HidePackUpdates`
  gives true.
- **Spoken's greeting question and slow reload warning** (3.17.0, 2026-12-28, harness only):
  unseen that neither window comes, on a new install and after Spoken's update. The question
  needs a voice pack with greetings, the warning two reloads in a row of over 5 seconds with
  20,000 voice files. `/dump SpokenEnv.Addon.db.global.SuggestedOptions` gives `barks = true`,
  `/dump SpokenEnv.Addon.db.global.SlowReload` has `hide = true`, and NPCs still greet in the
  game's own voices.
- **Spoken's settings**
  - That `VoiceOver.Addon.db.global` and the two module tables in the profile are the bound
    tables at LittleTurtle's PLAYER_LOGIN, and that LittleTurtle's comes before Spoken builds
    its frames.
  - The subtitles' real height and place against the layout and at other UI scales: the
    checks are under "The cast bar and Spoken's subtitles" in the layout's part of this file.
- **Game settings** (see "The game settings of 2026-12-02" in `bundled-data.md`)
  - Whether 128 sound channels needs a sound restart, whether `profanityFilter` survives a
    relog, where `pingMode` and the sound settings are kept (`GetCVarInfo` for them).
  - Mouse button 5: whether it has a default binding on Forever, and which key ping has.
  - The two soft-target settings are secure: not writable in combat. The pass does not run in
    combat.
  - OneForAll's node glow on a machine that is not the owner's: that it sparkles there now
    (fixed in the harness on 2026-12-02), and that `SoftTargetIconGameObject` is a setting the
    client has and takes.
- **Loot rolls** (`Modules/Layout.lua`)
  - That the roll frames are not protected: they are moved in combat. A "blocked" message
    means they are, and the hook then has to wait for combat to end.
  - `GroupLootContainer_Update` called from addon code out of combat.
  - The column's place over the player frame, and with three or four rolls up.
- **The tooltip's health bar**
  - That `SetAlpha(0)` lasts, at the mouse and in the corner, and through a unit frame's
    tooltip.
- **The first run, `/lt defaults`, `/lt reconcile`** (2026-12-02; open item 17)
  - That `LittleTurtleDB` really is empty at the first load of a new install, so that the
    account's mark comes out true, and that the owner's own data gives false.
  - A Questie profile of LittleTurtle's name filled in place: that Questie redraws with the
    values, and that the values written back by the switch survive AceDB's stripping.
  - A Baganator profile and an Edit Mode layout put back by the switch: both are written
    behind the addon's or the game's back (`BAGANATOR_CONFIG.Profiles[name]`, and
    `C_EditMode.SaveLayouts` from a restore). Both should show after a reload.
  - OpenMap's `unexploredOwn` cleared from outside: that its map follows at the next refresh.
  - The chat line for an update that is waiting, its length on one line of the chat frame, and
    the two extra lines at the top of a feature's page in the help window.
