# Testing

- What is here: how to run the harness, what its mock holds, what each of the eleven blocks
  covers, the mutation checks that were run, and CI.
- Moved here from `CLAUDE.md` on 2026-12-01. The wording is the old file's.
- The eleven lines, in order: `OPTIONS OK`, `KEYS OK`, `SNAPSHOT OK`, `AUTO OK`, `RESTORE OK`,
  `INTRO OK`, `MARKS OK`, `UPDATE OK`, `ADDONS OK`, `BUTTONS OK`, `PARTY OK`. `BUTTONS OK` is new
  on 2026-12-01.

```
pip install lupa
python3 tests/harness.py .
```

## The mock

- It loads the addon under Lua 5.1 against a mocked game.
- The mock keeps a world between sessions: saved bindings (the account's and a character's own, with
  the game's defaults behind them, which `LoadBindings` brings back, a list of binding commands for
  `GetBinding`, and the client's build for `GetBuildInfo`; `ops` records every load, bind, unbind
  and save in order, which is how "no set is left loaded" and "nothing saved in between" are
  checked), CVars per account and per character, Edit Mode layouts, OneForAll's data, which of
  Shortest Path Forever, QuestieDB, Questie and OpenMap are installed (none unless a test says so,
  which is why Map marks does nothing in the other blocks; and without `world.prompts` none of the
  other addons has a first-time window, which is why Other addons finds nothing to answer there: its
  mock OpenMap has both questions answered already) with Shortest Path's table, Questie's profile
  (its townsfolk pins, `nameplateEnabled`, and its `QuestieNameplate` module with
  `HideCurrentFrames`) and OpenMap's saved table (and its per-character one), each character's
  minimap tracking, and LittleTurtle's saved variables, which go through a plain-data copy as they
  would through their file.
- `login(name, options)` starts a new session on a character, which is how "the next login" and "a
  second character" are tested; `logout()` does what OneForAll does at logout (the live settings
  into the character's profile).
- `newVersion`, when a test sets it, is a function that changes LittleTurtle's data tables at every
  login from then on, after the files are loaded: a later version of the addon.
- `legacy()` strips the saved data down to what v1 and v2 left behind (no ledgers, nothing a record
  was made against), and `asV2`, used as `newVersion`, sets the data files back to v2's (from
  `ns.baseline`): the two together are a setup v2 made, whatever this version has added since.
- `helpPage(title)` opens the help window on a page, `reads(text, lines)` compares a page line by
  line, `pagesFit(what)` checks that every page fits the window.
- `readme` and `curseforge` hold `README.md` and the CurseForge description.
- Frames (since 2026-12-01, for the Minimap buttons module): a mock frame keeps its parent and
  children, its anchors (`SetPoint` read the way the game reads it, `GetPoint`), scale, alpha,
  strata and level with the two fixed flags (`SetParent` passes strata and level on unless they
  are fixed), its scripts (`GetScript`, `HookScript`; `Show` and `Hide` run `OnShow` and
  `OnHide`), and whether it is protected.
  - In combat the mock refuses to move, size, show or hide a protected frame, or one with a
    protected child, and lists it in `blocked`. `secure = true` stands for the frame's own
    secure code, which may.
  - `hooksecurefunc(object, method, hook)` works on a frame's method.
  - `minimapSetup(o)`, when a test sets it, runs at every login once the game has made the
    `Minimap` and before LittleTurtle loads. `minimapButton(name, parent, o)` makes a button as an
    addon does by hand, `iconLibrary()` makes LibDBIcon behind `LibStub`.
  - Without `minimapSetup` the minimap has no children but LittleTurtle's own two buttons, so in
    every other block the collector holds the party quest button and nothing else.
- Since 2026-12-02 (the settings of that day):
  - **Questie with profiles.** With `world.questieProfiles` set, Questie's settings object is
    AceDB's as Questie 12.17.0 carries it: `db.sv.profiles`, `db:GetCurrentProfile()`,
    `db:SetProfile(name)`, and `Questie:RefreshConfig()`.
    - The profile in use holds Questie's defaults (`world.questieProfileDefaults`); a profile
      that is left, and every profile at a login, holds only what differs.
    - A switch before `Questie.started` or in combat counts in `questieReloads` and raises an
      error: that is the reload of the UI. `questieReloadsEver` is never reset.
    - At every login Questie's migrations run on the profile in use, from its
      `migrationVersion` up to `questieMigration`, and write the play buttons, the focus
      buttons, super tracking and the width back. `questieMigrated` counts.
    - Without `world.questieProfiles` Questie has one plain profile and no such functions, as
      in every test before these. `questie.md`, "The Questie in the harness until then".
  - **The journey tracker** is made by the tests that need it (`ForeverCore.TrackerHost`): its
    `GetSettings` hands out a copy, so that only its own functions change anything.
  - **Shortest Path's arrow label** is a game Setting (`ShortestPathForever_arrowLabel`), with
    `arrowLabels` counting its callback. `spfDefaults` has no arrow label: a test gives
    Shortest Path one where it needs it.
  - **OpenMap**: `mod.RefreshLauncher()` (`openMapLaunchers`, `openMapButton`), its hold on
    the game's two map coordinates (`openMapHolds`, `openMapLetsGo` at logout), its two
    migration markers, and a new install without them and without `reopenView`
    (`world.openMapFresh`).
  - **The game's settings of 2026-12-02** start on LittleTurtle's own values in the mock world
    (`accountDefaults`, `charDefaults`), so that the counts of the older tests hold. Their own
    tests set the game's real defaults first.
  - **The tooltip's health bar** (`realStatusBar`, reset at every login), **Baganator**
    (`world.bags`, `bagsImport`, its welcome window) and **Spoken's modules** (made by a test's
    `promptsTweak`).
- The mock has two settings LittleTurtle does not set (`chatBubbles`, `lootUnderMouse`) for a later
  version to pick up, its `ConvertStringToLayoutInfo` gives a layout that depends on the text
  (`length`), and its OneForAll loads and saves the window's alpha with a profile.
- The blocks:

## The blocks

