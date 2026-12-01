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
- **The facts (which setting, when it is read, what was verified in which source file) are in
  `first-run-windows.md`. Read that before changing a prompt; do not copy it in here.**

## The owner's decisions

- The owner's decisions, all 2026-12-01, final:

| Prompt | Answer |
| --- | --- |
| OneForAll setup window | Marked as seen, nothing switched on (its "Recommended settings" button would undo parts of the setup) |
| OneForAll news popup | Does not open by itself; `/ofa news` still works |
| Questie objective chooser | "Blizzard Objectives" |
| QuestieTrace data collection | No |
| OpenMap "Choose your map" | "OpenMap" |
| OpenMap "Share where you are" | On ("openmap should default to sharing location as the preselect if possible"). Must stay disclosed: help page, options tooltip, first chat line, README, CurseForge description |
| Spoken welcome, and its invitation in chat | Seen with defaults kept; hidden |
| Shortest Path's and OpenMap's "what's new" | Silenced |
| Baganator welcome | Left alone: "for baganator just leave it's popup for now". No hiding, no pre-seeding, no view chosen, its settings not even read |
| "A newer version is available" (OneForAll `versionNotice`, OpenMap `updateNotice`) | Left alone |
| Forever Fishing | "preconfigure it to have the other sounds at like 20%ish rather than muted": 20% for music, ambience and dialogue, or the player's own level where that is lower |

## How it is built

- **The early phase** is described in `setup-framework.md`: the feature's `early` function runs
  at LittleTurtle's ADDON_LOADED ("loaded") and at PLAYER_LOGIN ("login").
- **Prompts.** Each question or setting is a table in `PROMPTS`: when it has to be written
  ("loaded", "login" or "pass"), how to find the addon's table, whether the question is open, and
  the things it writes. The pass runs every prompt again, so switching the feature on in mid-session
  answers what is still open.
- **Only while open.** A question the player or an earlier install answered is left, and nothing is
  recorded. So a v1 or v2 player keeps every choice; for them the feature sets the three settings
  (Spoken's invitation, Shortest Path's notice, the fishing levels) and says so in one line.
- **Saved and put back.**
  - `LittleTurtleDB.account.addons[id] = { was = value }` (an empty table for nil), Spoken's
    invitation in the character's record, the written value in the ledger.
  - Switching off puts a thing back only where it still holds what LittleTurtle wrote, and the keys
    of one answer together or not at all.
  - This is stricter than the other features, which put every backup back.
- **`/lt addons`** sets the settings again and never answers a question a second time.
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
  combat: both wait for the next login.
- The sharing disclosure. The harness asserts it on the page, in the chat line and in both docs.
- `tests/harness.py` models every one of these addons from the notes (`world.prompts`). When an
  addon changes, change the notes, the mock and the prompt together.
