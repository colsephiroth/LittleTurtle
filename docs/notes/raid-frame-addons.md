# Raid-frame addons for Forever (survey, 2026-12-01)

Owner's goal: keep the game's raid-style frames (too useful to give up) but make them look like
they belong to the Blizzard UI, like the ordinary unit frames (gold name above the bar, standard
bar art, ideally a portrait). BetterBlizzFrames judged "better, just not really blizzlike".
From CurseForge data (CFWidget mirror), `.toc` files and reading downloaded Forever builds;
nothing run in game, no screenshots viewed.

No addon turns raid-style frames into full portrait unit frames.

## Closest skin: Improved Forever Unit Frames

CurseForge project 1753373, slug `improved-forever-unit-frames`, author delete20, MIT, 131 KB,
6.8K downloads, Forever only, 23 releases since 2026-10-18 (newest 1.2.2, 2026-11-30).
- `Raid.lua` (579 lines) draws over the game's compact frames (CompactRaidFrameN,
  CompactRaidGroupNMemberN, CompactPartyFrameMemberN): Forever's bronze border, dark slot behind
  the bars, bronze line between health and power, Forever's bar fill. Adds a dispel highlight.
- Keeps the game's frames: Edit Mode placement, the bundled layout, click-casting, auras, range
  fading untouched. No portrait on raid frames; name stays inside the frame.
- `healthColor = "game"` follows `raidFramesDisplayClassColor`; green needs that CVar at 0.
- All nine setting groups start enabled; defaults enlarge player and target frames with 3D
  portraits and a swing bar. LittleTurtle would set `enabled = false` on player, pet, target,
  tot, focus, focustot, party in `ImprovedForeverUnitFramesDB.profiles.Default`, keep `raid`
  (enabled, border, powerSep, dispel true; background "forever"; barTexture "forever";
  healthColor "game") and `partyraid.sameAsRaid = true` (defaults).
- Saved data: `ImprovedForeverUnitFramesDB = { profiles = { Default = {...} }, chars = {...},
  schema }`; read at its ADDON_LOADED, starts at PLAYER_LOGIN; `/ifuf export|import`.
- Unverified: that disabled groups leave stock frames fully untouched; CurseForge comments.

## Portrait add-on: RaidPortraitsForever

Project 1811227, author scorchstar, MIT, 199 KB, 147 downloads, 5 releases 2026-11-16..26.
Adds a portrait (3D, 2D or class icon) beside each raid-style party frame (raid frames optional,
off by default). Options: position, round 2D shape, border colour (gold available). Saved:
`RaidPortraitsDB` per character, `RaidPortraitsLooks`/`RaidPortraitsGlobal` per account. Very
young; changelog shows taint fixes. Not checked together with Improved Forever Unit Frames.

## Replacement with the ordinary-frame look, party only: Simple Party Frames Forever!

Project 1789809, author fried_breakfast, All Rights Reserved, 62 KB, 3.1K downloads. Theme
"Blizzard default (Forever)": round gold-ringed portrait, name plate, gold-edged bars
(`theme = "CLASSIC"`, `healthColor = "GREEN"`, `classColorName = false`). Five portrait frames,
hides in a raid; hides the game's party frame so the Edit Mode layout no longer places the
party. Dispel highlight on the icon only, off by default.

## Others

RaidFrameSettings (688930, GPL-2.0, Forever build 4.7.0): mature generic skin, no portraits, no
Forever art. BetterBlizzFrames: Forever build exists, tweaks only. Classic Frames, DefaultFrames:
old Blizzard art. Cell, Enhanced Raid Frames, PitBull 4, Shadowed Unit Frames: no Forever build.
Grid2, VuhDo, HealBot, Aptechka: Forever builds, healer grids with their own look.
