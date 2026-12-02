-- LittleTurtle: what the other addons are told so that a new player is not met by a row of
-- first-time windows, how Forever Fishing mixes the other sounds while fishing, and how
-- Questie's tracker is sized.
-- Modules\OtherAddons.lua writes every line below into the other addon's saved settings and puts
-- back what was there before; this file only says what the answers are. A line taken out is a
-- question (or a setting) the feature leaves to the player.
--
-- The answers are the owner's decisions of 2026-12-01. How each addon asks, which saved setting
-- holds its answer and when that is read is in docs\notes\first-run-windows.md.
local _, ns = ...

ns.otherAddons = {
    oneForAll = {
        -- "OneForAll - Setup", its welcome window: marked as seen, and nothing switched on. Its
        -- "Recommended settings" button would undo parts of LittleTurtle's setup. The value is
        -- the id its window is marked as seen with (WELCOME_ID in its UI\Welcome.lua, 6.5.0 and
        -- 6.7.0). /ofa setup opens the window.
        welcomeSeen = "6.0.0",
        -- Its "Noteworthy changes" popup does not open by itself after login. /ofa news does.
        quietNews = true,
    },

    -- Questie's "Welcome to Questie" chooser: "Blizzard Objectives". What that answer sets: the
    -- icon theme, Questie's own objective icons off, and the game's quest objectives on (the
    -- game's setting questPOI).
    questie = {
        iconTheme = "blizzard",
        enableObjectives = false,
        questPOI = "1",
    },

    -- Settings for the named profile. The legacy values below can still be read for restore.
    questieProfile = {
        enableObjectives = true,
        iconTheme = "custom",
        questObjectiveColors = true,
        questMinimapObjectiveColors = true,
        hideIconsOnContinents = true,
        hideUnexploredMapIcons = true,
        mapCoordinatesEnabled = false,
        minimapCoordinatesEnabled = false,
        showPartyQuestObjectives = false,
        trackerFollowSuperTracking = true,
        trackerShowOnlyCurrentZoneQuests = true,
        hideCompletedQuestObjectives = true,
        trackerColorObjectives = "whiteAndGreen",
        trackerSortObjectives = "byProximity",
        sizerHidden = true,
        trackerShowQuestFocusButtons = false,
        trackerShowPlayButtons = false,
        trackerFadeMinMaxButtons = true,
        trackerFontSizeQuest = 12,
        trackerFontSizeObjective = 12,
        trackerFontSizeHeader = 14,
        trackerQuestPadding = 8,
        trackerWidthRatio = 0.15,
        trackerHeightRatio = 0.60,
    },

    -- Questie's tracker, which replaces the game's: the text sizes of the game's own tracker
    -- (the owner: "can we make the sizing more like the default tracker?"). Quest titles and
    -- objectives 12 (Questie's default 10), the header 14 (12), and 8 between quests (4; the
    -- gap is this plus 2). And no play button before each quest title, which Questie shows
    -- while Spoken is loaded (the owner: "i want that spoken button on the quests gone").
    -- And the width a line may run to before it wraps (the owner: "it's too wide or the text
    -- doesn't wrap soon enough"): 0.16 of the screen width, Questie's default 0.20. On a
    -- screen 1920 wide that is 307, less 76 for Questie's indents: 231 for an objective, where
    -- the game's tracker has about 230. The sum is in docs\notes\questie.md.
    -- And how tall it may get (the owner: "width looks good! lets make the height similar
    -- too"): 0.60 of the screen height, Questie's default 0.50. On a screen 1080 high that is
    -- 648: from under the minimap to about 923, which leaves a gap above the bag bar and the
    -- micro buttons (their top is near 1015). It was 0.66 in v3-beta4 (713, as tall as the
    -- game's tracker), and the owner, with a full quest log: "better but should still have a
    -- gap between the tracker and the stuff at the bottom". More quests than fit are reached
    -- with the mouse wheel. The sum is in the same file.
    -- Settings, not answers: /lt addons sets them again. The zone lines, the fonts, the
    -- outline, the colours, the backdrop and a size the player dragged are not touched.
    questieTracker = {
        trackerFontSizeQuest = 12,
        trackerFontSizeObjective = 12,
        trackerFontSizeHeader = 14,
        trackerQuestPadding = 8,
        trackerShowPlayButtons = false,
        trackerWidthRatio = 0.16,
        trackerHeightRatio = 0.60,
    },

    -- QuestieTrace, the data-collection addon that comes inside Questie's download: no.
    -- /qlt consent asks again.
    questieTrace = {
        consent = false,
    },

    openMap = {
        -- "Choose your map": "OpenMap", which changes nothing. ("Classic" would switch its
        -- dungeon entrances off, which Map marks has switched on.)
        presetAsked = true,
        -- "Share where you are": yes (the owner: "openmap should default to sharing location as
        -- the preselect if possible"). OpenMap then sends the character's position, class and
        -- level to the guild and to friends who use OpenMap. The help window, the README and the
        -- CurseForge page say so, and where to switch it off: OpenMap's menu > More > Sharing.
        friendsShare = true,
        -- Its "what's new" line in chat and its pulsing button after an update: not shown.
        quietNews = true,
    },

    spoken = {
        -- "Welcome to Spoken": marked as seen, its settings left on their defaults.
        welcomed = true,
        -- The chat line at every login that invites to rate voices: hidden.
        hideFeedback = true,
    },
    spokenPlayback = {
        SkipHeardQuestLines = true,
        showMapPanel = false,
        autoplayExplored = false,
        stopOnClose = true,
        LockFrame = true,
        Subtitle = { top = 528, x = 0 },
    },

    shortestPath = {
        -- Its "updated to ..." notice after an update (about three releases a day): off.
        whatsNew = false,
    },

    -- Forever Fishing turns music, ambience and dialogue down to nothing while its fishing bar is
    -- open, unless a level is saved for them. The owner: "preconfigure it to have the other
    -- sounds at like 20%ish rather than muted". `level` is a share of the game's slider, 0 to 1,
    -- and each channel gets it, or the player's own level where that is lower. Its boost of the
    -- sound effects and the master volume are not touched.
    foreverFishing = {
        level = 0.2,
        channels = { "Sound_MusicVolume", "Sound_AmbienceVolume", "Sound_DialogVolume" },
    },
}
