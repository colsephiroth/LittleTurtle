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
- `Modules/LayoutData.lua` also holds `ns.layoutLootRolls` since 2026-12-02, after the text.
  It is not part of the layout or of its signature ("Group loot rolls" below).
- The harness decodes the text this way and compares it with v2's ("The swing timer" in
  `UPDATE OK`).

## A layout called "LittleTurtle" that was there already (2026-12-02)

- On a first run (`setup-framework.md`) an installed layout of that name that LittleTurtle has
  no note of, and that is not the bundled one, is replaced. It is saved whole first
  (`LittleTurtleDB.account.layout.replaced`), and the switch puts it back in its place, unless
  the player has deleted the layout since.
- On an account an earlier version set up it is compared and left, as before.
- An edited layout and a newer bundled one: an update is waiting, said once, and
  `/lt reconcile` replaces the layout in place as `/lt layout` does. No copy of the edits is
  kept.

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


## Group loot rolls (2026-12-02)

- The owner's list, under "layout": "better loot roll placement (currently on top of action
  bars)".
- **The layout text was not changed for it.** Loot rolls are not an Edit Mode system: the text
  can't move them. `Modules/LayoutData.lua` grew by one Lua table after the text
  (`ns.layoutLootRolls`), and the text itself is byte for byte what it was, with its one NUL at
  the end. Its signature is the same, so no installed layout is replaced.
- What the game does (`Blizzard_UIPanels_Game/Mainline/GroupLootFrame.lua` and `.xml`,
  `UIParentPanelManager.lua`): `GroupLootContainer` is a bottom-managed frame. It sits above the
  first bar it finds in its default place, and `GroupLootContainer_Update` stacks
  `container.rollFrames[slot]` upward, a hundred apart. The bundled layout has moved those
  bars, so the rolls start at the bottom centre, over the main action bar.
- What was built (`Modules/Layout.lua`): a hook after `GroupLootContainer_Update` that anchors
  each roll frame `BOTTOM` to `UIParent`'s `TOP` at x -398, y -716 + 100 for each further slot.
  The layout has the player frame at TOP -398, -726: a column above it.
- Only while the Layout feature is on and the layout in use is the LittleTurtle one that
  LittleTurtle installed. That includes one the player has changed in Edit Mode (decided in the
  review of 2026-12-02: a player who nudges one frame should not get the rolls back on the
  bars). The first build asked for the untouched layout.
- In combat too: rolls mostly come up then, and the frames are plain ones by the research.
  LittleTurtle's own call of the game's function (to place rolls that are up when the layout
  or the switch changes) waits for combat to end, because that function also sizes and shows a
  frame the game manages.
- Nothing is saved. Switched off, the hook stays and does nothing.
- Not verified: that the frames are not protected, the pixel positions, and what the encounter
  bar, the extra ability button and the talking head do at the same bottom spot (Edit Mode
  systems 4, 5 and 7, in their default place in the layout).

## The game settings of 2026-12-02

- The owner's list, under "wow settings" and "investigate". The research with the game's
  option for each: `research/settings-game-and-loose-items.md`.
- Twelve lines in `Modules/GameSettingsData.lua`: `SoftTargetInteract = 3`,
  `SoftTargetEnemy = 3`, `cameraSmoothStyle = 1`, `occludedSilhouettePlayer = 1`,
  `profanityFilter = 0`, `autoAcceptQuickJoinRequests = 1`, `pingMode = 1`,
  `Sound_EnableSoundWhenGameIsInBG = 1`, `Sound_NumChannels = 128`, `Sound_MusicVolume = 1`,
  `Sound_AmbienceVolume = 1`, `scriptErrors = 0`.
- This takes back "deliberately left out: sound, the profanity filter, Lua error display and
  soft-target interact" of the first version. The owner asked for each by name.
- `scriptErrors = 0` is the answer to "some way to hide lua errors from popping up in the
  middle of my screen". It is the game's default on Forever; the owner's account had it on.
  `/console scriptErrors 1` shows them again.
- **Not here:** the three coordinate settings are Map marks' (they have to be written after
  OpenMap, `openmap.md`), "show low-level quests" was Map marks' already, and the ping key is
  the keybinding feature's (`keybindings.md`).
- **Scope.** The dump of the client's settings has the four sound settings and `pingMode` as
  neither the account's nor the character's: the machine's. The feature's test for "the
  character's" is false for them, so they are saved once, in `LittleTurtleDB.account.cvars`,
  and a second character does not save LittleTurtle's value as what was there.
- **Forever Fishing's mix.** While its fishing bar is open it holds music and ambience down
  and puts back what it found when the bar closes.
  - `ns:IsFishingMixActive()` (in `Modules/OtherAddons.lua`, which knows Forever Fishing) says
    so. While it is true the two volumes are neither judged nor saved nor written.
  - The feature's surroundings say "fishing mix", so the next login outside it sets them.
  - Switching the feature off during the mix puts the rest back and reports the two as not set
    back. The account's ledger is only forgotten when everything is back (it was forgotten
    first before; `Modules/MapMarks.lua` got the same order, which its new parts need).
  - The levels while fishing are the Other addons feature's, 20% (`forever-fishing.md`).
- Not verified: whether 128 sound channels needs a sound restart, whether `profanityFilter`
  survives a relog (the client suggests an account-side sync), where `pingMode` and the sound
  settings are really kept.

### The interact key and OneForAll's node glow

- OneForAll's node glow needs `SoftTargetInteract` at 2 or 3 and `SoftTargetIconGameObject = 1`
  (its `UI/NodeGlow.lua`, 6.7.1). It sets both itself only when "forced": when the player flips
  its switch, or when no `nodeGlowCVars` is saved in its settings. `nodeGlowCVars` is where it
  keeps what the settings were before, to put them back when the switch goes off.
- The bundled profile (`Modules/OneForAllData.lua`) carries the owner's `nodeGlowCVars` and
  `nodeGlow621 = true`. Two things follow on another machine:
  1. OneForAll is not forced at login, so it sets neither of the two. The glow's other three
     settings (range, arc, only in range) are set at every login.
  2. Switching node glow off writes the owner's saved values onto that machine, not that
     machine's own.
- What this batch does: Game settings sets `SoftTargetInteract = 3` itself, as the owner asked
  ("enable interact key"). That covers half of 1.
- What it does not do: `SoftTargetIconGameObject` is not set by anybody on another machine, and
  2 stands. Without the first the game makes no nameplate for objects, which the glow hangs on:
  the glow on herbs and ore may not show on a friend's machine.
- **Recommended, and left with the owner** (open item 16): take `nodeGlowCVars` out of the
  bundled profile. OneForAll then takes its own snapshot on each machine and switches both
  settings on, and its switch gives back that machine's values. It was not done here because
  a change of the profile replaces the stored profile on every untouched install and wants a
  reload, and nobody asked for that in this batch.
- The alternative, one more line in Game settings (`SoftTargetIconGameObject = 1`), fixes the
  glow but not 2.
