# LittleTurtle

- World of Warcraft: Forever addon. CurseForge listing name: "LittleTurtle Forever" (project ID
  1841425). Folder and in-game name stay `LittleTurtle`. Owner: colsephiroth. Licence: MIT.
- This file is the handoff that every session loads in full. It holds what a new session needs
  first. Read it before changing anything.
- It began as the handoff from the chat session that built the first version (2026-11-29). On
  2026-12-01 the detail moved to `docs/notes/`, which is not packaged into the addon. The index
  is at the end of this file.
- Keep it short. Research and long explanations go in a notes file. This file gets a line and a
  pointer.

## Purpose

- A better out-of-the-box experience for WoW: Forever, shared with friends through CurseForge: they
  install this one addon, the CurseForge app pulls in the dependencies, and it sets each character
  up on its first login, saving what was there before.
- Tests for any new feature or dependency:
  1. Would a new player be better off with this on from the first login?
  2. Does it look and feel Blizzard-native?

## Structure

```
LittleTurtle.toc          manifest; load order matters (Core, then Modules, then Core\Boot.lua last)
Core/Init.lua             namespace `ns`, Print/Debug, ApplyDefaults, global `LittleTurtle`
Core/Events.lua           one frame, ns:RegisterEvent(owner, event, handler)
Core/Database.lua         LittleTurtleDB (account-wide), defaults, migrations hook
Core/OneForAll.lua        ns:OneForAllHandles(key): true when OneForAllDB.qol[key] is on
Core/Modules.lua          ns:NewModule(name, info), enable/disable, per-module db and options (checkboxes, dropdowns), `label` for its switch on the options page; ns:SetModuleEnabled also tells an open options page
Core/Settings.lua         the options (Options > AddOns > LittleTurtle): PAGE lists the main page (the help button, switches under headers, child rows that are grey while their parent is off), a sub-page "Keybindings" with the modifier dropdowns, the fallbacks, ns:RefreshSwitch
Core/Slash.lua            /lt and /littleturtle; ns:RegisterCommand(name, fn, help)
Core/Setup.lua            the setup features: ns:RegisterFeature{key, order, module, title, apply, restore, describe, targets, revision, surroundings, needs, early, reconciles, ...}, per-character state, the first-run marks (ns:FirstRun, ns.keepEarlierNo), the pass after login (first apply, bringing up to date, putting back), the early phase before it (ns:RunEarly, ns:EarlyState), signatures, the ledgers (ns:Ledger: what LittleTurtle set, what is the player's, which updates are waiting), waiting for combat, error trapping (ns.Trap), /lt restore, /lt defaults, /lt reconcile
Core/IntroWindow.lua      the help window (/lt help): a first page that lists every part, a page per feature (short, with - lists), ns:RegisterIntroPage for other pages; Options, Reload UI and Close buttons
Core/RimButton.lua        ns:NewRimButton: a standard round button on the minimap's rim that can be dragged around it (the turtle, the party quest button)
Core/Boot.lua             ADDON_LOADED: db, modules, the early phase ("loaded"), settings. PLAYER_LOGIN: enable modules, the early phase ("login"), start the setup pass
Modules/BaselineData.lua  the data files of the release v2, frozen (ns.baseline): what records of v1 and v2 are judged against. Never edit it
Modules/Layout*.lua       the layout feature and /lt layout; bundled Edit Mode layout string (LayoutData.lua); group loot rolls moved above the player frame while the LittleTurtle layout is in use (a hook, nothing saved)
Modules/Keybind*.lua      the keybinding feature and /lt keybinds (snapshot, the default keys back on their defaults, the scheme, the list of changed keys; putting those back), the lookup of the game's defaults, the modifier dropdowns, class-following extra bar keys; the scheme and the keys asked about for the snapshot are in KeybindData.lua
Modules/GameSettings*.lua the game settings feature and /lt settings; bundled CVars and action bars; music and ambience wait while Forever Fishing's mix is on
Modules/OneForAll*.lua    the OneForAll feature (its title for players: "Quest and vendor helpers") and /lt oneforall; bundled OneForAll profile (OneForAllData.lua)
Modules/MapMarks*.lua     the map marks feature and /lt mapmarks: one source per kind of mark, OpenMap's own settings, the game's coordinates off, Shortest Path's arrow label, journey tracker and journey key; what is set is in MapMarksData.lua
Modules/OtherAddons*.lua  the other addons feature (its title for players: "Other addons' setup") and /lt addons: their first-time questions answered before they are asked, Forever Fishing's sound levels, Spoken's settings; the answers are in OtherAddonsData.lua. Two parts in files of their own: OtherAddonsQuestie.lua (Questie's "LittleTurtle" profile) and OtherAddonsBaganator*.lua (Baganator's)
Modules/MinimapButtons*.lua the turtle button on the minimap's rim (left-click: a bar with the other addons' minimap buttons, right-click: the options) and the collector behind it, /lt buttons; measures, timings, skip rules and other collectors are in MinimapButtonsData.lua
Modules/Tooltip.lua       the tooltip at the mouse is hidden at once when the mouse leaves (a hook after GameTooltip:FadeOut; the game's fade stays in its corner); and, by a box of its own, the health bar under a unit's tooltip hidden (its alpha); nothing saved
Modules/PartyQuests.lua   quest share prompt, its minimap button with the yellow question mark (left-click offers the quests for the area the player is in, or all of them: option `area`; right-click switches sharing on or off; collected like any other addon's), /lt share
Media/                    Logo.tga (128), LogoRound.tga (64, minimap), Logo.png (not packaged)
docs/                     CurseForge description, logo sources; docs/notes/ holds the detail (index at the end of this file)
tests/harness.py          stubbed load and behaviour test (eleven blocks, see docs/notes/testing.md); also reads README.md, the CurseForge description and the .toc
.pkgmeta, .github/        packaging and release workflow
```

