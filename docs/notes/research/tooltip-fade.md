# Tooltip fade (research, 2026-12-01)

Owner: "look into reducing the tooltip fade out delay, feels like it stays forever right now
especially in combination with it appearing by the cursor". From the Forever UI source and
OneForAll 6.7.1; nothing run in game.

- Cursor anchoring is OneForAll's `qol.tipMouse` (bundled profile: `tipMouse = true`,
  `tipMouseNoDungeon = true`, `tipMouseNoPvP = true`; `tipMousePos` unset = below right).
  OneForAll re-owns the tooltip with ANCHOR_NONE and repositions it every OnUpdate until OnHide,
  keeping anchor type Default, so the game's fade applies and the fading tooltip follows the
  pointer.
- Game: world tooltips (units, objects) go through `GameTooltip:SetWorldCursor`; on leave it
  calls `self:FadeOut()` (the only FadeOut call in the UI; `Blizzard_GameTooltip/Mainline/
  GameTooltip.lua:978-1022`). Engine timing about 1 s hold + 1 s fade (wiki, unverified here).
  The game's own Cursor anchor hides at once. No CVar, game setting, Edit Mode setting or
  OneForAll option for the fade.
- Fix: post-hook, installed once and gated on a flag:
  `hooksecurefunc(GameTooltip, "FadeOut", function(tt) if enabled and tt == GameTooltip then
  tt:Hide() end end)`; optional delay with C_Timer.After and a generation counter bumped by
  hooks on SetOwner and OnHide; optional "only at the cursor" test: skip when
  `select(2, tt:GetPoint(1)) == GameTooltipDefaultContainer`. GameTooltip is not protected; the
  hook reads no tooltip data. Interface elements, item links, other addons' tooltips never reach
  FadeOut. A true shorter fade is not possible (engine); "short" means hold X then vanish.
- Options: (1) hide at once for all world tooltips (recommended); (2) short linger e.g. 0.2 s;
  (3) only when at the cursor; (4) `tipMouse = false` (corner, fade stays).
- Unverified: timing, the hook being reached, no taint in combat, GetPoint relativeTo.
