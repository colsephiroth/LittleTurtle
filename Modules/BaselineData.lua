-- LittleTurtle: what the release v2 set, frozen. Never edit this file.
--
-- The releases v1 and v2 kept no note of what they had set (the ledgers of Core\Setup.lua came
-- after them). A character or an account they set up is taken over at its first login with a
-- later version, and this is what that goes by: the data files of v2, as they were. Each feature
-- works out from it what v2 set, thing by thing (its `baseline` in ns:RegisterFeature), so that
--   a thing v2 did not set          is new to LittleTurtle: saved first, then set
--   a thing that is as v2 left it   is LittleTurtle's, and follows what the data files say now
--   a thing that differs            was changed by the player, and is left as it is
-- v1 set the same things, except in two places that the features handle themselves: it had no
-- part for OpenMap (Modules\MapMarks.lua), and it bound its keys without putting the game's
-- default keys back (Modules\Keybinds.lua).
--
-- Written by a script from `git show v2:Modules/<name>Data.lua` (LayoutData, KeybindData,
-- GameSettingsData, OneForAllData, MapMarksData): the tables those files fill in, with their
-- comments left out, tables that are lists in their order and other keys sorted. Of the
-- keybindings only what the scheme is made of. The layout text is byte for byte v2's, also the
-- NUL at its end. The harness checks that none of it has changed (its signature).
local _, ns = ...

