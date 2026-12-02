# Party-frame power bars (research, 2026-12-01)

Sources: Forever UI source `Gethe/wow-ui-source` branch `forever` (commit d9c22e3, build 1.60.1
71139); a third-party dump of the client's variables, `Ketho/BlizzardInterfaceResources` branch
`forever` (`CVars.lua`); LittleTurtle's files. Nothing run in game.

- The bundled Edit Mode layout uses raid-style party frames (UseRaidStylePartyFrames = on,
  horizontal, 118 x 72 px, border on, sorted by role, opacity 80%, at TOPLEFT 660, -787; since
  2026-12-02 at TOP -1, -787: `bundled-data.md`).
- Raid-style frames show a power bar only when `raidFramesDisplayPowerBars` is "1" (default "0").
  Companion `raidFramesDisplayOnlyHealerPowerBars` (default "0"): with "1" a bar shows only for
  units whose assigned role is HEALER, so it must be "0" for every member's bar.
- Both are stored per character, as is `raidFramesDisplayClassColor`.
- Menu: Options > Gameplay > Interface > Raid Frames > "Display Power Bars". Not an Edit Mode
  setting. The same variable covers raid frames; no party-only switch. Classic-style party
  frames always show the bar.
- Setting the variable redraws at once via CVAR_UPDATE; no nudge, no reload.
  `CompactUnitFrameProfiles_ApplyCurrentSettings` does not exist on Forever. Keep it out of
  combat (the redraw touches protected frames).
- The bar takes 8 px of frame height (62 of 72 px left for health in the bundled layout).
- OneForAll has a switch "Power bars: raid frames" for the same variable in its welcome setup;
  it writes the variable directly and is not part of its profile.
- Lines for `Modules/GameSettingsData.lua`:
  `{ "raidFramesDisplayPowerBars", "1", "power bars (mana, rage, energy) on party and raid frames" }`
  `{ "raidFramesDisplayOnlyHealerPowerBars", "0", "power bars for every role, not only healers" }`
- In-game check: `/dump C_CVar.GetCVarInfo("raidFramesDisplayPowerBars")` should give value,
  default "0", false, true; `/console raidFramesDisplayPowerBars 1` in a party should show the
  bars with no reload.

Found on the way:
- Adoption gap: a v1/v2 character's first login on a ledger version adopts the present state, so
  a target new since v2 would be left off. Fix requested in the `help-window` build: a frozen v2
  baseline so ids v2 did not manage count as new.
- `Modules/LayoutData.lua` has one NUL byte at the end of the layout string, before `]==]`.
- The full Forever UI source is public at `Gethe/wow-ui-source` branch `forever`.

Where this stands in the repo (added 2026-12-01, when the note was copied in):
- Both lines are in `Modules/GameSettingsData.lua`.
- The adoption gap is closed: records of v1 and v2 are judged against the frozen v2 baseline
  (`setup-framework.md`).
- The NUL byte is open item 11 in `open-items.md`.