- No libraries (no Ace3).
- A feature is one file in `Modules\` plus a line in the `.toc`; the template is in the header of
  `Core/Modules.lua`.
- Modules register commands in `OnEnable` and remove them in `OnDisable`.
- A setup feature also calls `ns:RegisterFeature` when its file loads (template in the header of
  `Core/Setup.lua`); its command stays while it is switched off, because `/lt layout` also switches
  it on.
- The options pages, row by row, and where a module's switch and options go on them:
  `docs/notes/help-window-and-options.md`.

## Rules the owner has set

- These are the short forms. The full text of each rule, with everything that follows from it,
  is in the notes file named under it (all under `docs/notes/`).
- **Blizzard-native look.** No reskins (no ElvUI, EllesmereUI, Bartender, Plater-style
  replacements). Use the game's standard frame templates, fonts and buttons.
- **No theming** (the owner's decision, 2026-11-30). The owner: "i'm not interested in doing
  our own theming, being blizzlike is an explicit goal".
  - LittleTurtle does not restyle OneForAll in any way: no runtime skin module, no fork or
    relicensing to GPL to build its code in, and no theming through OneForAll's own appearance
    settings.
  - The only acceptable route to a native look is the author adding one. Asking him is the
    owner's call.
  - Full text: `oneforall.md`.
- **On by default, always reversible** (the owner's decision, 2026-11-30). The owner's words:
  "rather than having a setup page let's just make sure we save off whatever was there before
  where applicable and just enable everything by default", and "rather than the setup window
  that opens, we have a help/intro window (open with /help or in the options page) that
  explains what has been setup".
  - It replaces the earlier "nothing silent" rule, under which nothing was applied until the
    player clicked Apply selected in a setup window.
  - The six setup features are on by default: Edit Mode layout, keybindings, game settings with
    action bars 2 and 3, OneForAll profile, map marks, the other addons' first-time answers.
  - Each applies itself once per character, shortly after its first login, out of combat.
  - Before a feature changes anything it saves what was there, once. A later apply never
    overwrites that backup.
  - Each feature's module switch is the feature. Off puts the saved state back and drops the
    backup. On takes a fresh backup and applies.
  - A failure is recorded and shown, and never stops the other features. It is not tried again
    at every login.
  - The help window is `/lt help` and a button on the options page. `/help` is the game's own
    command and is not registered.
  - Full text: `setup-framework.md`.
- **The first run takes over what the player already had** (the owner, 2026-12-02: "on first
  run of littleturtle we definitely should trample the other addon's settings with our own
  since the users may have already installed some of the addons we're including").
  - First run: the first time LittleTurtle gets to a thing, on an account it has no record of
    (`LittleTurtleDB.firstRun.account`) or a character new to it. There, what looked like the
    player's choice in another addon (an answered question, a setting off its default, a
    profile or layout called "LittleTurtle") is saved and set like everything else.
  - After it, and on an account v1, v2 or a v3 beta set up: as before. Hand changes are left.
  - Off still gives back what was there. Off and on again is a first run again.
  - The assistant's exception, pending the owner (open item 17): sharing and data collection
    are never switched on over an earlier "no" (`ns.keepEarlierNo`).
  - `/lt defaults` ("one of our commands should apply everything as if it were a first run")
    does it again for every feature that is on.
  - Full text: "The first run" in `setup-framework.md`.
- **An update that could not be delivered is said once, and `/lt reconcile` takes it** (the
  owner, 2026-12-02: "tell the user that this is the case and prompt them to reconcile if they
  want littleturtle's update").
  - Waiting: a thing the player changed for which an update has another value. `/lt reconcile`
    sets exactly those; every other hand change stays.
  - Full text: "Updates that are waiting" in `setup-framework.md`.
- **Players never run a command after an update** (the owner, 2026-12-01: "people also
  shouldn't have to do anything on new updates, the addon should just take care of that").
  - It replaces "applied once", under which a new version of LittleTurtle, or an addon that
    was installed later, needed `/lt mapmarks` and the like.
  - The pass after login looks at every feature that is switched on and applied. It brings it
    up to date by itself when LittleTurtle's own setup for it has changed, or when what it
    works with has come or gone.
  - What the player changed by hand stays. A thing is only moved while it is as LittleTurtle
    left it.
  - A feature that is switched off is never touched.
  - `/lt layout`, `/lt keybinds`, `/lt settings`, `/lt oneforall` and `/lt mapmarks` are still
    "apply all of this again now", also over what the player changed in that feature.
  - `/lt addons` is the exception: it never answers a question the player answered.
  - Full text: `setup-framework.md`.
- **The tutorials are left as the game has them** (the owner's decision, 2026-12-01). The
  owner's words: the addon is "primarily optimized towards a better out of the box experience
  for players who will probably never hit level 60", so "we should actually probably not
  disable the tutorial by default".
  - It replaces what v1, v2 and v3-beta1 did: Game settings switched `showTutorials` and
    `showNPETutorials` off.
  - `Modules/GameSettingsData.lua` no longer has the two settings. `Modules/BaselineData.lua`
    keeps them, and that is what gives them back.
  - A character one of those versions set up gets the saved value back at its next login,
    where the setting is still as LittleTurtle wrote it. Off before LittleTurtle stays off.
  - Full text: "A dropped setting in practice: the tutorials" in `setup-framework.md`.
- **Do not trample other keybinds** (the owner's decision, 2026-11-30, the third way the
  keybinding feature has worked). The owner's words: "for the keybinds rather than full default
  just worry about things which are set by default (that way it won't conflict with other
  addons or other keybinds the user has set)".
  - Every apply is the same five steps: a snapshot of every keybinding (the first time only),
    the keys an earlier apply changed back to the snapshot, every key the game binds by default
    set to its default action, the scheme on top, the changed keys written down (`touched`)
    and `SaveBindings`.
  - A key that the game does not bind by default and that the scheme does not use is left
    exactly as it is.
  - The snapshot is taken once. No later apply overwrites it.
  - Switching the feature off gives every touched key what the snapshot has for it and leaves
    every other key as it is.
  - The default set is never left loaded. It is loaded for one thing only: to read which keys
    it binds.
  - One kind of default key is unbound instead (2026-12-02): what the game binds on W, A, S,
    D or Space with a bar's modifier. That is Ctrl-S, the game's sound toggle. It comes back
    with the switch. A key the player bound there is left.
  - It replaces the owner's decision of earlier the same day ("save off the current keybinds,
    reset everything to the default then apply our keybinds"), which cleared every customised
    key, also the ones bound in other addons.
  - When the lookup of the game's defaults does not bring the player's bindings back exactly,
    the apply stops with an error. Do not "repair" a difference by binding keys back and
    carrying on without the owner's say-so (open item 8).
  - Approved by the owner on 2026-11-30 and kept: while the feature is on, the "extra bar"
    keys are re-pointed at the bar the character's class uses (pet, stance or totem) at each
    login, with override bindings that are never saved.
  - Full text: `keybindings.md`.
- **One source per kind of map mark** (owner's rule, 2026-11-30): each kind of mark on the
  world map and the minimap comes from one source, managed by LittleTurtle's apply step.
  - Town marks, routes, the arrow, boats and zeppelins: Shortest Path. Quest marks on the map
    and the minimap: Questie. Zone transitions, library books, guild dots: OneForAll. The map
    itself: OpenMap.
  - OpenMap was added because the owner asked for it (2026-11-30): "i really like the icons we
    have now, but i want to add [OpenMap]".
  - Dungeon and raid entrances come from OpenMap when it is installed (the owner, 2026-11-30:
    "openmap's sounds better"). OneForAll draws them otherwise.
  - Unexplored areas are hidden in OpenMap (the owner answered "yes", 2026-11-30).
  - Quest marks on nameplates come from OneForAll, with Questie's off (the owner, 2026-12-01:
    "yeah i like oneforall's nameplate marks better").
  - Shortest Path's Nearby services button is off the world map; its tab stays (the owner,
    2026-12-01: "it has the tab on the right side").
  - Low-level quests are shown (the owner, 2026-12-01: "low level quests should be shown as
    well"): Questie's `lowLevelStyle` and the game's TrivialQuests tracking.
  - Quest turn-ins come from the game's own markers, with Questie's turn-in icons off (the
    owner, 2026-12-03: "we can turn off the questie turn in icons since we have the blizzard
    ones enabled"): Questie's `enableTurnins` (hides only the "?" of finished quests).
  - Shortest Path's journey key is Alt (2026-12-03): Alt-click plans to a quest icon or any
    spot on the map, Ctrl-click to a quest icon on the minimap. `guidance.journeyKey`.
  - Questie's quest icons draw over the other marks on the world map, under the player's
    arrow (the owner, 2026-12-01: "on top of everything other than our player icon"). A hook
    on Questie's draw order; nothing saved. See "Quest icons on top" in `map-marks.md`.
  - Full table and text: `map-marks.md`, `openmap.md`.
- **The other addons' first-time questions are answered for the player** (the owner,
  2026-12-01: "for the 3rd party addons is there any way we can silence/preselect their intro
  windows?").
  - Only a question that is still open is answered. One the player answered is left. (Not on a
    first run, since 2026-12-02: see the rule above.)
  - OpenMap's "Share where you are" is on ("openmap should default to sharing location as the
    preselect if possible"). It must stay disclosed: help page, options tooltip, first chat
    line, README, CurseForge description.
  - OpenMap's group pins are on too since 2026-12-02 (Map marks sets them: "send pins to group ->
    enabled", "auto-add group's pins -> enabled"). Disclosed the same way, without the chat
    line: help page, tooltip, README, CurseForge description. The way out is OpenMap's menu >
    More > Sharing.
  - Baganator's welcome is left alone ("for baganator just leave it's popup for now").
  - Forever Fishing: "preconfigure it to have the other sounds at like 20%ish rather than
    muted".
  - Questie's tracker stays, with the text sizes of the game's tracker and no play buttons
    ("can we make the sizing more like the default tracker?", "i want questies tracker", "i
    want that spoken button on the quests gone", "it's too wide or the text doesn't wrap soon
    enough", "width looks good! lets make the height similar too"). Seven settings; see
    `questie.md`.
  - Every answer, and how it is built: `other-addons.md`, `first-run-windows.md`.
- **No duplication.** Do not reimplement what a dependency already does. The first example module
  (auto-sell and repair) was removed for this reason.
- **Never copy code or art from the dependencies.** Depend on them. This project is MIT.
  - OneForAll is GPL-3.0. Questie and QuestieDB are GPLv3 by intent. Shortest Path Forever is
    GPL-3.0-or-later. Forever Fishing is all rights reserved, and so is Auto Potion (no licence).
    OpenMap's code is MIT, its map art is not.
- **Player-facing text is short and plain** (the owner, 2026-12-01, of the text the help window
  had until then: "it's a little dense/claudish atm", and "lists should be actual bullet point
  lists or - lists rather than paragraph style"). It holds for the help window, the options
  tooltips, the `/lt` chat output and the docs.
  - Short sentences, plain words, a real `-` list for anything that is more than one thing, no dash
    used as an aside.
  - How to undo is said once, on page 1. The pages do not repeat it.
  - Mechanics are in `README.md`, not in the window. What leaves the window goes there.
  - A status stays only where it carries information.
  - The extra bar is "Pet/Stance/Totem" on every character, whatever the class (the owner: "stance
    bar should be Pet/Stance/Totem").
  - The page texts the owner agreed are asserted line by line in the harness (`INTRO OK`). Change
    them there first.
  - Full text: `help-window-and-options.md`.
- **The right-click on Party quest sharing's minimap button switches it on or off** (the owner's
  decision, 2026-12-01: "the minimap button for party quest sharing should toggle whether it's
  active on right click"). Since the same day that button is the yellow question mark, not the
  turtle.
  - It replaces the earlier rule that the minimap button toggles nothing and that toggles live
    in the options panel only.
  - It is the module's own switch, `LittleTurtleDB.enabled.PartyQuests`, one for the account.
  - Full text: `party-quest-sharing.md`.
- **LittleTurtle has its own minimap button collector, behind the turtle button** (the owner,
  2026-12-01).
  - "we definitely also need a minimap addon button collector, we can just build that one by
    hand unless you can use oneforalls and use our turtle icon"
  - After hearing that OneForAll's collector button floats on the screen and right-clicks into
    OneForAll's window: "damn i would like it to be on the minimap border and for right click to
    open our settings"
  - "the party quest icon should be the yellow question mark"
  - So: the turtle is on the minimap's rim, left-click shows the collected buttons, right-click
    opens LittleTurtle's options. Party quest sharing has its own button with the game's yellow
    question mark, which is collected like any other.
  - OneForAll's collector stays off in the bundled profile. Where a player switches it on, or
    another collector addon is loaded, LittleTurtle's stands back.
  - Switching it off puts every button back exactly where it was.
  - Full text: `minimap-buttons.md`, `party-quest-sharing.md`.
- **The options are a main page of switches and a sub-page for the modifier keys** (the owner,
  2026-12-01). Of the one long page: "our settings page ugly / not user friendly". Of the
  proposal: "i like the sub page model. yes. keep."
  - Main page: the help button, then only on/off switches under four headers, and a "Modifier
    keys [Change]" button under Keybindings that opens the sub-page "Keybindings" with the four
    dropdowns. A row that depends on another sits under it and is grey while that one is off.
  - "yes": the two feature names a new player cannot guess were renamed. "OneForAll settings"
    is "Quest and vendor helpers", "Other addons" is "Other addons' setup". Only the title a
    player reads. Keys, module names, saved variables and `/lt oneforall`, `/lt addons` stay.
  - "keep": "Share button on new quests" stays a checkbox of its own.
  - The Debug row left the page. `/lt debug` stays.
  - No saved setting moved, and a title is in no signature: nobody is set up again for it.
  - Full text, the tree and the fallbacks: `help-window-and-options.md`.
- **Questie and Baganator each get a profile called "LittleTurtle"** (the owner's list of
  2026-12-02: "create LittleTurtle profile and switch to it", for both). It ends the decision
  of 2026-11-30 that both stay on their own defaults until the owner had set them up by hand.
  - Made once per account, each character switched to it, the profile it was on saved, and
    back with the switch. The player's own profile is never written. (A profile that already
    has the name "LittleTurtle" is taken over on a first run, saved first.)
  - Questie: never switched before `Questie.started` or in combat (Questie reloads the UI), and
    `migrationVersion` is copied into the new profile (its migrations would undo it). Objectives
    come from the game and from Questie, both ("i like the blizzard ones + the questie ones").
  - Baganator: pre-set although its download asks AI tools not to use it as a reference ("i do
    want pre-set baganator, i don't feel like that's not in the spirit of their request").
    None of its code is shipped. Never imported over a profile that is there.
  - Full text: `questie.md`, `baganator-auctionator.md`.
- **The owner's settings of 2026-12-02** (the list: `research/owner-changes-2026-12-02.md`).
  Each lands in the feature it belongs to and follows that feature's rules.
  - No coordinates anywhere ("in all applicable addons/settings"): OpenMap, the game, Questie.
  - "Only my professions" in Shortest Path is not set (taken back the same day).
  - Shortest Path's arrow label was "both" on that list, in v3 and in v4. Since 2026-12-02 it is
    "distance": "turn off the journey time, that shit is depressing to see when walking
    somewhere", meant for the arrow only (`shortest-path.md`).
  - Spoken's subtitles above the cast bar ("the second position"). Moved the same day, after
    the beta: "i want the bottom of the spoken window to be just above the cast bar, and the
    cast bar to be just above the party frames". The cast bar's place in the bundled layout
    and Spoken's `top` changed (`bundled-data.md`, `spoken.md`).
  - Where each is: `openmap.md`, `shortest-path.md`, `spoken.md`, `bundled-data.md`,
    `keybindings.md`, `tooltip.md`.
- **No release without the owner's say-so.** Pushing a `v*` tag publishes to CurseForge. Do not tag
  unprompted.
- **Versioning** (owner's choice, 2026-11-30): stable releases are plain counters, `v1`, `v2`,
  `v3`, with no dots. A pre-release adds a suffix to the next number (`v3-beta1`). See
  `releases.md`.

## Platform facts (WoW: Forever)

- Client 1.60.1, `## Interface: 16001`, Lua 5.1. Game type "forever" (internal name Camelot).
  Install folder `_forever_`.
