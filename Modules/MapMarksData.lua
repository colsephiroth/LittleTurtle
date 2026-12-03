-- LittleTurtle: who draws which mark on the world map and the minimap. The owner's rule: each kind
-- of mark comes from one source. Modules\MapMarks.lua sets every line below and puts back what was
-- there before; this file only says what "set" means.
--
-- Town marks come from Shortest Path Forever, because its one town-services switch covers the map
-- and the minimap. The same kinds are switched off everywhere else. A line is
-- { key, on, description }: `on` is what the feature sets, and a line taken out is a setting the
-- feature leaves as the player has it.
--
-- Quest marks on nameplates are in here too, although they are on neither map: OneForAll and
-- Questie both draw them, and the rule is the same (questieWithOneForAll below).
--
-- The lists belong together. A kind switched off under shortestPath should lose its "off" line
-- under tracking (and under questie), or nobody draws it. A line taken out of openMap leaves that
-- setting of OpenMap's as the player has it: where that is an icon, the addon that draws the kind
-- today then has to stop drawing it (an "off" line of its own), or the mark shows twice. The one
-- kind OpenMap draws for everybody, dungeon and raid entrances, has a line in two lists: on
-- under openMap, and off under oneForAllWithOpenMap, which is only set while OpenMap is there.
local _, ns = ...

