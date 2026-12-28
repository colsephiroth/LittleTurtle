# The Other addons feature

- What is here: the owner's decisions per prompt, how the feature is built, and what is easy
  to break.
- Moved here from `CLAUDE.md` on 2026-12-01. The wording is the old file's.
- The research (which setting, when it is read, what was verified in which source file) is in
  `first-run-windows.md`.
- Still to do in game, and the decisions left with the owner: item 12 in `open-items.md`.
- Tests: `ADDONS OK` (`testing.md`).

- The sixth setup feature, built 2026-12-01, harness only: `Modules/OtherAddons.lua`, answers in
  `Modules/OtherAddonsData.lua`, command `/lt addons`, key `addons`.
- The owner asked: "for the 3rd party addons is there any way we can silence/preselect their intro
  windows?" It writes the answer to each addon's first-time question into that addon's saved
  settings before the addon decides whether to ask, and sets Forever Fishing's sound levels.
- Since 2026-12-01 it also sets seven values of Questie's tracker (the sixth, the width, came
  after v3-beta2; the seventh, the height, after v3-beta3). They are settings, not answers.
  The facts are in `questie.md` ("The tracker").
- **The facts (which setting, when it is read, what was verified in which source file) are in
  `first-run-windows.md`. Read that before changing a prompt; do not copy it in here.**

## The owner's decisions

- The owner's decisions of 2026-12-01. Those of 2026-12-02 follow the table and change four of
  its rows (the chooser, Baganator, Spoken, the tracker's width):

| Prompt | Answer |
| --- | --- |
| OneForAll setup window | Marked as seen, nothing switched on (its "Recommended settings" button would undo parts of the setup) |
| OneForAll news popup | Does not open by itself; `/ofa news` still works |
| Questie objective chooser | "Blizzard Objectives" |
| QuestieTrace data collection | No |
| OpenMap "Choose your map" | "OpenMap" |
| OpenMap "Share where you are" | On ("openmap should default to sharing location as the preselect if possible"). Must stay disclosed: help page, options tooltip, first chat line, README, CurseForge description |
| Spoken welcome, and its invitation in chat | Seen with defaults kept; hidden |
| Spoken 3.17.0's greeting question and slow reload warning | "Hide both" (2026-12-28) |
| Shortest Path's and OpenMap's "what's new" | Silenced |
| Baganator welcome | Left alone: "for baganator just leave it's popup for now". No hiding, no pre-seeding, no view chosen, its settings not even read |
| "A newer version is available" (OneForAll `versionNotice`, OpenMap `updateNotice`) | Left alone |
| Forever Fishing | "preconfigure it to have the other sounds at like 20%ish rather than muted": 20% for music, ambience and dialogue, or the player's own level where that is lower |
| Questie's tracker, text sizes | "font size/style wise can we make the sizing more like the default tracker?", and "i want questies tracker" (it stays on): titles and objectives 12, header 14, padding 8 |
| Questie's tracker, width | After trying the sizes in game: "that looks so much better thanks, i feel like it's too wide or the text doesn't wrap soon enough or something in comparison to the normal tracker": `trackerWidthRatio = 0.16` (Questie's 0.20). The sum is in `questie.md` |
| Questie's tracker, height | After trying the width in game: "width looks good! lets make the height similar too": `trackerHeightRatio = 0.66` in v3-beta4. Then, with a full quest log: "better but should still have a gap between the tracker and the stuff at the bottom": `0.60` (Questie's 0.50). The sum is in `questie.md` |
| Questie's tracker, focus buttons | "if we can make the focus buttons similar in size we should do that too": not done. Questie has no setting for them; they follow the title's text size. LittleTurtle does not resize Questie's frames |
| Questie's tracker, play buttons | "yeah i want that spoken button on the quests gone": `trackerShowPlayButtons = false` |

- The owner's decisions of 2026-12-02 (the list is `research/owner-changes-2026-12-02.md`; the
  quotes are from the same day):

