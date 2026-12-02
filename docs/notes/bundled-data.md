# Where the bundled data came from

- What is here: the origin of the bundled Edit Mode layout, game settings and OneForAll
  profile.
- Moved here from `CLAUDE.md` on 2026-12-01. The wording is the old file's.
- The keybinding scheme and its origin: "The scheme" in `keybindings.md`.
- The power bars on party frames in detail: `party-power-bars.md`.
- The NUL byte at the end of the layout string is open item 11 in `open-items.md`.

- Layout: the owner's "cole layout" from `WTF\Account\<acct>\edit-mode-cache-account.txt`, converted
  to an export string (`5 <type> 59 <systems>`).
  - Two changes since, in place:
    - 2026-12-01: the swing timer's three bars show only in combat. See "The swing timer"
      below.
    - 2026-12-02: the cast bar sits just above the party row. See "The cast bar" below.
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

## The cast bar: just above the party frames (2026-12-02)

- The owner, after the beta, on a screen 1920 x 1080 with the UI 1920 x 1080 units: "i want
  the bottom of the spoken window to be just above the cast bar, and the cast bar to be just
  above the party frames". Spoken's part: "The place" in `spoken.md`.
- **The change.** One entry of the layout text, two offsets, the same length:
  - before: `1 -1 0 4 4 UIParent -6.0 -194.0 -1 ##$#%#`
  - after: `1 -1 0 4 4 UIParent -5.0 -225.5 -1 ##$#%#`
  - System 1 (the cast bar), CENTER to the screen's CENTER. Decoded before and after: 59
    systems, 2821 bytes, the one NUL at the end, and no other entry differs.
    `Modules/BaselineData.lua` is untouched.
- **The cast bar's measures** (the Forever UI source,
  `Blizzard_UIPanels_Game/Shared/CastingBarFrameTemplates.xml` and `CastingBarFrame.lua`):
  - The bar is 208 x 11 (`PlayerCastingBarFrameTemplate`), at 100% (setting 0, "Bar Size", is
    0 in the layout: the least).
  - The box with the spell's name (`TextBorder`) hangs from the bar's top to 12 under its
    bottom. Edit Mode's selection is drawn that far too. The border stands 2 around the bar.
  - So what is seen is 23 high (25 with the border), and the lowest part is the name box.
  - The spell's icon is hidden on the player's bar (`PlayerCastingBarMixin:OnLoad`, and the
    "CLASSIC" look never shows it). The cast time (setting 2) is off.
- **The sum** (y from the top of a UI 1080 high, x from the left of 1920):

| | x | The bar | The name box ends | To the party row (top 787) |
| --- | --- | --- | --- | --- |
| before: -6, -194 | 850 to 1058 | 728.5 to 739.5 | 751.5 | 35.5 |
| after: -5, -225.5 | 851 to 1059 | 760 to 771 | 783 | 4 |

  - "Before" is what the owner's Edit Mode screenshot shows: about y 728 to 752, x 850 to
    1058.
  - The party row is five raid-style frames of 118 x 72 in a row, TOPLEFT at (660, -787): x
    660 to 1250, y 787 to 859.
  - 4 is the gap the layout has between stacked action bars (`MainActionBar 0.0 4.0`). The
    half unit puts the bar's edges on whole units.
- **-6 across.** No reason was found for it in the game's code: there is no icon to make room
  for. It is the party row's middle, one unit off: 660 + 590 / 2 = 955, which is -5 from the
  screen's middle. So the bar is now at -5, exactly over the party row. The party row itself
  is 5 left of the screen's middle (the action bars are at 0); it was not moved, the owner did
  not ask for that.
- **Nothing else is there.** In the layout: the player frame is at x 446 to 678 and the
  target frame at 1242 to 1474 (both from y 726), the swing bars under the player frame
  (around x 560, y 840), the loot rolls above it. Between them, from y 628 to the party row,
  the layout has only the cast bar. Not known: where the game puts the things that are in
  their default place at the bottom (the encounter bar, the extra ability button, the
  talking head) and the cooldown viewer, if this client shows it (`unverified.md`).
- **Existing installs**, through the layout's normal update path (the text's signature
  changed; no `revision` bump), as for the swing timer:

| The account | What happens at the next login |
| --- | --- |
| New to LittleTurtle | The new layout is installed |
| Set up by v2 or a beta, or by `main` with the swing timer's change, layout untouched | The installed layout is replaced, once for the account: "brought up to date: Interface layout." |
| Any of them, layout changed in Edit Mode | Left, cast bar and all. Said once: "Interface layout has an update waiting for what you changed. /lt reconcile takes LittleTurtle's version." `/lt reconcile` or `/lt layout` installs the new layout; the edits go |
| The Interface layout switch off | Nothing |

- A player with an edited layout whose Spoken subtitles are still LittleTurtle's gets the new
  subtitle place but keeps the old cast bar (728 to 752): subtitles of three or four lines
  then lie across that cast bar. `/lt reconcile` brings the layout along.