ns.mapMarks = {
    -- The game's own coordinates: on the world map for the player and for the cursor, and at the
    -- minimap. All off (the owner's list, 2026-12-02: "coordinates -> disabled (in all
    -- applicable addons/settings)"). { setting, value }. Written after OpenMap's part, because
    -- OpenMap holds the first two itself while its own coordinates show (see MapMarks.lua).
    coordinates = {
        { "worldMapShowPlayerCoords", "0" },
        { "worldMapShowCursorCoords", "0" },
        { "minimapShowPlayerCoords", "0" },
    },
    -- Shortest Path's guidance (the same list): the arrow's label is "distance", which is also
    -- its own default. The list said "both" (the time left and the distance), and v3 and v4
    -- set that; the owner took the time out again on 2026-12-02 ("turn off the journey time,
    -- that shit is depressing to see when walking somewhere"), under the arrow only: the journey
    -- tracker's own times are a different thing and stay. And the journey tracker that the Forever
    -- addons share is taken off the quest tracker, put at the top left of the screen (x 0, y 0
    -- from the top left corner) and locked. "Only my professions" was on the list and taken off
    -- it again by the owner the same day: it is not set.
    -- journeyKey: the key held to plan a journey on a map click ("Key to plan a journey"), "alt"
    -- (its own default "shift"). With Shift, Shortest Path leaves Shift-click on Questie's icons
    -- to Questie and plans to them on Alt-click only; with Alt, Alt-click plans on any spot of
    -- the world map, Questie's icons and the game's quest pins included (the owner, 2026-12-03).
    guidance = { arrowLabel = "distance", tracker = { x = 0, y = 0 }, locked = true, journeyKey = "alt" },
    -- Shortest Path Forever's town-services layer (ShortestPathForeverDB).
    shortestPath = {
        -- "Town service icons": "off", "capitals", "important" (capitals, plus trainers,
        -- innkeepers, banks and mailboxes elsewhere) or "all" (every town).
        level = "all",
        -- Its switch for each kind. `groups` (or `prefix`) are the kind's names in its
        -- townServiceKinds table, where a choice made on the map's filter menu overrides the
        -- switch: an entry there that says the opposite is cleared.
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
        -- Its other switches, which are game Settings ("ShortestPathForever_<key>"): { key, on,
        -- description }. A missing one counts as on, as Shortest Path reads it.
        -- nearbyMapButton: its "Nearby services" button on the world map. Off (the owner,
        -- 2026-12-01: "the nearby services button also doesn't need to be on the big map since it
        -- has the tab on the right side"). The tab is nearbyTab, which is not listed: left alone.
        settings = {
            { "nearbyMapButton", false, "the Nearby services button on the map" },
        },
    },

    -- The game's own minimap tracking, by Enum.MinimapTrackingFilter name. Off for the kinds
    -- Shortest Path draws on the minimap. Flight masters are the exception: Shortest Path draws
    -- them on the world map only, so the game shows them on the minimap. Low-level quests are on
    -- (the owner, 2026-12-01: "low level quests should be shown as well"): the same switch as the
    -- world map filter's "Trivial Quests", off in the game's defaults. Stable masters,
    -- battlemasters and the tracking spells are not listed: left alone.
    tracking = {
        { "TaxiNode", true, "flight masters" },
        { "TrivialQuests", true, "low-level quests" },
        { "Innkeeper", false, "innkeepers" },
        { "Repair", false, "repair" },
        { "Banker", false, "bankers" },
        { "Mailbox", false, "mailboxes" },
        { "Auctioneer", false, "auctioneers" },
        { "TrainerClass", false, "class trainers" },
        { "TrainerProfession", false, "profession trainers" },
    },

    -- Questie's townsfolk pins (Questie.db.profile.townsfolkConfig). Its other settings are in
    -- the lists below.
    questie = {
        { "Flight Master", false, "flight masters" },
        { "Innkeeper", false, "innkeepers" },
        { "Mailbox", false, "mailboxes" },
    },

    -- Questie's other settings (Questie.db.profile, the one profile every character shares). A
    -- line is { key, value, description }.
    -- lowLevelStyle: which quests below the player's level Questie shows. 1 none (its default),
    -- 2 all of them (a grey "!"), 3 and 4 a range of levels. The owner, 2026-12-01: "low level
    -- quests should be shown as well".
    -- enableTurnins: Questie's "?" where a finished quest is handed in ("Completed Quests" in its
    -- Icons options), on the map and the minimap alike; it hides nothing else. Off: the game
    -- draws its own turn-in marks while its quest markers (questPOI) are on, which the Other
    -- addons feature keeps. The owner, 2026-12-03: "we can turn off the questie turn in icons
    -- since we have the blizzard ones enabled".
    questieSettings = {
        { "lowLevelStyle", 2, "low-level quests" },
        { "enableTurnins", false, "turn-in icons" },
    },

    -- Questie's settings that are only set while OneForAll draws the same thing
    -- (Questie.db.profile, the one profile every character shares). `oneForAll` is OneForAll's
    -- setting for it: the line is set while that is on for the character, and what was switched
    -- off goes back to what it was once OneForAll no longer draws it.
    -- The owner, 2026-12-01, on quest marks on nameplates: "i like oneforall's nameplate marks
    -- better" (a sword or a bag with the progress, "3/10"; qol.questMarks, on in the bundled
    -- OneForAll profile). Questie's icons on nameplates (nameplateEnabled, on by default) go off,
    -- so that a mob does not carry two. Its icon on the target frame is another setting and stays.
    questieWithOneForAll = {
        { "nameplateEnabled", false, "quest icons on nameplates", oneForAll = "questMarks" },
    },

    -- OneForAll's map landmarks (its qol settings). Zone transitions, library books and the rest
    -- stay with OneForAll, and so do the dungeon and raid entrances while OpenMap is not there.
    oneForAll = {
        { "lmFlight", false, "flight masters" },
        { "lmTransport", false, "boats, zeppelins and the tram" },
    },

    -- OneForAll's landmarks that are only set while OpenMap draws the same thing. `openMap` is
    -- OpenMap's setting for it (a line under openMap below): the landmark is set while OpenMap is
    -- loaded, its part of Map marks is set and that setting is on. Without OpenMap the landmark is
    -- not touched, and one that was switched off is put back when the feature is applied again.
    -- The owner, 2026-11-30, on dungeon and raid entrances: "openmap's sounds better" (its level
    -- range under each entrance, and the click that opens its own map of the dungeon). lmDungeons
    -- is OneForAll's one switch for both dungeon and raid entrances.
    oneForAllWithOpenMap = {
        { "lmDungeons", false, "dungeon and raid entrances", openMap = "icons" },
    },

    -- OpenMap's settings (OpenMapDB.worldmap, its menu on the map). OpenMap is there for the map
    -- itself: every zone stitched into one map that zooms. A line's `on` is the value the setting
    -- gets: true or false for a switch, a text for a choice.
    -- Off: its icons for what the addons above already draw. The first three matter most: wherever
    -- OpenMap shows a flight master, a boat or a zeppelin, Shortest Path Forever hides its own pin
    -- for it, so these are what keeps Shortest Path's on the map. Its boat and zeppelin routes go
    -- with their icons.
    -- On: its dungeon and raid entrances ("Dungeons and raids", one switch for both), which is
    -- what switches OneForAll's off (oneForAllWithOpenMap above). The level ranges under them
    -- (dungeonLevels) are left as the player has them: on unless switched off.
    -- "hide": unexplored areas ("show", "dim" or "hide" in OpenMap; it shows the whole map by
    -- default). The owner, 2026-11-30: hidden, to match the bundled OneForAll profile, which has
    -- its Remove Fog off. This is the account's value; a character with its own choice ("Only for
    -- this character" in OpenMap's menu) keeps that.
    -- The owner's own choices in OpenMap's menu, set for everyone (2026-12-02; the owner set them
    -- by hand in game and asked for them as the setup): your arrow over every icon, the quest
    -- badges of other zones off, no chat line about a newer OpenMap, new pins sent to the group
    -- and the group's pins added, its coordinates off, other addons' icons resting while the map
    -- zooms, the map fading to 80% while you move, softening and paper grain, the map reopening
    -- on you at the zoom it was closed at, the places still to explore, its minimap button and
    -- the sea chart round the world ("Responsive ocean & border").
    -- This changed the owner's mind on four lines: playerArrowOnTop, allQuests and coords were
    -- "left as the player has them" until then, and updateNotice was deliberately left alone.
    -- pinsShareGroup and pinsGroupAdd share with other players: the pins a player drops, with
    -- the note they typed, go to their party or raid, and the group's pins are added without
    -- asking. That has to stay disclosed (the help page, the options tooltip, the README, the
    -- CurseForge description), like "Share where you are".
    -- `marker`: OpenMap forces that setting off once for every save that is not new, and
    -- remembers that it did in this key (its mod.Migrate, 0.8.15). A new install skips that, so
    -- at its second login the value LittleTurtle wrote would be undone: the marker is written
    -- as true with the value. `unset`: OpenMap has no default for the setting and reads a
    -- missing one as this; a line without `unset` whose setting is missing is one this version
    -- of OpenMap does not have, and is skipped.
    -- coords: while OpenMap's coordinates are on it holds two of the game's own coordinate
    -- settings off. `coordinates` further down switches the game's off for good, after this.
    -- Not listed, and so left as the player has them: friends on the map, party and raid
    -- members, whether your own arrow shows, its map pins themselves (nobody else draws those),
    -- the zone levels in its hover text (OneForAll's own stand back for them by themselves), its
    -- routes, and its townsfolk and rare mobs (off until the player switches them on).
    openMap = {
        { "flight", false, "flight masters" },
        { "boats", false, "boats" },
        { "zeppelins", false, "zeppelins" },
        { "guild", false, "guild members" },     -- its zone badges and dots: OneForAll draws the dots
        { "icons", true, "dungeon and raid entrances" },
        { "unexplored", "hide", "unexplored areas" },
        { "playerArrowOnTop", true, "your arrow over every icon" },
        { "allQuests", false, "quests from every zone" },
        { "updateNotice", false, "its line about a newer OpenMap" },
        { "pinsShareGroup", true, "new pins sent to your group" },
        { "pinsGroupAdd", true, "your group's pins added" },
        { "coords", false, "its coordinates" },
        { "zoomHidePins", true, "other addons' icons resting while zooming", marker = "zoomHidePinsOff" },
        { "moveFade", 0.8, "the fade while moving" },
        { "soften", true, "softening and paper grain", marker = "softenOff" },
        { "reopenView", "zoom", "reopening on you at the same zoom", unset = "player" },
        { "explore", true, "places to explore" },
        { "minimapButton", true, "its minimap button" },
        { "chart", true, "the ocean and border" },
    },

    -- Questie's quest icons on the world map: the frame levels they are raised to, so that they
    -- draw over the other addons' and the game's marks (the owner, 2026-12-01: "quest icons should
    -- also show up on top of everything other than our player icon"). Nothing is saved for this:
    -- Questie sets an icon's level each time it draws it, and Map marks raises it right after.
    -- Turn-ins over available quests over everything else, as Questie orders them itself.
    -- Over: Shortest Path's marks (to 2855), the game's own pins (to about 2830) and OneForAll's
    -- landmarks (3002 to 3007), read from their code on 2026-12-01. Under: the player's arrow on
    -- OpenMap's map (about 8500). Where the arrow is lower than these (the game's own map has it
    -- near 2770), the three levels go just under the arrow instead.
    questIcons = { turnIn = 3102, available = 3101, other = 3100 },
}