- Uses the modern Mainline (Midnight-era, 12.1.5) addon API, not the Classic API. Secret values
  apply: no logic on combat state, no combat log for addons, no addon comms in instances.
- `WOW_PROJECT_ID` is reported as both 1 and 18 by different sources. Check in game:
  `/dump WOW_PROJECT_ID`, `/dump select(4, GetBuildInfo())`.
- **`ReloadUI()` is protected.** Addons cannot call it. Use a `SecureActionButtonTemplate` button
  with `type=macro`, `macrotext=/reload`, anchored to the parent frame (a secure button cannot be
  anchored to an ordinary region). See `Core/IntroWindow.lua`.
- **`QuestLogPushQuest()` only works straight from a mouse click, and not in combat.** From an event
  or timer it raises ADDON_ACTION_BLOCKED. This is why quest sharing is one click per quest. Do not
  work around it by piggybacking on unrelated clicks; the owner was told this option exists and it
  was left out on purpose.
- Bindings and action bar toggles are blocked in combat. `Core/Setup.lua` checks
  `InCombatLockdown()` before every apply and restore, and runs them when combat ends instead.
- New files in an addon load only after a full client restart. Edits to existing files need only
  `/reload`.
- Addon textures must be TGA or BLP (PNG is not usable in game).

## How to work here

