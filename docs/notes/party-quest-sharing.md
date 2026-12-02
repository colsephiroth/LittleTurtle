# Party quest sharing

- What is here: the owner's rule for the minimap button's right-click in full, the button's
  yellow question mark and its place among the collected buttons (2026-12-01), and what is easy
  to break.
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
    - It is the module's own switch: "Share quests with my party" under Party quest sharing
      (until 2026-12-01 "Enable"),
      `LittleTurtleDB.enabled.PartyQuests`, one for the account. The button and the panel write the
      same value, so they always agree.
    - Off: the button stays on the minimap, dimmed. No Share button appears on accepting a quest. A
      left-click and `/lt share` share nothing and say in chat that sharing is off and how to switch
      it on.
    - On: left-click offers all quests, as before. Each toggle prints one short line. The tooltip
      shows the state and the clicks.
    - "Minimap button" in the options hides the button itself, on or off.

## The question mark, and the collector (2026-12-01)

- The owner: "the party quest icon should be the yellow question mark".
- Until then the button was the turtle. The turtle is now the collector's button
  (`minimap-buttons.md`), and Party quest sharing has a button of its own:
  `LittleTurtlePartyQuestButton`, made by `ns:NewRimButton` (`Core/RimButton.lua`).
- The art is the game's own: `Interface\GossipFrame\ActiveQuestIcon`, 16 pixels, on the standard
  minimap-button disc and ring.
  - It is the icon a quest giver shows for a quest that is ready to hand in.
  - It exists on Forever: the game's own code for build 1.60.1.71139 returns that file from
    `QuestUtil.GetQuestIconActive` (`Blizzard_FrameXMLUtil/Mainline/QuestUtils.lua`) for a
    complete quest. The same build's atlas list also has `QuestTurnin` (32 pixels), which was
    not used: a file path needs no atlas call.
  - How it looks at 16 pixels under the ring was not seen.
- Its behaviour is unchanged: left-click offers all quests, right-click switches sharing on or
  off, dimmed while off, the same tooltip, "Minimap button" in the options hides it.
- What changed in the words: the chat line and the help page say "the question mark button"
  where they said "the minimap button", because the turtle's right-click now opens the options.
- It is an ordinary minimap button. The Minimap buttons module collects it like any other
  addon's, so by default it is in the turtle's bar. With that module off, or standing back, it
  is on the rim. Its help page says which.
- On the rim its first place is 25 degrees clockwise from the turtle. Dragged, its angle is
  `LittleTurtleDB.modules.PartyQuests.buttonAngle`. It can't be dragged while it is in the bar.
- The old key `minimapAngle` went to the turtle: see "Existing players" in `minimap-buttons.md`.

## The art beside its title in the help window (2026-12-01)

- The owner, playing the beta: "our icon in the box for the quest sharing's title should be
  something about quest sharing not littleturtle".
- Where the turtle was: the help window draws LittleTurtle's logo, 40 pixels, beside every
  page's title (`Core/IntroWindow.lua`). On the Party quest sharing page that read as the
  turtle standing for quest sharing.
  - It was the only place. The minimap button already wears the question mark, the Share box
    is the game's plain button with a close button and no art, and the tooltip's first line is
    text.
  - The request was first read as "the box with the Share button". That box has no icon and no
    title, so nothing was changed there. If the owner meant another place, it is not built.
- What was built: a page can name its own art (`icon`, and `iconAtlas`, in
  `ns:RegisterIntroPage`). The Party quest sharing page names the yellow question mark. Every
  other page keeps the turtle, also Minimap buttons, where the turtle is the subject.
- Which art, and why:
  - `Interface\GossipFrame\ActiveQuestIcon`, the file the minimap button uses. It is known to
    be on this client, and the two then match.
  - It is 16 pixels and the box is 40. So where the client says it has the atlas `QuestTurnin`
    (`C_Texture.GetAtlasInfo`), that is drawn instead: the same question mark as the map draws
    it, 32 pixels. The file is set first either way, so the box is never empty.
  - Looked at and not taken: the Party Sync art (`QuestSharing-DialogIcon`,
    `QuestSharing-QuestLog-Button` in `Blizzard_FrameXML/QuestSession`). It says "share" best,
    but Party Sync is a retail feature, and the UI source can't show that the atlas is in the
    Forever client's art. The quest log's own Share Quest button is a text button with no art.
    `Interface\QuestFrame\UI-QuestLog-BookIcon` says "quest log", not "share".
- Not seen in game: how either looks at 40 pixels, and whether `QuestTurnin` is there.

## Easy to break

- When the button is first made, the module calls `MinimapButtons:Scan()`, so the collector
  takes it at once. Its clicks, dimming and tooltip must not depend on where it is parented.
- Party quest sharing: the minimap button is made at `PLAYER_LOGIN` whether the module is on or off
  (`OnInitialize`), and `/lt share` stays registered while it is off; both then say that sharing is
  off. The button is dimmed by the module's switch only, not by "Share button when you accept a
  quest".
