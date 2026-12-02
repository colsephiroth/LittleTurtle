-- LittleTurtle: what the Minimap buttons module goes by (Modules\MinimapButtons.lua): how the
-- bar is laid out, when it looks for buttons, what counts as an addon's minimap button and what
-- is never touched, and which other addons collect minimap buttons themselves.
-- Notes: docs/notes/minimap-buttons.md.
local _, ns = ...

ns.minimapButtons = {
    -- The bar
    perRow = 6,          -- buttons in a row; LittleTurtle's own setup has six buttons
    slot = 34,           -- the square each button gets (a minimap button is 31 wide)
    pad = 6,             -- between the bar's edge and the buttons
    strata = "HIGH",     -- above the minimap and ordinary windows, below menus and tooltips
    autoClose = 5,       -- seconds without the mouse over the bar or the turtle; 0 leaves it open
    checkEvery = 0.5,    -- seconds between two looks at the held buttons while the bar is open

    -- When it looks for buttons, besides each time the bar opens
    scanDelays = { 1, 5, 15 }, -- seconds after login, and after the module is switched on
    addonDelay = 2,            -- seconds after another addon has loaded

    -- Where addon buttons sit, and what one looks like when LibDBIcon does not know it
    parents = { "Minimap", "MinimapBackdrop", "MinimapCluster" },
    minSize = 20,        -- narrower or lower than this is a pin
    maxSize = 44,        -- wider or higher is a panel
    squareSlack = 6,     -- width and height may differ by this much

    -- LibDBIcon, where some addon has loaded it: its buttons are always addon buttons
    library = "LibDBIcon-1.0",
    libraryEvent = "LibDBIcon_IconCreated",
    sortPrefixes = { "LibDBIcon10_" }, -- its buttons' names begin so; left out before the buttons are sorted

    -- Never collected, by name. (An unnamed frame, a protected one, the turtle and the bar are
    -- left alone whatever these say. A LibDBIcon button is collected whatever these say.)
    -- The game's own minimap parts:
    skipNames = {
        GameTimeFrame = true, TimeManagerClockButton = true, AddonCompartmentFrame = true,
        ExpansionLandingPageMinimapButton = true, GarrisonLandingPageMinimapButton = true,
        QueueStatusButton = true, QueueStatusMinimapButton = true, GuildInstanceDifficulty = true,
        HelpOpenTicketButton = true, HelpOpenWebTicketButton = true, FeedbackUIButton = true,
    },
    skipPrefixes = {
        "MiniMap",            -- MiniMapTracking, MiniMapMailFrame, MiniMapWorldMapButton, ...
        "MinimapZo",          -- MinimapZoomIn, MinimapZoomOut, MinimapZoneTextButton
        "MinimapCluster", "MinimapBackdrop", "MinimapBorder", "MinimapCompass", "MinimapNorthTag",
        "MinimapToggle", "ExternalEventURL", "HybridMinimap", "Blizzard_",
    },
    -- Map pins and waypoint arrows of other addons, which are also children of the minimap:
    skipWords = {
        "Pin", "Arrow", "Waypoint", "Node", "Blip", "POI", "Questie", "HandyNotes",
        "GatherMate", "Gatherer", "TomTom", "ShortestPath", "HereBeDragons", "Routes",
    },

    -- Other addons that collect minimap buttons. While one is loaded, LittleTurtle leaves the
    -- buttons to it. (OneForAll's own collector is asked about in the module: it is a setting.)
    collectors = {
        "MinimapButtonBag", "MBB", "MinimapButtonButton", "MinimapButtonFrame", "MinimapBar",
        "HidingBar", "ButtonBin", "AddonButtonCollector",
    },
    -- And addons in which collecting is a setting: the saved table, the key, the value for "on".
    collectorSettings = {
        { addon = "Leatrix_Plus", name = "Leatrix Plus", saved = "LeaPlusDB", key = "CombineAddonButtons", on = "On" },
    },
}
