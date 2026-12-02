# Where the bundled data came from

- What is here: the origin of the bundled Edit Mode layout, game settings and OneForAll
  profile.
- Moved here from `CLAUDE.md` on 2026-12-01. The wording is the old file's.
- The keybinding scheme and its origin: "The scheme" in `keybindings.md`.
- The power bars on party frames in detail: `party-power-bars.md`.
- The NUL byte at the end of the layout string is open item 11 in `open-items.md`.

- Layout: the owner's "cole layout" from `WTF\Account\<acct>\edit-mode-cache-account.txt`, converted
  to an export string (`5 <type> 59 <systems>`).
  - One change since, in place (2026-12-01): the swing timer's three bars show only in combat.
    See "The swing timer" below.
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

## The layout text

- `5 <layout type> <number of systems>`, then ten fields for each system, separated by spaces:
  system, index (`-1` for none, otherwise counted from 0), in its default position (0 or 1),
  point, relative point, relative frame, x, y, `-1`, settings.
- The settings field is two characters per setting: the setting's number and its raw value, each
  as the character 35 above it (`#` is 0, `$` is 1, `U` is 50). A system without settings has a
  lone `#`.
- A slider's raw value counts from the slider's least where its `ConvertValue` is
  `ConvertValueDiffFromMin`, or in steps from it (`ConvertValueDefault`):
  `Blizzard_EditMode/Shared/EditModeSettingDisplayInfo.lua`.
- The text ends with one NUL byte (open item 11). An edit in place must keep it.
- The harness decodes the text this way and compares it with v2's ("The swing timer" in
  `UPDATE OK`).

## The swing timer: only in combat (2026-12-01)

- The owner, playing the beta: "i also don't like that the swing bar shows out of combat". In
  the screenshot a "Main Hand" bar sat under the player frame in a city.
- What decides it, read in the Forever UI source (`Blizzard_SwingTimer/Blizzard_SwingTimer.lua`,
  `SwingTimerMixin:ShouldBeShown`):
  - The console variable `showSwingTimer` (default `0`; the checkbox "Enable Swing Timer" in the
    game's options). Off: never shown. LittleTurtle's Game settings set it to `1`.
  - A weapon for that bar: the off-hand and ranged bars are hidden without one.
  - The Edit Mode setting "Visibility" of the swing timer system (system 29, setting 2,
    `Enum.EditModeSwingTimerVisibility`): 0 Always, 1 In Combat (`UnitAffectingCombat("player")`,
    looked at again on `PLAYER_IN_COMBAT_CHANGED`), 2 Hidden. The game's presets have Always.
  - In Edit Mode the bars always show.
  - No other variable. `GamepadEnableReticleSwingTimer` is the gamepad reticle's own.
- So the game has a built-in way, and it is used. Nothing of Blizzard's frame is hidden from
  addon code.
- The change: in `Modules/LayoutData.lua` the three swing bars (`29 0`, `29 1`, `29 2`: main
  hand, off hand, ranged) have `%$` where they had `%#`: setting 2 from 0 to 1. Three bytes. The
  length, the NUL and everything else are as they were. `showSwingTimer` stays `1` in
  `Modules/GameSettingsData.lua`. `Modules/BaselineData.lua` is untouched.
- Existing installs, through the layout's normal update path (the bundled text's signature
  changed; no `revision` bump):

| The account | What happens at the next login |
| --- | --- |
| New to LittleTurtle | The new layout is installed. The bars show in combat only |
| Set up by a beta (v3-beta1 to v3-beta4; a ledger), layout untouched | The installed layout is replaced by the new one, once for the account. "brought up to date: Interface layout." |
| Set up by v1 or v2 (no ledger), layout untouched | The same: it is compared with v2's layout from the baseline, and replaced |
| Any of them, layout changed in Edit Mode | Left as it is. The bars keep showing all the time. The help page says "/lt layout installs the newer one" |
| The Interface layout switch off | Nothing |

- "Changed" means anything the player did to the LittleTurtle layout in Edit Mode, also moving
  one frame. Such a player sets Visibility by hand (Edit Mode, click a swing bar), or runs
  `/lt layout`, which replaces their layout.
- The other way was not needed: taking `showSwingTimer` out of the game settings would have
  switched the swing timer off for everyone.
- Not verified in game: that the layout text with `%$` converts (the value 1 is in the game's
  own enum, so it should), that the bars appear when combat starts and go when it ends, and
  that an installed layout that was never edited still compares as untouched (the layout's
  measure, the first point under "Check first" in `CLAUDE.md`).


## December 2 game settings

Game settings sets the chosen targeting, camera, social, relaxed ping and audio options.
Music and ambience are left alone during Forever Fishing's temporary mix and revisited on
the next login outside it. Shared settings use the first account backup. Keybindings moves
ping to mouse button 5 and handles another ping key as a displaced binding. Map marks manages
the game's coordinate displays after OpenMap releases the world-map variables.

The bundled OneForAll node-glow snapshot still belongs to that profile. Game settings enables
the interact key directly. Test the interaction after changing OneForAll's node-glow setting.