- Run the harness before every commit:

  ```
  pip install lupa
  python3 tests/harness.py .
  ```

- Eleven lines must print, in this order: `OPTIONS OK`, `KEYS OK`, `SNAPSHOT OK`, `AUTO OK`,
  `RESTORE OK`, `INTRO OK`, `MARKS OK`, `UPDATE OK`, `ADDONS OK`, `BUTTONS OK`, `PARTY OK`.
  `PARTY OK` stays the last line.
- It is a mock: it proves logic and syntax, not that the real API behaves the same. Extend it
  when adding modules.
- It also reads `README.md`, `docs/curseforge-description.md` and the `.toc`. A change of
  player-facing text often has to change the docs and the harness together.
- After building new behaviour, break its rules on purpose, one at a time in a scratch copy,
  and confirm that the harness fails for each. The runs so far are in
  `docs/notes/testing.md`.
- Pull requests:
  - CI: `.github/workflows/tests.yml` runs the harness on every pull request and on pushes to
    `main`.
  - At the owner's request (2026-11-30) a pull request into `main` from a branch of this repository
    is merged automatically (rebase, branch deleted) once the harness passes.
  - Open it as a draft to hold it back; that includes pull requests that change the workflows
    themselves, which merge the same way.
  - Merging is not releasing: a release is still a `v*` tag, on the owner's say-so.