| What | Decision |
| --- | --- |
| Questie | "create LittleTurtle profile and switch to it", with the owner's settings. The tracker's seven values of the table above are the profile's now. `questie.md`, "The LittleTurtle profile" |
| Questie objective chooser | Both: "i like the blizzard ones + the questie ones". The flag is still answered and `questPOI` stays "1"; Questie's own objective icons are on in the profile; Questie's `ExecuteTheme` is no longer called |
| Questie's tracker, width | 0.15, the slider's lowest, with the focus buttons off |
| Questie's tracker, focus buttons | Off ("show quest focus buttons -> disabled"). That settles the row above that could not be done |
| Baganator | "create LittleTurtle profile and switch to it", pre-set although its download asks AI tools not to use it as a reference: "i do want pre-set baganator, i don't feel like that's not in the spirit of their request". Its welcome window still opens once. `baganator-auctionator.md` |
| Spoken | Six settings: quest lines once per account, no story beside the map, no places found before, books stop when closed, the narrator locked, the subtitles just above the cast bar (at "the second position" first; lower since the owner's word of the same day). `spoken.md` |
| OpenMap's `updateNotice` | Off (it was "left alone"). It is one of OpenMap's thirteen settings, which Map marks sets: `openmap.md` |

## The first run (2026-12-02)

- The owner, 2026-12-02: "on first run of littleturtle we definitely should trample the other
  addon's settings with our own since the users may have already installed some of the addons
  we're including". The rule, what a first run is and the marks: "The first run" in
  `setup-framework.md`.
- It changes the row "Only while open" below, for an account or character under the rule
  (`ns:FirstRun(prompt.shared)` in `Judge`):
  - A thing LittleTurtle has no record of is saved and set whatever it holds: a question the
    player had answered, a setting off its addon's default, subtitles the player had dragged,
    a fishing level the player had saved.
  - A thing that holds LittleTurtle's value already is written into the ledger, with nothing
    saved for it. So the ledger is no longer "only what it wrote". Without this a hand change
    made later would read as "nobody set this" and be set at the next login.
  - Everything after that is as before: a thing in the ledger that the player changes is
    theirs.
- **`hold`**: a thing can say that it is not to be written even then. The sharing exception
  (`ns.keepEarlierNo`: OpenMap's sharing after the player's "no", QuestieTrace's consent once
  answered), OneForAll's window while it is not due, OpenMap's `presetAsked` while nothing is
  there, its `newsSeen` while `false`. And no value of another kind than LittleTurtle's is ever
  written over for the rule's sake (`alike`).
- **The page.** A held thing is not "answered by LittleTurtle" because the flag beside it holds
  LittleTurtle's value (`has.spared` in `StateOf`): with sharing declined the page does not say
  "sharing on". It says "- Location sharing: left off, as you had it" under "Left as you have
  it:", and "- QuestieTrace: left on, as you had it" for a consent that was "yes".
- **`/lt defaults`** also answers a question whose answer the player changed after LittleTurtle
  (`redo`), and moves dragged subtitles back. `/lt addons` still does neither.
- **An account an earlier version set up** (v1, v2, a v3 beta): everything below is unchanged.
- **Updates that are waiting**: a thing of the player's is settled with the value it was judged
  against, so a later version with another value for it is noticed (`ns:Passed`), also at the
  early phase. `/lt reconcile` sets it. Not for the fishing levels, whose target follows the
  player's own sound levels (`derived`).

## How it is built

- **The early phase** is described in `setup-framework.md`: the feature's `early` function runs
  at LittleTurtle's ADDON_LOADED ("loaded") and at PLAYER_LOGIN ("login").
- **Prompts.** Each question or setting is a table in `PROMPTS`: when it has to be written
  ("loaded", "login" or "pass"), how to find the addon's table, whether the question is open, and
  the things it writes. The pass runs every prompt again, so switching the feature on in mid-session
  answers what is still open.
- **Only while open** (after the first run, and on an account an earlier version set up). A
  question the player or an earlier install answered is left, and nothing is
  recorded. So a v1 or v2 player keeps every choice; for them the feature sets the settings
  (Spoken's invitation, Shortest Path's notice, the fishing levels, Questie's tracker) and says so
  in one line.
- **A setting** (`setting = true`) is not a question. Each of its things has its own `open`:
  LittleTurtle's to set while LittleTurtle has not set it before and it is on the addon's
  default. `/lt addons` sets it again over the player's own.
- **Saved and put back.**
  - `LittleTurtleDB.account.addons[id] = { was = value }` (an empty table for nil), Spoken's
    invitation in the character's record, the written value in the ledger.
  - Switching off puts a thing back only where it still holds what LittleTurtle wrote, and the keys
    of one answer together or not at all.
  - This is stricter than the other features, which put every backup back.
- **`/lt addons`** sets the settings again and never answers a question a second time.
- **Questie's tracker** is two prompts, `q.tracker` (the four sizes, the width and the height) and `q.play` (the play
  buttons), so that the help page can say each by itself. Both are written at "login".
  - Why "login" and not "loaded": at PLAYER_LOGIN every addon has loaded, so Questie's settings
    are real whatever the load order. Questie's start-up only begins in its own PLAYER_LOGIN
    handler, on a later frame, and the tracker is built far into it. So the values are there
    before the first draw, whichever handler the game runs first, and Questie is not called.
  - Written later (the switch or `/lt addons` in mid-session, a restore), Questie is told with
    `QuestieLoader:ImportModule("QuestieTracker"):Update()`, in an error trap, only when
    `Questie.started == true` and not in combat.
  - While Questie is still starting the values are written and the call is skipped. That is
    unlike its chooser, which waits for the next login: nothing reads these values but the
    tracker's own draw.
  - A missing or failing `Update` is not an error, asks for no reload, and is not said on the
    help page. Questie reads the values at its next redraw (any quest change).
- **A new setting on a record that exists** (v3-beta1 has the feature without the tracker):
  - The early phase runs every prompt at every login, so the values are written at
    PLAYER_LOGIN with no look at the record. That is what gives the right first draw.
  - The data file's signature has changed, so the pass brings the feature up to date. What the
    early phase wrote is counted there (`told.early` in `M:Apply`), which gives the one line
    "brought up to date: Other addons' setup.".
  - v1 and v2 have no record of this feature: it is applied for the first time, with its usual
    line, which now names Questie.
  - Nothing is written, saved or said for a value the player had already changed.
- **A new setting in a group that an install already has** (the width; v3-beta2 has the four
  sizes and the play buttons):
  - It works the same way, and needs no code for it. A thing is judged by its own id
    (`qtk.trackerWidthRatio`). Nothing has claimed a new id, so it is open while it is on
    Questie's default.
  - It is written at the next PLAYER_LOGIN, saved first, and put in the ledger. The pass then
    says "brought up to date: Other addons' setup." once.
  - The sizes' backups and ledger entries stay as they were.
  - A width the player had chosen is left, with nothing recorded. `/lt addons` sets it.
  - No `revision` bump: the data file changed, and the signature notices that.
  - Tested with the data of v3-beta2 as `newVersion` (`beta2` in the ADDONS block).
  - The height (2026-12-01) is the second setting added this way. A v3-beta3 install has the
    sizes, the play buttons and the width; `qtk.trackerHeightRatio` is new to it. Tested with
    the data of v3-beta3 as `newVersion` (`beta3`). A v3-beta2 install gets the width and the
    height at the same login, with one line.
- **A managed value that gets another target** (the height, 0.66 to 0.60, 2026-12-01):
  - No code for it either. A thing that still holds what the ledger says LittleTurtle wrote
    gets the new target (`Judge`: "it still holds what LittleTurtle wrote and the data file
    says another value by now").
  - Written at the next PLAYER_LOGIN, with one line from the pass. The backup is not touched:
    it stays what the setting was before LittleTurtle.
  - A value the player changed since is left and becomes theirs.
  - Tested with the data of v3-beta4 as `newVersion` (`beta4`).
- **OneForAll's news** have no setting: its `ShowNews` function is replaced by one that does nothing
  from ADDON_LOADED until 10 seconds after PLAYER_LOGIN. Nothing is saved for it.
- **Never breaks another addon.** Every prompt runs in `pcall`; a missing addon, table or function
  makes it do nothing, and the help page lists it under "Not set".
- **Unverified:** all of it. Nothing has run in game; what to check is at the end of
  `first-run-windows.md` and in open item 12 in `open-items.md`.

## Easy to break

- A prompt's `at`. Each is the latest moment that still comes before its addon decides. Forever
  Fishing is the opposite: never before the pass, or its own reset wipes the levels.
- OpenMap's `presetAsked` is nil, not false, on a new install at ADDON_LOADED; it is recorded and
  put back as false.
- Questie is not written while it is starting (`Questie.started == false`), and `questPOI` not in
  combat: both wait for the next login. That is its chooser. Its tracker values are written at
  any time; only the call into Questie is held back.
- A tracker thing is open only while `not claimed and live == Questie's default`. Without
  `not claimed`, a player who sets a size back to Questie's default gets it overwritten at the
  next login.
- The tracker's defaults are in `Modules/OtherAddons.lua` (`TrackerThing`), not in the data
  file. A Questie that changes a default makes that value "the player's own": it is then left.
- A tracker key that Questie does not have (nil) is not written.
- `TrackerWidth` and `TrackerHeight` (the size a player drags the tracker to) are never written.
  The harness checks that with a dragged size, at login, at `/lt addons` and at the switch, for
  the width and again for the height.
- The sharing disclosure. The harness asserts it on the page, in the chat line and in both docs.
- `tests/harness.py` models every one of these addons from the notes (`world.prompts`). When an
  addon changes, change the notes, the mock and the prompt together.

## The two profiles and Spoken (2026-12-02)

- Two parts of the feature are files of their own, called from `Modules/OtherAddons.lua`'s
  apply, restore, surroundings and help page. Neither is a prompt: they answer no question.
  - `Modules/OtherAddonsQuestie.lua` (`ns.questieSetup`): Questie's profile. `questie.md`.
  - `Modules/OtherAddonsBaganator.lua` (`ns.bags`) with `OtherAddonsBaganatorData.lua`:
    Baganator's profile. `baganator-auctionator.md`.
- Spoken's six settings are five more prompts (`spoken.md`).
- **Questie's old prompts stay.** "q.tracker" and "q.play" find nothing while Questie has
  profiles (`LegacyQuestieSaved`), and the chooser's two profile values have no line then, so
  what a beta wrote of them is released at PLAYER_LOGIN. They are kept for the switch (which
  puts back what the betas wrote) and for a Questie without profiles, which is also how the
  harness makes a beta's record.
- **Waiting for Questie.** The profile can only be switched once Questie has started, after
  the pass. `WatchQuestie` looks every 2 seconds for 10 minutes, and the feature's surroundings
  carry "questie-profiles:starting" only while an apply of this session waits. See "What it
  does, in order" in `questie.md`. Easy to break: making that token depend on
  `Questie.started` alone makes the feature look stale at every login.
- **One line per login.** The look that follows Questie's start is brought up to date with a
  summary of its own and says a line only when the session's apply said none.
- **Each value has one owner.** The profile's values are `questieProfile`; Map marks' Questie
  values stay Map marks' and are written into the same profile; the game's coordinates are Map
  marks'; the sound volumes outside fishing are Game settings'.