- `OPTIONS OK` (rewritten 2026-12-01 for the two pages): the main page and the sub-page row by
  row, with which rows are indented; every label and tooltip as the owner approved them; the
  README's Options section listing the same rows; where each setting is kept; which page each way
  in opens (the Change button: the sub-page); each child's parent and what is grey, after a tick
  on the page and after a flip from outside it (`/lt enable`, `disable`, `toggle`, `restore`,
  `/lt keybinds`, the question mark's right-click), each being one flip and one apply; a module
  that raises an error; and every fallback (no sub-page function, no parent and child rows,
  controls that return no row, no dropdown, no button, no header, no layout, nothing but
  checkboxes, no Settings at all), and modules the page does not list.
  - At its end, the tooltip at the mouse (`tooltip.md`): hooked once, also over any number of
    switches; hidden at the mouse and with no anchor, left to fade in either corner container;
    the switch from the page and by command; another tooltip untouched; nothing read but the
    anchor (a tooltip that raises on any other field); errors from `GetPoint` and `Hide` going
    nowhere; a client without `hooksecurefunc`, `GameTooltip` or `FadeOut`, and the hook found
    at the next switch-on; off over a relog; its help line; both docs.
  - The mock's `GameTooltip` has `FadeOut`, `GetPoint` (its `anchor`) and counts `fades` and
    `hides`. `login` gives it the game's own `FadeOut` back, as a new session would.
  - The Settings mock: `panel` is the main page, `subpanel` the sub-page; `opened` and `openedSub`
    count which was opened. A row has `SetParentInitializer`, `AddModifyPredicate` and
    `EvaluateModifyPredicates` as the game's has; `indented(e)` is true while its parent is on the
    same page. `e.grey` is what the row shows: it is only worked out again when the parent's
    setting says it changed, so a missing `NotifyUpdate` leaves it out of date, and the block
    compares it with what the predicate says now. A setting that is told to update from inside
    its own callback is an error. `noNesting = true` is a client without parent and child rows.
    `box(variable)` finds a row on either page, `pageButton(name)` a button, `tick(variable,
    value)` ticks as the page does.
  - The rename is tested in `ADDONS OK` (a character set up under the old names: nothing
    applied, nothing said, the saved data as it was; where the new names show; the docs).
- `KEYS OK`: on a player with the game's defaults: the key scheme as a whole map (the defaults with
  the keys on top), the list of changed keys, the dropdowns and `/lt keybinds bar1=...` (swap, the
  keys of the old layer back to what they were, the snapshot still holding the original keys, the
  defaults looked up once), a key bound by hand since (kept where LittleTurtle has no key,
  overwritten on a default key or one of its own), the class-following overrides, a second character
  on the account's bindings.
- `SNAPSHOT OK`: the keybindings of a player who has their own (`customise()`: default keys bound to
  something else, one of them to a macro, one a gamepad button; defaults unbound; keys on a macro, a
  spell, an item, another addon's button and another addon's command; a macro on one of
  LittleTurtle's keys; a command with three keys, and one of the player's keys for a command
  LittleTurtle moves).
  - The lookup of the defaults by itself (no trace, nothing saved in between, kept per build, looked
    up again after a patch or when the game does not say its build) and each way it can fail (the
    default set not loading, a key that does not come back, the player's set not loading, an empty
    result): an error, nothing bound, nothing kept.
  - The snapshot complete before the first key changes; the result (every default key LittleTurtle
    does not use on its default, every other key of the player's and of other addons as it was,
    LittleTurtle's keys on top) and the list of changed keys; a second apply, a patch and a modifier
    change leaving the snapshot alone, nothing of an old modifier layer left behind, and a key that
    is back on its snapshot action being the player's again; combat; each way of switching off
    putting back the changed keys and no others, with a key bound since left alone; keys that will
    not go back (a macro refused, a key that will not unbind) and an apply that misses keys; errors
    at the first key and at the save; the default set's name; missing functions (and the next login
    trying again once the client has them); a `SetBinding` that returns nothing; a character's own
    bindings beside the account's.
  - Then the two older kinds of backup: one from before 2026-11-30 (left alone at login, put back
    its own way, replaced by a real snapshot at the next apply, with errors at the lookup, while its
    keys are put back and at the save) and a snapshot of the full-reset version (left alone at
    login, switched off each way with and without the defaults known, in combat, with other
    modifiers, when the lookup fails, applied over by the command and by a dropdown, never saved,
    and with the character).
- `AUTO OK`: the first login (waiting for the world, the order, a backup per feature), a second
  apply leaving the backups alone, nothing at later logins, combat, a feature that errors or can't
  apply (not tried again while nothing has changed, tried again by itself once what it could not do
  without is there), waiting for Edit Mode, a second character, a character with its own bindings,
  the upgrade from version 1.
- `RESTORE OK`: each switch putting back the exact earlier values, fresh backups, combat,
  `/lt restore`, another character restoring at login, a restore that fails.
- `INTRO OK`: the help window opening once per character; every page's text line by line, as the
  owner agreed it, with other modifiers (the longest name on the extra bar) and on other classes;
  each status as a word on page 1 and a line on its own page; a long reason cut short; the Reload
  button only when needed; `/lt help`; the options button; every page fitting its window; and the
  docs: what left the window is in `README.md` (every game setting, a sentence per mechanic), the
  CurseForge description names what players notice, neither uses a long dash, and the window's short
  lists stand for settings that are really set. Since 2026-12-01 also: the tutorials are not set,
  neither file says they are off, and the README says they are left as the game has them.
