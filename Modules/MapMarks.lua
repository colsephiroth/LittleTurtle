-- LittleTurtle setup feature: one source for each kind of mark on the world map and the minimap
-- (the owner's rule, 2026-11-30). What is set is in MapMarksData.lua.
--
--   Town marks      Shortest Path Forever, on the map and the minimap
--   Flight masters  Shortest Path Forever on the map, the game's own tracking on the minimap
--   Quest marks     Questie
--   Entrances       dungeon and raid entrances: OpenMap when it is loaded, otherwise OneForAll
--                   (the owner, 2026-11-30: "openmap's sounds better", for its level ranges and
--                   the click that opens its own map of the dungeon)
--   The rest        OneForAll (zone transitions, library books, guild dots)
--   The map itself  OpenMap (every zone stitched into one map that zooms), with unexplored areas
--                   hidden (the owner, 2026-11-30, to match the bundled OneForAll profile)
--
-- The feature has five parts, one per source:
--   shortestpath  its town-services layer is switched on, kind by kind. One table for the account.
--   tracking      the game's minimap tracking: off for the kinds Shortest Path now draws, on for
--                 flight masters. The game keeps it per character.
--   questie       its flight master, innkeeper and mailbox pins go off. One profile for everyone.
--   oneforall     its flight-master and transport landmarks go off, in the profile in use. Its
--                 dungeon and raid entrances go off too, but only while OpenMap draws them.
--   openmap       its own icons for what the others draw go off, its dungeon and raid entrances
--                 on, unexplored areas hidden. One table for the account.
--
-- Nothing at all is done unless Shortest Path Forever and QuestieDB (the data its layer draws
-- from) are both loaded: switching the other sources off with nothing in their place would only
-- remove marks. That is the feature's `needs` (Core\Setup.lua): it is not a failure, and the
-- feature is applied at the first login that has both. With those there, each other part is set
-- when its addon (or the game's tracking) is there, and skipped with a remark when not. An error
-- in one part is recorded and the others still run; only Shortest Path's own part stops the rest.
-- OpenMap is optional: without it the feature does what it did before there was such a part, and
-- says and records nothing about it. OneForAll's entrances are then not touched.
--
-- What was there before, saved once and never overwritten:
--   LittleTurtleDB.account.mapmarks = {
--       shortestpath = { level = "off", switches = { townServiceRepair = false, ... },
--                        kinds = { repair = false, ... } },      -- entries of townServiceKinds
--       questie      = { ["Flight Master"] = true, ... },
--       oneforall    = { [profile name] = { lmFlight = true, lmTransport = true, lmDungeons = true } },
--       openmap      = { flight = true, boats = true, ..., unexplored = "show" },
--   }
--   ...chars["Name-Realm"].features.mapmarks.backup.tracking = { Repair = true, TaxiNode = false, ... }
-- A part's table is there (empty when nothing had to change) once that part was set for the
-- account. A second character's first apply then leaves the part as the player has it by now,
-- and only sets its own minimap tracking. Switching the feature off puts the account's parts
-- back at once, from whichever character does it; every character puts its own tracking back,
-- the others at their next login.
--
-- The record also holds `parts`: per part { kind, remark }, the kind being "applied", "kept"
-- (set from another character), "absent", "waiting" (the tracking list was not there yet) or
-- "failed". There is no `openmap` in it while OpenMap was not loaded.
local _, ns = ...

local KEY = "mapmarks"
local LEVEL_SETTING = "ShortestPathForever_townServices" -- Shortest Path's game Setting for the level
local DEFAULT_PROFILE = "Default" -- what OneForAll calls the profile of a character that has not picked one
local OPENMAP_MODULE = "worldmap" -- OpenMap's one module: its settings are OpenMapDB[this]

local PARTS = { "shortestpath", "tracking", "questie", "oneforall", "openmap" }
local NAMES = {
    shortestpath = "Shortest Path Forever",
    tracking = "the game's minimap tracking",
    questie = "Questie",
    oneforall = "OneForAll",
    openmap = "OpenMap",
}
local LEVELS = {
    all = "in every town",
    important = "in the capitals, and for the important services elsewhere",
    capitals = "in the capitals",
    off = "switched off",
}

local M = ns:NewModule("MapMarks", {
    title = "Map marks",
    desc = "Each kind of mark on the map and the minimap from one addon: town marks from Shortest Path Forever, and the same marks off in the game's minimap tracking, Questie and OneForAll, so nothing shows twice. OpenMap provides the seamless map, with unexplored areas hidden; when it is installed it also draws the dungeon and raid entrances, otherwise OneForAll does. Switching it off puts each of them back on what it was set to before.",
    defaultEnabled = true,
    section = "Setup",
    order = 45,
})

local function InCombat()
    return InCombatLockdown and InCombatLockdown()
end

local function Capital(text)
    return (text:gsub("^%l", string.upper))
end

-- An addon that could not be told about a change shows it after a reload; the help window then
-- offers one.
local function WantReload()
    ns.reloadNeeded = true
end

------------------------------------------------------------------------------------------------
-- What has to be there

local function AddOnLoaded(name)
    if not (C_AddOns and C_AddOns.IsAddOnLoaded) then return true end -- can't ask: its globals decide
    local ok, loaded = pcall(C_AddOns.IsAddOnLoaded, name)
    return not ok or loaded == true
end

-- Shortest Path's settings: one flat table for the account. Nil when it is not loaded.
local function ShortestPath()
    if AddOnLoaded("ShortestPathForever") and type(ShortestPathForeverDB) == "table" then
        return ShortestPathForeverDB
    end
end

-- Shortest Path draws its town marks from QuestieDB, which it finds by this global.
local function HasQuestieDB()
    return type(LibQuestieDB) == "table"
end

-- OpenMap's settings: one table for the account. Nil when it is not loaded.
local function OpenMapSettings()
    local saved = OpenMapDB
    local db = type(saved) == "table" and saved[OPENMAP_MODULE]
    if type(db) == "table" and AddOnLoaded("OpenMap") then return db end
end

-- True when OpenMap is loaded with its map switched on. With the map switched off in its own
-- options it draws nothing. Asked where nothing may go wrong (the help page), so its table is
-- read in an error trap.
local function OpenMapOn(db)
    db = db or OpenMapSettings()
    if not db then return false end
    local ok, enabled = pcall(function() return db.enabled end)
    return ok and enabled ~= false
end

-- What is missing, in words, or nil.
function M:Missing()
    local missing = {}
    if not ShortestPath() then missing[#missing + 1] = "Shortest Path Forever" end
    if not HasQuestieDB() then missing[#missing + 1] = "QuestieDB" end
    if #missing > 0 then
        return "needs " .. table.concat(missing, " and ")
    end
end

-- The account's backup. It is only made when something is about to be applied.
local function Store(create)
    local account = ns.db.account
    if create and type(account.mapmarks) ~= "table" then
        account.mapmarks = {}
    end
    return account.mapmarks
end

local function Tidy()
    local account = ns.db.account
    if type(account.mapmarks) == "table" and next(account.mapmarks) == nil then
        account.mapmarks = nil
    end
end

------------------------------------------------------------------------------------------------
-- Shortest Path Forever: the town-services layer

-- True when the entry `group` of its townServiceKinds table belongs to this kind.
local function InKind(kind, group)
    if type(group) ~= "string" then return false end
    if kind.prefix and group:sub(1, #kind.prefix) == kind.prefix then return true end
    for _, name in ipairs(kind.groups or {}) do
        if name == group then return true end
    end
    return false
end

-- Sets the layer's level through the game's Settings, where Shortest Path registers it: that
-- runs its callback, which repaints the map and the minimap. Returns false when the level could
-- only be written into its table, which shows after a reload.
local function SetLevel(db, level)
    if Settings and Settings.GetSetting and Settings.SetValue then
        local ok, setting = pcall(Settings.GetSetting, LEVEL_SETTING)
        if ok and setting and pcall(Settings.SetValue, LEVEL_SETTING, level) and db.townServices == level then
            return true
        end
    end
    db.townServices = level
    return false
end

local function ApplyShortestPath(db, store, again)
    if store.shortestpath and not again then
        return "kept"
    end
    local data = ns.mapMarks.shortestPath
    local backup = store.shortestpath or {}
    store.shortestpath = backup

    -- The kinds first. Only the level is a game Setting, and its callback paints with whatever
    -- the table holds at that moment.
    local changed = false
    for _, kind in ipairs(data.kinds) do
        local key, on = kind[1], kind[2]
        local current = db[key] ~= false -- Shortest Path reads a missing switch as on
        if current ~= on then
            backup.switches = backup.switches or {}
            if backup.switches[key] == nil then backup.switches[key] = current end
            db[key] = on
            changed = true
        end
    end

    -- A choice made on its map filter menu sits in townServiceKinds and overrides the switch.
    -- One that says the opposite is cleared, so that the switch decides.
    local overrides = db.townServiceKinds
    if type(overrides) == "table" then
        for group, shown in pairs(overrides) do
            for _, kind in ipairs(data.kinds) do
                if InKind(kind, group) then
                    if (shown and true or false) ~= kind[2] then
                        backup.kinds = backup.kinds or {}
                        if backup.kinds[group] == nil then backup.kinds[group] = shown and true or false end
                        overrides[group] = nil
                        changed = true
                    end
                    break
                end
            end
        end
    end

    local level = db.townServices or "off"
    if level ~= data.level then
        if backup.level == nil then backup.level = level end
        if not SetLevel(db, data.level) then WantReload() end
    elseif changed then
        -- The level stays the same, and its callback may not run for that. Only a reload is
        -- sure to show the kinds.
        SetLevel(db, data.level)
        WantReload()
    end
    return "applied"
end

-- Each Restore below returns true when its part is back (or had nothing to put back), and false
-- and why when it could not be done; its backup then stays for another try.
local function RestoreShortestPath(store)
    local backup = store.shortestpath
    if not backup then return true end
    local db = ShortestPath()
    if not db then
        return false, "it is not loaded"
    end

    local changed = false
    for key, old in pairs(backup.switches or {}) do
        db[key] = old
        changed = true
    end
    if backup.kinds and next(backup.kinds) ~= nil then
        if type(db.townServiceKinds) ~= "table" then db.townServiceKinds = {} end
        for group, old in pairs(backup.kinds) do
            db.townServiceKinds[group] = old
        end
        changed = true
    end

    local level = db.townServices or "off"
    if backup.level ~= nil and backup.level ~= level then
        if not SetLevel(db, backup.level) then WantReload() end
    elseif changed then
        SetLevel(db, level)
        WantReload()
    end
    store.shortestpath = nil
    return true
end

------------------------------------------------------------------------------------------------
-- Questie: its townsfolk pins

-- Questie's townsfolk settings, in its one profile. Nil when Questie is not loaded; before its
-- own ADDON_LOADED its `db` is a placeholder without them, which counts the same.
local function QuestieConfig()
    local questie = Questie
    local db = type(questie) == "table" and questie.db
    local profile = type(db) == "table" and db.profile
    local config = type(profile) == "table" and profile.townsfolkConfig
    if type(config) == "table" then return config end
end

-- Questie has no setter for these. A Questie that has finished starting is told through the
-- function it redraws its townsfolk pins with itself, which is not a public one, so it runs in
-- an error trap. Returns false when Questie could not be told: the change then shows after a
-- reload (or when Questie gets that far by itself, if it is still starting).
local function RefreshQuestie()
    if Questie.started ~= true then return false end
    local loader = QuestieLoader
    if type(loader) ~= "table" or type(loader.ImportModule) ~= "function" then return false end
    local ok, menu = pcall(loader.ImportModule, loader, "QuestieMenu")
    if not ok or type(menu) ~= "table" or type(menu.OnLogin) ~= "function" then return false end
    return (pcall(menu.OnLogin, menu, true))
end

local function ApplyQuestie(store, again)
    local config = QuestieConfig()
    if not config then
        return "absent"
    end
    if store.questie and not again then
        return "kept"
    end
    local backup = store.questie or {}
    store.questie = backup

    local changed = false
    for _, pin in ipairs(ns.mapMarks.questie) do
        local key, on = pin[1], pin[2]
        local current = config[key] and true or false
        if current ~= on then
            if backup[key] == nil then backup[key] = current end
            config[key] = on
            changed = true
        end
    end
    if changed and not RefreshQuestie() then WantReload() end
    return "applied"
end

local function RestoreQuestie(store)
    local backup = store.questie
    if not backup then return true end
    local config = QuestieConfig()
    if not config then
        return false, "it is not loaded"
    end

    local changed = false
    for key, old in pairs(backup) do
        if (config[key] and true or false) ~= old then
            config[key] = old
            changed = true
        end
    end
    if changed and not RefreshQuestie() then WantReload() end
    store.questie = nil
    return true
end

------------------------------------------------------------------------------------------------
-- OneForAll: its map landmarks
--
-- OneForAll keeps these in its live settings, which belong to the profile the character is on:
-- it loads that profile into them when it starts and saves them back into it at logout. So what
-- was there before is kept per profile name. The profile in use is set through OneForAll's own
-- setter, which applies at once; a profile that is only stored is written where it is stored.
--
-- One landmark is OpenMap's to decide: dungeon and raid entrances (the oneForAllWithOpenMap list in
-- the data file). OneForAll's go off only while OpenMap draws them, and are saved and put back
-- like the others. While OpenMap does not draw them, the landmark is not touched; one that was
-- switched off earlier goes back to what the profile had when the feature is applied again.

local function OneForAllQoL()
    local addon = OneForAll
    local qol = type(addon) == "table" and addon.QoL
    if type(qol) == "table" and type(qol.Get) == "function" and type(qol.Set) == "function" then
        return qol
    end
end

local function OneForAllProfile()
    local char = OneForAllCharDB
    local name = type(char) == "table" and char.profile
    return type(name) == "string" and name or DEFAULT_PROFILE
end

-- A landmark switch as OneForAll reads it. Its landmarks are on until they are switched off
-- (DEFAULTS in its QoL.lua), so nothing saved means on.
local function Landmark(key)
    local qol = OneForAllQoL()
    if qol then
        local ok, value = pcall(qol.Get, key)
        if ok then return value and true or false end
    end
    local live = OneForAllDB.qol
    if type(live) == "table" and live[key] ~= nil then
        return live[key] and true or false
    end
    return true
end

-- Returns false when the value could only be written into OneForAll's saved settings.
local function SetLandmark(key, value)
    local qol = OneForAllQoL()
    if qol and pcall(qol.Set, key, value) and Landmark(key) == value then
        return true
    end
    if type(OneForAllDB.qol) ~= "table" then OneForAllDB.qol = {} end
    OneForAllDB.qol[key] = value
    return false
end

-- True while OpenMap draws what its switch `key` stands for: it is loaded, its part of Map marks
-- is set for the account and did not fail (`part` is that part's { kind, remark }, where there is
-- one), and the switch is on. A version of OpenMap without the switch does not count, and neither
-- does an OpenMap whose map is switched off in its own options: that one draws nothing.
local function OpenMapDraws(store, part, key)
    if part and part[1] == "failed" then return false end
    local db = store.openmap and OpenMapSettings()
    if not (db and OpenMapOn(db)) then return false end
    local ok, on = pcall(function() return db[key] end)
    return ok and on and true or false
end

-- `openmap` is OpenMap's part as it went in this pass, or as the record has it. `fresh` is true
-- when that part was set for the account in this very pass: the landmarks that depend on it are
-- then set as well, also in a profile that is otherwise left as the player has it by now.
local function ApplyOneForAll(store, again, openmap, fresh)
    if type(OneForAllDB) ~= "table" then
        return "absent"
    end
    local profile = OneForAllProfile()
    local kept = store.oneforall and store.oneforall[profile] and not again
    if kept and not fresh then
        return "kept"
    end
    store.oneforall = store.oneforall or {}
    local backup = store.oneforall[profile] or {}
    store.oneforall[profile] = backup

    local function Switch(key, on)
        local current = Landmark(key)
        if current ~= on then
            if backup[key] == nil then backup[key] = current end
            if not SetLandmark(key, on) then WantReload() end
        end
    end
    if not kept then
        for _, mark in ipairs(ns.mapMarks.oneForAll) do
            Switch(mark[1], mark[2])
        end
    end
    for _, mark in ipairs(ns.mapMarks.oneForAllWithOpenMap) do
        local key = mark[1]
        if OpenMapDraws(store, openmap, mark.openMap) then
            Switch(key, mark[2])
        elseif again and backup[key] ~= nil then
            -- OpenMap does not draw it (any more): OneForAll gets back what this profile had.
            local old = backup[key]
            if Landmark(key) ~= old and not SetLandmark(key, old) then WantReload() end
            backup[key] = nil
        end
    end
    return kept and "kept" or "applied"
end

-- True while a landmark that was switched off for OpenMap is still off in the profile in use
-- although OpenMap does not draw that kind (any more): it was disabled or removed, or its own
-- switch went off. Nobody draws the kind then, until the feature is applied again.
local function NobodyDraws(store, openmap)
    local backup = type(OneForAllDB) == "table" and store and store.oneforall and store.oneforall[OneForAllProfile()]
    if not backup then return false end
    for _, mark in ipairs(ns.mapMarks.oneForAllWithOpenMap) do
        local key = mark[1]
        if backup[key] ~= nil and Landmark(key) == mark[2] and not OpenMapDraws(store, openmap, mark.openMap) then
            return true
        end
    end
    return false
end

local function RestoreOneForAll(store)
    local saved = store.oneforall
    if not saved then return true end
    if type(OneForAllDB) ~= "table" then
        return false, "it is not loaded"
    end

    local active = OneForAllProfile()
    for profile, keys in pairs(saved) do
        if profile == active then
            for key, old in pairs(keys) do
                if Landmark(key) ~= old and not SetLandmark(key, old) then WantReload() end
            end
        else
            -- Not in use right now: OneForAll loads it as it is stored. A profile that was
            -- deleted since has nothing to put back.
            local stored = type(OneForAllDB.profiles) == "table" and OneForAllDB.profiles[profile]
            local qol = type(stored) == "table" and stored.qol
            if type(qol) == "table" then
                for key, old in pairs(keys) do
                    qol[key] = old
                end
            end
        end
    end
    store.oneforall = nil
    return true
end

------------------------------------------------------------------------------------------------
-- OpenMap: its own icons, and unexplored areas
--
-- OpenMap is there for the map itself. Its icons for what the other addons already draw go off;
-- for flight masters, boats and zeppelins that is also what keeps Shortest Path's pins on the
-- map, because Shortest Path hides its own pin wherever OpenMap shows one. Its dungeon and raid
-- entrances go on (OneForAll's then go off, see above), and unexplored areas are hidden. OpenMap
-- keeps one table of settings for the account (OpenMapDB.worldmap), without profiles, and fills
-- in every setting it has when it loads.

-- A setting of OpenMap's as it is compared with `like`, a value the feature sets or has saved. A
-- switch counts as on or off whatever is stored for it; a choice (unexplored areas: "show", "dim"
-- or "hide") is taken as it is.
local function OpenMapValue(value, like)
    if type(like) == "boolean" then return value and true or false end
    return value
end

-- A character can have its own choice for unexplored areas ("Only for this character" in
-- OpenMap's menu, kept in OpenMap's per-character settings), which OpenMap then uses in place of
-- the account's. That choice is the player's: it is never written. Returns it while it is in
-- force and is not `wanted`, else nil.
local UNEXPLORED = { show = "shown", dim = "darkened", hide = "hidden" }
local function OwnUnexplored(wanted)
    local saved = OpenMapCharDB
    local char = type(saved) == "table" and saved[OPENMAP_MODULE]
    if type(char) == "table" and char.unexploredOwn and char.unexplored and char.unexplored ~= wanted then
        return char.unexplored
    end
end

-- What goes with OpenMap's part: the settings this version of it does not have, and a
-- character's own choice for unexplored areas that stays in force.
local function OpenMapRemark(unknown)
    local remarks = {}
    if unknown and #unknown > 0 then
        remarks[#remarks + 1] = "not in this version of it: " .. table.concat(unknown, ", ")
    end
    for _, line in ipairs(ns.mapMarks.openMap) do
        local own = line[1] == "unexplored" and OwnUnexplored(line[2])
        if own then
            remarks[#remarks + 1] = ("this character's own choice keeps unexplored areas %s"):format(UNEXPLORED[own] or tostring(own))
        end
    end
    if #remarks > 0 then
        return table.concat(remarks, "; ")
    end
end

-- OpenMap offers other addons no setter (its OpenMapAPI only reads). Once it has built its map
-- it is told through the function its own menu runs after a change, which is not a public one,
-- so it runs in an error trap. Before that there is nothing to tell: it reads its settings when
-- it builds the map. Returns false when OpenMap could not be told: the change then shows after a
-- reload.
local function RefreshOpenMap(db)
    local addon = OpenMap
    if type(addon) ~= "table" or type(addon.GetModule) ~= "function" then return false end
    local ok, map = pcall(addon.GetModule, addon, OPENMAP_MODULE)
    -- `map.db` is what its code reads: when that is another table, writing this one told it nothing
    if not ok or type(map) ~= "table" or map.db ~= db or type(map.Refresh) ~= "function" then return false end
    if map.enabled ~= true then
        -- Its map is not running. Switched off in its own options, it draws nothing and reads
        -- its settings when it is switched on again. Otherwise (it stands back for the Gamepad
        -- UI, or failed to start) there is no knowing what it shows.
        return db.enabled == false
    end
    local stitch = addon.MapStitch
    if type(stitch) ~= "table" or type(stitch.IsBuilt) ~= "function" then return false end
    local okBuilt, built = pcall(stitch.IsBuilt)
    if not okBuilt then return false end
    if not built then return true end
    return (pcall(map.Refresh, map))
end

local function ApplyOpenMap(store, again)
    local db = OpenMapSettings()
    if not db then
        return "absent"
    end
    if store.openmap and not again then
        return "kept", OpenMapRemark()
    end
    local backup = store.openmap or {}
    store.openmap = backup

    local changed, unknown = false, {}
    for _, line in ipairs(ns.mapMarks.openMap) do
        local key, target = line[1], line[2]
        local current = OpenMapValue(db[key], target)
        if db[key] == nil then
            unknown[#unknown + 1] = line[3] -- a setting this version of OpenMap does not have
        elseif current ~= target then
            if backup[key] == nil then backup[key] = current end -- saved before it changes, once
            db[key] = target
            changed = true
        end
    end
    if changed and not RefreshOpenMap(db) then WantReload() end
    return "applied", OpenMapRemark(unknown)
end

local function RestoreOpenMap(store)
    local backup = store.openmap
    if not backup then return true end
    local db = OpenMapSettings()
    if not db then
        return false, "it is not loaded"
    end

    local changed = false
    for key, old in pairs(backup) do
        if OpenMapValue(db[key], old) ~= old then
            db[key] = old
            changed = true
        end
    end
    if changed and not RefreshOpenMap(db) then WantReload() end
    store.openmap = nil
    return true
end

------------------------------------------------------------------------------------------------
-- The game's own minimap tracking
--
-- Kinds are found by their filter (Enum.MinimapTrackingFilter), never by name or position.
-- Every call is guarded: a client without one of them skips this part.

local busy = false -- true while this file is setting the tracking; the game announces each change

local function Tracking()
    local api, filters = C_Minimap, Enum and Enum.MinimapTrackingFilter
    if type(api) == "table" and type(filters) == "table" and api.GetNumTrackingTypes
        and api.GetTrackingInfo and api.GetTrackingFilter and api.SetTracking then
        return api, filters
    end
end

-- What the game lists right now, by filter: { index, active }. A tracking spell has a spell and
-- no filter, and is left out. Nil while the game has no list yet, which is so early in a login.
local function TrackingList(api)
    local ok, count = pcall(api.GetNumTrackingTypes)
    if not ok or type(count) ~= "number" or count < 1 then return nil end
    local list = {}
    for index = 1, count do
        local okFilter, filter = pcall(api.GetTrackingFilter, index)
        local okInfo, info = pcall(api.GetTrackingInfo, index)
        if okFilter and okInfo and type(filter) == "table" and type(info) == "table" and filter.filterID ~= nil then
            list[filter.filterID] = { index = index, active = info.active and true or false }
        end
    end
    return list
end

local function ApplyTracking(backup)
    local api, filters = Tracking()
    if not api then
        return "absent"
    end
    local list = TrackingList(api)
    local wanted, listed, unknown = {}, 0, {}
    for _, kind in ipairs(ns.mapMarks.tracking) do
        local id = filters[kind[1]]
        if id == nil then
            unknown[#unknown + 1] = kind[3]
        else
            local entry = list and list[id]
            wanted[#wanted + 1] = { name = kind[1], on = kind[2], text = kind[3], entry = entry }
            if entry then listed = listed + 1 end
        end
    end
    if #wanted == 0 then
        return "absent"
    end
    if listed == 0 then
        return "waiting" -- the game has not loaded its tracking yet; see FinishTracking
    end

    backup.tracking = backup.tracking or {}
    busy = true
    for _, kind in ipairs(wanted) do
        local entry = kind.entry
        if not entry then
            unknown[#unknown + 1] = kind.text
        elseif entry.active ~= kind.on then
            local first = backup.tracking[kind.name] == nil
            if first then backup.tracking[kind.name] = entry.active end -- saved before it changes, once
            if not pcall(api.SetTracking, entry.index, kind.on) then
                if first then backup.tracking[kind.name] = nil end
                unknown[#unknown + 1] = kind.text
            end
        end
    end
    busy = false

    if #unknown > 0 then
        return "applied", "not on this client: " .. table.concat(unknown, ", ")
    end
    return "applied"
end

local function RestoreTracking(backup)
    local saved = backup.tracking
    if not saved or next(saved) == nil then
        backup.tracking = nil
        return true
    end
    local api, filters = Tracking()
    if not api then
        return false, "this client has none that can be set"
    end
    local list = TrackingList(api)
    if not list then
        return false, "the game has not loaded it yet"
    end

    busy = true
    for name, old in pairs(saved) do
        local id = filters[name]
        local entry = id ~= nil and list[id]
        -- A kind the game no longer lists has nothing to put back.
        if not entry or entry.active == old or pcall(api.SetTracking, entry.index, old) then
            saved[name] = nil
        end
    end
    busy = false

    if next(saved) ~= nil then
        return false, "some kinds could not be set"
    end
    backup.tracking = nil
    return true
end

------------------------------------------------------------------------------------------------
-- The feature

-- Runs one part with its errors trapped. Returns what goes into the record: { kind, remark }.
local function Run(fn, ...)
    local ok, kind, remark = ns.Trap(fn, ...)
    if not ok then
        return { "failed", tostring(kind) }
    end
    return { kind, remark }
end

-- What goes with "Applied": only what did not go as planned.
local function Note(parts)
    local notes = {}
    for _, name in ipairs(PARTS) do
        local part = parts[name]
        local kind, remark = part and part[1], part and part[2]
        if kind == "failed" then
            notes[#notes + 1] = NAMES[name] .. " couldn't be set: " .. tostring(remark)
        elseif kind == "absent" then
            notes[#notes + 1] = name == "tracking" and "this client has no minimap tracking that can be set"
                or (NAMES[name] .. " is not loaded")
        elseif kind == "waiting" then
            notes[#notes + 1] = NAMES[name] .. " follows once the game has loaded it"
        elseif remark then
            notes[#notes + 1] = NAMES[name] .. ", " .. remark
        end
    end
    if #notes > 0 then
        return table.concat(notes, "; ")
    end
end

-- While the game has no tracking list yet, the tracking part waits for the game to announce it.
function M:WatchTracking(waiting)
    if waiting then
        pcall(self.RegisterEvent, self, "MINIMAP_UPDATE_TRACKING", "FinishTracking")
    else
        self:UnregisterEvent("MINIMAP_UPDATE_TRACKING")
        self:UnregisterEvent("PLAYER_REGEN_ENABLED")
    end
end

function M:Apply(state, again)
    local db = ShortestPath()
    if not (db and HasQuestieDB()) then
        return false, self:Missing() -- the feature's `needs` is asked first; this is a safeguard
    end
    local store = Store(true)
    local parts = {}

    -- Shortest Path first: if its marks can't be switched on, the other sources stay as they
    -- are. What a first try had already changed in Shortest Path is put back; a later try that
    -- fails leaves the layer and the backup of the earlier one alone.
    local before = store.shortestpath ~= nil
    parts.shortestpath = Run(ApplyShortestPath, db, store, again)
    if parts.shortestpath[1] == "failed" then
        if not before then
            ns.Trap(RestoreShortestPath, store)
            Tidy()
        end
        return false, ("Shortest Path Forever's town marks couldn't be switched on (%s), so the other marks were left as they are"):format(parts.shortestpath[2])
    end
    parts.tracking = Run(ApplyTracking, state.backup)
    parts.questie = Run(ApplyQuestie, store, again)
    -- OpenMap is optional: while it is not loaded there is no part for it, and nothing is said.
    local first = store.openmap == nil
    local openmap = Run(ApplyOpenMap, store, again)
    if openmap[1] ~= "absent" then parts.openmap = openmap end
    -- A part that failed before it changed anything was not set for the account.
    for _, name in ipairs({ "questie", "openmap" }) do
        if parts[name] and parts[name][1] == "failed" and store[name] and next(store[name]) == nil then
            store[name] = nil
        end
    end
    -- OneForAll after OpenMap: its dungeon and raid entrances go off only where OpenMap's are on.
    parts.oneforall = Run(ApplyOneForAll, store, again, parts.openmap, first and openmap[1] == "applied")
    state.parts = parts
    self:WatchTracking(parts.tracking[1] == "waiting")

    local note = Note(parts)
    local message = "town marks now come from Shortest Path Forever, on the map and the minimap, and the same marks are off everywhere else."
    if note then
        message = message .. " Except: " .. note .. "."
    end
    return true, message, note
end

-- The game has announced its tracking: do the part that was waiting for it. Out of combat only,
-- like everything else the feature sets.
function M:FinishTracking()
    if busy then return end
    local state = ns:FeatureState(KEY)
    local parts = state and state.status == "applied" and state.parts
    if not (self.enabled and parts and parts.tracking and parts.tracking[1] == "waiting") then
        self:WatchTracking(false)
        return
    end
    if InCombat() then
        self:RegisterEvent("PLAYER_REGEN_ENABLED", "FinishTracking")
        return
    end
    self:UnregisterEvent("PLAYER_REGEN_ENABLED")

    local part = Run(ApplyTracking, state.backup)
    if part[1] == "waiting" then return end -- announced, but still nothing listed
    self:WatchTracking(false)
    parts.tracking = part
    state.note = Note(parts)
    if part[1] == "applied" then
        self:Print("the game's minimap tracking is set now.")
    end
    ns:RefreshIntro()
end

-- LittleTurtle's OneForAll feature has just replaced OneForAll's live settings with a profile
-- (Modules\OneForAllSetup.lua), and the landmark switches went with them. While Map marks is on
-- and applied on this character they are set again, on top of whichever profile that was; what
-- that profile had is saved under its name, once, like any other. The entrances' switch only
-- while OpenMap draws them: without OpenMap the profile's own value stays.
function M:OneForAllReplaced()
    local state = ns:FeatureState(KEY)
    if not (self.enabled and state and state.status == "applied") then return end
    state.parts = state.parts or {}
    state.parts.oneforall = Run(ApplyOneForAll, Store(true), true, state.parts.openmap)
    state.note = Note(state.parts)
end

function M:Restore(state)
    self:WatchTracking(false)
    local stuck = {}
    local function Part(name, fn, ...)
        local ok, done, why = ns.Trap(fn, ...)
        if not (ok and done) then
            stuck[#stuck + 1] = ("%s (%s)"):format(NAMES[name], tostring((ok and why) or (not ok and done) or "no reason given"))
        end
    end

    -- The other sources come back before Shortest Path's marks go.
    local store = Store()
    if store then
        Part("openmap", RestoreOpenMap, store)
        Part("oneforall", RestoreOneForAll, store)
        Part("questie", RestoreQuestie, store)
    end
    Part("tracking", RestoreTracking, state.backup or {})
    if store then
        Part("shortestpath", RestoreShortestPath, store)
        Tidy()
    end

    if #stuck > 0 then
        return false, "these could not be set back: " .. table.concat(stuck, ", ")
    end
    return true, "the marks on the map and the minimap are drawn as they were before."
end

-- The descriptions of the lines that are set on (or off), as "a, b and c".
local function Join(words)
    if #words < 2 then return words[1] or "nothing" end
    return table.concat(words, ", ", 1, #words - 1) .. " and " .. words[#words]
end

local function Words(rows, on)
    local words = {}
    for _, row in ipairs(rows) do
        if row[2] == on then words[#words + 1] = row[3] end
    end
    return words
end

local function List(rows, on)
    return Join(Words(rows, on))
end

-- OpenMap's choices as they are set, in words ("unexplored areas hidden"): the lines whose value
-- is a text.
local function OpenMapChoices(rows)
    local words = {}
    for _, row in ipairs(rows) do
        if type(row[2]) ~= "boolean" then
            words[#words + 1] = row[3] .. " " .. (UNEXPLORED[row[2]] or tostring(row[2]))
        end
    end
    return words
end

-- What is set in OpenMap, in words: its switches by what they are set to, then its choices.
local function OpenMapLine(rows)
    local off, on = Words(rows, false), Words(rows, true)
    local pieces = OpenMapChoices(rows)
    if #on > 0 then table.insert(pieces, 1, "its " .. Join(on) .. " on") end
    if #off > 0 then table.insert(pieces, 1, "its icons for " .. Join(off) .. " off") end
    return table.concat(pieces, ", ") .. "."
end

function M:Describe(state)
    local data = ns.mapMarks
    local parts = state and state.status == "applied" and state.parts
    local store = Store()
    -- Dungeon and raid entrances are OpenMap's while it is loaded with its map switched on, and
    -- OneForAll's otherwise. Nobody's, where OneForAll's are still off for an OpenMap that does
    -- not draw them (any more).
    local loaded = OpenMapSettings() ~= nil
    local mapOn = OpenMapOn() and #data.oneForAllWithOpenMap > 0
    local nobody = NobodyDraws(store, parts and parts.openmap)
    local entrances = List(data.oneForAllWithOpenMap, false)
    local choices = OpenMapChoices(data.openMap)
    local lines = {
        "Each kind of mark on the map and the minimap is drawn by one addon:",
        "",
        ("- Town marks (%s): Shortest Path Forever, on the map and the minimap."):format(List(data.shortestPath.kinds, true)),
        "- Flight masters: Shortest Path Forever on the map, the game's own tracking on the minimap.",
        "- Quest marks: Questie.",
        nobody and "- Dungeon entrances: nobody right now. The other landmarks: OneForAll."
            or mapOn and ("- %s: OpenMap. The other landmarks: OneForAll."):format(Capital(entrances))
            or "- Dungeon entrances and the rest: OneForAll.",
        "- The seamless map: OpenMap" .. (#choices > 0 and (", with " .. Join(choices)) or "") .. ".",
        "",
        "What the feature sets for that:",
    }

    -- OpenMap is optional, so a record can be without a part for it: it was not loaded when
    -- Map marks was applied here, or the record is older than this part. What stands in for the
    -- part then says where things are now.
    local openmap = parts and parts.openmap
    if parts and not openmap then
        if not loaded then
            openmap = { "absent" }
        elseif store and store.openmap then
            openmap = { "kept", OpenMapRemark() }
        else
            openmap = { "later" }
        end
    end

    -- One line per part: what is set, or what happened instead. The parts that were set from
    -- another character are named together afterwards; the page has to fit its window.
    local kept = {}
    local function Line(name, text, part)
        part = part or (parts and parts[name])
        local kind, remark = part and part[1], part and part[2]
        if kind == "failed" then
            text = "couldn't be set (" .. tostring(remark) .. "). /lt mapmarks tries again."
        elseif kind == "absent" then
            text = name == "tracking" and "this client has none that can be set, so it is left alone."
                or "not loaded, so it is left alone. /lt mapmarks sets it once it is."
        elseif kind == "later" then
            text = "not set yet, because it came after Map marks was applied here. /lt mapmarks sets it."
        elseif kind == "waiting" then
            text = text .. " This follows as soon as the game has loaded its tracking."
        elseif kind == "kept" then
            kept[#kept + 1] = Capital(NAMES[name])
        end
        if remark and (kind == "applied" or kind == "kept") then
            text = text .. " (" .. Capital(remark) .. ".)"
        end
        lines[#lines + 1] = ("- %s: %s"):format(Capital(NAMES[name]), text)
    end
    Line("shortestpath", ("town service icons %s."):format(LEVELS[data.shortestPath.level] or tostring(data.shortestPath.level)))
    Line("tracking", ("%s on; %s off."):format(List(data.tracking, true), List(data.tracking, false)))
    Line("questie", ("its pins for %s off. Its quest marks are not touched."):format(List(data.questie, false)))
    local landmarks = ("its landmarks for %s off."):format(List(data.oneForAll, false))
    if nobody then
        landmarks = landmarks .. (" Nobody draws the %s right now: /lt mapmarks brings them back."):format(entrances)
    elseif mapOn then
        landmarks = landmarks .. (" Its %s too: OpenMap draws those."):format(entrances)
    end
    Line("oneforall", landmarks)
    Line("openmap", OpenMapLine(data.openMap), openmap)

    lines[#lines + 1] = ""
    if #kept > 0 then
        lines[#lines + 1] = ("%s set from another character and left here as %s now."):format(
            Join(kept) .. (#kept > 1 and " were" or " was"), #kept > 1 and "they are" or "it is")
    end
    local missing = self:Missing()
    if missing and parts then
        lines[#lines + 1] = ("This %s, and that is not loaded right now, so the town marks are missing. Enable it again, or switch Map marks off to get the other marks back."):format(missing)
    elseif missing then
        lines[#lines + 1] = ("This %s. Nothing is changed until Shortest Path Forever and QuestieDB are both loaded, because switching the other marks off with nothing in their place would only remove marks. It is applied at the first login that has them."):format(missing)
    else
        lines[#lines + 1] = "Switching Map marks off puts each of these back on what it was set to before. /lt mapmarks sets them again."
    end
    return table.concat(lines, "\n")
end

ns:RegisterFeature({
    key = KEY, order = 5,
    module = M,
    title = M.title,
    help = "set the map and minimap marks again: town marks from Shortest Path Forever, the same marks off elsewhere",
    needs = function() return M:Missing() end,
    apply = function(state, again) return M:Apply(state, again) end,
    restore = function(state) return M:Restore(state) end,
    describe = function(state) return M:Describe(state) end,
})

function M:OnEnable()
    -- A character whose tracking could not be set in an earlier session keeps waiting for it.
    local state = ns:FeatureState(KEY)
    local parts = state and state.status == "applied" and state.parts
    if parts and parts.tracking and parts.tracking[1] == "waiting" then
        self:WatchTracking(true)
    end
end
