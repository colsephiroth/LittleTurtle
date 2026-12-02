# The game's settings and four loose items: the owner's list (research, 2026-12-02)

From the Forever UI source (build 1.60.1.71139) and a dump of the client's console variables;
nothing run in game. `SD` = `Blizzard_SettingsDefinitions_Frame`, `CV` = the dump `CVars.lua`
(columns: default, category, account, character, secure). "Machine" = neither account nor
character in the dump.

## Three things to know first

- The coordinates are the game's own options, but writing the console variables alone will not
  stick, because OpenMap holds two of them (see "Coordinates").
- OneForAll does not force `SoftTargetInteract` to 3 on a friend's machine: the bundled profile
  ships the owner's saved `nodeGlowCVars` and `nodeGlow621 = true`, so OneForAll's login path
  runs without "force". LittleTurtle should set it itself.
- Loot rolls are not an Edit Mode system; the layout string cannot move them.

## Game settings

| Owner's item | Label, page | Mechanism | Default | Write | Scope |
|---|---|---|---|---|---|
| Enable interact key | "Enable Interact Key", Controls | `SoftTargetInteract` (0 off, 1 gamepad, 2 KBM, 3 always) | 1 | `3` | account, secure |
| Camera following style | Controls > Camera | `cameraSmoothStyle` (1 only horizontal when moving, 4 only when moving, 2 always, 0 never) | 4 | `1` | account |
| Player map coordinates | Interface > Map Coordinates | `worldMapShowPlayerCoords` | 1 | `0` | account |
| Cursor map coordinates | same | `worldMapShowCursorCoords` | 1 | `0` | account |
| Player minimap coordinates | same | `minimapShowPlayerCoords` | 1 | `0` | account |
| Show silhouette when obscured | Combat | `occludedSilhouettePlayer` | 0 | `1` | account |
| Enable action targeting | Combat | `SoftTargetEnemy` (same 0-3) | 1 | `3` | character, secure |
| Mature language filter | Social | `profanityFilter` | 1 | `0` | account |
| Auto accept quick-join requests | Social | `autoAcceptQuickJoinRequests` | 0 | `1` | account |
| Ping hotkey | Keybindings > Ping System | binding `TOGGLEPINGLISTENER` | not in the source | `SetBinding("BUTTON5", "TOGGLEPINGLISTENER")` | bindings |
| Ping mode | Ping System | `pingMode` (0 Quick, 1 Relaxed) | 0 | `1` | machine |
| Sound in background | Audio | `Sound_EnableSoundWhenGameIsInBG` | 0 | `1` | machine |
| Audio channels | Audio | `Sound_NumChannels` (20 to 128) | 64 | `128` | machine |
| Music | Audio | `Sound_MusicVolume` | 0.4 | `1` | machine |
| Ambience | Audio | `Sound_AmbienceVolume` | 0.6 | `1` | machine |
| Show low-level quests | Interface > Quests | proxy over the `TrivialQuests` minimap tracking kind | off | on | tracking state |

Evidence: `SD/Controls.lua:72-95,201-212`; `SD/Mainline/InterfaceOverrides.lua:255-264`;
`SD/Mainline/CombatOverrides.lua:241-243`; `SD/Combat.lua:182-197`; `SD/Social.lua:86-92,
156-159`; `SD/PingSystem.lua:21-33`; `Blizzard_SettingsDefinitions_Shared/Audio.lua:514-622`;
`SD/Camelot/InterfaceOverrides.lua:8-30`; `Blizzard_PingUI/Bindings.xml:3-5`; `CV:80,283,1055,
1146,1187,1205,1345,1447,1458,1489,1510,1518,1520,1759,1760`.

- Plain console variables take effect at once with `SetCVar`. The two secure ones cannot be
  written in combat. The ping key goes through the keybinding feature.

### Coordinates

- OpenMap's own bar is `OpenMapDB.worldmap.coords` (default true). While it is on, OpenMap holds
  `worldMapShowPlayerCoords` and `worldMapShowCursorCoords` at 0 and keeps the player's values in
  `OpenMapCharDB.worldmap.cvars`; it puts them back when `coords` goes off and at every logout.
- Trap: Game settings runs before Map marks. It would write 0 over a value already held at 0 and
  back up OpenMap's 0; when `coords` is then set false and OpenMap refreshes, OpenMap writes the
  kept "1" back, and keeping up to date would read that as the player's own change.
- Proposal: add `{ "coords", false, "coordinates" }` to `MapMarksData.openMap`, and write the
  three game variables after OpenMap's refresh, inside Map marks or with a guaranteed order.
  Take the backup of the two map variables from `OpenMapCharDB.worldmap.cvars` where present.
- Questie: `Questie.db.profile.mapCoordinatesEnabled` defaults true (set false);
  `minimapCoordinatesEnabled` defaults false. OneForAll and Shortest Path have no coordinates.

### Interact key and action targeting

- (Done on 2026-12-02: both markers are out of the bundled profile and Game settings sets
  `SoftTargetIconGameObject`. See "The interact key and OneForAll's node glow" in
  `../bundled-data.md`. What follows is the research as it was.)