ns.baseline = {
    layoutString = "5 0 59 0 0 0 4 4 UIParent 0.0 -451.0 -1 ##$&%/&('%)$+$,$ 0 1 0 4 4 UIParent -200.0 -450.5 -1 ##$&%/&('%(#,$ 0 2 0 7 1 MainStatusTrackingBarContainer 198.0 4.0 -1 ##$&%/&('%(#,$ 0 3 1 5 5 UIParent -5.0 -77.0 -1 #$$$%/&('%(#,$ 0 4 1 5 5 UIParent -5.0 -77.0 -1 #$$$%/&('%(#,$ 0 5 1 1 4 UIParent 0.0 0.0 -1 ##$$%/&('%(#,$ 0 6 1 1 4 UIParent 0.0 -50.0 -1 ##$$%/&('%(#,$ 0 7 1 1 4 UIParent 0.0 -100.0 -1 ##$$%/&('%(#,$ 0 10 0 6 0 MainActionBar 0.0 4.0 -1 ##$$&('% 0 11 0 4 4 UIParent 0.0 -363.0 -1 ##$$&('%,# 0 12 0 6 0 MainActionBar 0.0 4.0 -1 ##$$&('% 1 -1 0 4 4 UIParent -6.0 -194.0 -1 ##$#%# 2 -1 1 2 2 UIParent 0.0 0.0 -1 ##$#%(&( 3 0 0 1 1 UIParent -398.0 -726.0 -1 $#3# 3 1 0 1 1 UIParent 398.0 -726.0 -1 %#3# 3 2 0 6 0 TargetFrame 4.5 -26.0 -1 %#&#3# 3 3 0 0 0 UIParent 660.0 -787.0 -1 '$(#)$-Q.G/$1#3#5$6(7A8&9* 3 4 1 0 2 CompactRaidFrameManager 0.0 -5.0 -1 ,#-=.+/#0#1#2(3#5#6(7-7$8(9( 3 5 1 5 5 UIParent 0.0 0.0 -1 &#*$3# 3 6 1 5 5 UIParent 0.0 0.0 -1 -=.+/#4$5#6(7-7$8(9( 3 7 0 8 2 PlayerFrame -16.0 -18.0 -1 3# 4 -1 1 7 7 UIParent 0.0 -4.0 -1 # 5 -1 1 7 7 UIParent 0.0 -4.0 -1 # 6 0 1 2 2 UIParent -255.0 -10.0 -1 ##$#%#&.(()( 6 1 1 2 2 UIParent -270.0 -155.0 -1 ##$#%#'+(()(-$ 6 2 1 1 1 UIParent 0.0 -25.0 -1 ##$#%$&.(()(+#,-,$ 7 -1 1 7 7 UIParent 0.0 -4.0 -1 # 8 -1 0 4 4 UIParent -726.0 -314.0 -1 #'$#%%&$ 9 -1 0 6 8 MultiBarBottomRight 4.0 0.0 -1 # 10 -1 0 1 1 UIParent 488.0 -342.0 -1 # 11 -1 0 6 0 BagsBar 0.2 3.8 -1 # 12 -1 1 2 2 UIParent -110.0 -275.0 -1 #K$#%# 13 -1 0 6 0 MainStatusTrackingBarContainer 0.0 4.0 -1 ##$#%' 14 -1 0 8 2 MainStatusTrackingBarContainer 0.5 3.5 -1 ##$#%& 15 0 0 0 0 UIParent 185.2 -1063.0 -1 &3 15 1 1 7 7 UIParent 0.0 17.0 -1 &- 16 -1 1 5 5 UIParent 0.0 0.0 -1 #( 17 -1 1 1 1 UIParent 0.0 -100.0 -1 ## 18 -1 1 5 5 UIParent 0.0 0.0 -1 #- 19 -1 1 7 7 UIParent 0.0 0.0 -1 ## 20 0 1 7 7 UIParent 0.0 310.0 -1 ##$/%$&('%(-($)#+$,$-$ 20 1 1 7 7 UIParent 0.0 240.0 -1 ##$*%$&('%(-($)#+$,$-$ 20 2 1 7 7 UIParent 0.0 370.0 -1 ##$$%$&('((-($)#+$,$-$ 20 3 1 7 7 UIParent 420.0 430.0 -1 #$$$%#&('((-($)#*#+$,$-$.-.$ 21 -1 1 7 7 UIParent -410.0 380.0 -1 ##%#&#'((()#*-*$+#,&-#.#/(0#1# 22 0 1 8 7 UIParent -457.0 336.0 -1 #$$$%#&('((#)U*$+%,$-#.#/U0% 22 1 1 1 1 UIParent 0.0 -40.0 -1 &('()U*#+% 22 2 1 1 1 UIParent 0.0 -90.0 -1 &('()U*#+% 22 3 1 1 1 UIParent 0.0 -130.0 -1 &('()U*#+% 23 -1 1 0 0 UIParent 0.0 0.0 -1 ##$#%$&7&%'7(%)U+$,$-$.(/U 24 -1 1 1 1 UIParent 0.0 -182.0 -1 # 25 -1 0 6 0 MultiBarBottomRight 0.0 4.0 -1 # 26 0 0 8 6 MainStatusTrackingBarContainer 30.0 -2.0 -1 ## 26 1 0 6 8 MainStatusTrackingBarContainer -30.0 -2.0 -1 ## 27 -1 1 4 4 Minimap -68.0 -68.0 -1 #- 28 -1 1 4 4 UIParent 0.0 0.0 -1 #( 29 0 0 4 4 UIParent -400.0 -300.0 -1 #&$U%#&#'2($)# 29 1 0 0 6 SwingTimerMainHandFrame 0.0 -2.0 -1 #&$U%#&#'2($)# 29 2 0 2 8 SwingTimerOffHandFrame 0.0 -3.2 -1 #&$U%#&#'2($)#\000",

    keybindData = {
        extraTail = {
            { "Z", "TOGGLEUI", "hide the interface; Alt-Z is also the game's default" },
            { "X", "SITORSTAND", "sit or move down; was X" },
            { "C", "TOGGLECHARACTER0", "character window; was C" },
            { "V", "NAMEPLATES", "show enemy nameplates; was V" },
            { "G", "TARGETLASTHOSTILE", "target last hostile; was G, which now interacts" },
            { "T", "REPLY", "reply to a whisper; was R, and R in this layer is the bar's button 7" },
        },
        fixed = {
            { "G", "INTERACTTARGET" },
            { "A", "STRAFELEFT" },
            { "D", "STRAFERIGHT" },
            { "5", false },
            { "6", false },
            { "7", false },
            { "8", false },
            { "9", false },
            { "0", false },
            { "-", false },
            { "=", false },
        },
        sections = {
            { command = "ACTIONBUTTON%d", default = "NONE", key = "bar1", keys = { "Z", "X", "C", "V", "Q", "E", "R", "F", "1", "2", "3", "4" } },
            {
                command = "MULTIACTIONBAR1BUTTON%d",
                default = "CTRL",
                key = "bar2",
                keys = { "Z", "X", "C", "V", "Q", "E", "R", "F", "1", "2", "3", "4" },
            },
            {
                command = "MULTIACTIONBAR2BUTTON%d",
                default = "SHIFT",
                key = "bar3",
                keys = { "Z", "X", "C", "V", "Q", "E", "R", "F", "1", "2", "3", "4" },
            },
            { default = "ALT", extra = true, key = "extra", keys = { "1", "2", "3", "4", "Q", "E", "R", "F" } },
        },
        unbindCommands = {
            "ACTIONPAGE1",
            "ACTIONPAGE2",
            "ACTIONPAGE3",
            "ACTIONPAGE4",
            "ACTIONPAGE5",
            "ACTIONPAGE6",
            "PREVIOUSACTIONPAGE",
            "NEXTACTIONPAGE",
            "BONUSACTIONBUTTON1",
            "BONUSACTIONBUTTON2",
            "BONUSACTIONBUTTON3",
            "BONUSACTIONBUTTON4",
            "BONUSACTIONBUTTON5",
            "BONUSACTIONBUTTON6",
            "BONUSACTIONBUTTON7",
            "BONUSACTIONBUTTON8",
            "BONUSACTIONBUTTON9",
            "BONUSACTIONBUTTON10",
        },
    },

    modifiedClicks = {
        { "SELFCAST", "NONE" },
    },

    gameSettings = {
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
        { "displayFreeBagSlots", "1", "free bag slot count" },
        { "showSwingTimer", "1", "swing timer" },
        { "showQuestLevel", "1", "quest levels in the quest log" },
        { "raidFramesDisplayClassColor", "1", "class colours on raid frames" },
        { "enableFloatingCombatText", "1", "floating combat text" },
        { "showTutorials", "0", "tutorials off" },
        { "showNPETutorials", "0", "new-player tutorials off" },
    },

    gameSettingsActionBars = { 2, 3 },

    oneForAllProfileName = "LittleTurtle",

    oneForAllProfile = {
        browse = { hiddenBrackets = {} },
        nearbyAlertsEnabled = true,
        qol = {
            arrowTiers = true,
            autoAccept = true,
            autoRepair = true,
            autoTurnIn = true,
            bagSlots = false,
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
            lootFeedPos = { 616, -374 },
            lootFeedQuality = 0,
            lowRankKeep = {},
            mapFog = false,
            mapQuestsGrey = true,
            mmCollect = false,
            mmSquare = false,
            moveWindows = true,
            nodeGlow = true,
            nodeGlow621 = true,
            nodeGlowCVars = {
                SoftTargetIconGameObject = "1",
                SoftTargetInteract = "3",
                SoftTargetInteractArc = "2",
                SoftTargetInteractOnlyInRange = "0",
                SoftTargetInteractRange = "60",
                SoftTargetNameplateInteract = "0",
            },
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
            sparkleOrig = { outlineModeShowLootEffectWhenDisabled = "1" },
            thanksBuff = true,
            tipMouse = true,
            tipMouseNoDungeon = true,
            tipMouseNoPvP = true,
            unitTarget = true,
            windowPos = { ContainerFrameCombinedBags = { 1204, 482 }, PlayerSpellsFrame = { 196, 1006 }, WorldMapFrame = { 276, 987 } },
            windowScale = {},
        },
        windowAlpha = 0.95,
    },

    mapMarks = {
        oneForAll = {
            { "lmFlight", false, "flight masters" },
            { "lmTransport", false, "boats, zeppelins and the tram" },
        },
        oneForAllWithOpenMap = {
            { "lmDungeons", false, "dungeon and raid entrances", openMap = "icons" },
        },
        openMap = {
            { "flight", false, "flight masters" },
            { "boats", false, "boats" },
            { "zeppelins", false, "zeppelins" },
            { "guild", false, "guild members" },
            { "icons", true, "dungeon and raid entrances" },
            { "unexplored", "hide", "unexplored areas" },
        },
        questie = {
            { "Flight Master", false, "flight masters" },
            { "Innkeeper", false, "innkeepers" },
            { "Mailbox", false, "mailboxes" },
        },
        shortestPath = {
            kinds = {
                { "townServiceInnkeeper", true, "innkeepers", groups = { "innkeeper" } },
                { "townServiceRepair", true, "repair", groups = { "repair" } },
                { "townServiceBank", true, "banks", groups = { "bank" } },
                { "townServiceMailbox", true, "mailboxes", groups = { "mailbox" } },
                { "townServiceAuction", true, "the auction house", groups = { "auction" } },
                { "townServiceClass", true, "class trainers", groups = { "class", "portal" } },
                { "townServiceProfessions", true, "profession trainers", prefix = "profession:" },
                { "townServiceWeapon", true, "weapon masters", groups = { "weapon" } },
                { "townServiceStable", false, "stable masters", groups = { "stable" } },
                { "townServiceTransmog", false, "transmogrifiers", groups = { "transmog" } },
                { "townServiceBattlemaster", false, "battlemasters", groups = { "battlemaster" } },
                { "townServiceFood", false, "food and drink vendors", groups = { "food", "drink" } },
                { "townServiceAmmunition", false, "ammunition vendors", groups = { "arrows", "bullets" } },
                { "townServiceBags", false, "bag and trade supply vendors", groups = { "bags", "trade" } },
                { "townServiceReagents", false, "reagent vendors", groups = { "reagents" } },
                { "townServiceBooks", false, "book and recipe vendors", groups = { "books" } },
                { "townServiceGear", false, "weapon and armour vendors", groups = { "gear" } },
            },
            level = "all",
        },
        tracking = {
            { "TaxiNode", true, "flight masters" },
            { "Innkeeper", false, "innkeepers" },
            { "Repair", false, "repair" },
            { "Banker", false, "bankers" },
            { "Mailbox", false, "mailboxes" },
            { "Auctioneer", false, "auctioneers" },
            { "TrainerClass", false, "class trainers" },
            { "TrainerProfession", false, "profession trainers" },
        },
    },
}