- `MARKS OK`: Map marks.
  - All four parts with their backups and every target value, a second apply, a later login, the
    switch off and on, Shortest Path or QuestieDB missing (nothing changed, the status, applied at a
    later login), Questie missing and arriving later (its part set by itself at the next login, with
    one chat line), the tracking list not there yet, a second character, `/lt oneforall` and the
    profile switch back with Map marks on, missing `C_Minimap` functions, an error in one part,
    combat, an addon gone at restore, the reload cases, the help page.
  - All of that runs without OpenMap, which is the test that the feature is unchanged for players
    who do not have it.
  - The Nearby services button (2026-12-01), before those two: off through its Setting with
    backup and ledger, the tab untouched, a hand change left and named, `/lt mapmarks`, the
    switch, a button that was off already, a table without the key, a second character, every
    way the Setting can be missing or fail (written, reload asked for, both ways), and the
    page at its fullest with every line of the list. The records of v1, v2 and the v3 betas
    are in `UPDATE OK`.
    - The mock: the Setting `ShortestPathForever_nearbyMapButton` (`spfButtonSetting`,
      `spfButtonError`), `mapButton` (shown or not) and `mapButtonRefreshes`.
  - Low-level quests (2026-12-01), before that: both settings with backup and ledger, hand
    changes left and named on the help page, `/lt mapmarks`, the switch, a player with a level
    range or with both on already, a second character, Questie starting (told once it has
    started, also after a fight, also when switched off meanwhile, never when it does not
    start), each of Questie's two functions missing or raising an error, a Questie without the
    setting, a client without the tracking kind, a profile that cannot be written.
    - The records of v1, v2 and the v3 betas getting both are in `UPDATE OK`, after the
      nameplate icons: each version, a second character, a player's own range, and a later
      version that drops them again.
    - The mock: `questieAvailable` (Questie's two functions; `levelResets`, `levelDraws`,
      `levelAttempts`, `levelDrawn`, `levelError`).
  - Quest icons on top (2026-12-01), at the end of the block: which frames are raised and to
    which levels, the fixed flag, the hook installed once, the arrow at several levels and none,
    the map opening with the arrow moved, the switch off (three ways, and in combat) and on, a
    later login, a second character, the feature needing something, OpenMap's hook before and
    after ours, Questie starting (and never getting there, and without timers), each missing
    piece, and errors inside the hook and inside Questie's own function.
    - The mock: `questieMap.utils.SetDrawOrder` (Questie's levels, with 12.21.0's base),
      `questieSetBase(level, manual)` (12.21.0's `SetWorldMapIconBaseFrameLevel`, as OpenMap
      0.8.19.2 calls it), `questIcon(o)` makes `QuestieFrame<n>`, `arrowAt(level)` puts the
      arrow's pin on `WorldMapFrame`, which is closed at login; `drawOrders` and `arrowLooks`
      count.
  - All of that also asserts that OneForAll's entrance switch (`lmDungeons`) is never touched.
  - Then the same ground again with OpenMap installed: its six targets with their backup (a value
    that already matched not saved, the text "show" saved as a text and surviving the
    saved-variables copy), OneForAll's entrances off with their backup under the profile in use, a
    second apply, a later login, the switch off and on, a second character (also on another
    OneForAll profile, and one whose OpenMap entrances the player has switched off since), OpenMap
    absent or half there, OpenMap arriving after the setup (its part set by itself at the next
    login, with the help page saying that it follows at the next login until the pass has run; or by
    `/lt mapmarks`; or by the next character, which then also switches the entrances off in a
    profile it otherwise leaves alone), every way of telling it or failing to (not built yet,
    switched off, standing back, a refresh that raises an error, each piece of its namespace
    missing), a setting it does not have (among them its entrance switch: OneForAll's then stay), an
    error in its part (which switches nothing off in OneForAll, and gives the entrances back when it
    happens on a later apply), combat, OpenMap gone at restore, OpenMap disabled after the setup
    (the pass after the next login gives the entrances back to OneForAll, the page says nobody draws
    them until then, `/lt mapmarks` and `/lt oneforall` do the same at once, OpenMap returning and
    getting them again), OpenMap's own entrances or its whole map switched off by the player,
    `/lt oneforall` and the profile switch back with OpenMap there, an account on which the first
    version of the part was applied (`icons = false` with `true` in its backup: nothing by itself,
    `/lt mapmarks` moves to the new targets, the first backup stays and restores), a character's own
    choice for unexplored areas (left alone, mentioned on the first and on a second character, not
    mentioned when it hides them too or is not in force), OneForAll absent or gone, the help page in
    its states and that it fits its window in six of them, the switch's tooltip.
  - The mock of OpenMap is the surface the feature uses and no more: `OpenMapDB.worldmap`,
    `OpenMapCharDB.worldmap` (per character, with the own choice for unexplored areas as OpenMap
    reads it), `OpenMap:GetModule("worldmap")` with `db`, `char`, `enabled` and `Refresh()`,
    `OpenMap.MapStitch.IsBuilt()`, and `C_AddOns.IsAddOnLoaded("OpenMap")`.
  - The mock of OneForAll's getter has its three landmark defaults.
  - Questie's nameplate icons (2026-12-01): off with OneForAll's quest marks, with their backup,
    their place in the ledger and Questie's own function called once; left alone where OneForAll
    draws none; following by themselves when OneForAll's are switched on or off later; off before
    LittleTurtle; switched back on by hand (kept, named on the help page, set again by
    `/lt mapmarks`); the profile switch both ways, judged and not forced; a second character on a
    profile without quest marks; Questie's function missing, raising an error, or its loader failing
    (no error, no reload); a setting that can't be written; a Questie without the setting; OneForAll
    without its getter, or gone.
  - The help page in every state above, as whole pages, and the worst there is for it.
- `UPDATE OK`: keeping up to date.
  - At its end, the swing timer (2026-12-01): the bundled layout text and v2's are decoded, and
    exactly three settings differ (the three swing bars' visibility, 0 to 1), with the NUL in
    place; then the layout's update path with those two real texts: a new install, a beta
    install untouched (replaced once, one line, a second character silent) and edited (left,
    the help page, `/lt layout`), a v2 install untouched and edited, a character on another
    layout, the switch off; and the help page's line. 8 rules broken on purpose, all caught.
  - The mock's layout has `sum` beside `length` since then: two texts of the same length are
    different layouts.
  - Signatures and what a ledger holds after a first login.
  - Then for each of the five features a later version of its data (`newVersion`): brought up to
    date at the next login without a command, with one chat line, the help window shut, once; a
    thing the player changed left alone, remembered, named on the feature's page and mentioned once;
    a new thing saved first and set; a thing no longer set given back when untouched and left when
    changed, its backup gone either way; `/lt <feature>` still setting all of it; the switch
    afterwards still returning to before LittleTurtle; a second character after the update.
  - Game settings also: a switched-off feature untouched, the revision, a setting the game gets
    later.
  - Layout also: an edited layout kept and "a newer layout is available", an edit against a position
    a hair off, a character on another layout staying there, a deleted layout not put back, waiting
    for Edit Mode and giving up, a first apply that gave up tried again, a client with the game's
    own layout text, a game that adds to a layout when it saves it.
  - OneForAll also: what OneForAll added and what the player changed left, a character on another
    profile, a deleted profile.
  - Keybindings also: the same keys as a first apply of the later version, only the changed keys
    bound and one save, the snapshot and `touched` still true, a key new to the scheme taking what
    the player had on it as its snapshot entry, modifiers changed from a character with other
    bindings, a character's own bindings, combat, an update that fails (the saved keys in force
    again, nothing written down, said once, not tried at every login, tried at the next change or on
    command), a key the game refuses, no lookup of the defaults after a patch.
  - Map marks also: every part with a changed, a new and a dropped setting, a filter choice not
    cleared, the longest help page still fitting, OpenMap's entrances switched off by the player and
    on again, its whole map off and on, another OneForAll profile, what it needs arriving and
    leaving, Shortest Path's part failing, another part failing, combat, the tracking finishing
    after the pass.
  - Records of v2 (nothing changed or said, everything adopted, a later version followed from there,
    hand changes left without a word, a new character logging in first) and of v1 (nothing applied
    again, no default key put back and no lookup, OpenMap's part and OneForAll's entrances brought
    in, a later scheme followed in v1's way, the switch still returning everything), a full-reset
    snapshot left alone, a step that failed under an earlier version tried once.
  - All five at once (order, not forced, one line; some switched off; one failing), a ledger not
    saved when the apply failed, another feature not saving a half ledger, and every help page still
    fitting its window with a great deal left to the player.
  - Records of v1 and v2 against the frozen baseline (2026-12-01): its signature; each feature's
    `baseline` equal to what an apply of v2's data writes into a ledger; a later version of all five
    features met by a v2 record and by a record with a ledger, ending in exactly the same place,
    untouched and with things changed by hand (a new thing saved and set, a thing as v2 left it
    following, a hand change left without a word, a dropped thing given back or left); a character
    on its own bindings; a new character logging in first; v1 at its first login; the modifiers
    changed meanwhile; no baseline where v1 and v2 left no record; a feature without a baseline.
  - The power bars and Questie's nameplate icons arriving on v2 and v1 records without a command,
    with one line, also in combat and for a second character.
  - The tutorials (2026-12-01), which v1, v2 and v3-beta1 switched off and this version leaves
    alone. `asBeta` is the beta's data, `written(fn)` counts the settings written while `fn` runs.
    - For a v2 and a beta character: both settings back on after the pass, without a command, one
      line, the help window shut, once; nothing of them left in a ledger or a backup; afterwards not
      written by a login, `/lt settings` or the switch either way.
    - One switched back on by hand: not written, the other given back. Off before LittleTurtle:
      stays off, also when the feature is switched off.
    - A beta character with nothing to give back hears nothing. v2 then the beta then this version.
    - v1, untouched and with a hand change.
    - A new character first on a v2 account, the beta's second character, a character new to
      LittleTurtle with tutorials on or off, a feature that is switched off.
    - One of the two settings kept per character instead of with the account.
  - And the worst case for the help window: every feature not up to date with a long reason, on top
    of a great deal left to the player.
- `ADDONS OK`: the Other addons feature (2026-12-01).
  - With `world.prompts` set, the mock's other addons behave at login as the real ones do by their
    source (`promptsEarly`, `promptsLate`, `promptsLogin`, `promptsWorld`; Forever Fishing with its
    fishing bar and sound mix), `shown` counts what the player was shown, `runTimers(upTo)` runs
    only the timers due by then, and the realm's name is nil before PLAYER_LOGIN.
  - The block covers: what a new player met without the feature; a new install's first login (every
    value, backup and ledger entry, what is written at the load, at the login and in the pass,
    either order of the PLAYER_LOGIN handlers, the chat line, the page); later logins and a second
    character; OneForAll's news; a player who had answered everything, and changes by hand
    afterwards; `/lt addons`; the switch in every case; Questie starting or in combat; the fishing
    levels; addons arriving or updating, a later version of the data, an account v2 set up; every
    piece of an addon missing or raising an error; the page's states and its worst case; Map marks'
    quest line; the early phase; the `.toc`; the docs.
  - Questie's tracker (2026-12-01). The mock: `trackerDefaults` in Questie's profile,
    `trackerShows` (what the tracker was last drawn with; first at the end of Questie's
    start-up), `questieTracker.Update` counted in `trackerUpdates`, with `trackerError`,
    `trackerEarly` and `trackerInCombat`.
    - The seven values with their backup and ledger entries; written at PLAYER_LOGIN and not
      before; the first draw with them and no call; nothing else of the tracker written.
    - A beta record (the data without the tracker, as `newVersion`): set at the next login, one
      line, the help window shut, once; its second character first; a player with sizes of their
      own (nothing written or said). A v2 account. A player who had answered everything.
    - One size chosen before LittleTurtle; hand changes afterwards (also back to Questie's
      default) left, remembered, named on the page; `/lt addons`; the switch, value by value;
      switched on in mid-session.
    - `Update` missing, raising an error, the loader failing: no error, no reload, the page as
      usual. Questie still starting. Combat. Questie missing, arriving, gone at the switch. A
      Questie without a key, or with a value of another kind. A later version of the data.
    - The width, as a setting added to a group an install already has (the data of v3-beta2 as
      `newVersion`): written at the next PLAYER_LOGIN, saved, in the ledger, one line, once; a
      dragged size (`TrackerWidth`, `TrackerHeight`) never written; a width of the player's
      own left, set by `/lt addons`, given back by the switch; changed back to 0.20 afterwards.
    - The height, the same way one release later (the data of v3-beta3 as `newVersion`): written
      at the next PLAYER_LOGIN, saved, in the ledger, one line, once; the second character; the
      width's and the sizes' backups as they were; a dragged size never written, at login, at
      `/lt addons` and at the switch; a height of the player's own left, set by `/lt addons`,
      given back by the switch; changed back to 0.50 afterwards; a Questie without the key. A
      v3-beta2 record gets the width and the height together.
    - A changed target (2026-12-01, the height from 0.66 to 0.60; the data of v3-beta4 as
      `newVersion`): moved at PLAYER_LOGIN with one line, once; the ledger on the new value and
      the backup still Questie's own; a second character; a height changed by hand (three
      values) left and taken as the player's; `/lt addons` over it; 0.60 set by hand; a dragged
      size; the feature switched off; the README's sum.
