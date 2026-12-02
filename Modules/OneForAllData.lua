-- LittleTurtle: bundled OneForAll profile, converted from OneForAll's own profile export
-- (Settings > Profiles > Export). To update it, export the profile again and regenerate this table.
local _, ns = ...

ns.oneForAllProfileName = "LittleTurtle"

-- What the help window says of the profile below: a short list, not every setting (the README
-- names more). { words, the qol settings they stand for }: a line is shown while one of them is
-- on in the profile. Changing this changes nothing in the profile.
ns.oneForAllHelp = {
    { "Auto accept and turn in quests", "autoAccept", "autoTurnIn" },
    { "Sell junk and repair", "sellJunk", "autoRepair" },
    { "Loot feed", "lootFeed" },
    { "Quest progress on nameplates", "questMarks" },
}

ns.oneForAllProfile = {
    browse = {
        hiddenBrackets = {},
    },
    nearbyAlertsEnabled = true,
    qol = {
        arrowTiers = true,
        autoAccept = true,
        autoRepair = true,
        autoTurnIn = true,
        bagSlots = false, -- changed from the export: the game's own free-slot count is used instead
        bagsFull = true,
        bagsIgnore = {},
        bagsNever = {},
        bookAlertNoFlying = true,
        bossDrops = true,
        buffReminder = true,
        buffSleepCities = true,
        cameraOrig = "1",
        cameraZoom = true,
        classColors = true,
        copyChat = true,
        duelOn = true,
        durability = true,
        guildGames = true,
        infoBar = false,
        infoBarItems = {},
        infoBarX = 19,
        inviteOn = true,
        lmSkyborne = true,
        logoColor = "teal",
        lootFeed = true,
        lootFeedMoney = true,
        lootFeedPos = {
            [1] = 616,
            [2] = -374,
        },
        lootFeedQuality = 0,
        lowRankKeep = {},
        mapFog = false,
        mapQuestsGrey = true,
        mmCollect = false,
        mmSquare = false,
        moveWindows = true,
        -- Taken out of the export on 2026-12-02 (the owner: "that makes sense, i agree with the
        -- fix"): nodeGlow621 and nodeGlowCVars, which the export carried after this line. They
        -- are OneForAll's own notes for its node glow, made on the owner's machine: the values
        -- the game had there before the glow was switched on, and that its first-time switch-on
        -- is done. With them in the profile, OneForAll on another machine took that switch-on as
        -- done, and would have given the owner's values "back" there when the glow goes off.
        -- Without them it makes both on each machine itself (its UI\NodeGlow.lua, 6.7.1). When
        -- the profile is exported again, take the two out again. docs\notes\bundled-data.md.
        nodeGlow = true,
        petAlertLower = true,
        questMarks = true,
        questSparkles = true,
        questXP = true,
        questXPTracked = true,
        quickLoot = true,
        quiverAmmo = true,
        recipeTip = true,
        sellJunk = true,
        shortStats = false,
        socialMigrated = true,
        sparkleOrig = {
            outlineModeShowLootEffectWhenDisabled = "1",
        },
        thanksBuff = true,
        tipMouse = true,
        tipMouseNoDungeon = true,
        tipMouseNoPvP = true,
        unitTarget = true,
        windowPos = {
            ContainerFrameCombinedBags = {
                [1] = 1204,
                [2] = 482,
            },
            PlayerSpellsFrame = {
                [1] = 196,
                [2] = 1006,
            },
            WorldMapFrame = {
                [1] = 276,
                [2] = 987,
            },
        },
        windowScale = {},
    },
    windowAlpha = 0.95,
}
