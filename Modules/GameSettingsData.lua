-- LittleTurtle: bundled game settings, applied in order by /lt settings.
-- The December 2 setup includes targeting, ping, audio and selected social settings.
-- Graphics, frame rate, and OneForAll's camera zoom and loot outline stay with their owners.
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
    { "SoftTargetInteract", "3", "interact key enabled for keyboard and gamepad" },
    { "SoftTargetEnemy", "3", "action targeting enabled for keyboard and gamepad" },
    { "cameraSmoothStyle", "1", "horizontal camera following while moving" },
    { "occludedSilhouettePlayer", "1", "player silhouette when obscured" },
    { "profanityFilter", "0", "mature language filter off" },
    { "autoAcceptQuickJoinRequests", "1", "automatically accept quick-join requests" },
    { "pingMode", "1", "Relaxed Ping mode" },
    { "Sound_EnableSoundWhenGameIsInBG", "1", "sound in the background" },
    { "Sound_NumChannels", "128", "128 audio channels" },
    { "Sound_MusicVolume", "1", "music at 100%" },
    { "Sound_AmbienceVolume", "1", "ambience at 100%" },
    { "scriptErrors", "0", "Lua error pop-ups off" },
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
