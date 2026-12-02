-- LittleTurtle: bundled game settings, applied in order by /lt settings.
-- Deliberately left out: graphics and frame rate (hardware-specific), and what OneForAll manages
-- itself (camera zoom, loot outline).
-- Until 2026-12-02 sound, the profanity filter, the Lua error display and soft-target interact
-- were left out too. The owner's list of that day asks for them (the last twelve lines below):
-- the interact key and action targeting, the camera, the silhouette, the language filter,
-- quick-join, the ping mode, four sound settings, and no Lua error pop-ups ("some way to hide
-- lua errors from popping up in the middle of my screen").
--   The interact key and the interact icon on objects are set here although OneForAll's node
--   glow switches them on too: on an install whose profile came with the owner's notes of the
--   glow (the bundled profile until 2026-12-02) OneForAll never did (docs\notes\bundled-data.md).
--   The sound settings and the ping mode are the machine's, not the account's or the
--   character's. They are treated as the account's: saved once, not once per character.
--   Music and ambience are not looked at while Forever Fishing's own mix is on (it holds them
--   down while the fishing bar is open): they follow at the next login outside it.
--   The game's coordinates are Map marks' (MapMarksData.lua), which has to write them after
--   OpenMap. The ping key is the keybinding feature's (KeybindData.lua).
-- The tutorials too (showTutorials, showNPETutorials): v1, v2 and v3-beta1 switched them off,
-- and the owner took that out on 2026-12-01, because the addon is for new players ("we should
-- actually probably not disable the tutorial by default"). They are left as the game has them.
-- Where an earlier version switched them off, they are given back (Modules\BaselineData.lua
-- still has the two lines, and has to).
local _, ns = ...

-- { console variable, value, description }
ns.gameSettings = {
    { "autoLootDefault", "1", "auto-loot" },
    { "nameplateShowEnemies", "1", "enemy nameplates" },
    { "nameplateShowClassColor", "1", "class colours on enemy nameplates" },
    { "nameplateShowFriendlyClassColor", "1", "class colours on friendly nameplates" },
    { "statusText", "1", "health and mana text" },
    { "statusTextDisplay", "BOTH", "health and mana as number and percent" },
    { "xpBarText", "1", "experience bar text" },
    { "showTargetOfTarget", "1", "target of target" },
    { "countdownForCooldowns", "1", "cooldown countdown numbers" },
    { "combinedBags", "1", "combined bags" },
    -- The game's own "(13)" count on the backpack. OneForAll's duplicate of it (qol.bagSlots)
    -- is turned off in the bundled OneForAll profile so the two do not overlap.
    { "displayFreeBagSlots", "1", "free bag slot count" },
    -- Switched on here; that it shows only in combat is in the bundled layout (Edit Mode's
    -- "Visibility" for the swing timer, Modules\LayoutData.lua). The owner, 2026-12-01: "i also
    -- don't like that the swing bar shows out of combat".
    { "showSwingTimer", "1", "swing timer" },
    { "showQuestLevel", "1", "quest levels in the quest log" },
    { "raidFramesDisplayClassColor", "1", "class colours on raid frames" },
    -- The bundled layout uses raid-style party frames, which only show the mana, rage or energy
    -- bar while this is on (the owner, 2026-12-01: "add powerbars to the party frames"). One
    -- setting for party and raid frames alike. The second line keeps the bars from being limited
    -- to healers: that is the game's default, so it is only written where it was changed.
    { "raidFramesDisplayPowerBars", "1", "power bars (mana, rage, energy) on party and raid frames" },
    { "raidFramesDisplayOnlyHealerPowerBars", "0", "power bars for every role, not only healers" },
    { "enableFloatingCombatText", "1", "floating combat text" },
    -- The owner's list of 2026-12-02 (see the header). 0 off, 1 gamepad only, 2 keyboard and
    -- mouse, 3 both, for the two soft-target settings; the camera style 1 is "only horizontal
    -- when moving"; ping mode 1 is "Relaxed Ping" (press the key, then click or drag).
    { "SoftTargetInteract", "3", "interact key" },
    -- The game gives herbs, ore and other objects a nameplate only while this is on, and
    -- OneForAll's node glow hangs on that nameplate. OneForAll switches it on itself where it
    -- does its own first-time switch-on of the glow; on an install whose profile came with the
    -- owner's notes of that (the bundled profile until 2026-12-02) it never did. Set here too,
    -- to the value OneForAll sets: the two never disagree. docs\notes\bundled-data.md.
    { "SoftTargetIconGameObject", "1", "interact icon on herbs, ore and other objects" },
    { "SoftTargetEnemy", "3", "action targeting" },
    { "cameraSmoothStyle", "1", "camera follows only sideways while moving" },
    { "occludedSilhouettePlayer", "1", "your silhouette when something hides you" },
    { "profanityFilter", "0", "mature language filter off" },
    { "autoAcceptQuickJoinRequests", "1", "quick-join requests accepted by themselves" },
    { "pingMode", "1", "Relaxed Ping mode" },
    { "Sound_EnableSoundWhenGameIsInBG", "1", "sound while the game is in the background" },
    { "Sound_NumChannels", "128", "128 sound channels" },
    { "Sound_MusicVolume", "1", "music at 100%" },
    { "Sound_AmbienceVolume", "1", "ambience at 100%" },
    { "scriptErrors", "0", "no Lua error pop-ups" },
}

-- Extra action bars to show. 2 = bottom left, 3 = bottom right (the Ctrl and Shift keybinds use them).
ns.gameSettingsActionBars = { 2, 3 }

-- What the help window says of the settings above: a short list, not every line (the README has
-- them all). { words, the settings they stand for }: a line is shown while one of its settings is
-- still set above and this client has it. Changing this changes no setting.
ns.gameSettingsHelp = {
    { "Auto-loot", "autoLootDefault" },
    { "Class-coloured nameplates", "nameplateShowClassColor", "nameplateShowFriendlyClassColor" },
    { "Health and mana numbers", "statusText", "statusTextDisplay" },
    { "Experience bar text", "xpBarText" },
    { "Target of target", "showTargetOfTarget" },
    { "Cooldown numbers", "countdownForCooldowns" },
    { "Combined bags", "combinedBags" },
    -- (only in combat: that part is the bundled layout's, see Modules\LayoutData.lua)
    { "Swing timer, only in combat", "showSwingTimer" },
    { "Party power bars", "raidFramesDisplayPowerBars" },
    { "Floating combat text", "enableFloatingCombatText" },
    { "Interact key, action targeting and Relaxed Ping", "SoftTargetInteract", "SoftTargetEnemy", "pingMode" },
}
