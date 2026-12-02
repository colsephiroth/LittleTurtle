# The help window, the options pages, and player-facing text

- What is here: the owner's rule for the help window's text in full (it also holds for the
  options tooltips, the `/lt` chat output and the docs), how the options pages are laid out,
  and what is easy to break.
- Moved here from `CLAUDE.md` on 2026-12-01. The wording is the old file's.
- Code: `Core/IntroWindow.lua` (the window), `Core/Settings.lua` (the panel).
- What a status reads like, and the chat line of an update: "What is said" in
  `setup-framework.md`.
- Unverified in the game: `unverified.md`, under `Core/IntroWindow.lua` and
  `Core/Settings.lua`.
- Still to do in game, and the decisions left with the owner: item 10 in `open-items.md`.
- Tests: `INTRO OK` and `OPTIONS OK` (`testing.md`).

## The rule: short and plain

- **The help window is short and plain** (the owner, 2026-12-01, of the text it had until then:
  "it's a little dense/claudish atm", and "lists should be actual bullet point lists or - lists
  rather than paragraph style"). What follows from it, also for the options tooltips, the `/lt` chat
  output and the docs:
    - Short sentences, plain words, a real `-` list for anything that is more than one thing, no
      dash used as an aside.
    - How to undo is said once, on page 1. The pages do not repeat it.
    - Mechanics are in `README.md`, not in the window: how keybindings are saved and reset, every
      game setting, each addon's settings behind Map marks, why sharing a quest takes a click. What
      leaves the window goes there.
    - A status stays only where it carries information (not on this client, needs a reload, needs
      Shortest Path, could not be brought up to date, a failed step, what was left as the player has
      it): a word on page 1, and on the feature's page a short line with a `-` list, cut short where
      it could get long ("- and 4 more").
    - The extra bar is "Pet/Stance/Totem" on every character, whatever the class (the owner: "stance
      bar should be Pet/Stance/Totem").
    - The page texts the owner agreed are asserted line by line in the harness (`INTRO OK`). Change
      them there first.

- The art beside a page's title is the turtle, except on the Party quest sharing page: the
  game's yellow question mark (the owner, 2026-12-01; `party-quest-sharing.md`). A page names
  its own with `icon` and `iconAtlas` in `ns:RegisterIntroPage`.

## The options pages

- The decision (the owner, 2026-12-01). Of the one long page there was: "our settings page ugly /
  not user friendly". Of the proposal (a main page of switches, a sub-page for the modifier keys;
  rename the two feature names a new player cannot guess; keep the Share button row): "i like the
  sub page model. yes. keep."
- Two pages, both the game's own Settings pages (no custom window):

```
LittleTurtle (main; /lt, /lt options, the turtle's right-click, the help window's Options button)
  What LittleTurtle set up  [Show]
  -- Set up for you --             (the header has a tooltip)
  [x] Interface layout
  [x] Keybindings
      > Modifier keys [Change]     grey while Keybindings is off; opens the sub-page
  [x] Game settings
  [x] Quest and vendor helpers     (the OneForAll feature)
  [x] Map marks
  [x] Other addons' setup          (the Other addons feature)
  -- Minimap buttons --
  [x] Turtle button                (MinimapButtons' option `button`)
      > [x] Keep other buttons behind it   grey while the turtle is hidden (MinimapButtons' switch)
  -- Party quest sharing --
  [x] Share quests with my party   (PartyQuests' switch)
      > [x] Share button on new quests     grey while sharing is off (option `active`)
      > [x] Only quests for this area      grey while sharing is off (option `area`)
  [x] Question mark button         (option `minimap`)
  -- Tooltip --
  [x] Hide the mouse tooltip at once   (Tooltip's switch; `tooltip.md`)

LittleTurtle > Keybindings (sub-page)
  -- Key held for each bar --      (the header has a tooltip)
  Action bar 1 / Action bar 2 / Action bar 3 / Pet/Stance/Totem bar   grey while Keybindings is off
```

- Where it is written down: `PAGE`, `HELP` and `MODIFIERS` at the top of `Core/Settings.lua` hold
  the structure, the headers and the two buttons. A row's label and tooltip are the module's: a
  switch reads as the module's `label` (or its title) with its `desc`, an option as its `name` and
  `tooltip`. Every label and tooltip is asserted in the harness (`OPTIONS OK`). Change them there
  first.
- The fourth header, "Tooltip", came on 2026-12-01 with the Tooltip module: one switch, at the
  end, because it is neither a setup step nor about a button.
- A module that `PAGE` does not list comes last, under a header that is its title: its switch reads
  "Enable", its options sit under it. `section`, `optionsSection` and `order` are gone from
  `ns:NewModule`.
- Parent and child rows are the game's: `child:SetParentInitializer(parent, predicate)`. The child
  is indented while its parent is on the page shown, and is disabled while the predicate says no.
  The game asks the predicate when the row is drawn and when the parent's setting says its value
  changed. The dropdowns on the sub-page have the Keybindings row of the main page as their parent:
  not indented there, grey with it all the same.
- A switch flipped from outside the page (`/lt enable`, `/lt disable`, `/lt toggle`, `/lt restore`,
  `/lt layout` and the like, the question mark's right-click): `ns:SetModuleEnabled` and
  `ns:ApplyFeatureNow` call `ns:RefreshSwitch`, which tells the setting (`NotifyUpdate`). The
  checkbox of an open page follows, and so do the rows under it.
  - `NotifyUpdate` also runs the setting's value-changed callback. Two flags in `Core/Settings.lua`
    keep that from switching the module a second time (`telling`), and keep a tick on the page
    from telling the setting again from inside its own callback (`fromPanel`).
- No saved setting moved. The variable names are the same (`LittleTurtle_<Module>_enabled`,
  `LittleTurtle_<Module>_<option>`). `LittleTurtle_debug` is no longer registered: the Debug row
  left the page, `/lt debug` stays.
- Fallbacks, each tested with the function taken away:
  - No `Settings.RegisterVerticalLayoutSubcategory` (or it returns nothing), or no button to open
    the page with: the dropdowns sit under the Keybindings switch on the main page.
  - No `SetParentInitializer` (or controls that return no row): the same rows, flat. "Keep other
    buttons behind it" then reads "Keep other buttons behind the turtle", and a dropdown on the
    main page "Keybindings: Action bar 1".
  - No header function: no headers. No layout: no headers and no buttons. No dropdown pieces: no
    modifiers on the page (`/lt keybinds bar1=...` stays). No button function: no help button
    (`/lt help` stays).

## The two renamed features

- The owner agreed (2026-12-01, "yes") to rename the two feature names a new player cannot guess:
  "OneForAll settings" is "Quest and vendor helpers", "Other addons" is "Other addons' setup".
- Only the title changed: `title` in `Modules/OneForAllSetup.lua` and `Modules/OtherAddons.lua`.
  It shows on the options page, as the help window's page title and on its first page, in the chat
  lines ("brought up to date: ...", "... switched on."), in `/lt list`, in the README and in the
  CurseForge description.
- What did not change: the feature keys (`oneforall`, `addons`), the module names
  (`OneForAllSetup`, `OtherAddons`), the saved-variable keys, the commands (`/lt oneforall`,
  `/lt addons`). The notes still say "the Other addons feature" and "the OneForAll feature".
- A title is in no signature, revision, surroundings, ledger id or saved setting, so a character
  that was set up under the old names is not set up again and is told nothing. `ADDONS OK` tests
  that: set up under the old names, then a login under the new ones applies nothing, says nothing
  and leaves the saved data as it was.
- The tooltips still say what each is: the first names the OneForAll addon, the second keeps its
  sentence about OpenMap's sharing (a rule, see `other-addons.md`).

## Added on 2026-12-02: the first run, an update that is waiting

- **The sharing exception** shows as one line under "Left as you have it:" on the Other
  addons' setup page, only where the first-run rule would otherwise have set the thing:
  "- Location sharing: left off, as you had it", "- QuestieTrace: left on, as you had it". With
  sharing declined the page no longer says "sharing on" for OpenMap.
- **An update that is waiting** (`setup-framework.md`): page 1 shows "Update waiting" in yellow
  for the feature (the kind `update`), and its page starts with "An update is waiting for
  something you changed." and "- /lt reconcile <what it does>." Two more lines on a page that
  is near its limit: the fit checks pass with the longest pages there are.
- Page 1 names no command, so `/lt defaults` and `/lt reconcile` are not on it. They are in
  `/lt commands`, the README and the CurseForge description.
- Nothing lists what a first run replaced. "Switch any part off ... to get back what you had"
  on page 1 covers it.

## Easy to break

- The help pages have to fit their window (`Core/IntroWindow.lua` caps the height at the screen's
  minus 120: 31 lines in the mock's measure).
  - The longest is Keybindings: 20 lines as the owner agreed it, and exactly 31 with the worst there
    is on top (it could not be brought up to date and says why at length, keys the game refused,
    keys left to the player).
  - That is why a reason is cut at 160 characters (`ns.Cut`, `REASON_ROOM` in `Core/Setup.lua`), a
    part's reason on the Map marks page at 36, the kept keys are one line (`ns.Some(keys, 40)`), and
    every other list stops at three with "- and N more" (`ns.Listed`).
  - A longer text has to pass the harness's fit checks (`pagesFit`): after a first setup, in Map
    marks' states, and with everything gone wrong at once.
- The help window's short lists are data: `ns.gameSettingsHelp`, `ns.oneForAllHelp` and
  `ns.keybindData.help` in the data files.
  - They are outside the features' signatures on purpose: a change of wording must not look like a
    new setup to every player.
  - For the same reason the section labels in `KeybindData.lua`, which are inside the keybindings'
    signature, were left as they are ("Pet, stance or totem bar"). Since 2026-12-01 the dropdowns
    do not read them: a dropdown's label is `ns.keybindData.help.sections[key]`, with " bar" after
    the extra bar's. The harness asserts that the section labels are untouched.
  - A line of a short list is only shown while a setting it stands for is still set and exists on
    this client.
  - Until 2026-12-01 the Game settings list had a sentence under it, "Tutorials are off." (the
    `off` entry of `ns.gameSettingsHelp`). It went with the two tutorial settings (the owner's
    decision, see `bundled-data.md`), and nothing else used the entry.

## Changed with the settings of 2026-12-02

- **Keybindings page.** One more line, "- Mouse button 5: ping". With it the longest form of
  the page was one line over its window, so the last line went from "Change the modifiers in
  the options. Your old keys come back when you switch this off." (two lines) to "Change the
  modifiers in the options. Off: your old keys come back." (one). The first build had shortened
  it further; this wording keeps the owner's. **The owner agreed the old sentence and has not
  seen the new one.**
- **Map marks page.** A block of its own while OpenMap's pin sharing is on: "OpenMap sends your
  pins and their notes to your group, and adds theirs." and "- Switch it off: OpenMap's menu >
  More > Sharing." On a page with that block the "Not set" list shows two lines, a count of the
  rest, and "/lt mapmarks tries again" after it.
- **Map marks' tooltip** says what the feature does and then what OpenMap sends (170 characters
  is the limit the harness sets).
- **Other addons' page.** Questie's line reads "Blizzard and Questie objectives, its
  LittleTurtle profile" (with "once it has started" while the session still waits for Questie).
  Baganator has a line; Spoken's four settings have none (the README has them).
- **Options page.** "Hide the tooltip's health bar" under "Tooltip", a row of its own, with a
  tooltip.