- When a feature's data or behaviour changes:
  - For a change in its data file (another value, a line added or taken out): nothing.
  - The signature notices it, and every player's next login brings the feature up to date.
  - For a change in what the code does with the same data (another function called, another order, a
    new rule): bump the feature's `revision`.
  - A new kind of thing needs an id in the feature's ledger that nothing else has, and an id is
    never reused for something else: players' saved ledgers hold it.
  - Something outside LittleTurtle that the feature depends on (an addon, a function of the game)
    belongs in its `surroundings`.
  - And see the note on skipped versions under "Records from before the ledgers" in
    `docs/notes/setup-framework.md`.
  - `Modules/BaselineData.lua` is never edited. A new release does not add to it: it is what v2 set,
    and only v1 and v2 left records without a ledger.
- Keep the docs current with every change that players would notice: `README.md` (it holds the
  mechanics), `docs/curseforge-description.md` and `docs/curseforge-summary.txt` (the owner
  pastes both by hand), this file and the notes.
- Attribution: end commit messages with the `Co-Authored-By:` line, and pull request
  descriptions with the "Generated with Claude Code" line, that the session's own instructions
  give. On 2026-12-01 the commit line was
  `Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`. Add no other attribution lines.

## Commands

- `/lt` options, `/lt help` the help window (also opens once per character after its first setup),
  `/lt restore <layout|keybinds|settings|oneforall|mapmarks|addons|all>`, `/lt layout`,
  `/lt keybinds [bar1=none bar2=ctrl bar3=shift extra=alt]`, `/lt settings`, `/lt oneforall`,
  `/lt mapmarks` (each applies its feature again now and switches it on), `/lt addons` (switches it
  on, answers what is still open and sets its settings again), `/lt defaults` (everything that is
  on, again, as on a first run), `/lt reconcile` (LittleTurtle's version of what an update is
  waiting for, and nothing else), `/lt share`, `/lt buttons` (lists
  the minimap buttons the turtle holds), `/lt list`,
  `/lt enable|disable|toggle <module>`, `/lt commands`, `/lt debug`. There is no `/lt setup` any
  more. `/help` is the game's and is not registered.