- `BUTTONS OK`: the Minimap buttons module (2026-12-01).
  - The default place (2026-12-01): 247, not saved; that neither button touches the Group
    Finder eye on a minimap 198 wide, and that 225, 215 and 245 would; the eye's entry in the
    bundled layout; a saved 215 and a carried-over 215 following the default; six dragged
    angles staying, 214.99 among them; a drag after the update kept. 7 rules broken on
    purpose, all caught.
  - The mock world (`standard()`): Questie, Spoken and Forever Fishing through LibDBIcon,
    OpenMap's and OneForAll's own buttons, eight of the game's minimap parts, five pins and
    arrows, an unnamed frame, frames that are no buttons by kind or size, a button on `UIParent`.
    `home` holds every one as it was before LittleTurtle loaded; `asBefore()` compares.
  - What is collected and what is not, with each skip rule and each size limit by itself.
  - Layout and order: one row of six, a second row, capitals ignored, another scale, another
    anchor, hooks made once.
  - Open and close: the click, the tooltip in both states, Escape, the four directions, a
    scaled minimap, the five seconds with the mouse over the bar or the turtle, `autoClose = 0`.
  - The right-click opening the options.
  - Switched off: everything as before, the turtle staying, nothing collected by a timer, an
    addon's load or a new LibDBIcon button; on again; the next login; the turtle unticked.
  - Pull-backs: LibDBIcon's refresh, a re-parent with a second anchor, another part of the
    minimap, strata, level and scale, fixed again, a pull-back two seconds after login, drag
    scripts, a button moved to another frame or to none, and back.
  - Fixed strata and level; a "show on mouseover" button; buttons that come later (the
    callback, an addon's load, the bar opening, the tooltip, the three timers); hidden buttons.
  - Protected buttons and combat: never collected, a login in combat, a held button that
    becomes protected (nothing in `blocked`, let go after combat, the bar not opened or closed
    meanwhile, the switch in combat).
  - Another collector: OneForAll's setting and its button, the profile switching it off, five
    addons, Leatrix Plus's setting; the tooltip, the page, `/lt buttons`.
  - Misbehaving buttons (a method that raises an error, one at a time), a broken or missing
    LibDBIcon in ten ways, a client without `hooksecurefunc`, `C_Timer`, the tooltip,
    `UISpecialFrames`, the backdrop template or the `Minimap`.
  - The turtle's drag and what is saved; existing players' saved angle and switches; the party
    quest button's icon, clicks, dimming and hiding in the bar and on the rim.
  - The options, `/lt buttons`, the help page in each state, the data file, the README, the
    CurseForge description (its About section last), the `.toc`.
- `PARTY OK`: party quest sharing.
  - Since 2026-12-01 its button is `LittleTurtlePartyQuestButton`, and by default it is in the
    turtle's bar: everything below runs with it there, and the block then repeats the clicks with
    it on the rim.
  - The Share button and the left-click as before.
  - The right-click (2026-12-01): sharing off and on through the module's saved switch, the options
    checkbox agreeing, one chat line each way, the button staying and dimmed, the tooltip in both
    states and redrawn after a click, no Share button and a left-click and `/lt share` that only say
    so while it is off, the checkbox and `/lt toggle` moving the button, "Minimap button" hiding it
    on or off, the other option not dimming it, the next login and another character, no button made
    while it is unticked.
  - Only the quests for this area (2026-12-01): a log of five headers (two zones, a class, a
    dungeon, professions) against the zone text, the map's quests, a city and a cave under a
    zone, the continent's map, a looping map chain; nothing for the area and the party having
    it all, each with its line; the option off, over a relog, in the tooltip and on the help
    page; an accepted quest not limited; and a client that can't tell (no zone text and no
    map, an empty text, headers without names, no headers, functions that raise or return
    odd things): all offered, or what is left used. 14 rules broken on purpose: 13 caught, and
    one guard that the outer `pcall` covers.
  - The art beside each help page's title (2026-12-01): the question mark on its page, the
    turtle on the eight others and after paging back, the atlas where the client has it and
    cleared on the next page, a lookup that returns nothing or raises.
  - It stays the last line.
