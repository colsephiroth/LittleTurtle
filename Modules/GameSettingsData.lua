-- LittleTurtle: bundled game settings, applied in order by /lt settings.
-- Deliberately left out: graphics, sound and frame rate (hardware-specific), the profanity
-- filter and Lua error display (personal), and anything OneForAll manages itself
-- (camera zoom, soft-target interact, loot outline).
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
    { "showSwingTimer", "1", "swing timer" },
    { "showQuestLevel", "1", "quest levels in the quest log" },
    { "raidFramesDisplayClassColor", "1", "class colours on raid frames" },
    { "enableFloatingCombatText", "1", "floating combat text" },
    { "showTutorials", "0", "tutorials off" },
    { "showNPETutorials", "0", "new-player tutorials off" },
}

-- Extra action bars to show. 2 = bottom left, 3 = bottom right (the Ctrl and Shift keybinds use them).
ns.gameSettingsActionBars = { 2, 3 }
