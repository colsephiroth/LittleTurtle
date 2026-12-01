# A light skin for raid-style party frames inside LittleTurtle (research, 2026-12-01)

From the Forever UI source (`Gethe/wow-ui-source` branch `forever`, build 1.60.1.71139) and the
atlas list of the same build (`Ketho/BlizzardInterfaceResources` branch `forever`). Nothing run
in game; nothing visual judged. Owner's priority: the five raid-style PARTY frames (118 x 72,
horizontal); raid frames are secondary. Status: not built; owner is first trying the addons in
`raid-frame-addons.md` in game.

## Findings

- Forever re-arts unit, party and nameplate art in its own sheets (`...c60`) under the same atlas
  names; the raid frame sheet has no `c60` version, so compact frames keep Mainline's flat art.
- Compact name font is `GameFontHighlightSmall` (inherits the party frame's `GameFontNormalSmall`);
  only the colour differs (white vs gold).
- Bar textures are set once in XML and never re-applied by Blizzard's Lua, so a swap sticks and
  must be put back by hand on switch-off.
- With LittleTurtle's OneForAll profile (`classColors = true`) the ordinary player-unit frames are
  class-coloured with `Interface\TargetingFrame\UI-StatusBar`; "like the rest of the UI" therefore
  means that texture with class colours.
- The bundled party layout's Edit Mode Template is "Buffs On Top" (name centred). "Legacy" puts
  the name top left. In `Modules/LayoutData.lua` the Party blob `'$(#)$-Q.G/$1#3#5$6(7A8&9*`
  occurs once: `5$` -> `5#` is Template Legacy; `7A` -> `7U` is opacity 100%.
- Aura icons are drawn by the secure `Blizzard_PrivateAurasUI`; out of reach.
- Settings alone cannot give a gold name, unit-frame bar art, a portrait or frame art.
- Ordinary party frame: 120 x 53, art atlas `UI-HUD-UnitFrame-Party-PortraitOn` (fixed 120 x 49
  picture, cannot be stretched to 118 x 72), portrait 37 x 37 circle-masked, gold name above a
  70 x 10 health bar, 74 x 7 power bar in pre-coloured art per power type.
- OneForAll offers nothing for compact frames beyond the two CVars LittleTurtle already sets.

## Spec, option 3 (light skin)

Plain module (not a setup feature; nothing is saved by the game). Weak-keyed table of skinned
frames. Asset names and numbers in a data file.

Filter in every hook: module enabled; not `frame:IsForbidden()`; `frame.groupType` is
`CompactRaidGroupTypeEnum.Party` or `.Raid` (nameplates share this code and have no groupType).

Hooks (`hooksecurefunc`, once):
1. `CompactUnitFrame_UpdateAll`: on `frame.healthBar:GetStatusBarTexture()`
   `SetTexture("Interface\\TargetingFrame\\UI-StatusBar")`, `SetHorizTile(false)`,
   `SetVertTile(false)`. Name strip only if
   `EditModeManagerFrame:GetRaidFrameAuraOrganizationType(frame.groupType)` is
   `Enum.RaidAuraOrganizationType.Legacy` and `frame:GetHeight() >= 56`:
   `frame.healthBar:SetPoint("TOPLEFT", frame, "TOPLEFT", 1, -19)`. Then the power step.
   (Hook UpdateAll, not DefaultCompactUnitFrameSetup: existing frames hold the unhooked function.)
2. `CompactUnitFrame_UpdatePowerColor`: skip without a shown `frame.powerBar`; token from
   `UnitPowerType(frame.displayedUnit)` guarded with `issecretvalue`; for MANA, RAGE, ENERGY,
   FOCUS, RUNIC_POWER on a connected unit `SetAtlas("UI-HUD-UnitFrame-Party-PortraitOn-Bar-<Mana|
   Rage|Energy|Focus|RunicPower>")` and `SetStatusBarColor(1,1,1)`; otherwise
   `SetAtlas("UI-HUD-UnitFrame-Party-PortraitOn-Bar-Mana-Status")` and keep Blizzard's colour.
3. `CompactUnitFrame_UpdateName`: `frame.name:SetVertexColor(NORMAL_FONT_COLOR:GetRGB())`.

Apply pass on enable and one frame after PLAYER_ENTERING_WORLD / GROUP_ROSTER_UPDATE over
`CompactPartyFrameMember1-5`, `CompactPartyFramePet1-5`, `CompactRaidGroup1-8Member1-5`,
`CompactRaidFrame1..n`.

Restore on disable: health `SetAtlas("RaidFrame-Hp-Fill")` with both tile flags true; power
`SetAtlas("_RaidFrame-Resource-Fill")`, horizontal tile true, vertical false, tint from
`PowerBarColor[token]`; health bar TOPLEFT back to (1,-1); name white.

Taint rules: post-hooks only; never call Blizzard `CompactUnitFrame_*` / `DefaultCompact*Setup`
functions; never write a field on the frame or into the default option tables; never call
SetSize, SetPoint, Show, Hide or SetAttribute on the unit frame itself (children only).

## Outline, option 4 (portrait; party only, Legacy only, height >= 56)

Portrait 30 x 30 at TOPLEFT (5,-5), `SetPortraitTexture`, circle mask, ring from atlas
`UI-HUD-UnitFrame-TotemFrame` scaled to about 41 px (or the left 47 px of the party frame
picture); refresh in the UpdateAll hook and on UNIT_PORTRAIT_UPDATE / PORTRAITS_UPDATED from the
addon's own event frame. Re-anchor `frame.roleIcon` to TOPLEFT (42,-2); health bar TOPLEFT to
(42,-19). Costs about 40 px of bar width. Ready check, centre status icon and big defensive stay
centred on the frame. Sizes need eyes on the game.

## In-game checks

`/dump C_Texture.GetAtlasInfo("UI-HUD-UnitFrame-Party-PortraitOn-Bar-Mana")` returns a table;
with `/console taintLog 1`, join, leave and summon a pet in combat without blocked actions; a
dungeon with friendly nameplates without forbidden-object errors; switch-off restores the stock
look without a reload.

## Owner decisions needed if built

Class colours or green; Party Template to Legacy and opacity to 100%; on by default or not; how
the "no reskins" rule in CLAUDE.md should read (this uses only Blizzard assets but is a reskin).

## Addendum: sized for the five party frames (replaces the option 4 outline above)

With party-only scope a portrait is reasonable: at 118 x 72 the health bar is still about
74 x 44. Recommended: skin and portrait in one module for party frames, the portrait as its own
checkbox. Prerequisite: Party Template Legacy (`5$` -> `5#`).

Conditions for the name strip and portrait: `frame.groupType == CompactRaidGroupTypeEnum.Party`,
Template Legacy, `frame:GetHeight() >= 56`. Otherwise only bar textures and the gold name (this
also keeps both off raid frames at 98 x 44).

| Element | In the post-hook on CompactUnitFrame_UpdateAll | Restore |
|---|---|---|
| Health bar texture | `Interface\TargetingFrame\UI-StatusBar`, tile flags off | atlas `RaidFrame-Hp-Fill`, tile flags on |
| Health bar, no portrait | TOPLEFT (1,-19) | (1,-1) |
| Health bar, with portrait | TOPLEFT (43,-19) | (1,-1) |
| Name, with portrait | ClearAllPoints; TOPLEFT (45,-3) and TOPRIGHT (-3,-3) on the frame | TOPLEFT to `frame.roleIcon` TOPRIGHT (0,-1) and TOPRIGHT (-3,-3) |
| Name colour | NORMAL_FONT_COLOR (UpdateName hook) | white |
| Portrait | own texture 30 x 30 at TOPLEFT (5,-5), layer BORDER, `SetPortraitTexture(tex, frame.displayedUnit)`, mask atlas `CircleMask` | hide |
| Ring | own texture, atlas `UI-HUD-UnitFrame-TotemFrame`, 41 x 41, centred on the portrait offset (1.4,-2), ARTWORK sublevel -1 | hide |
| Power bar art | as in the spec above (UpdatePowerColor hook) | atlas `_RaidFrame-Resource-Fill` |

- Do NOT touch `frame.roleIcon` (secret-safe helper, size may be a secret value); move the name
  instead. The role icon then sits on the portrait's corner as a badge.
- Only the TOPLEFT point on the health bar (Blizzard resets TOPLEFT and BOTTOMRIGHT each setup).
- The power bar follows the health bar's left edge, leaving a 42 x 9 dark patch under the
  debuffs; optional knob, off by default: power bar TOPLEFT to frame BOTTOMLEFT (1,7).
- Portrait refresh: UpdateAll hook, plus own event frame on UNIT_PORTRAIT_UPDATE (compare the
  unit to `frame.unit` as plain strings) and PORTRAITS_UPDATED.
- Create textures and masks in the apply pass outside combat.
- Debuffs (Legacy): bottom left, 3 per row, 11 px; a second row overlaps the ring by about 2 px.
- One or the other: running this alongside Improved Forever Unit Frames or Simple Party Frames
  would have two skins fighting over the same frames.
- Unverified: how the ring looks at 41 px, the role icon as a badge, CreateTexture/
  CreateMaskTexture on a compact frame in combat.