- Added to the blocks with the settings of 2026-12-02:
  - `OPTIONS OK`: the health bar's row and tooltip; the bar's alpha at the load, on a tick and
    an untick, with the tooltip switch off, unticked over a relog (not touched), on a client
    with only `GameTooltip.StatusBar`, without the bar, and with a bar that can't be set.
  - `KEYS OK` and `SNAPSHOT OK`: mouse button 5 in the scheme and among the touched keys. The
    ping key's own test is in `ADDONS OK`, beside the game settings.
  - `INTRO OK`: the Keybindings page's new lines; at its end the loot rolls: the column in the
    data file, the hook at login, each roll by its slot (with a gap), in combat, LittleTurtle's
    own call waiting for combat, another layout, a tweaked LittleTurtle layout, odd entries,
    off and on, off at login, and a client without the function, the list or the hook.
  - `MARKS OK`: OpenMap's thirteen settings in every list and backup of the older tests; at its
    end a new OpenMap install (`reopenView`, the minimap button, the two markers over a second
    login), the game's coordinates (OpenMap's hold, a map not built, no OpenMap, a missing
    setting, hand changes, the switch, a second character, a v2 record), Shortest Path's
    guidance (through the tracker's own functions only, a dragged place, each missing piece),
    and what the README and the CurseForge description say of the pins.
  - `ADDONS OK`, at its end:
    - Baganator's profile: the JSON text, the first import, a second character, the player's
      own profile, the welcome window, the switch, `/lt addons`, each failure.
    - Questie's profile, against a Questie with profiles: a new install step by step (nothing
      before Questie has started, one line in chat, the profile value by value, the migration
      number), the second and third login, a second character, an update with a hand change,
      `/lt addons`, a character moved to another profile, off and on, a profile that is gone,
      the player's own profile of that name, 12.16.0, a slow Questie, a session that ended
      early, combat at either moment, off while Questie is starting, a refused switch, broken
      pieces, Map marks alone and joined later, quest icons on top and the low-level quests
      after a switch, a v3 beta's record, v2's record with and without hand changes, and the
      whole setup with one line in chat per feature.
    - Spoken's six settings: scopes, the moment, hand changes, dragged subtitles, `/lt
      addons`, the switch, missing modules, failing setters.
    - The twelve game settings from the game's defaults, the ping key, and Forever Fishing's
      mix at a first login, at an update and at switching off.

## What it proves, and the mutation checks

- It is a mock: it proves logic and syntax, not that the real API behaves the same.
- Extend it when adding modules.
- When the on-by-default flow was written, 91 rules were broken on purpose, one at a time in a
  scratch copy (a backup overwritten, an apply in combat, a retry at login, a missing guard, ...),
  to confirm that the harness fails for each.
- The same was done for Map marks with 33 (the precondition dropped, a backup overwritten, a part
  not put back, a second character setting the account's parts again, the call from the OneForAll
  feature removed, the tracking set in combat, a missing guard, a wrong target, ...): 32 failed the
  harness, and the one that passed can't be seen from outside (overwriting a boolean backup with the
  same boolean).
- And for the keybindings' save, reset, apply with 33 (a later apply overwriting the snapshot, no
  reset, the snapshot taken after the reset or without one of its two sources, a restore that leaves
  an unbound default or skips the reset, the snapshot dropped after a restore that was not exact, an
  old backup read as a snapshot or restored with a reset, the self-cast modifier read too late,
  ...): all 33 failed.
- And for OpenMap's part of Map marks with 31 (the backup table replaced, a value not saved, a
  second character setting it again, the part left out of the restore, an absent OpenMap recorded or
  raising an error, OpenMap never told, told before its map is built, told without the error trap,
  no reload asked, a wrong target or key, ...): 30 failed, and the one that passed is the same
  boolean case as in Map marks' own run.
- And for the keybindings' default keys only with 43 (no default pass, a default pass that only
  fills unbound keys or also clears the others, the default set left loaded, the lookup not loading
  the player's set again or saving in between, the kept defaults unused or blind to the build, a
  difference after the lookup not noticed, old modifier layers not undone, the snapshot overwritten
  or taken too late, changed keys not written down or written down before the save, switching off
  putting the whole snapshot back or only binding, the snapshot dropped after an incomplete restore,
  a full-reset snapshot restored with a reset or with nothing counted as changed, an old backup read
  as a snapshot, ...): 42 failed at the first run; the one that passed (the read-back after
  switching off skipping keys that had nothing) got a test, a key that will not unbind, and fails
  now.
- And for the entrances from OpenMap and the hidden unexplored areas with 45 (the old target for
  `icons`, `unexplored` not set or set to another value, the wrong OneForAll key, the key set
  without OpenMap or never, not given back when OpenMap is gone, its backup kept or overwritten, a
  text saved or compared as a switch, the character's own choice written or not mentioned,
  OneForAll's part before OpenMap's, the call from the OneForAll feature removed, a failed or unset
  OpenMap part or one with its map switched off counting as drawing, a part left out of the restore,
  the help page's lines, a longer help line, ...): 44 failed, and the one that passed is again a
  boolean backup overwritten with the same boolean.
- And for keeping up to date with 114 (a data change, a revision or changed surroundings not
  noticed; an update forced, not written down, looping, run or forgotten in combat, opening the help
  window, saying a line per feature or none; the player's change overwritten or forgotten; an old
  record applied again or never adopted; a backup overwritten or not taken; a dropped thing always
  or never given back; a ledger saved after a failed apply, or half of one from another feature; an
  edited layout replaced, an untouched one not; a character switched back to the layout or the
  profile; the tracking, a part or a filter choice set in full; OpenMap, Questie or another profile
  not noticed; the entrances not given back; the keys not saved, half a scheme left in force,
  `touched` or the snapshot wrong, a v1 setup given the default keys, the defaults looked up after a
  patch, a help page too long for its window, ...): 107 failed at the first run.
- The seven that passed got tests and fail now: the help window opening for an update on a character
  that was never shown it, the player's changes announced when only the surroundings had changed,
  the three places where a forced apply should forget what the player had taken over, a full apply
  writing down the target of a key the game had refused, and the layout measured as it was sent to
  the game instead of as the game gave it back.
- The script is not in the repository; it copied the addon, replaced one piece of text and ran the
  harness.
- And for the round of 2026-12-01 (the baseline for v1 and v2 records, the power bars, Questie's
  nameplate icons, the minimap button's right-click, the rewritten help window) with 123 (adoption
  taking everything that differs as the player's again, a new thing left or a hand change set, the
  baseline used where no v1 or v2 record is, a part of a baseline missing or taken from today's
  data, the baseline file edited; the nameplate line with a wrong key or target, set without
  OneForAll's quest marks or never, not given back, no backup, forced, the icons not taken down, a
  reload asked, not restored; the right-click opening the options, not saved, silent, the button
  hidden or not dimmed while off, a left-click that still shares, no button at login; a page with
  its status dropped, a list not cut, the modifiers ignored, the extra bar named after the class, a
  setting gone from the README, ...): 115 failed at the first run.
- Of the eight that passed, four got tests and fail now (the baseline asked about for a feature that
  was only switched off and on, the keys' baseline worked out with today's modifiers, a hand change
  to Questie's nameplate icons not named on the help page, the button dimmed by the wrong option),
  and four can't be seen in the mock (the layout's baseline measured without its name and type,
  default keys in the baseline of a v1 backup, a guard that an error trap repeats, and a mutation
  that changed nothing).
- And for the Other addons feature with 102 (a prompt answered at the wrong moment, the early phase
  missing or run while switched off, a question answered over the player's own, a backup overwritten
  or not taken, a thing put back whatever it holds or by halves, the news not kept quiet or never
  given back, Questie written while starting or in combat, a fishing level louder than the player's
  or guessed from a muted variable, its reset not noticed, a missing guard, the sharing not
  disclosed, Baganator read, QuestieTrace dropped from the `.toc`, ...): 97 failed at the first run,
  and the five that passed got tests and fail now (Spoken's invitation hidden again after the player
  showed it, no record for the character without Spoken, the news still quiet after a restore, a
  level rounded up, OpenMap's news counted for the chat line).

- And for the tutorials (2026-12-01) with 30 (a tutorial line back in the data, a line taken out of
  the baseline, a dropped thing always or never given back, the baseline not asked, the backup
  kept, a give-back without a backup, the account's or the character's things not let go, the
  tutorials let go only with or only without a ledger, written whatever they hold, a restore or an
  apply that writes them, a second chat line, the `off` line or the page's sentence back, the
  README's lines, ...): all 30 failed.

- And for Questie's tracker (2026-12-01) with 52 (a prompt at the load or in the pass, not a
  setting, per character, no redraw or a redraw while starting, in combat, untrapped, with a
  reload asked, through another module; `open` without "not set before" or always; a wrong
  default, value, key or id; a value dropped or added in the data, ...): 48 failed at the first
  run.
  - Two of the four that passed got tests and fail now: the play buttons written at the load,
    and a key Questie does not have made by `/lt addons`.
- And for the tracker's width (2026-12-01) with 5 (the thing taken out, a wrong default, another
  value in the data, `TrackerWidth` written with it, `open` without "not set before"): all 5
  failed.
- And for the tracker's height (2026-12-01) with the same 5 (`TrackerHeight` for
  `TrackerWidth`): all 5 failed.
  - Two can't be seen: the check that `Update` is a function (the error trap repeats it), and
    a thing in the code with no line in the data file (it does nothing).

- And for the Minimap buttons module (2026-12-01) with 276 (something not written down or not
  given back, a step into the bar left out, a hook that does not note or does not put back, a
  button let go or taken wrongly, each skip rule and size limit, a look left out, a timer or
  an event left out, the combat guards, the bar's direction, scale and closing, the turtle's
  clicks and tooltip, each way of standing back, the old angle, each error trap, the question
  mark's art, name and place, each value of the data file, ...): 243 failed at the first run.
  - Of the 33 that passed, 20 got tests and fail now: a release without clearing the anchors, a
    button not made solid when it is taken, capitals in the order, the bar sized in combat, a
    button given no parent on a client without `MinimapBackdrop`, a cleared anchor not
    forgotten or not put back, hooks made twice, the gap left after a protected button was let
    go at a look, a fixed flag set meanwhile not remembered, an anchor not checked at a look,
    LibDBIcon's word not taken for a button, width and height limits apart, a broken old
    angle saved, the open help window not following the switch, `/lt buttons` not looking
    first, the two traps around the game's addon list and `hooksecurefunc`, and a button that
    was let go still made solid when shown.
  - 9 showed code that did nothing, which was taken out: three checks that an error trap
    repeats, two "is the module on" checks in timers (a scan then only lets go), a second
    "close the bar" after everything is released, a second "is it collecting" on opening, a
    "not already held" check on children of the minimap, and the skip word "Ping" (covered by
    "Pin").
  - 4 can't be seen: the strata set by hand that `SetParent` also passes on, an anchor
    replaced or added under the same point name, an extra scan, and the turtle made in
    `OnEnable` (it matters only when the game runs the module's switch-on before its login
    handler, an order the mock does not fix).
- And for the options pages of 2026-12-01 with 38 (the two guards against a second flip, the
  refresh left out of the switch or of `/lt <feature>`, a child without its predicate or with a
  wrong one, the turtle pair the other way round, the question mark's row under sharing, either
  page opened by the wrong way in, the sub-page made without its button or its dropdowns or with
  the function unchecked, the dropdowns on the wrong page or without their parent, a flat label
  missing, a header tooltip dropped, the Debug row back, the sub-page registered as an addon
  category, the title in the signature, the dropdown labels taken from the section labels or the
  section labels edited, an old title, the OpenMap sentence gone from the tooltip, `/lt list`
  without titles, a module the page does not list dropped, ...): 37 failed at the first run.
- The one that passed got a test and fails now: a label of the old page left in the README's
  Options section.
- And for the tooltip module (2026-12-01) with 11 (no corner test, no switch, no `pcall`, hooked
  twice, any tooltip, an anchor without a frame taken as the corner, off by default, a read of
  the tooltip's text, three guards removed): 9 failed. The two that passed are guards the
  `pcall` covers anyway (`GetPoint` missing, `FadeOut` missing): the outcome is the same.
- And for the Nearby services button of 2026-12-01 with 20: 17 failed at the first run. Two
  of the three that passed got a test and fail now (the button written back although it is
  what it was already, a Setting that takes the call and writes nothing). The third is the
  check that the Setting exists before it is set, which the mock cannot tell from the error
  trap around the call; it was there for the level already and stays.
- And for the low-level quests of 2026-12-01 with 27: 23 failed at the first run. The four
  that passed got a test and fail now (the second function still called after the first raised
  an error, no waiting for a starting Questie once there is nothing left to hook, the combat
  event left registered, a module that is not a table).
- And for the quest icons on top of 2026-12-01 with 34: 23 failed at the first run. Of the
  eleven that passed, five were guards that did nothing and were taken out (a second "already
  hooked" check, a `hooksecurefunc` type check in front of its `pcall`, the lowering in
  `Restore` as well as in `OnDisable`, an error trap around a call that traps everything
  itself, a stricter end of the frame walk); six got a test and fail now (off in combat, one
  icon Questie cannot draw, Questie's function not run when the map opens while off, the second
  look after the map opens, the lowest of several arrow pins, the open help page following).
- And for the settings of 2026-12-02, after the review, with 91 (see the next section): 88
  failed. The three that passed can't be seen from outside:
  - Switching Map marks off writes a coordinate back although the player changed it: the
    setting has two values, and the only other one is what was saved.
  - The loot roll hook put in with the feature off, and its test for the feature being on
    dropped: each covers the other, and with the feature off the ledger that says "the
    LittleTurtle layout is LittleTurtle's" is gone as well.

## The settings of 2026-12-02: the review

- Three builds of the owner's list were interrupted and finished by another tool, which
  combined them in one branch. The harness passed. The review of 2026-12-02 read the whole
  change against the list and the sources, and found the tests thin where that tool had
  written them: mostly one scenario per part, assertions without a message, and a mock
  arranged so that the new code had nothing to do.
- **What the tests had hidden:**
  - Every older test ran with a Questie without profiles, and the new profile had some sixty
    lines of its own. With a Questie as it really is (it is still starting at every pass):
    the feature looked stale at every login, gave up for good after a minute, said two lines
    on a new install, and left "Follows at your next login: Questie's objective question" on
    the help page for ever. v2's townsfolk stayed off in the profile the character left.
  - The mock world had each of the twelve new game settings on LittleTurtle's value already,
    so none was ever set, saved or put back in a test.
  - The mock's Questie did not strip a profile it left, did not migrate, and its `SetProfile`
    only asserted, inside the `pcall` around it: a switch before Questie had started could not
    fail the harness.
- **What was wrong without a test noticing:** a menu of OpenMap's that does not exist ("Pins
  and quill"), the Map marks tooltip that no longer said what the feature does, a gamepad test
  on a function that is not in the client source (`InputUtil`), the tooltip's health bar tied
  to another switch, the owner's sentence on the Keybindings page replaced, "BUTTON5" on a
  help page, the try-again hint of the Map marks page folded into "and 4 more", and README
  sentences kept only so that old assertions still matched.
- **What was added:** the tests named in the blocks above for the profile, Spoken, the twelve
  game settings, the coordinates, the guidance, the loot rolls and the health bar, each with
  new installs, v2 and beta records, hand changes, the switch and missing pieces.
- **The mutation run**, in two passes:
  - The first, of 86 rules: 76 failed. Of the ten that passed, four got a test and fail now
    (the switch-off while Questie is starting, `reopenView` on a new OpenMap, its minimap
    button, the ping key's old key), one more after a second look (a key that must not be
    bundled, now pinned by comparing the data file), two were code that did nothing and went
    (a second "tell Questie", a second source for the coordinates' backup), and three are the
    ones named above.
  - The second, of 91 with the rules added in between: 88 failed.
  - Among them, each failing the harness: the profile switched before Questie has started
    (either of its two gates removed needs the other; both removed fails), `migrationVersion`
    not copied, an existing profile managed or written over, OpenMap's marker not written,
    the coordinates written over OpenMap's hold or before its part, the tracker's place or
    lock written into its settings table, Baganator imported over a profile that is there.

## The first run, `/lt defaults`, updates that are waiting, `/lt reconcile` (2026-12-02)

- **Helpers.** `older(...)` marks the saved data as an account an earlier version set up (the
  first-run marks false), for a test whose world stands for such an account; `legacy()` does
  the same for v1 and v2 and strips the notes of `seen` and `missed`. `identical` reports the
  caller's line.
- **Existing cases.** The cases about v1, v2 and beta records run with their expectations as
  they were for the first-run rule. Where a case's world stood for an earlier version without
  holding a record of it (a beta's own first login, "a player who had the addons before this
  feature", the owner's hand-made Baganator profile), `older()` says so now. Cases that were
  about a new install with something of the player's in place were split: the old expectation
  stays under `older()`, and a first-run twin was added. Two comparisons of a v2 record with a
  record of this version leave out the first-run marks and what a first run writes down of the
  other addons' answers.
- **What the chat line changed.** Where an update comes across a hand change and has another
  value for it, the expected line is now the one that prompts `/lt reconcile`; eleven
  expectations moved, for records of this version and of v2 alike. The case "a v2 install with
  hand changes" used to expect no line: it expects one, for the layout only, because the
  bundled layout is no longer v2's. The values a v2 player changed that today's data sets as
  v2 did claim nothing, which the same case asserts.
- **New, at the end of `ADDONS OK` ("The first run")**: a player who had every addon set their
  own way and every question answered: after the first login everything is LittleTurtle's,
  each previous value is in the backup, the ledger has what was written and what was found in
  place, one chat line; a later login writes nothing; hand changes after it are left, also of
  a thing found in place; a second character; off (every previous value back) and on again;
  the sharing exception in each state (never asked, yes, no) for OpenMap and for QuestieTrace,
  with the page's line, `/lt addons`, `/lt defaults`, and with `ns.keepEarlierNo` false; the
  same player on an earlier version's account; the marks themselves from saved data without
  marks.
- **Beside the profiles there**: a Questie profile of LittleTurtle's name (filled, saved, a
  later login, an update, off, a character already on it, `/lt defaults` on an earlier
  version's account); a Baganator profile of that name (imported over, saved whole, a second
  character, `/lt defaults`, off, a failed import); the whole setup over a player's own (a
  layout and a OneForAll profile of that name, OpenMap, Shortest Path, Questie, the tracking, a
  character's own unexplored choice), compared value by value with what was there before
  after everything is switched off; a new character on an earlier version's account.
- **`/lt defaults`**: after hand changes in every feature and each addon; a feature that is
  off; combat; the one line; the backups; a second character; everything off afterwards.
- **In `UPDATE OK` ("An update that is waiting, and /lt reconcile")**: told once, not at the
  next login, again by a later update; an update of untouched values only; combat; nothing to
  reconcile; another hand change with an unchanged target survives; `/lt defaults` and
  `/lt <feature>` afterwards; the switch; a beta's ledger; the layout; OneForAll's values and a
  character on its own profile. In `ADDONS OK`: Questie's profile and a character on its own,
  Baganator, a prompt's value, the fishing levels that must not claim.
- **OneForAll's notes for its node glow** (`UPDATE OK`): `bundled-data.md` has the cases.
- **The mutation run**, in a scratch copy, one rule broken at a time: 95 rules. 78 failed the
  harness at once. Of the 17 that passed:
  - Nine got a test and fail now: the account's mark always true; a character with records
    marked as new; a record or the account's table not counting as a trace; the account's
    things taken over from a new character on an earlier version's account; pin receiving held
    like pin sending; `/lt defaults` leaving its mode on; its reload sentence; a later
    version's value for a thing that was the player's already, in a prompt.
  - Eight change nothing that can be seen, and stay as guards: the character's mark read
    through the account's (they are always true together); `newsSeen`'s own `hold` (a value of
    another kind is not written anyway); three "save only if nothing is saved yet" for the
    profiles (a second take-over can't happen once the profile is LittleTurtle's); "not a v1
    or v2 record" in the two take-overs (such an account is never under the rule); a feature
    that is off named in the line (off drops the notes).
  - With the new tests 87 of the 95 fail. Among them: the rule not applied, or applied to an earlier version's account; a thing
    found in place not written down; each `hold`; each profile and the layout not taken over,
    taken over where it must not be, not saved, not put back; the sharing exception removed in
    each of its three places; `/lt defaults` not forced, not quiet, in combat, on a feature
    that is off; nothing or everything counted as waiting; the first comparison not against
    what LittleTurtle had set, or not against the baseline; told at every login; `/lt
    reconcile` setting nothing, or every hand change; the notes not cleared; OneForAll's notes
    removed from a live profile or lost when it is written anew.

## The cast bar and Spoken's place (2026-12-02)

- New tests: in `UPDATE OK`, inside the swing timer's block (it has the decoder): exactly one
  system moved against v2's layout and which, the sums (the name box 4 above the party row,
  the bar over the party row's middle, four lines of subtitles 4 above the bar's border), an
  install with the layout of `main` before the change (untouched: replaced once; edited: said
  once, `/lt reconcile`), v2 with an edited layout, the baseline's own cast bar. In `ADDONS
  OK`: subtitles at an earlier build's `{ top = 528, x = 0 }` move at the next login, once,
  through Spoken; dragged ones stay, are said once, and `/lt reconcile` takes the new place.
- Broken on purpose in a scratch copy, one at a time; each fails the harness: `top` 460 for
  452; the cast bar's y -220.5; its x -6; the baseline's cast bar edited (all four in `UPDATE
  OK`); "still as LittleTurtle wrote it" no longer followed in `Modules/OtherAddons.lua`
  (`ADDONS OK`).

## The party row and the cast bar in the middle (2026-12-02)

- New tests, in `UPDATE OK` beside the cast bar's: exactly two systems moved against v2's
  layout and which; the text two bytes shorter; the party frames' anchor (TOP to TOP, -1,
  -787) and the settings the sum hangs on (frame width, border, scale); the row's middle at
  960 for one to five members, and that the earlier anchor had it there for none; the cast
  bar at 0 over it; the action bars at 0, the player and target frames a pair; an install
  with the layout of `main` before the change (untouched: replaced once; edited: said once,
  `/lt reconcile`; the switch off: nothing); the baseline's own party frames.
- Broken on purpose in a scratch copy, one at a time; each fails the harness in `UPDATE
  OK`: the party frames' x 0 for -1; TOPLEFT 665 for the TOP anchor; their y -780; the cast
  bar's x -5; the baseline's party frames edited; the border setting off.

## The sound toggle key and the arrow's label (2026-12-02)

- The mock's default keys gained `W`, `S`, `CTRL-S` (`TOGGLESOUND`) and `CTRL-M`
  (`TOGGLEMUSIC`), as the retail game has them. Not read from Forever.
- `scheme()` unbinds a default on a movement key with a bar's modifier. `schemeV3()` is the
  same without that, for what a version up to v3 left. `keysOfV3` as `newVersion` makes a
  login "v3" for the keybindings; `asV2` empties `moveKeys` too.
- New tests, keybindings, in `SNAPSHOT OK` and `UPDATE OK`:
  - a first apply: Ctrl-S unbound, the snapshot has the toggle, S and W move, Ctrl-M stays
  - a v3 setup: one key unbound at the next login, after the pass, nothing loaded, saved
    once, `touched` and the ledger written, the usual line, once; a second character; the
    switch off puts the toggle back
  - a v3 player with a macro on Ctrl-S since: left, also at the switch off
  - one who had unbound it: no key written, and it stays unbound at the switch off
  - a v2 record
  - made-up defaults on Alt-W and Shift-Space: unbound; a player's macro on Shift-D: left; a
    player's macro on Ctrl-S: overwritten, in the snapshot, back with the switch
  - after a change of modifiers; a key of the scheme's own on Ctrl-S stays bound; a later
    version without `moveKeys` gives the key back
- New tests, the arrow's label, in `MARKS OK`: a v3 setup goes from "both" to "distance"
  through the Setting, once, the tracker untouched; a label chosen since is left; "distance"
  already is not written or saved, and a later choice is the player's. The older guidance
  tests now start from a player's own "time".
- The README's lines on the sound toggle and the arrow's label are asserted.
- Broken on purpose in a scratch copy, one at a time; each fails the harness: a key that is
  not a default cleared; no check for a section without a modifier (bare S unbound);
  `moveKeys` out of the signature; `Targets` without the defaults; the apply without them;
  `S` out of `moveKeys`; `M` in it; only Ctrl looked at; a key the scheme bound cleared; the
  arrow's label "both" again. Ten rules, ten fail.

## Questie's Journey bubble (2026-12-24)

- In `ADDONS OK`, with a mock of Questie 12.22.0's first hint (`questieHintsNew`): the bubble
  without the feature; a new install, marked before Questie has started; a later login and a
  second character; the switch off and on, also with the bubble up; Questie's `Acknowledge`
  missing or raising an error; clicked away by the player first; an older Questie, and one
  updated since; another kind of value.
- Broken on purpose in a scratch copy, one at a time; each fails the harness: no line for it;
  written at the pass; no `Acknowledge`; `Acknowledge` after the mark; no check that the table
  is one; the mark kept as false, or never given back; the whole tour marked; no error trap;
  kept per character. Ten rules, ten fail.

## Spoken's greeting question and slow reload warning (2026-12-28)

- In `ADDONS OK`, with a mock of both of Spoken 3.17.0's windows (`spoken317`): both without the
  feature; a new install; later logins and a second character; the switch; answered by the
  player first; an older Spoken, and one updated since; what Spoken keeps in the same two
  tables; another kind of value; the help page's line and its fit.
- Broken on purpose in a scratch copy, one at a time; each fails the harness: no line for either;
  written at the pass; kept per character; no check for an older Spoken, or that the table is
  one; the table replaced; the mark never given back, or the whole table with it; a wrong id or
  mark; the mark read as false. Twelve rules, twelve fail.

## CI

- CI: `.github/workflows/tests.yml` runs the harness on every pull request and on pushes to `main`.
- At the owner's request (2026-11-30) a pull request into `main` from a branch of this repository is
  merged automatically (rebase, branch deleted) once the harness passes.
- Open it as a draft to hold it back; that includes pull requests that change the workflows
  themselves, which merge the same way.
- Merging is not releasing: a release is still a `v*` tag, on the owner's say-so.
