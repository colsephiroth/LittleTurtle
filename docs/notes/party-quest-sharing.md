# Party quest sharing

- What is here: the owner's rule for the minimap button's right-click in full, and what is
  easy to break.
- Moved here from `CLAUDE.md` on 2026-12-01. The wording is the old file's.
- Code: `Modules/PartyQuests.lua`.
- Why sharing is one click per quest (`QuestLogPushQuest()`): "Platform facts" in `CLAUDE.md`.
- Unverified in the game: `unverified.md`, under `Modules/PartyQuests.lua`.
- Still to do in game, and the decisions left with the owner: item 10 in `open-items.md`.
- Tests: `PARTY OK` (`testing.md`).

## The rule

- **The minimap button's right-click switches Party quest sharing on or off** (the owner's decision,
  2026-12-01: "the minimap button for party quest sharing should toggle whether it's active on right
  click").
  - It replaces the earlier rule that the minimap button toggles nothing and that toggles live in
    the options panel only.
  - What follows from it:
    - It is the module's own switch: "Enable" under Party quest sharing,
      `LittleTurtleDB.enabled.PartyQuests`, one for the account. The button and the panel write the
      same value, so they always agree.
    - Off: the button stays on the minimap, dimmed. No Share button appears on accepting a quest. A
      left-click and `/lt share` share nothing and say in chat that sharing is off and how to switch
      it on.
    - On: left-click offers all quests, as before. Each toggle prints one short line. The tooltip
      shows the state and the clicks.
    - "Minimap button" in the options hides the button itself, on or off.

## Easy to break

- Party quest sharing: the minimap button is made at `PLAYER_LOGIN` whether the module is on or off
  (`OnInitialize`), and `/lt share` stays registered while it is off; both then say that sharing is
  off. The button is dimmed by the module's switch only, not by "Share button when you accept a
  quest".
