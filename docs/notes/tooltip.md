# The tooltip at the mouse (`Modules/Tooltip.lua`)

- What is here: the owner's decision, what the game and OneForAll do, what was built, and what
  only the game can confirm.
- Built 2026-12-01, harness only. Read in the Forever UI source and OneForAll 6.7.1. Nothing was
  run in game.
- Tests: the end of `OPTIONS OK` (`testing.md`).

## The decision

- The owner (2026-12-01): "look into reducing the tooltip fade out delay, feels like it stays
  forever right now especially in combination with it appearing by the cursor".
- Four ways were offered: hide at once everywhere, a short linger, hide at once only at the
  mouse, or the tooltip back in the corner. The owner: "i like option 3".
- So: the tooltip is hidden at once when the mouse leaves, but only while it is at the mouse.
  In the game's corner the game's fade stays.

## What the game and OneForAll do

- The game starts a fade with `GameTooltip:FadeOut()`. Two callers in the Forever UI source:
  - `GameTooltipDataMixin:SetWorldCursor` (`Blizzard_GameTooltip/Mainline/GameTooltip.lua`):
    the mouse left a unit or an object in the world, and the tooltip had the default anchor.
    With the game's own cursor anchor it calls `Hide()` instead.
  - `UnitFrame_OnLeave` (`Blizzard_UnitFrame/Mainline/UnitFrame.lua`): the mouse left a unit
    frame. The first research note missed this one.
- The fade itself is the game's engine: about a second of holding, then about a second of
  fading (from the wiki, not measured). No console variable, game option or Edit Mode setting
  changes it, and OneForAll has no option for it.
- The default anchor (`GameTooltip_SetDefaultAnchor`, `Blizzard_SharedXML`): the tooltip is
  owned with `ANCHOR_NONE` and gets one anchor, to `GameTooltipDefaultContainer` (the Edit Mode
  frame in the corner), or to `SharedTooltipDefaultContainer` where the first does not exist.
- OneForAll's "Tooltip at the mouse" (`qol.tipMouse`, on in the bundled profile, with
  `tipMouseNoDungeon` and `tipMouseNoPvP`): a hook after `GameTooltip_SetDefaultAnchor` owns the
  tooltip again and anchors it to `UIParent` at the pointer, at every frame until it hides. It
  does nothing in dungeons, raids and battlegrounds with those two switches, or with the option
  off. The fade is untouched, so a fading tooltip follows the pointer.

## What was built

- A module of its own, `Tooltip`, with one switch and no options. On by default. It is not a
  setup feature: it saves nothing and puts nothing back.
- `hooksecurefunc(GameTooltip, "FadeOut", ...)`, put in once when the module is first switched
  on (at login for most). It stays in. The switch is the flag the hook looks at (`M.enabled`),
  so off is the game's behaviour again at once.
- The hook, in a `pcall`:
  - Does nothing while the module is off, or for another tooltip than `GameTooltip`.
  - Reads the first anchor (`GetPoint(1)`). Relative to `GameTooltipDefaultContainer` or
    `SharedTooltipDefaultContainer`: the corner, nothing is done. A tooltip that has no
    `GetPoint`, or whose `GetPoint` raises: nothing is done.
  - Otherwise `Hide()`. No delay. An anchor that names no frame counts as "at the mouse".
- It reads no text, no unit and no owner, and calls nothing but `GetPoint` and `Hide`.
- A client without `hooksecurefunc`, `GameTooltip` or `GameTooltip.FadeOut`: nothing is hooked,
  nothing is raised, and the next switch-on looks again.
- Unit frames: with OneForAll's option on, a unit frame's tooltip is at the mouse as well, and
  is hidden at once like the others.
- Not possible: a shorter fade. The length is the engine's. A linger was not asked for.
- Where it shows:
  - The options page: a header "Tooltip" at the end, with "Hide the mouse tooltip at once".
  - The help window: one line on the Quest and vendor helpers page, while the bundled profile
    has `tipMouse` on and the module is on.
  - README ("Quest and vendor helpers", and the Options table) and the CurseForge description
    ("Good to know").

## Easy to break

- The corner test. Without it the fade is gone in dungeons and battlegrounds too, which the
  owner did not choose.
- The hook is never taken out (`hooksecurefunc` can't be undone) and must not go in twice.
- No `pcall`, no hook: an error here would show at every mouse-over.

## Not verified in game

- That both callers reach the hook (a hook on the frame's own `FadeOut`).
- That `GetPoint(1)` returns the container itself as its second value, and returns at all for
  the game's tooltip in combat.
- That hiding from addon code leaves no taint behind in combat. `GameTooltip` is not protected.
- The fade's timing, and so how different on and off feel.
- Check in game: point at a creature and away, in the open world (gone at once) and in a
  dungeon (fades). The same over the player frame. Then the switch off.

## The health bar under the tooltip (2026-12-02)

- The owner's list of 2026-12-02, under "new ideas": "no health bar on tooltip".
- No game setting and no OneForAll option hides it. The bar is `GameTooltipStatusBar`
  (`GameTooltip.StatusBar`), 8 high, anchored below the tooltip's bottom edge: hiding it
  leaves no gap. The game shows it again for every unit, so `Hide()` does not last; its alpha
  does.
- Built in the same module: an option `hideHealthBar`, on by default, a row of its own under
  "Tooltip" on the options page ("Hide the tooltip's health bar").
  - `SetAlpha(0)` when the saved settings are there (the module's `OnInitialize`), and again,
    0 or 1, when the box changes. A box that is unticked at login leaves the bar untouched.
  - It does not depend on "Hide the mouse tooltip at once". The first build tied it to that
    switch although the row is not indented under it; the review of 2026-12-02 separated them.
  - Nothing is saved but the box. A client without the bar, or with one that can't be set:
    nothing, no error.
- Not verified: that the alpha lasts (nothing else sets it), and that no other addon's skin
  of the tooltip relies on the bar.
