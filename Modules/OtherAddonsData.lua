-- LittleTurtle: what the other addons are told so that a new player is not met by a row of
-- first-time windows, how Forever Fishing mixes the other sounds while fishing, what Questie's
-- "LittleTurtle" profile holds, and a few of Spoken's settings.
-- Modules\OtherAddons.lua writes every line below into the other addon's saved settings and puts
-- back what was there before; this file only says what the answers are. A line taken out is a
-- question (or a setting) the feature leaves to the player.
--
-- The answers are the owner's decisions of 2026-12-01, the profile and Spoken's settings the
-- owner's list of 2026-12-02 (docs\notes\research\owner-changes-2026-12-02.md). How each addon
-- asks, which saved setting holds its answer and when that is read is in
-- docs\notes\first-run-windows.md; the profile is in docs\notes\questie.md.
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

    -- Questie's "Welcome to Questie" chooser: marked as answered, with the game's quest
    -- objectives on (the game's setting questPOI).
    -- iconTheme and enableObjectives are what its "Blizzard Objectives" button sets, which was
    -- LittleTurtle's answer until 2026-12-02. They are only written into a Questie whose
    -- settings have no profiles (none does today). With profiles, the two are the profile's
    -- (questieProfile below: Questie's own objective icons on as well, the owner's "i like the
    -- blizzard ones + the questie ones"), and what a v3 beta wrote of them into the player's
    -- own profile goes back.
    questie = {
        iconTheme = "blizzard",
        enableObjectives = false,
        questPOI = "1",
        -- Its bubble "The Journey has been rebuilt!" (Questie 12.22.0): marked as seen. The
        -- hints inside the Journey window still come when the player opens it.
        journeyHint = true,
    },

    -- Questie's "LittleTurtle" profile (Modules\OtherAddonsQuestie.lua): the owner's settings,
    -- set by hand in game and listed on 2026-12-02 ("create LittleTurtle profile and switch to
    -- it"), with the tracker's values LittleTurtle had set before. Questie's own default, and
    -- its option's name, are in docs\notes\questie.md. A value is only written into a Questie
    -- that has the setting (trackerShowOnlyCurrentZoneQuests came with 12.17.0).
    -- Never in here: where the tracker is or how large it was dragged (TrackerLocation,
    -- TrackerWidth, TrackerHeight), ldbDisplayText, the minimap button's place, and
    -- tutorialShowRunesDone. They are the player's, or the machine's.
    -- Map marks adds its own to the same profile (MapMarksData.lua): lowLevelStyle, the
    -- nameplate icons and three kinds of townsfolk. Each value has one owner.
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
        -- The chat line when someone in the guild or group has a newer voice pack (Spoken
        -- 3.15.0): hidden, like the invitation.
        hidePackUpdates = true,
        -- Its question whether NPCs should greet you in Spoken's voices (3.17.0): marked as
        -- asked. The greetings stay the game's own; Spoken's Gossip page has the switch.
        greetingAsked = true,
        -- Its warning that large voice packs slow down reloads (3.17.0): its own "Don't Show
        -- Again".
        hideSlowReload = true,
    },
    -- Spoken's settings from the owner's list of 2026-12-02, by Spoken's own names for them:
    spokenPlayback = {
        -- "Read Quest Lines Once per Account" (Spoken Quests; one setting for the account)
        SkipHeardQuestLines = true,
        -- "Show Story Beside Map": off, and "Include Places Found Before": off (Spoken Places)
        showMapPanel = false,
        autoplayExplored = false,
        -- "Stop When Book Closes" (Spoken Readables)
        stopOnClose = true,
        -- "Lock Position": the narrator can't be dragged by accident
        LockFrame = true,
        -- Where its subtitles sit: `top` is the top edge's height above the bottom of the
        -- screen, `x` the middle's offset from the screen's middle. Spoken's own place (336, 0)
        -- covers the party frames of LittleTurtle's layout. The owner, 2026-12-02: "i want the
        -- bottom of the spoken window to be just above the cast bar, and the cast bar to be
        -- just above the party frames". Spoken hangs the window from its top edge and it grows
        -- downward with the text; nothing in Spoken anchors it by its bottom. So `top` is
        -- chosen for the tallest it gets by itself, four lines of text (126 high): on a UI 1080
        -- high it spans y 628 to 754 from the top, and the cast bar of LittleTurtle's layout
        -- starts at 758. Fewer lines end higher. The sum is in docs\notes\spoken.md. It was
        -- 528 before (552 to 678: "a little too right in the middle"). Only written while the
        -- player has not dragged them.
        Subtitle = { top = 452, x = 0 },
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
