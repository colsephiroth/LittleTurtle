-- LittleTurtle: who draws which mark on the world map and the minimap. The owner's rule: each kind
-- of mark comes from one source. Modules\MapMarks.lua sets every line below and puts back what was
-- there before; this file only says what "set" means.
--
-- Town marks come from Shortest Path Forever, because its one town-services switch covers the map
-- and the minimap. The same kinds are switched off everywhere else. A line is
-- { key, on, description }: `on` is what the feature sets, and a line taken out is a setting the
-- feature leaves as the player has it.
--
-- The lists belong together. A kind switched off under shortestPath should lose its "off" line
-- under tracking (and under questie), or nobody draws it. A line taken out of openMap leaves that
-- icon of OpenMap's on: the addon that draws the kind today then has to stop drawing it (an "off"
-- line of its own), or the mark shows twice.
local _, ns = ...

ns.mapMarks = {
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
    },

    -- The game's own minimap tracking, by Enum.MinimapTrackingFilter name. Off for the kinds
    -- Shortest Path draws on the minimap. Flight masters are the exception: Shortest Path draws
    -- them on the world map only, so the game shows them on the minimap. Stable masters,
    -- battlemasters, low-level quests and the tracking spells are not listed: left alone.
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

    -- Questie's townsfolk pins (Questie.db.profile.townsfolkConfig). Its quest marks are not
    -- touched, and neither is any other Questie setting.
    questie = {
        { "Flight Master", false, "flight masters" },
        { "Innkeeper", false, "innkeepers" },
        { "Mailbox", false, "mailboxes" },
    },

    -- OneForAll's map landmarks (its qol settings). Dungeon entrances, zone transitions, library
    -- books and the rest stay with OneForAll.
    oneForAll = {
        { "lmFlight", false, "flight masters" },
        { "lmTransport", false, "boats, zeppelins and the tram" },
    },

    -- OpenMap's own icons (OpenMapDB.worldmap, the "On the map" tab of its menu). OpenMap is
    -- there for the map itself: every zone stitched into one map that zooms. Its icons for what
    -- the addons above already draw go off. The first three matter most: wherever OpenMap shows
    -- a flight master, a boat or a zeppelin, Shortest Path Forever hides its own pin for it, so
    -- these are what keeps Shortest Path's on the map. OpenMap's level ranges under the dungeon
    -- entrances and its boat and zeppelin routes go with their icons.
    -- Not listed, and so left as the player has them: friends on the map, party and raid
    -- members, your own arrow, the coordinates and its map pins (nobody else draws those), the
    -- zone levels in its hover text (OneForAll's own stand back for them by themselves), the
    -- quest-log badges from every zone (the game's own, under the game's own setting), and its
    -- townsfolk and rare mobs (off until the player switches them on).
    openMap = {
        { "flight", false, "flight masters" },
        { "boats", false, "boats" },
        { "zeppelins", false, "zeppelins" },
        { "icons", false, "dungeon entrances" }, -- "Dungeons and raids": OneForAll draws the entrances
        { "guild", false, "guild members" },     -- its zone badges and dots: OneForAll draws the dots
    },
}