## Dependencies

- `.toc`: `## Dependencies: OneForAll, SpokenAll`, and
  `## OptionalDeps: ShortestPathForever, Questie, QuestieDB, OpenMap, QuestieTrace, Baganator` (the
  first three added with Map marks on 2026-11-30, OpenMap with its part the same day, so that they
  load before LittleTurtle when they are installed; LittleTurtle still loads without them.
  QuestieTrace added 2026-12-01 for the Other addons feature, which writes its answer at
  LittleTurtle's own ADDON_LOADED. Baganator added 2026-12-02: its saved profile is looked at
  then. Spoken and Forever Fishing are not listed: their settings are written later. Auto Potion
  is not listed either: LittleTurtle reads and writes nothing of it).
  - Open question: drop `SpokenAll` from the `.toc` (LittleTurtle uses no Spoken code); the owner
    has not decided.
- `.pkgmeta` `required-dependencies`: `oneforall-forever`, `spoken-english`, `auctionator`,
  `questie`, `questiedb`, `baganator`, `shortest-path-forever`, `openmap`, `forever-fishing`,
  `auto-potion` (added 2026-12-03, a dependency only: see `auto-potion.md`).
  - This, not the `.toc`, is what makes the CurseForge app install them.
  - A wrong slug makes the packager's CurseForge upload fail, and with it the whole release.
- One notes file per dependency: see the index at the end.

## Current state (2026-12-02)

- Stable release: `v2` (2026-12-01). Before it: `v1` (2026-11-30), the first stable release,
  and `v0.1.0-beta1` (2026-11-30).
- Betas, all released on 2026-12-01 to CurseForge's beta channel: `v3-beta1` (6e96a1c),
  `v3-beta2` (f458125), `v3-beta3` (79773e7) and `v3-beta4` (f3b2964). Stable `v3` waits for
  the owner's word, after they have tested the beta in game.
- `v3-beta1` is `main` as it was at 6e96a1c. In it and not in `v2`:
  - Forever Fishing as a dependency.
  - The setup features keeping themselves up to date.
  - The rewritten help window, the minimap button's right-click, the power bars on party
    frames, Questie's nameplate icons, the baseline for v1 and v2 records.
  - The Other addons feature.
- `v3-beta2` adds: Game settings no longer switch the tutorials off, and Other addons sets
  Questie's tracker (text sizes, no play buttons).
- `v3-beta3` adds the tracker's width.
- `v3-beta4` (f3b2964, 2026-12-01) adds the tracker's height (0.66 then) and the Minimap
  buttons module with the party quest button's yellow question mark (`minimap-buttons.md`, open
  item 14).
- On `main` after `v3-beta4`, in no release (681510c on 2026-12-02), harness only:
  - The options as a main page and a sub-page, and the two renamed features.
  - The tooltip at the mouse is hidden at once (`tooltip.md`).
  - The swing timer shows only in combat: the bundled layout's Edit Mode setting, three bytes
    ("The swing timer" in `bundled-data.md`). An untouched installed layout is replaced.
  - Questie's tracker height is 0.60, not 0.66, for a gap above the bottom bars.
  - The help window's Party quest sharing page has the yellow question mark beside its title,
    and the question mark and `/lt share` offer only the quests for the area the player is in
    (`party-quest-sharing.md`).
  - The turtle's default place is the bottom left of the minimap ("Where the turtle sits" in
    `minimap-buttons.md`).
  - Map marks: Questie's quest icons over the other marks, low-level quests shown, Shortest
    Path's Nearby services button off the map (`map-marks.md`).
- On the branch `beta5-resume`, not merged: the settings of 2026-12-02 (the next section).
- On the branch `spoken-position` (2026-12-02), not merged, harness only: the cast bar just
  above the party frames (the layout text, two offsets) and Spoken's subtitles just above the
  cast bar (`{ top = 452, x = 0 }`). "The cast bar" in `bundled-data.md`, "The place" in
  `spoken.md`.
- On the branch `centre-party-row` (2026-12-02), not merged, harness only: the party frames
  hang from the screen's top centre (TOP -1, -787) and the cast bar is at x 0, so both are
  in the middle for any party size and screen width. The row was never "5 left": "The party
  row and the cast bar in the middle" in `bundled-data.md`.