- OneForAll's node glow sets `SoftTargetInteract` 3 and `SoftTargetIconGameObject` 1 only when
  "forced" (the player flips the switch, or no `nodeGlowCVars` is saved). The bundled profile
  carries both markers (`Modules/OneForAllData.lua:61-70`), so on a friend's machine neither is
  set. Switching node glow off would also write the owner's saved values onto that machine.
- Recommendation: set `SoftTargetInteract = 3` and `SoftTargetEnemy = 3` in Game settings;
  consider `SoftTargetIconGameObject = 1` and dropping `nodeGlowCVars` from the bundled profile.
  Reword the comment in `GameSettingsData.lua` that leaves soft-target interact to OneForAll.
- The key is the `INTERACTTARGET` binding, which LittleTurtle already puts on G.

### Ping

- Relaxed Ping: press the ping key, then click to ping or click-drag for the wheel.
- One more line in the scheme's `fixed` list: `{ "BUTTON5", "TOGGLEPINGLISTENER" }`.
- Not verifiable here: whether BUTTON5 has a default binding and what the default ping key is
  (in the owner's `LittleTurtleDB.modules.Keybinds.defaultKeys`). If the ping command has a
  default key, the scheme puts it back each apply, so ping would sit on both keys unless the
  command is added to the unbind list.

### Profanity, sound, camera

- `profanityFilter`: the panel only locks it for zhCN; a client string says it "may not be
  saved" when Blizzard services are down, which suggests an account-side sync.
- Sound variables are machine-wide: one character's apply changes them for every character, and
  a second character's backup would record LittleTurtle's own values.
- `Sound_NumChannels`: no sound restart call exists in the UI source; whether 128 applies
  without a restart is unverified.
- Forever Fishing: LittleTurtle's fishing level is the lower of 0.2 and the player's own. A
  player who had music at 0 keeps a fishing level of 0 until `/lt addons` or the next update.
  If Game settings applies while the fishing bar is open it would back up Forever Fishing's
  temporary values; add a guard.
- OneForAll only touches `cameraDistanceMaxZoomFactor`; no conflict with `cameraSmoothStyle`.
- The "deliberately left out" wording for sound and the profanity filter in
  `GameSettingsData.lua`, the README and `bundled-data.md` needs updating.

## Loose items

### No health bar on the tooltip

- No game setting or OneForAll option. The bar is `GameTooltip.StatusBar`
  (`GameTooltipStatusBar`), 8 high, anchored below the tooltip's bottom edge, so hiding it
  leaves no gap. The game shows it again for every unit tooltip, so `Hide()` does not last.
- Smallest safe way: `GameTooltipStatusBar:SetAlpha(0)` once at login; undo with `SetAlpha(1)`.

### Loot roll placement

- `GroupLootContainer` is a bottom-managed frame, not an Edit Mode system. It is placed above
  the first bar in default position among `OverrideActionBar`, `MultiBarBottomLeft`,
  `MicroMenuContainer`; the bundled layout moves both bars, so rolls (277 x 67, one per 100 px,
  growing upward) start at the bottom centre, over the main action bar.
- Proposal: `hooksecurefunc("GroupLootContainer_Update", ...)` that re-anchors each
  `self.rollFrames[i]` with `SetPoint("BOTTOM", UIParent, "TOP", -398, -716 + 100 * (i - 1))`:
  a column over the player frame (the layout's player entry is TOP, -398, -726). Only while the
  Layout feature is on; undo by switching the hook off and calling
  `GroupLootContainer_Update(GroupLootContainer)`. Mirror at +398 over the target frame as an
  alternative. The frames are not protected.
- Side finding: the encounter bar, extra ability button and talking head (Edit Mode systems 4,
  5, 7) are in default position and share the same bottom spot.
- Evidence: `Blizzard_UIPanels_Game/Mainline/GroupLootFrame.xml:632-640`, `GroupLootFrame.lua:
  114-137`; `Blizzard_UIParentPanelManager/Shared/UIParentPanelManager.lua:808-821`;
  `Blizzard_EditMode/Camelot/EditModeUtil.lua:26-29`.

### Lua error popup

- `ScriptErrorsFrame`, shown only when `scriptErrors` is 1. Default on Forever is 0,
  account-wide; no checkbox in the settings panel. No addon in the set turns it on. The owner
  sees it because their account has it on from earlier debugging.
- Recommendation: `{ "scriptErrors", "0", ... }` in Game settings. `/console scriptErrors 1`
  shows errors again. Whether errors are written under `Logs/` is unverified.
- The "blocked from an action only available to the Blizzard UI" dialog is a separate popup
  that `scriptErrors` does not control.

## Not verified

- BUTTON5's default binding and the default ping key.
- Whether `profanityFilter` set to 0 survives a relog.
- Whether `Sound_NumChannels` needs a sound restart.
- Where `pingMode` and the sound variables are really stored.
- The `SetAlpha(0)` and loot roll hook behaviour, and the pixel positions.
- OpenMap's put-back sequence as read from its code.
