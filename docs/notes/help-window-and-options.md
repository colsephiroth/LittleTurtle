# The help window, the options panel, and player-facing text

- What is here: the owner's rule for the help window's text in full (it also holds for the
  options tooltips, the `/lt` chat output and the docs), how the options panel is laid out,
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

## The options panel

- The options panel (2026-11-30): a "Show" button that opens the help window, then the sections
  "Setup" (Interface layout, Keybindings, Game settings, OneForAll settings, Map marks, Other
  addons: the six switches), "Keybinding modifiers" (a dropdown each for action bar 1, 2, 3 and the
  extra bars: None, Ctrl, Shift, Alt), "Minimap buttons" (Enable, which is the collector; Turtle
  button on the minimap; since 2026-12-01), "Party quest sharing" (Enable, which is also its
  button's right-click; Share button when you accept a quest; Minimap button), "Advanced" (Debug
  messages).
- A module names its section with `section` in its `NewModule` info and its place with `order`; with
  no `section` it gets one of its own, headed by its title, where its checkbox reads "Enable" and
  its options drop the "Title: " prefix.
- `optionsSection` gives a module's options a header of their own (the modifier dropdowns).
- The `.toc` order only breaks ties: modules with the same number, or with no `order` (those come
  last).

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
    signature, were left as they are (the dropdown still reads "Pet, stance or totem bar").
  - A line of a short list is only shown while a setting it stands for is still set and exists on
    this client.
  - Until 2026-12-01 the Game settings list had a sentence under it, "Tutorials are off." (the
    `off` entry of `ns.gameSettingsHelp`). It went with the two tutorial settings (the owner's
    decision, see `bundled-data.md`), and nothing else used the entry.