- On the branch `first-run-overwrite` (2026-12-02), not merged, harness only: the first run
  takes over what the player had, OneForAll's node glow notes out of the bundled profile,
  `/lt defaults`, updates that are waiting and `/lt reconcile`. Open item 17.
- On the branch `sound-toggle-key` (2026-12-02), a draft pull request, harness only: the
  game's sound toggle is off Ctrl-S while Keybindings is on (what the game binds by default
  on W, A, S, D or Space with a bar's modifier is unbound), and Shortest Path's arrow label
  is "distance" again. Open item 20.
  - Why: on v3 the owner's effects and ambience went silent. `Sound_EnableSFX` and
    `Sound_EnableAmbience` were 0, the volumes untouched: Ctrl+S, hit by accident beside
    action bar 2's keys. Not Forever Fishing. `keybindings.md`.
- All of that is harness only. Everything passes the stubbed harness in `tests/`. Almost
  nothing has been confirmed in game.
- The CurseForge description already says that updates need no action, so it should be pasted
  with the stable `v3`, not before.
- Being decided by the owner:
  - The raid-style party frames. The owner finds them ugly and wants them to look Blizzard-like
    while keeping them (2026-12-01). They are trying the addons "Improved Forever Unit Frames"
    and "Simple Party Frames Forever!" in game. The fallback is a light skin inside
    LittleTurtle using only Blizzard's own art, which would need the owner's wording for the
    "no reskins" rule. See `raid-frame-addons.md`, `raid-frame-skin.md` and open item 13.
  - Whether `SpokenAll` stays in the `.toc` (open item 2).
  - The lettered decisions under open items 6, 8, 9, 10, 12, 16 and 17 (17 has the sharing
    exception of the first run, which is the assistant's rule until the owner confirms it).

## The settings of 2026-12-02 (branch `beta5-resume`, not merged, not released)

- The owner's list of 2026-12-02, built in three parts, finished by another tool after an
  interruption, then reviewed and completed the same day. Harness only.
- In it: Questie's and Baganator's profiles, OpenMap's thirteen settings with group pins, no
  coordinates, Shortest Path's arrow label and journey tracker, six Spoken settings, twelve game
  settings, ping on mouse button 5, the tooltip's health bar hidden, loot rolls above the player
  frame.
- `Modules/LayoutData.lua` grew by a table for the loot rolls. The layout text is unchanged.
- What the review found and fixed, and the mutation run (91 rules, 88 fail the harness):
  "The settings of 2026-12-02: the review" in `testing.md`.
- Left with the owner, and what to look at first in game: open item 16.

## Open items

- The full text of each, with the steps to do in game and the decisions left with the owner, is
  in `docs/notes/open-items.md`. The numbers are the same there.

1. The in-game test: the first login, each switch off and on again, a second character, the
   help window and the party quest sharing. Fix what breaks.
2. Decide whether `SpokenAll` stays in the `.toc`.
3. Spoken configuration: done with the owner's list of 2026-12-02 (item 16).
4. Stable `v3`, on the owner's say-so, after the beta.
5. Candidate dependencies: boss alerts (DBM/BigWigs), mail helper (could be a small module
   here), rare alerts. Reskins, nameplate addons and a second map addon are out.
6. Map marks in game, with and without OpenMap. Left with the owner: whether
   `mapFlightMasters` and `minimapPins` should be forced on, whether OpenMap's guild badges
   should stay, and what to do if OneForAll and OpenMap fight over the map window's place.
7. Questie and Baganator settings: done on 2026-12-02 as a profile each (item 16).
8. Keybindings in game, on a character or account with keys of its own. Decisions (a) to (g).
9. Keeping the setup up to date in game, over a character that v2 set up. Points (a) to (k).
10. The help window, the minimap button, the power bars and the nameplates in game. Points (a)
    to (h).
11. `Modules/LayoutData.lua` has one unexplained NUL byte at the end of the layout string. It
    was left alone: taking it out changes the layout's signature.
12. The Other addons feature in game, on an account with no saved variables of the other
    addons. Points (a) to (h).
13. Raid-style party frames (new 2026-12-01). See "Current state".
14. Minimap buttons in game (new 2026-12-01): the turtle, the bar, every collected button, the
    question mark. Decisions (a) to (h).
15. The options pages in game (new 2026-12-01): the sub-page, the child rows, greying from
    outside the page, the Defaults button. Points (a) to (c).
16. The settings of 2026-12-02 in game (new 2026-12-02): both profiles, the pins, the
    coordinates, the tracker, the loot rolls. Decisions (b) to (i); (a), OneForAll's node glow
    on another machine, was done on 2026-12-02 (`bundled-data.md`).
17. The first run, `/lt defaults` and `/lt reconcile` in game (new 2026-12-02), and the sharing
    exception, which waits for the owner's word. Points (a) to (h).
18. The cooldown reminder centre right in the bundled layout (new 2026-12-02). Noted only,
    not started.
19. Auto Potion as a dependency, for the consumable macros (new 2026-12-02). Done on
    2026-12-03 as a dependency only; its settings and a place for its macros wait for the owner.
20. The sound toggle key and the arrow's label in game (new 2026-12-02). Decisions (a) to (g).

## Not verified in the live client

- The full list, by source file, is in `docs/notes/unverified.md`. Read it before trusting any
  call into the game or into another addon.
- The one thing seen in game: how the action bar keys sit on screen (the owner's screenshot).
- An in-game session starts with a full restart of the client. Files were added and renamed,
  so `/reload` is not enough.
- Check first:
  - The first run (open item 17): `/dump LittleTurtleDB.firstRun` is `account = true` on an
    install with no saved LittleTurtle data and `false` on the owner's own; with the other
    addons set up beforehand, a first login leaves none of their own settings in place.
  - The layout's measure of "still exactly what LittleTurtle installed". After a first apply
    and a `/reload`, `/dump LittleTurtleDB.account.ours.layout` must have `layout` and
    `bundle`. On a character v2 set up, `/dump LittleTurtleDB.account.theirs` must not hold
    `layout` for an untouched layout.
  - The lookup of the game's default keys. After a first apply and a `/reload`,
    `/dump LittleTurtleDB.modules.Keybinds.defaultKeys.keys.Q` should be `STRAFELEFT`.
  - The Other addons feature: a new install's first login with no window but Baganator's,
    `/dump LittleTurtleDB.account.addons` after a `/reload`, and that no `LittleTurtleDB.chars`
    entry has a name without its realm.
  - Questie's profile: no reload of the UI at the first login,
    `/dump Questie.db:GetCurrentProfile()` gives "LittleTurtle" a little after it, and after a
    relog the tracker still has no play and focus buttons (its migrations stayed off).
- Also unverified, among others: the auto-apply timing at login, the restore paths, the split
  between per-character and account state, everything about OpenMap (read at 0.8.15, nothing
  seen in game), `Settings.SetValue` on Shortest Path's setting, `C_Minimap.SetTracking` from
  addon code, Questie's redraw, the help window's look and fit, the options panel's calls, the
  binding command names on Forever, and everything about the minimap buttons (which frames are
  collected, how the bar and the two buttons look).

## Owner's machine (Windows)

- Game: `C:\Program Files (x86)\World of Warcraft\_forever_\`
- Installed copy: `...\_forever_\Interface\AddOns\LittleTurtle` (a plain folder, not a git checkout;
  matched GitHub `main` at the end of the chat session). Suggested: develop in a git clone and make
  this folder the clone, a junction to it, or a copy step, so the two cannot drift.
- Saved variables: `...\_forever_\WTF\Account\<acct>\SavedVariables\LittleTurtle.lua`. It still has
  a harmless leftover `Vendor` entry from the removed module.
- Other addons installed: OneForAll, Forever Fishing, the Spoken family. BugSack was uninstalled;
  errors show in the game's own popup (`scriptErrors` is on).

## Notes index (`docs/notes/`)

- `README.md` there is the same index, one line per file.
- `setup-framework.md`: records, the pass after login, signature, revision and surroundings,
  the ledgers, the v2 baseline, the early phase, backups. Read before touching `Core/Setup.lua`,
  a feature's `apply` or `restore`, or a data file's meaning.
- `keybindings.md`: the rule, the scheme, the snapshot and `touched`, the two older backups.
  Read before touching `Modules/Keybind*.lua`.
- `map-marks.md`: who draws what, what is set in each addon, the game's minimap tracking. Read
  before touching Map marks.
- `other-addons.md` and `first-run-windows.md`: the owner's answers, how the feature is built,
  and the research on each addon's first-run window. Read before changing a prompt.
- `help-window-and-options.md`: the text rules, the options pages, the two renamed features,
  the page-fit limits. Read before changing any text a player reads, or the options pages.
- `party-quest-sharing.md`: its button's right-click, and the yellow question mark. Read before
  touching `Modules/PartyQuests.lua`.
- `tooltip.md`: the tooltip at the mouse hidden at once (the owner's "option 3"), the hook and
  the corner test, and the health bar under it. Read before touching `Modules/Tooltip.lua`.
- `minimap-buttons.md`: the turtle button and the collector: the research, what was built, each
  pitfall, existing players. Read before touching `Modules/MinimapButtons*.lua` or
  `Core/RimButton.lua`.
- `oneforall.md`, `questie.md`, `shortest-path.md`, `openmap.md`, `baganator-auctionator.md`,
  `spoken.md`, `forever-fishing.md`, `auto-potion.md`: the research facts on each dependency,
  and what LittleTurtle sets in it (Questie's and Baganator's profiles, OpenMap's settings and
  the pins, the journey tracker, Spoken's settings). Read before writing to that addon's settings,
  calling into it, or when it has a new version.
- `bundled-data.md`: where the bundled layout, game settings and OneForAll profile came from,
  the loot rolls, and OneForAll's node glow on another machine. Read before changing a data
  file.
- `party-power-bars.md`: the power bars on raid-style party frames. Read before touching the
  raid frame settings.
- `raid-frame-addons.md` and `raid-frame-skin.md`: the survey of raid-frame addons, and the
  spec for a light skin. Read before any work on how the party frames look.
- `testing.md`: the mock, the eleven blocks, the mutation checks, CI. Read before extending the
  harness.
- `releases.md`: the pipeline, versioning, the history of v1, v2 and the v3 betas, the CurseForge
  page text. Read before a release or a change to `.pkgmeta` or the workflows.
- `unverified.md`: everything only the game can confirm. Read before an in-game session.
- `open-items.md`: what is left to do and to decide. Read before picking the next piece of work
  or asking the owner a question.