- The tests: "The cast bar just above the party frames" in `UPDATE OK` (the decode against
  v2's, the sums, each kind of install, the baseline).
- Not verified in game: see "The cast bar and Spoken's subtitles" in `unverified.md`.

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

- Fixed on 2026-12-02, harness only. The owner: "that makes sense, i agree with the fix". It
  was open item 16 (a).
- **What OneForAll does** (read in its `UI/NodeGlow.lua`, 6.7.1, the Forever build; read only,
  nothing copied):
  - The glow needs `SoftTargetInteract` at 2 or 3 and `SoftTargetIconGameObject = 1`. Without
    the second the game makes no nameplate for objects, and the glow hangs on that nameplate.
  - It keeps two notes of its own in `qol`, which a profile carries like any setting
    (`UI/Profiles.lua` copies the whole `qol` table):
    - `nodeGlowCVars`: what six game settings were before the glow changed them
      (`SoftTargetInteract`, `SoftTargetNameplateInteract`, `SoftTargetInteractRange`,
      `SoftTargetInteractArc`, `SoftTargetInteractOnlyInRange`, `SoftTargetIconGameObject`).
      Switching the glow off writes them back and removes the note.
    - `nodeGlow621`: that its one-time switch-on of 6.2.1 is done.
  - At login, with the glow on: where `nodeGlow621` is missing it sets it and counts as
    "forced"; where `nodeGlowCVars` is missing it notes the six values as they are then and
    counts as forced. Only when forced does it set `SoftTargetInteract = 3` and
    `SoftTargetIconGameObject = 1`. Range 15, arc 2 and "only in range" 0 are set every time.
  - No other key belongs to this. (`cameraOrig` and `sparkleOrig` in the bundled profile are
    notes of the same kind for the camera zoom and the loot outline. They were not looked at
    here and are still bundled: open item 16 (i).)
- **The fault.** The bundled profile was a copy of the owner's and carried both notes. On
  another machine OneForAll then took its switch-on as done and never set
  `SoftTargetIconGameObject`, so herbs and ore might not glow; and switching the glow off there
  would have written the owner's old values onto that machine.
- **The fix, in three parts.**
  1. The two notes are out of `Modules/OneForAllData.lua`. OneForAll makes both on each machine
     itself.
  2. `Modules/OneForAllSetup.lua` never writes, changes or removes them (`NOTES`). A profile
     that has them keeps them when the bundled profile no longer names them, and a stored
     profile that is written anew (`/lt oneforall`, `/lt defaults`, a first run over a profile
     of that name) keeps the ones it had.
  3. Game settings sets `SoftTargetIconGameObject = 1` itself, beside `SoftTargetInteract = 3`.
     Both are the values OneForAll sets, so the two never disagree; a player who changes one by
     hand keeps it, like any game setting.
- **Case by case** (each is a test, "OneForAll's own notes for its node glow" in `UPDATE OK`):

| Who | What happens |
| --- | --- |
| A new player | The profile arrives without the notes. After the reload OneForAll notes that machine's own values and switches both settings on. Its switch gives that machine's values back |
| A player whose profile is still what an earlier LittleTurtle wrote | The profile's signature has changed, so the pass looks at it once. It is brought up to date value by value, not replaced, and no value has changed: nothing is written, nothing is said, no reload is asked. The two notes stay in the profile exactly as they are; LittleTurtle only drops its claim on them. Game settings switches `SoftTargetIconGameObject` on at the same login (one line, "brought up to date: Game settings."), which is what makes the glow work there |
| A player who changed the profile by hand | The same. Their changes stay theirs, with the usual line where the update comes across one for the first time |
| The owner's machine | The notes in the live profile are that machine's own, made by its own OneForAll. They are left as they are, so OneForAll still has the true "before" values to give back. `/lt oneforall` keeps them too |
| A record of v2 | The frozen baseline has the notes (it is what v2 wrote). They are left the same way. `Modules/BaselineData.lua` is unchanged |
| Notes OneForAll has made anew since | Its own, left |

- **Why the notes are not removed from an existing profile.** It would fix the "before" values
  on a friend's machine, but the same profile on the owner's machine looks exactly alike, and
  there removal would make OneForAll note the glow's own values as "before". The harness can't
  tell the two machines apart, and neither can the addon.
- **What stays as it was for an install of an earlier version on a friend's machine:** its
  profile keeps the owner's notes, so switching the glow off in OneForAll there still writes
  the owner's six values (interact key on, icon on, arc 2, "only in range" 0, range 60, the
  object nameplate off). `/ofa` > the glow's switch off and on again makes OneForAll note that
  machine's own values from then on.
- **A new export of the profile** will carry the owner's notes again: take `nodeGlow621` and
  `nodeGlowCVars` out again (the comment in the data file says so).
- Not seen in game: that `SoftTargetIconGameObject` is a setting the client has under that name
  and takes outside combat, and where it is kept (the mock keeps it with the account).
