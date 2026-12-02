# Where the bundled data came from

- What is here: the origin of the bundled Edit Mode layout, game settings and OneForAll
  profile.
- Moved here from `CLAUDE.md` on 2026-12-01. The wording is the old file's.
- The keybinding scheme and its origin: "The scheme" in `keybindings.md`.
- The power bars on party frames in detail: `party-power-bars.md`.
- The NUL byte at the end of the layout string is open item 11 in `open-items.md`.

- Layout: the owner's "cole layout" from `WTF\Account\<acct>\edit-mode-cache-account.txt`, converted
  to an export string (`5 <type> 59 <systems>`).
- Game settings: chosen from `config-cache.wtf` (account and character), plus `xpBarText = 1`
  (experience bar text always shown), which the owner asked for on 2026-11-30.
  - Left out on purpose: graphics, sound, frame rate, profanity filter, Lua error display, and
    anything OneForAll manages (camera zoom, soft-target interact, loot outline).
  - On 2026-12-01 the owner asked for power bars on the party frames ("add powerbars to the party
    frames, didn't understand what those were yet"): `raidFramesDisplayPowerBars = 1` and
    `raidFramesDisplayOnlyHealerPowerBars = 0`.
  - The bundled layout uses raid-style party frames, which show no mana, rage or energy bar without
    the first.
  - The tutorials are not set (the owner's decision, 2026-12-01). v1, v2 and v3-beta1 had
    `showTutorials = 0` and `showNPETutorials = 0`, from the owner's own `config-cache.wtf`.
    - The owner's words: the addon is "primarily optimized towards a better out of the box
      experience for players who will probably never hit level 60", so "we should actually probably
      not disable the tutorial by default".
    - The two lines are out of `Modules/GameSettingsData.lua`, and so is the help page's sentence
      "Tutorials are off." with the `off` entry of `ns.gameSettingsHelp` that held it.
    - They stay in `Modules/BaselineData.lua`, which is never edited.
    - What happens on a character an earlier version set up: "A dropped setting in practice: the
      tutorials" in `setup-framework.md`.
- OneForAll profile: the owner's `OFAP1:` export string, converted to a Lua table. One deliberate
  change: `qol.bagSlots = false`, because the owner prefers the game's own free-slot count
  (`displayFreeBagSlots = 1`) and the two overlap.
- The layout and the OneForAll profile carry pixel positions from the owner's screen; they may sit
  differently on other resolutions.
