-- LittleTurtle setup feature: one source for each kind of mark on the world map and the minimap
-- (the owner's rule, 2026-11-30). What is set is in MapMarksData.lua.
--
--   Town marks      Shortest Path Forever, on the map and the minimap
--   Flight masters  Shortest Path Forever on the map, the game's own tracking on the minimap
--   Quest marks     Questie, on the map and the minimap; on nameplates OneForAll, while its quest
--                   marks are on (the owner, 2026-12-01: "i like oneforall's nameplate marks better").
--                   The objectives on the map are the game's areas and Questie's icons, both
--                   (the owner, 2026-12-02: "i like the blizzard ones + the questie ones"; the
--                   Other addons feature sets that, in Questie's LittleTurtle profile): the help
--                   page reads which it is
--   Entrances       dungeon and raid entrances: OpenMap when it is loaded, otherwise OneForAll
--                   (the owner, 2026-11-30: "openmap's sounds better", for its level ranges and
--                   the click that opens its own map of the dungeon)
--   The rest        OneForAll (zone transitions, library books, guild dots)
--   The map itself  OpenMap (every zone stitched into one map that zooms), with unexplored areas
--                   hidden (the owner, 2026-11-30, to match the bundled OneForAll profile)
--   The order       Questie's quest icons over the other marks on the world map, under the
--                   player's arrow (the owner, 2026-12-01). No setting: a hook, see further down
--
-- The feature has six parts, one per source (Questie has two):
--   shortestpath  its town-services layer is switched on, kind by kind, and its Nearby services
--                 button on the map goes off (the owner, 2026-12-01: the tab beside the map does
--                 the same). One table for the account.
--   tracking      the game's minimap tracking: off for the kinds Shortest Path now draws, on for
--                 flight masters and low-level quests. The game keeps it per character.
--   questie       its flight master, innkeeper and mailbox pins go off, and it shows low-level
--                 quests (the owner, 2026-12-01). Its turn-in icons go off: the game draws its
--                 own (the owner, 2026-12-03). In Questie's LittleTurtle profile while the
--                 Other addons feature is on (see QuestieWritable), else in the profile in use.
--   nameplates    Questie's quest icons on nameplates go off, but only while OneForAll draws its
--                 own quest marks there. The same profile.
--   oneforall     its flight-master and transport landmarks go off, in the profile in use. Its
--                 dungeon and raid entrances go off too, but only while OpenMap draws them.
--   openmap       its own icons for what the others draw go off, its dungeon and raid entrances
--                 on, unexplored areas hidden, and thirteen of the owner's own choices in its
--                 menu (2026-12-02), two of which send pins to the player's group. One table
--                 for the account.
-- And two things that are no part with a name of their own (nothing is said of them unless they
-- wait): the game's own coordinates go off, after OpenMap's part, and Shortest Path's guidance
-- (the arrow's label, the journey tracker's place and lock, the key that plans a journey), with
-- Shortest Path's part.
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
--                        kinds = { repair = false, ... },        -- entries of townServiceKinds
--                        settings = { nearbyMapButton = true } },
--       questie      = { ["Flight Master"] = true, ..., settings = { lowLevelStyle = 1, enableTurnins = true } },
--       nameplates   = { nameplateEnabled = true },
--       oneforall    = { [profile name] = { lmFlight = true, lmTransport = true, lmDungeons = true } },
--       openmap      = { flight = true, boats = true, ..., unexplored = "show" },
--       coordinates  = { worldMapShowPlayerCoords = "1", ... },
--       guidance     = { arrow = "distance", position = { placement = "under", attached = true }, locked = false,
--                        journeyKey = "shift" },
--       questieProfile = "LittleTurtle",   -- the Questie profile `questie` and `nameplates` were written into
--   }
--   ...chars["Name-Realm"].features.mapmarks.backup.tracking = { Repair = true, TaxiNode = false, ... }
-- A part's table is there (empty when nothing had to change) once that part was set for the
-- account. A second character's first apply then leaves the part as the player has it by now,
-- and only sets its own minimap tracking. Switching the feature off puts the account's parts
-- back at once, from whichever character does it; every character puts its own tracking back,
-- the others at their next login.
--
-- The record also holds `parts`: per part { kind, remark }, the kind being "applied", "kept"
-- (set from another character), "absent", "waiting" (the tracking list was not there yet),
-- "profile" or "ownprofile" (Questie's two parts while the character is not on Questie's
-- LittleTurtle profile: see QuestieWritable) or "failed". There is no `openmap` in it while OpenMap was not loaded, and no `nameplates` while
-- Questie was not.
--
-- Kept up to date (Core\Setup.lua): every setting above is one thing in the feature's ledger,
-- named by its part and its key ("sp.level", "sp.townServiceRepair", "sps.nearbyMapButton",
-- "q.Innkeeper", "qs.lowLevelStyle", "qs.enableTurnins",
-- "qn.nameplateEnabled", "ofa.<profile>.lmFlight", "om.icons", "coords.minimapShowPlayerCoords",
-- "guide.arrow", "guide.position", "guide.locked", "guide.journeyKey"; "t.Repair" in the
-- character's ledger, the others in the account's). When the data file changes, each is judged
-- on its own:
-- still as LittleTurtle set it, it gets the new value; changed by the player since, it is left.
-- The feature's surroundings are which of the addons are there, the OneForAll profile in use,
-- whether OpenMap draws the entrances and whether OneForAll draws the quest marks on nameplates:
-- when one of those changes, the pass after login sets the part that was missing, gives OneForAll
-- its entrances back when OpenMap no longer draws them, and Questie its nameplate icons when
-- OneForAll no longer draws its own.
local _, ns = ...

local KEY = "mapmarks"
local SP_SETTING = "ShortestPathForever_" -- Shortest Path's game Settings are named this and its key
local DEFAULT_PROFILE = "Default" -- what OneForAll calls the profile of a character that has not picked one
local OPENMAP_MODULE = "worldmap" -- OpenMap's one module: its settings are OpenMapDB[this]

-- OpenMap's settings that send something of the player's to other players. /lt defaults does not
-- switch one on again over the player's "off": the sharing exception (ns.keepEarlierNo, Core\Setup.lua).
local SHARING = { pinsShareGroup = true }

local PARTS = { "shortestpath", "tracking", "questie", "nameplates", "oneforall", "openmap" }
local NAMES = { -- as players are told of them; the first is "Shortest Path Forever" in full
    shortestpath = "Shortest Path",
    tracking = "the game's minimap tracking",
    questie = "Questie",
    nameplates = "Questie's nameplate icons",
    oneforall = "OneForAll",
    openmap = "OpenMap",
}
local M = ns:NewModule("MapMarks", {
    title = "Map marks",
    desc = "One addon draws each kind of mark, so nothing shows twice. OpenMap then sends the pins you drop to your group and adds theirs. Off: every addon is as you had it before.",
    defaultEnabled = true,
})

local function InCombat()
    return InCombatLockdown and InCombatLockdown()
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
    if not ShortestPath() then missing[#missing + 1] = NAMES.shortestpath end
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

-- Sets one of Shortest Path's settings through the game's Settings, where Shortest Path
-- registers it: that runs its callback, which shows the change at once. Returns false when the
-- value could only be written into its table, which shows after a reload.
local function SetShortestPath(db, key, value)
    local name = SP_SETTING .. key
    if Settings and Settings.GetSetting and Settings.SetValue then
        local ok, setting = pcall(Settings.GetSetting, name)
        if ok and setting and pcall(Settings.SetValue, name, value) and db[key] == value then
            return true
        end
    end
    db[key] = value
    return false
end

-- The layer's level: its callback repaints the map and the minimap.
local function SetLevel(db, level)
    return SetShortestPath(db, "townServices", level)
end

-- One of its switches as Shortest Path reads it: a missing one is on.
local function Switch(db, key)
    return db[key] ~= false
end

-- Every Apply below judges each of its settings through the feature's ledger (Core\Setup.lua).
-- A part that is new to the account, or that the player asked for (`force`), is set in full. One
-- that was set before is brought up to date: what is still as LittleTurtle set it gets the value
-- the data file has now, what the player changed since is left. It returns "applied", or "kept"
-- when the part was there already and was only looked over.
local function ApplyShortestPath(db, store, force)
    local was = store.shortestpath ~= nil
    local ledger = ns:Ledger(KEY, true)
    local how = ledger:How(force, was)
    local data = ns.mapMarks.shortestPath
    local backup = store.shortestpath or {}
    store.shortestpath = backup

    -- The kinds first. Only the level is a game Setting, and its callback paints with whatever
    -- the table holds at that moment.
    local changed, wanted = false, { ["sp.level"] = true }
    for _, kind in ipairs(data.kinds) do
        local key, on = kind[1], kind[2]
        local id = "sp." .. key
        wanted[id] = true
        local current = db[key] ~= false -- Shortest Path reads a missing switch as on
        local verdict = ledger:Judge(how, id, current, on)
        if verdict == "set" then
            backup.switches = backup.switches or {}
            if backup.switches[key] == nil then backup.switches[key] = current end
            db[key] = on
            changed = true
        end
        ledger:Settle(id, verdict, on)
    end

    -- A choice made on its map filter menu sits in townServiceKinds and overrides the switch.
    -- One that says the opposite is cleared, so that the switch decides. Only when the part is
    -- set in full: a choice made on that menu after the setup is the player's, and stays.
    local overrides = db.townServiceKinds
    if type(overrides) == "table" and (force or not was) then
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

    -- A kind that is no longer in the data file: its switch goes back to what it was when it is
    -- still as LittleTurtle set it, and so does a filter choice that was cleared for it.
    for _, id in ipairs(ledger:Ids()) do
        local key = id:match("^sp%.(.+)$")
        if key and not wanted[id] then
            local switches = backup.switches or {}
            if ledger:Release(id, db[key] ~= false, function(old) db[key] = old end, switches, key) == "back" then changed = true end
        end
    end
    for group, old in pairs(backup.kinds or {}) do
        local listed = false
        for _, kind in ipairs(data.kinds) do
            if InKind(kind, group) then listed = true break end
        end
        if not listed then
            if type(db.townServiceKinds) ~= "table" then db.townServiceKinds = {} end
            if db.townServiceKinds[group] == nil then
                db.townServiceKinds[group] = old
                changed = true
            end
            backup.kinds[group] = nil
        end
    end
    if backup.switches and next(backup.switches) == nil then backup.switches = nil end
    if backup.kinds and next(backup.kinds) == nil then backup.kinds = nil end

    local level = db.townServices or "off"
    local verdict = ledger:Judge(how, "sp.level", level, data.level)
    if verdict == "set" then
        if backup.level == nil then backup.level = level end
        if not SetLevel(db, data.level) then WantReload() end
    elseif changed then
        -- The level stays the same, and its callback may not run for that. Only a reload is
        -- sure to show the kinds.
        SetLevel(db, level)
        WantReload()
    end
    ledger:Settle("sp.level", verdict, data.level)

    -- Its other switches (`settings` in the data file), each through its own game Setting. What
    -- they were is kept under `settings`, apart from the kinds' switches: those are put back by
    -- writing the table, these through the Setting.
    local settings = backup.settings or {}
    local function Write(key)
        return function(on)
            if not SetShortestPath(db, key, on) then WantReload() end
        end
    end
    local listed = {}
    for _, line in ipairs(data.settings or {}) do
        local key, id = line[1], "sps." .. line[1]
        listed[id] = true
        ledger:Manage(how, id, Switch(db, key), line[2], Write(key), settings, key)
    end
    for _, id in ipairs(ledger:Ids()) do
        local key = id:match("^sps%.(.+)$")
        if key and not listed[id] then
            ledger:Release(id, Switch(db, key), Write(key), settings, key)
        end
    end
    backup.settings = next(settings) ~= nil and settings or nil
    return (was and not force) and "kept" or "applied"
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
    for key, old in pairs(backup.settings or {}) do
        if Switch(db, key) ~= old and not SetShortestPath(db, key, old) then WantReload() end
    end
    store.shortestpath = nil
    return true
end

------------------------------------------------------------------------------------------------
-- Questie: its townsfolk pins

-- Questie's townsfolk settings, in its one profile. Nil when Questie is not loaded; before its
-- own ADDON_LOADED its `db` is a placeholder without them, which counts the same.
local function QuestieConfig(profile)
    local questie = Questie
    local db = type(questie) == "table" and questie.db
    profile = profile or (type(db) == "table" and db.profile)
    local config = type(profile) == "table" and profile.townsfolkConfig
    if type(config) == "table" then return config end
end

-- Whether Questie's settings may be written right now. While Other addons' setup is on, it
-- puts each character on Questie's "LittleTurtle" profile (Modules\OtherAddonsQuestie.lua), and
-- Map marks' values for Questie belong in that profile and nowhere else: `store.questieProfile`
-- is the profile they were written into. Returns true, or the kind of part to record instead:
--   "profile"     the character is not on the profile yet (Questie is still starting, and the
--                 switch follows): Other addons' setup calls RefreshManagedQuestie once it is
--   "ownprofile"  the player has moved this character to another profile: left alone
-- With that feature off (and nothing written into the profile), the profile in use is written.
local function QuestieWritable(store)
    local setup, addons = ns.questieSetup, ns.modules.OtherAddons
    -- (a Questie that is not loaded, or has no profiles: the part says so itself, as before)
    if not setup.Available() then return store.questieProfile == nil or QuestieConfig() == nil or "profile" end
    if store.questieProfile or (addons and addons.enabled) then
        if setup.OnProfile() then return true end
        return setup.Moved() and "ownprofile" or "profile"
    end
    return true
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

local function ApplyQuestie(store, force)
    local writable = QuestieWritable(store)
    if writable ~= true then return writable end
    local config = QuestieConfig()
    if not config then
        return "absent"
    end
    local was = store.questie ~= nil
    local ledger = ns:Ledger(KEY, true)
    local how = ledger:How(force, was)
    local backup = store.questie or {}
    store.questie = backup
    if ns.questieSetup.OnProfile() then store.questieProfile = ns.questieSetup.name end

    local changed, wanted = false, {}
    local function Write(key)
        return function(on)
            config[key] = on
            changed = true
        end
    end
    for _, pin in ipairs(ns.mapMarks.questie) do
        local key, on = pin[1], pin[2]
        wanted["q." .. key] = true
        ledger:Manage(how, "q." .. key, config[key] and true or false, on, Write(key), backup, key)
    end
    for _, id in ipairs(ledger:Ids()) do
        local key = id:match("^q%.(.+)$")
        if key and not wanted[id] then
            ledger:Release(id, config[key] and true or false, Write(key), backup, key)
        end
    end
    if changed and not RefreshQuestie() then WantReload() end

    -- Its other settings (questieSettings in the data file), in the profile itself. What was
    -- there is kept apart from the pins', under `settings`. A Questie that does not have a
    -- setting (it fills in every one it has) is not given it, and the part says so.
    local profile, unknown, told = Questie.db.profile, {}, false
    local settings = backup.settings or {}
    for _, line in ipairs(ns.mapMarks.questieSettings) do
        local key, id = line[1], "qs." .. line[1]
        wanted[id] = true
        if profile[key] == nil then
            unknown[#unknown + 1] = line[3]
        else
            ledger:Manage(how, id, profile[key], line[2], function(value) profile[key] = value; told = true end, settings, key)
        end
    end
    for _, id in ipairs(ledger:Ids()) do
        local key = id:match("^qs%.(.+)$")
        if key and not wanted[id] then
            ledger:Release(id, profile[key], function(value) profile[key] = value; told = true end, settings, key)
        end
    end
    backup.settings = next(settings) ~= nil and settings or nil
    if told then M:QuestieChanged() end

    local remark = #unknown > 0 and ("not in this version of it: " .. table.concat(unknown, ", ")) or nil
    return (was and not force) and "kept" or "applied", remark
end

local function RestoreQuestie(store)
    local backup = store.questie
    if not backup then return true end
    local profile = store.questieProfile and ns.questieSetup.Profile(store.questieProfile)
        or (not store.questieProfile and Questie and Questie.db and Questie.db.profile)
    local config = profile and QuestieConfig(profile)
    if not config then
        return false, "it is not loaded"
    end

    local changed = false
    for key, old in pairs(backup) do
        -- (a table is not a pin: `settings`, below)
        if type(old) ~= "table" and (config[key] and true or false) ~= old then
            config[key] = old
            changed = true
        end
    end
    local active = profile == Questie.db.profile
    if changed and active and not RefreshQuestie() then WantReload() end

    local told = false
    for key, old in pairs(type(backup.settings) == "table" and backup.settings or {}) do
        if profile[key] ~= old then
            profile[key] = old
            told = true
        end
    end
    if told and active then M:QuestieChanged() end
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

-- "ofa.<profile>.<key>": a landmark switch in the feature's ledger, which is kept per profile
-- like its backup.
local function LandmarkId(profile, key)
    return "ofa." .. profile .. "." .. key
end

-- `openmap` is OpenMap's part as it went in this pass, or as the record has it. `fresh` is true
-- when that part was set for the account in this very pass: the landmarks that depend on it are
-- then new to LittleTurtle, also in a profile that an earlier version set up.
local function ApplyOneForAll(store, force, openmap, fresh)
    if type(OneForAllDB) ~= "table" then
        return "absent"
    end
    local profile = OneForAllProfile()
    local was = store.oneforall ~= nil and store.oneforall[profile] ~= nil
    local ledger = ns:Ledger(KEY, true)
    local how = ledger:How(force, was)
    store.oneforall = store.oneforall or {}
    local backup = store.oneforall[profile] or {}
    store.oneforall[profile] = backup

    local function Write(key)
        return function(on)
            if not SetLandmark(key, on) then WantReload() end
        end
    end
    local wanted = {}
    for _, mark in ipairs(ns.mapMarks.oneForAll) do
        local key = mark[1]
        wanted[key] = true
        ledger:Manage(how, LandmarkId(profile, key), Landmark(key), mark[2], Write(key), backup, key)
    end
    for _, mark in ipairs(ns.mapMarks.oneForAllWithOpenMap) do
        local key = mark[1]
        local id = LandmarkId(profile, key)
        wanted[key] = true
        if OpenMapDraws(store, openmap, mark.openMap) then
            -- With OpenMap's part new in this pass the landmark is new to LittleTurtle, whatever
            -- version set the profile's other landmarks: it is set, not taken as it is.
            local mode = how
            if how == "adopt" and fresh then mode = false end
            ledger:Manage(mode, id, Landmark(key), mark[2], Write(key), backup, key)
        elseif backup[key] ~= nil or ledger:Known(id) then
            -- OpenMap does not draw it (any more): OneForAll gets back what this profile had. It
            -- is a switch, so one that is not what the profile had is as LittleTurtle set it.
            local old, given = backup[key], "drop"
            if old ~= nil and Landmark(key) ~= old then
                Write(key)(old)
                given = "back"
            end
            backup[key] = nil
            ledger:Settle(id, given)
        end
    end
    -- A landmark that is no longer in the data file, in this profile.
    local prefix = LandmarkId(profile, "")
    for _, id in ipairs(ledger:Ids()) do
        if id:sub(1, #prefix) == prefix then
            local key = id:sub(#prefix + 1)
            if not wanted[key] then
                ledger:Release(id, Landmark(key), Write(key), backup, key)
            end
        end
    end
    return (was and not force) and "kept" or "applied"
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
-- Questie: its quest icons on nameplates
--
-- OneForAll and Questie both mark the mobs of a quest on their nameplates. The owner prefers
-- OneForAll's, so Questie's go off (the questieWithOneForAll list in the data file): its setting
-- nameplateEnabled, in the one profile every character shares. Questie reads it each time a
-- nameplate appears (NameplateCreated in its Modules\QuestieNameplate.lua, 12.16.0), so no new
-- icon is drawn from then on. The icons that are up at that moment are taken down the way its own
-- checkbox does it, with QuestieNameplate:HideCurrentFrames().
--
-- Only while OneForAll really draws its quest marks on this character (its qol.questMarks, which
-- is on in the bundled profile and off in OneForAll's own defaults). While it does not, Questie's
-- setting is not touched, and one that was switched off earlier goes back to what it was when
-- the feature is applied or looked at again: nameplates are not left without quest marks.

-- Questie's profile. Nil when Questie is not loaded; before its own ADDON_LOADED its `db` is a
-- placeholder without its settings, which counts the same.
local function QuestieProfile()
    local questie = Questie
    local db = type(questie) == "table" and questie.db
    local profile = type(db) == "table" and db.profile
    if type(profile) == "table" and type(profile.townsfolkConfig) == "table" then return profile end
end

-- True while OneForAll's setting `key` is on for this character: read through its own getter,
-- which knows its defaults, or from its live settings when the getter is not there.
local function OneForAllOn(key)
    if type(OneForAllDB) ~= "table" then return false end
    local qol = OneForAllQoL()
    if qol then
        local ok, value = pcall(qol.Get, key)
        if ok then return value and true or false end
    end
    return ns:OneForAllHandles(key)
end

-- Takes down the nameplate icons Questie has up right now, through the function its own
-- checkbox runs when it is unticked. It is not a public one, so it runs in an error trap, and a
-- Questie without it is left alone: its icons then go as their nameplates leave the screen.
local function HideQuestieNameplates()
    local loader = QuestieLoader
    if type(loader) ~= "table" or type(loader.ImportModule) ~= "function" then return false end
    local ok, plates = pcall(loader.ImportModule, loader, "QuestieNameplate")
    if not ok or type(plates) ~= "table" or type(plates.HideCurrentFrames) ~= "function" then return false end
    return (pcall(plates.HideCurrentFrames, plates))
end

local function ApplyNameplates(store, force)
    local writable = QuestieWritable(store)
    if writable ~= true then return writable end
    local profile = QuestieProfile()
    if not profile then
        return "absent"
    end
    local was = store.nameplates ~= nil
    local ledger = ns:Ledger(KEY, true)
    local how = ledger:How(force, was)
    local backup = store.nameplates or {}
    store.nameplates = backup
    if ns.questieSetup.OnProfile() then store.questieProfile = ns.questieSetup.name end

    local hidden, wanted = false, {}
    local function Write(key)
        return function(on)
            profile[key] = on
            if not on then hidden = true end
        end
    end
    for _, line in ipairs(ns.mapMarks.questieWithOneForAll) do
        local key, id = line[1], "qn." .. line[1]
        local live = profile[key] and true or false
        wanted[id] = true
        if OneForAllOn(line.oneForAll) then
            ledger:Manage(how, id, live, line[2], Write(key), backup, key)
        elseif backup[key] ~= nil or ledger:Known(id) then
            -- OneForAll does not draw them (any more): Questie gets back what it had. It is a
            -- switch, so one that is not what it was before is as LittleTurtle set it.
            local old, given = backup[key], "drop"
            if old ~= nil and live ~= old then
                Write(key)(old)
                given = "back"
            end
            backup[key] = nil
            ledger:Settle(id, given)
        end
    end
    -- A line that is no longer in the data file.
    for _, id in ipairs(ledger:Ids()) do
        local key = id:match("^qn%.(.+)$")
        if key and not wanted[id] then
            ledger:Release(id, profile[key] and true or false, Write(key), backup, key)
        end
    end
    -- Icons that come back need no telling: Questie draws them as nameplates appear.
    if hidden then HideQuestieNameplates() end
    return (was and not force) and "kept" or "applied"
end

local function RestoreNameplates(store)
    local backup = store.nameplates
    if not backup then return true end
    local profile = store.questieProfile and ns.questieSetup.Profile(store.questieProfile)
        or (not store.questieProfile and QuestieProfile())
    if not profile then
        return false, "it is not loaded"
    end
    for key, old in pairs(backup) do
        if (profile[key] and true or false) ~= old then
            profile[key] = old
            if not old and profile == Questie.db.profile then HideQuestieNameplates() end
        end
    end
    store.nameplates = nil
    return true
end

-- Other addons' setup is about to move this character from the Questie profile `previous`
-- (its table: `profile`) to the LittleTurtle profile (Modules\OtherAddonsQuestie.lua). What Map
-- marks wrote into the profile that is left goes back to what it was, where it still holds
-- Map marks' value; what the player changed there since stays. Questie's two parts then start
-- afresh in the new profile (RefreshManagedQuestie).
-- AceDB takes a profile's defaults out of it as it is left, so each value is read and judged
-- here, before the switch; the function this returns writes them, after it. Nil when Map marks
-- has nothing in that profile.
-- A record of v1 or v2 has no ledger entry for these values (the part is not taken over while
-- the character waits for the profile): there, a value with a backup that is still what v2
-- had set counts as Map marks' own.
function M:PrepareQuestieProfileChange(profile, previous)
    local store = Store()
    if not store or (store.questieProfile and store.questieProfile ~= previous) then return end
    local ledger = ns:Ledger(KEY, true)
    local pins = QuestieConfig(profile)
    local base
    local function AsV2Left(id, live)
        if ledger:Known(id) then return false end
        if base == nil then
            local ok, values = pcall(self.Baseline, self, true)
            base = ok and type(values) == "table" and values or {}
        end
        return base[id] ~= nil and ns.Fingerprint(base[id]) == ns.Fingerprint(live)
    end
    local work = {}
    local function Queue(prefix, backup, values, boolean)
        if not values then return end
        for key, old in pairs(backup or {}) do
            if type(old) ~= "table" then
                local live = values[key]
                if boolean then live = live and true or false end
                work[#work + 1] = { id = prefix .. key, live = live, values = values, backup = backup, key = key,
                    legacy = AsV2Left(prefix .. key, live) }
            end
        end
    end
    Queue("q.", store.questie, pins, true)
    Queue("qs.", store.questie and store.questie.settings, profile)
    Queue("qn.", store.nameplates, profile, true)
    return function()
        for _, item in ipairs(work) do
            local values, backup, key = item.values, item.backup, item.key
            if item.legacy then
                values[key] = backup[key]
                backup[key] = nil
                ledger:Settle(item.id, "back")
            else
                ledger:Release(item.id, item.live, function(old) values[key] = old end, backup, key)
            end
        end
        -- Entries without a backup were observed, not changed. They belong to the old profile.
        for _, id in ipairs(ledger:Ids()) do
            if id:match("^q[ns]?%.") then ledger:Settle(id, "drop") end
        end
        store.questie, store.nameplates, store.questieProfile = nil, nil, nil
    end
end

-- Who draws quest objectives on the map right now, for the help page: Questie (its own objective
-- icons, enableObjectives), the game (its quest areas, the game's setting questPOI), both or
-- neither (two answers); nil while Questie's settings can't be read. Quest givers are Questie's
-- either way; its turn-in icons as long as its enableTurnins is on (the third answer). Which of
-- the two it is, is the answer to Questie's first question
-- ("Questie Objectives" or "Blizzard Objectives"), which the Other addons feature gives for a new
-- player, and both can be changed in Questie and in the game at any time: so it is read here,
-- and never assumed.
local function QuestObjectives()
    local profile = QuestieProfile()
    if not profile then return nil end
    local getter = (C_CVar and C_CVar.GetCVar) or GetCVar
    local ok, value = false, nil
    if getter then ok, value = pcall(getter, "questPOI") end
    return profile.enableObjectives ~= false, ok and tostring(value) == "1", profile.enableTurnins ~= false
end

-- Who draws the quest marks on nameplates right now, for the help page: OneForAll, Questie, both
-- or neither (two answers).
local function NameplateMarks()
    local ofa, questie = false, false
    local profile = QuestieProfile()
    for _, line in ipairs(ns.mapMarks.questieWithOneForAll) do
        if OneForAllOn(line.oneForAll) then ofa = true end
        if profile and profile[line[1]] then questie = true end
    end
    return ofa, questie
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
    -- Its minimap button does not wait for the map: the function its own menu runs for that
    -- switch shows or hides the button as the setting says (a plain function, not a method).
    local launcher = true
    if type(map.RefreshLauncher) == "function" then launcher = (pcall(map.RefreshLauncher)) end
    local stitch = addon.MapStitch
    if type(stitch) ~= "table" or type(stitch.IsBuilt) ~= "function" then return false end
    local okBuilt, built = pcall(stitch.IsBuilt)
    if not okBuilt then return false end
    if not built then return launcher end
    return (pcall(map.Refresh, map)) and launcher
end

-- A setting as OpenMap reads it: one it keeps no default for (`unset` in the data file) counts
-- as that value while nothing is stored. Nil for a setting this version of OpenMap does not have.
local function OpenMapStored(db, line)
    local value = db[line[1]]
    if value == nil then value = line.unset end
    return value
end

-- A character's own choice for unexplored areas (see OwnUnexplored) on that character's first
-- run (Core\Setup.lua): switched off, so that the account's value holds, like everything else
-- the player had set. That it was on is saved in the character's backup (`unexploredOwn`) and
-- written in its ledger ("omc.unexploredOwn"); OpenMap keeps the choice's value beside the
-- flag, so the switch only has to put the flag back. After the first run it is the player's
-- again: one they switch on later stays. Returns true when it was written.
local function ApplyOwnUnexplored(backup, force)
    local saved = OpenMapCharDB
    local char = type(saved) == "table" and saved[OPENMAP_MODULE]
    if type(char) ~= "table" or type(backup) ~= "table" then return false end
    local id = "omc.unexploredOwn"
    -- (only a choice that is in force and says something else than the account's value)
    local differs = false
    for _, line in ipairs(ns.mapMarks.openMap) do
        if line[1] == "unexplored" and OwnUnexplored(line[2]) then differs = true end
    end
    local known = ns:Ours(KEY, false)[id] ~= nil or ns:Kept(KEY, false)[id] ~= nil
    if not ((ns:FirstRun(false) and differs) or known) then return false end
    local ledger = ns:Ledger(KEY, false)
    local how = force and ns:Redoing() and true or false
    return ledger:Manage(how, id, char.unexploredOwn and true or false, false, function(on) char.unexploredOwn = on end, backup, "unexploredOwn") == "set"
end

local function RestoreOwnUnexplored(backup)
    if type(backup) ~= "table" or backup.unexploredOwn == nil then return end
    local saved = OpenMapCharDB
    local char = type(saved) == "table" and saved[OPENMAP_MODULE]
    -- (still off, as LittleTurtle left it: the character's choice is in force again)
    if type(char) == "table" and not char.unexploredOwn then char.unexploredOwn = backup.unexploredOwn end
    backup.unexploredOwn = nil
end

local function ApplyOpenMap(store, force, mine)
    local db = OpenMapSettings()
    if not db then
        return "absent"
    end
    local was = store.openmap ~= nil
    local ledger = ns:Ledger(KEY, true)
    local how = ledger:How(force, was)
    local backup = store.openmap or {}
    store.openmap = backup

    local changed, unknown, wanted = false, {}, {}
    local function Write(key)
        return function(value)
            db[key] = value
            changed = true
        end
    end
    for _, line in ipairs(ns.mapMarks.openMap) do
        local key, target = line[1], line[2]
        wanted["om." .. key] = true
        local stored = OpenMapStored(db, line)
        if stored == nil then
            unknown[#unknown + 1] = line[3] -- a setting this version of OpenMap does not have
        elseif SHARING[key] and ns.keepEarlierNo and force and ns:Redoing() and ledger:Known("om." .. key) and not stored then
            -- The sharing exception (Core\Setup.lua): LittleTurtle had switched this on (it is
            -- in the ledger) and the player switched it off. /lt defaults leaves that "no" alone.
            ledger:Settle("om." .. key, "keep")
        else
            ledger:Manage(how, "om." .. key, OpenMapValue(stored, target), target, Write(key), backup, key)
            -- OpenMap switches this setting off once for every save that is not new, and notes
            -- that under `marker`. A new install has no such note, so its second login would
            -- undo the value: the note is written with it. It is OpenMap's own bookkeeping, not
            -- a setting: nothing is saved for it and it is not taken back.
            if line.marker and target == true and db[key] == true and db[line.marker] ~= true then
                db[line.marker] = true
            end
        end
    end
    for _, id in ipairs(ledger:Ids()) do
        local key = id:match("^om%.(.+)$")
        if key and not wanted[id] then
            ledger:Release(id, OpenMapValue(db[key], ledger:Value(id)), Write(key), backup, key)
        end
    end
    if ApplyOwnUnexplored(mine, force) then changed = true end
    if changed and not RefreshOpenMap(db) then WantReload() end
    return (was and not force) and "kept" or "applied", OpenMapRemark(unknown)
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
-- The game's own coordinates
--
-- The owner's list (2026-12-02): "coordinates -> disabled (in all applicable addons/settings)".
-- OpenMap's bar is one of its settings above (coords) and Questie's text is in its profile
-- (Other addons' setup). These are the game's three (`coordinates` in the data file): the
-- player's and the cursor's on the world map, and the player's at the minimap.
--
-- OpenMap holds the first two at "0" by itself while its own bar shows, keeps the player's
-- values aside (OpenMapCharDB.worldmap.cvars) and gives them back when its bar goes off and at
-- every logout (its Map/Extras.lua, 0.8.15). Written while OpenMap holds them, "0" would be
-- saved as the player's value, and OpenMap's giving back would then read as the player's own
-- change. So this runs after OpenMap's part, whose refresh makes OpenMap let go, and a setting
-- OpenMap still holds then (its map is not built yet) is left for the next login: the feature's
-- surroundings name each setting that is held, so that login looks at it again.
-- Each is one thing in the account's ledger ("coords.<setting>"), saved first like any other.
local function HeldCoordinates()
    local saved = type(OpenMapCharDB) == "table" and OpenMapCharDB[OPENMAP_MODULE]
    return type(saved) == "table" and type(saved.cvars) == "table" and saved.cvars or {}
end

local function CoordinateValue(name)
    local get = C_CVar and C_CVar.GetCVar or GetCVar
    if not get then return end
    local ok, value = pcall(get, name)
    if ok and value ~= nil then return tostring(value) end
end

local function WriteCoordinate(name, value)
    local set = C_CVar and C_CVar.SetCVar or SetCVar
    if not set then return false end
    local ok, result = pcall(set, name, value)
    return ok and result ~= false
end

local function ApplyCoordinates(store, force)
    local ledger = ns:Ledger(KEY, true)
    local backup = store.coordinates or {}
    local held, waiting = HeldCoordinates(), false
    for _, line in ipairs(ns.mapMarks.coordinates or {}) do
        local name, target = line[1], line[2]
        if held[name] ~= nil then
            waiting = true
        else
            local live = CoordinateValue(name)
            if live ~= nil then
                ledger:Manage(ledger:How(force), "coords." .. name, live, target,
                    function(value) return WriteCoordinate(name, value) end, backup, name)
            end
        end
    end
    store.coordinates = next(backup) and backup or nil
    return waiting
end

------------------------------------------------------------------------------------------------
-- Shortest Path's guidance
--
-- The owner's list (2026-12-02): "arrow label -> both" (back to "distance" the same day, after
-- v3: no time under the arrow), "lock the tracker -> enabled", and of
-- the layout: the journey tracker "at top left + lock". ("only my professions" is not set: the
-- owner took it back the same day.)
--   The arrow's label is a setting of Shortest Path's own, set like its others (SetShortestPath).
--   The journey tracker is the column the Forever addons share (ForeverCore's TrackerHost, also
--   the global ForeverTrackerHost). Its settings live in a store that the Forever addons
--   reconcile between their copies at login, so a value written into the table would not last:
--   its own functions are used. SavePosition(0, 0) takes it off the quest tracker and puts it at
--   the top left; SetLocked(true) stops a drag on its header from moving it. What comes back
--   when the feature is switched off is the place it had: a dragged one through SavePosition,
--   otherwise its placement ("under" the quest tracker or "left" of it) through SetPlacement.
--   The key that plans a journey on a map click is Alt (the owner, 2026-12-03, so that Alt-click
--   plans to a Questie icon as well as to any other spot of the map; with Shift, Shortest Path
--   leaves Shift-click on Questie's icons to Questie). A setting of Shortest Path's own, set like
--   the arrow's label.
-- Four things in the account's ledger: "guide.arrow", "guide.position", "guide.locked",
-- "guide.journeyKey".

local function TrackerHost()
    local host = type(ForeverCore) == "table" and ForeverCore.TrackerHost or ForeverTrackerHost
    if type(host) == "table" and type(host.GetSettings) == "function" then
        local ok, settings = pcall(host.GetSettings)
        if ok and type(settings) == "table" then return host, settings end
    end
end

local function TrackerPosition(settings)
    if type(settings.x) == "number" and type(settings.y) == "number" then
        return { x = settings.x, y = settings.y }
    end
    return { placement = settings.placement, attached = settings.attached ~= false }
end

local function WriteTrackerPosition(host, position)
    if position.x ~= nil then
        return type(host.SavePosition) == "function" and pcall(host.SavePosition, position.x, position.y)
    elseif position.placement and type(host.SetPlacement) == "function" then
        return pcall(host.SetPlacement, position.placement)
    elseif type(host.SetAttached) == "function" then
        return pcall(host.SetAttached, position.attached)
    end
    return false
end

local function ApplyGuidance(db, store, force)
    local data = ns.mapMarks.guidance
    if not data then return end
    local ledger = ns:Ledger(KEY, true)
    local backup, how = store.guidance or {}, ledger:How(force)
    if db.arrowLabel ~= nil then
        ledger:Manage(how, "guide.arrow", db.arrowLabel, data.arrowLabel, function(value)
            if not SetShortestPath(db, "arrowLabel", value) then WantReload() end
        end, backup, "arrow")
    end
    -- (a Shortest Path without the setting is not given it)
    if db.journeyKey ~= nil and data.journeyKey then
        ledger:Manage(how, "guide.journeyKey", db.journeyKey, data.journeyKey, function(value)
            if not SetShortestPath(db, "journeyKey", value) then WantReload() end
        end, backup, "journeyKey")
    end
    local host, settings = TrackerHost()
    if host then
        if type(host.SavePosition) == "function" and (host.SetPlacement or host.SetAttached) then
            ledger:Manage(how, "guide.position", TrackerPosition(settings), data.tracker, function(value)
                return WriteTrackerPosition(host, value)
            end, backup, "position")
        end
        if type(host.SetLocked) == "function" then
            ledger:Manage(how, "guide.locked", settings.locked == true, data.locked, function(value)
                return pcall(host.SetLocked, value)
            end, backup, "locked")
        end
    end
    store.guidance = next(backup) and backup or nil
end

local function RestoreGuidance(store)
    local backup = store.guidance
    if not backup then return true end
    local db, host, settings = ShortestPath(), TrackerHost()
    local ledger = ns:Ledger(KEY, true)
    if backup.arrow ~= nil then
        if not db then return false, "it is not loaded" end
        ledger:Release("guide.arrow", db.arrowLabel, function(value)
            if not SetShortestPath(db, "arrowLabel", value) then WantReload() end
        end, backup, "arrow")
    end
    if backup.journeyKey ~= nil then
        if not db then return false, "it is not loaded" end
        ledger:Release("guide.journeyKey", db.journeyKey, function(value)
            if not SetShortestPath(db, "journeyKey", value) then WantReload() end
        end, backup, "journeyKey")
    end
    if backup.position or backup.locked ~= nil then
        if not host then return false, "the journey tracker is not available" end
        if ledger:Release("guide.position", TrackerPosition(settings), function(value)
            return WriteTrackerPosition(host, value)
        end, backup, "position") == "failed" then return false, "could not restore the tracker position" end
        if ledger:Release("guide.locked", settings.locked == true, function(value)
            return type(host.SetLocked) == "function" and pcall(host.SetLocked, value)
        end, backup, "locked") == "failed" then return false, "could not restore the tracker lock" end
    end
    store.guidance = nil
    return true
end

local function RestoreCoordinates(store)
    local backup = store.coordinates
    if not backup then return true end
    local held = HeldCoordinates()
    for name, old in pairs(backup) do
        if held[name] ~= nil then
            if tostring(held[name]) == "0" then held[name] = old end
        else
            local current = CoordinateValue(name)
            if current == nil or (current == "0" and not WriteCoordinate(name, old)) then
                return false, "could not restore " .. name
            end
        end
        backup[name] = nil
    end
    store.coordinates = nil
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

local function ApplyTracking(backup, force)
    local api, filters = Tracking()
    if not api then
        return "absent"
    end
    local list = TrackingList(api)
    local wanted, listed, unknown, named = {}, 0, {}, {}
    for _, kind in ipairs(ns.mapMarks.tracking) do
        local id = filters[kind[1]]
        named["t." .. kind[1]] = true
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

    -- The game keeps the tracking per character, and so is this part of the ledger.
    local ledger = ns:Ledger(KEY, false)
    local how = ledger:How(force, backup.tracking ~= nil)
    backup.tracking = backup.tracking or {}
    busy = true
    for _, kind in ipairs(wanted) do
        local entry = kind.entry
        if not entry then
            unknown[#unknown + 1] = kind.text
        else
            local verdict = ledger:Manage(how, "t." .. kind.name, entry.active, kind.on,
                function(on) return (pcall(api.SetTracking, entry.index, on)) end, backup.tracking, kind.name)
            if verdict == "failed" then unknown[#unknown + 1] = kind.text end
        end
    end
    -- A kind that is no longer in the data file.
    for _, id in ipairs(ledger:Ids()) do
        local name = id:match("^t%.(.+)$")
        if name and not named[id] then
            local entry = filters[name] ~= nil and list[filters[name]]
            if entry then
                ledger:Release(id, entry.active, function(on) return (pcall(api.SetTracking, entry.index, on)) end, backup.tracking, name)
            else
                backup.tracking[name] = nil
                ledger:Settle(id, "drop")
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
-- Questie: its quest icons over the other marks on the world map
--
-- The owner, 2026-12-01: "quest icons should also show up on top of everything other than our
-- player icon if possible on both minimap and big map". On the minimap Questie's icons are over
-- every other mark already. On the world map no setting of any addon decides the order: Questie
-- gives an icon a fixed frame level each time it draws it (QuestieMap.utils.SetDrawOrder, 12.17.0),
-- under Shortest Path's marks, the game's own and OneForAll's landmarks.
--
-- So Map marks runs after that function, once per session, and raises the icon it was called for
-- to the levels in the data file (questIcons). Only quest icons on the world map: not Questie's
-- minimap icons, not its townsfolk pins. Never over the player's arrow: where the arrow's own
-- level is not above those levels, the icons go just under it. The arrow is read each time; it
-- has no level before the map was first opened, and OpenMap moves it, so the icons are levelled
-- again when the map opens with the arrow somewhere else than last time.
--
-- Nothing is written to any saved variable, so there is nothing to back up and no part in the
-- record. It works only while Map marks is on and applied on this character. Switched off, the
-- icons get Questie's own levels again at once, through Questie's own function (and OpenMap's
-- lift, which hangs on the same function before OpenMap 0.8.19.2).
--
-- Since Questie 12.21.0 another addon can move the whole range of levels Questie draws its map
-- icons from (Questie.API.SetWorldMapIconBaseFrameLevel), and OpenMap 0.8.19.2 does that to keep
-- them over its art instead of hooking. Questie then hands that base to its function at every
-- draw of a world map icon, SetDrawOrder(frame, base, manualBase), and keeps it to itself. So the
-- hook notes the last base it was handed for a world map icon, and Map marks hands the same back
-- when it runs Questie's function itself: run without one, the icons would drop to Questie's
-- default range, under OpenMap's art, until Questie next draws them.
--
-- All of it is Questie's inside: its module, the function and the fields of its icon frames. A
-- Questie without one of them leaves this piece doing nothing, without an error, and what runs
-- inside Questie's drawing runs in an error trap.
--
-- Questie 12.21.0 and later (2026-12-16) have a public call for this:
-- Questie.API.SetWorldMapIconBaseFrameLevel(level, manualLevel), with Questie.API.isReady.
-- Questie then gives every icon on the world map, the ones it has and the ones it draws later,
-- levels from that base: its townsfolk pins from manualLevel, its quest icons from level + 4 to
-- level + 7 and its turn-ins at level + 8 (its Public/README.md). With that call there is no
-- hook on Questie's function and no frame of Questie's is touched: Map marks asks for a base
-- whose turn-ins are at the data file's turnIn level (under the arrow as before), and Questie
-- keeps its own order inside the range. The older way above stays for a Questie without it.
--
-- The call holds one request for every addon: the latest wins, and a clear also clears another
-- addon's. OpenMap 0.8.19 asks through it too, on its own map. So Map marks listens to the call
-- from the moment this file loads (a hook on Questie.API, which changes nothing) and keeps what
-- the other addon asked for last. While the icons are raised, Map marks asks again after each
-- such request, and only where its base is above the other one (only ever up); its townsfolk
-- level is left as the other addon asked. Switched off, Map marks asks for what the other addon
-- asked for, or clears the call when no other addon used it.

local ARROW_PINS = "GroupMembersPinTemplate" -- the game's pin with the player's arrow on the world map
local ICON_FRAMES = "QuestieFrame"           -- Questie names its icon frames QuestieFrame1, 2, ...
local QUESTIE_WAIT, QUESTIE_TRIES = 2, 30    -- how long, and how often, a Questie that is still starting is waited for
local BASE_DEFAULT = 2016                    -- Questie.API: Questie's own base, for quest icons and townsfolk alike
local TURNIN_OVER = 8                        -- Questie.API: its turn-ins this many levels over the base

local watcher = {} -- owns this piece's events
local order = {
    recalc = false, -- a setting of Questie's was written that it has to be told about (further down)
    want = false,   -- Map marks is on and applied here
    on = false,     -- the icons are being raised
    hooked = false, -- Questie's function has our hook, for the rest of the session
    utils = nil,    -- the table that function is in
    base = nil,     -- the base levels Questie last drew a world map icon from (12.21.0), or nil for its own
    manual = nil,   -- ... and the one for its townsfolk pins
    arrow = false,  -- the arrow's level the icons were last levelled against; false for none
    tries = 0,
    -- with Questie.API (12.21.0 and later)
    api = nil,       -- Questie.API, once the icons are raised through it
    listening = false, -- the hook on its call is there, for the rest of the session
    theirs = false,  -- what another addon asked that call for last: { level, manualLevel }; false for nothing (Questie's own)
    asked = false,   -- what was asked of it last, by anyone, the same way
    asking = false,  -- Map marks' own request is under way
}

-- The table with Questie's SetDrawOrder, once Questie has finished starting.
local function QuestieDrawing()
    if type(Questie) ~= "table" or Questie.started ~= true then return nil end
    local loader = QuestieLoader
    if type(loader) ~= "table" or type(loader.ImportModule) ~= "function" then return nil end
    local ok, map = pcall(loader.ImportModule, loader, "QuestieMap")
    local utils = ok and type(map) == "table" and map.utils
    if type(utils) == "table" and type(utils.SetDrawOrder) == "function" then return utils end
end

-- The frame level of the player's arrow on the world map, or nil while the map has none.
-- (Called in an error trap only.)
local function ArrowLevel()
    local map = WorldMapFrame
    if type(map) ~= "table" or type(map.EnumeratePinsByTemplate) ~= "function" then return nil end
    local lowest
    for pin in map:EnumeratePinsByTemplate(ARROW_PINS) do
        local level = pin:GetFrameLevel()
        if type(level) == "number" and (lowest == nil or level < lowest) then lowest = level end
    end
    return lowest
end

-- True for a frame of Questie's that is a quest icon on the world map. Questie marks its minimap
-- icons (miniMapIcon) and its townsfolk pins (isManualIcon); a frame that says nothing about the
-- first is not taken for a map icon.
local function IsQuestIcon(frame)
    return type(frame) == "table" and frame.miniMapIcon == false and not frame.isManualIcon
end

-- Raises one icon, right after Questie has set its level. (Called in an error trap only.)
local function RaiseQuestIcon(frame)
    if not (order.on and IsQuestIcon(frame)) then return end
    local levels = ns.mapMarks.questIcons
    local kind = type(frame.data) == "table" and frame.data.Type
    local level = (kind == "complete" and levels.turnIn) or (kind == "available" and levels.available) or levels.other
    local arrow = ArrowLevel()
    if arrow and arrow <= levels.turnIn then
        level = arrow - 1 - (levels.turnIn - level)
    end
    -- only ever up: an arrow that reads lower than Questie's own levels moves nothing
    if level <= frame:GetFrameLevel() then return end
    frame:SetFixedFrameLevel(false)
    frame:SetFrameLevel(level)
    frame:SetFixedFrameLevel(true)
end

-- Questie.API, where its Questie has the call for the draw order and has finished starting.
-- False where it has the call and is not ready for it yet; nil for a Questie without it.
local function QuestieApi()
    if type(Questie) ~= "table" or Questie.started ~= true then return nil end
    local api = Questie.API
    if type(api) ~= "table" or type(api.SetWorldMapIconBaseFrameLevel) ~= "function" then return nil end
    if api.isReady ~= true then return false end
    return api
end

-- The base levels to ask Questie.API for now: { level, manualLevel }, or false for Questie's own.
-- (Called in an error trap only.)
local function WantedLevels()
    local theirs = order.theirs
    if not order.on then return theirs end
    local top = ns.mapMarks.questIcons.turnIn
    local ok, arrow = pcall(ArrowLevel)
    arrow = ok and type(arrow) == "number" and arrow or nil
    order.arrow = arrow or false
    if arrow and arrow <= top then top = arrow - 1 end
    local level = top - TURNIN_OVER
    -- only ever up: not under what the other addon asked for, nor under Questie's own
    if level <= (theirs and theirs[1] or BASE_DEFAULT) then return theirs end
    -- (the townsfolk pins stay where the other addon, or Questie, has them)
    return { level, theirs and (theirs[2] or theirs[1]) or BASE_DEFAULT }
end

local function SameLevels(a, b)
    if not (a and b) then return not a and not b end
    return a[1] == b[1] and a[2] == b[2]
end

-- Asks Questie.API for the levels Map marks wants now, where that is not what was asked last.
-- (Called in an error trap only.)
local function RequestLevels()
    local api = order.api
    if not api then return end
    local want = WantedLevels()
    if SameLevels(want, order.asked) then return end
    order.asking = true
    local ok, done
    if want then
        ok, done = pcall(api.SetWorldMapIconBaseFrameLevel, want[1], want[2])
    else
        ok, done = pcall(api.SetWorldMapIconBaseFrameLevel, nil)
        done = true -- (false only says there was nothing to clear)
    end
    order.asking = false
    if ok and done then order.asked = want end
end

-- Another addon asked Questie.API for levels: kept, and Map marks asks again on top of it while
-- the icons are raised. Requests made before Questie is ready change nothing and are not kept.
local function HeardRequest(level, manualLevel)
    if order.asking then return end
    local api = type(Questie) == "table" and Questie.API
    if type(api) ~= "table" or api.isReady ~= true then return end
    local theirs = level ~= nil and { level, manualLevel } or false
    order.theirs, order.asked = theirs, theirs
    if order.on then RequestLevels() end
end

-- Listens to Questie.API's call for the draw order, once per session. True when the hook is there.
local function ListenToQuestieApi()
    if order.listening then return true end
    local api = type(Questie) == "table" and Questie.API
    if type(api) ~= "table" or type(api.SetWorldMapIconBaseFrameLevel) ~= "function" then return false end
    -- (in an error trap: a client without hooksecurefunc ends here too)
    if not pcall(hooksecurefunc, api, "SetWorldMapIconBaseFrameLevel", function(level, manualLevel) pcall(HeardRequest, level, manualLevel) end) then return false end
    order.listening = true
    return true
end
-- (from the start: OpenMap asks as soon as Questie is ready, which can be before Map marks is applied)
pcall(ListenToQuestieApi)

-- Notes the base levels Questie drew a world map icon from (12.21.0: what another addon set, or
-- nothing for Questie's own). A minimap icon's draw never carries one, so it says nothing about
-- the world map. (Called in an error trap only.)
local function NoteBase(frame, base, manual)
    if type(frame) ~= "table" or frame.miniMapIcon ~= false then return end
    order.base = type(base) == "number" and base or nil
    order.manual = order.base and type(manual) == "number" and manual or nil
end

-- Runs Questie's own function again over every quest icon it has on the world map: each gets
-- Questie's level, then OpenMap's, then ours while the icons are being raised. That is how they
-- are raised when Map marks comes on in the middle of a session, and how they go back.
-- With Questie.API it asks that instead, and Questie levels its icons itself.
local function LevelQuestIcons()
    if order.api then return RequestLevels() end
    local utils = order.utils
    if not utils then return end
    local ok, arrow = pcall(ArrowLevel)
    order.arrow = ok and arrow or false
    local index = 1
    while true do
        local frame = _G[ICON_FRAMES .. index]
        if frame == nil then break end
        if IsQuestIcon(frame) then pcall(utils.SetDrawOrder, frame, order.base, order.manual) end
        index = index + 1
    end
end

-- The map has opened: where the arrow is not where the icons were last levelled against, they
-- are levelled again. Looked at twice, because the game and OpenMap place the arrow as the map opens.
local function MapOpened()
    local function Look()
        if not (order.on and order.hooked) then return end
        local ok, arrow = pcall(ArrowLevel)
        if ok and (arrow or false) ~= order.arrow then pcall(LevelQuestIcons) end
    end
    if C_Timer and C_Timer.After then
        C_Timer.After(0, Look)
        C_Timer.After(0.5, Look)
    else
        Look()
    end
end

-- Puts the hook on Questie's function, or with Questie.API the hook on its call. True when it is
-- there.
local function HookQuestieDrawing()
    local api = QuestieApi()
    if api == false then return false end -- (it has the call and is not ready: waited for)
    if api then
        if not ListenToQuestieApi() then return false end
        order.hooked, order.api = true, api
    else
        local utils = QuestieDrawing()
        if not utils then return false end
        -- (in an error trap: a client without hooksecurefunc ends here too)
        if not pcall(hooksecurefunc, utils, "SetDrawOrder", function(frame, base, manual)
            pcall(NoteBase, frame, base, manual)
            pcall(RaiseQuestIcon, frame)
        end) then return false end
        order.hooked, order.utils = true, utils
    end
    local map = WorldMapFrame
    if type(map) == "table" and type(map.HookScript) == "function" then
        pcall(map.HookScript, map, "OnShow", MapOpened)
    end
    return true
end

-- Which quests Questie shows depends on the player's level and on its lowLevelStyle setting,
-- and it remembers the answer per quest. After that setting is written it is told the way its own
-- options and its "Trivial Quest" menu entry do it (12.17.0): AvailableQuests'
-- ResetLevelRequirementCache(), then CalculateAndDrawAll(). Neither is a public function, so each
-- is checked and runs in an error trap. False when Questie could not be told: the change then
-- shows after a reload.
local function ShowQuestLevels()
    local loader = QuestieLoader
    if type(loader) ~= "table" or type(loader.ImportModule) ~= "function" then return false end
    local ok, quests = pcall(loader.ImportModule, loader, "AvailableQuests")
    if not ok or type(quests) ~= "table" then return false end
    if type(quests.ResetLevelRequirementCache) ~= "function" or type(quests.CalculateAndDrawAll) ~= "function" then return false end
    return pcall(quests.ResetLevelRequirementCache) and (pcall(quests.CalculateAndDrawAll))
end

-- Which of the icons it has drawn Questie shows depends on its settings too (enableTurnins hides
-- the turn-ins, which stay drawn). After such a setting is written it is told the way its own
-- switch for the map or the minimap icons does it (12.18.0): MapIconVisibility.Refresh(), which
-- looks at every quest icon again. Not a public function either: checked, in an error trap.
-- False when Questie could not be told.
local function ShowQuestIcons()
    local loader = QuestieLoader
    if type(loader) ~= "table" or type(loader.ImportModule) ~= "function" then return false end
    local ok, icons = pcall(loader.ImportModule, loader, "MapIconVisibility")
    if not ok or type(icons) ~= "table" or type(icons.Refresh) ~= "function" then return false end
    return (pcall(icons.Refresh))
end

-- Does what has to wait for Questie: called when Map marks is applied, switched off or enabled,
-- when a setting of Questie's was written, when combat ends, and by its own timer while Questie
-- is still starting.
function M:FollowQuestie()
    local there = type(Questie) == "table"
    local started = there and Questie.started == true
    if order.want and not order.hooked then HookQuestieDrawing() end
    local on = order.want and order.hooked
    if on ~= order.on then
        order.on = on
        pcall(LevelQuestIcons)
        ns:RefreshIntro()
    end
    -- A setting was written: a Questie that has started is told, out of combat. One that is
    -- still starting reads the setting as it draws its quests for the first time; it is told
    -- once more when it has started, in case it had read it already.
    if order.recalc and started then
        if InCombat() then
            ns:RegisterEvent(watcher, "PLAYER_REGEN_ENABLED", function() M:FollowQuestie() end)
        else
            ns:UnregisterEvent(watcher, "PLAYER_REGEN_ENABLED")
            order.recalc = false
            local levels, icons = ShowQuestLevels(), ShowQuestIcons()
            if not (levels and icons) then WantReload() end
        end
    end
    -- Questie is there and has not finished starting: looked at again a little later, for about
    -- a minute of the session. A Questie that never gets there is left alone. (With Questie.API
    -- also while Questie has started and its API is not ready yet.)
    local starting = not started or (order.want and not order.hooked and QuestieApi() == false)
    if there and starting and (order.recalc or (order.want and not order.hooked)) and not order.waiting
        and order.tries < QUESTIE_TRIES and C_Timer and C_Timer.After then
        order.waiting, order.tries = true, order.tries + 1
        C_Timer.After(QUESTIE_WAIT, function()
            order.waiting = false
            M:FollowQuestie()
        end)
    end
end

-- A setting of Questie's that it has to be told about was written (lowLevelStyle, enableTurnins).
function M:QuestieChanged()
    order.recalc = true
    self:FollowQuestie()
end

-- Quest icons over the other marks, on or off. Off also stops the waiting for Questie.
function M:QuestOrder(on)
    order.want = on and true or false
    self:FollowQuestie()
end

-- True while Questie's quest icons are raised over the other marks. For the help page.
function M:QuestsOnTop()
    return order.on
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

function M:RefreshManagedQuestie(force)
    local state, store = ns:FeatureState(KEY), Store()
    if not (self.enabled and state and state.status == "applied" and state.parts and store) then return end
    state.parts.questie = Run(ApplyQuestie, store, force)
    state.parts.nameplates = Run(ApplyNameplates, store, force)
    -- (ApplyQuestie tells Questie itself when it wrote a setting Questie has to be told of)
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

function M:Apply(state, force)
    local db = ShortestPath()
    if not (db and HasQuestieDB()) then
        return false, self:Missing() -- the feature's `needs` is asked first; this is a safeguard
    end
    local store = Store(true)
    local parts, earlier = {}, state.parts or {}

    -- Shortest Path first: if its marks can't be switched on, the other sources stay as they
    -- are. What a first try had already changed in Shortest Path is put back; a later try that
    -- fails leaves the layer and the backup of the earlier one alone.
    local before = { shortestpath = store.shortestpath ~= nil, questie = store.questie ~= nil, nameplates = store.nameplates ~= nil, openmap = store.openmap ~= nil }
    parts.shortestpath = Run(ApplyShortestPath, db, store, force)
    if parts.shortestpath[1] == "failed" then
        if not before.shortestpath then
            ns.Trap(RestoreShortestPath, store)
            Tidy()
        end
        return false, ("Shortest Path's town marks couldn't be switched on (%s), so the other marks were left as they are"):format(parts.shortestpath[2])
    end
    ApplyGuidance(db, store, force)
    parts.tracking = Run(ApplyTracking, state.backup, force)
    parts.questie = Run(ApplyQuestie, store, force)
    -- Questie's nameplate icons: without Questie there is no part for them (the line above has
    -- said that it is not loaded).
    local nameplates = Run(ApplyNameplates, store, force)
    if nameplates[1] ~= "absent" then parts.nameplates = nameplates end
    -- OpenMap is optional: while it is not loaded there is no part for it, and nothing is said.
    local openmap = Run(ApplyOpenMap, store, force, state.backup)
    if openmap[1] ~= "absent" then parts.openmap = openmap end
    -- (after OpenMap's part: its refresh has given the two it held back to the game by now)
    local coordsWaiting = ApplyCoordinates(store, force)
    -- A part that failed before it changed anything was not set for the account.
    for _, name in ipairs({ "questie", "nameplates", "openmap" }) do
        if parts[name] and parts[name][1] == "failed" and not before[name] and store[name] and next(store[name]) == nil then
            store[name] = nil
        end
    end
    -- OneForAll after OpenMap: its dungeon and raid entrances go off only where OpenMap's are on.
    parts.oneforall = Run(ApplyOneForAll, store, force, parts.openmap, not before.openmap and openmap[1] == "applied")
    -- A part this character set itself stays its own when it is only brought up to date: "kept"
    -- is for a part that was set from another character. `made` remembers such a part while it
    -- is away (its addon disabled, or an error), so that it is this character's again afterwards.
    local made, away = state.made or {}, nil
    for _, name in ipairs(PARTS) do
        local was, now = earlier[name] and earlier[name][1], parts[name] and parts[name][1]
        local own = was == "applied" or made[name]
        if now == "kept" and own then
            parts[name][1] = "applied"
        elseif own and (now == nil or now == "absent" or now == "failed") then
            away = away or {}
            away[name] = true
        end
    end
    state.parts, state.made = parts, away
    self:WatchTracking(parts.tracking[1] == "waiting")
    self:QuestOrder(true) -- Questie's quest icons over the other marks; nothing saved, no part

    local note = Note(parts)
    if coordsWaiting then
        local waiting = "the game's map coordinates follow after OpenMap releases them"
        note = note and (note .. "; " .. waiting) or waiting
    end
    local message = "town marks now come from Shortest Path, on the map and the minimap, and the same marks are off everywhere else."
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

    local first = state.backup.tracking == nil -- not set here before; otherwise this only brings it up to date, quietly
    local part = Run(ApplyTracking, state.backup)
    if part[1] == "waiting" then return end -- announced, but still nothing listed
    self:WatchTracking(false)
    parts.tracking = part
    state.note = Note(parts)
    if part[1] == "applied" and first then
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
    -- The profile that came in may draw quest marks on nameplates where the one before did not,
    -- or the other way round: Questie's icons follow. Judged, not forced: a choice the player
    -- made in Questie since stays.
    if state.parts.nameplates then
        local own = state.parts.nameplates[1] == "applied"
        local nameplates = Run(ApplyNameplates, Store(true), false)
        if nameplates[1] == "kept" and own then nameplates[1] = "applied" end
        state.parts.nameplates = nameplates
    end
    state.note = Note(state.parts)
end

-- LittleTurtle's OneForAll feature has put back a stored profile that its first run had replaced
-- (Modules\OneForAllSetup.lua): the profile Map marks set its landmarks in is gone, and the one
-- under that name is the player's again. What Map marks kept for that name goes with it, so
-- that nothing of it is written into the player's profile later.
function M:OneForAllProfileRestored(profile)
    local store = Store()
    if store and type(store.oneforall) == "table" then
        store.oneforall[profile] = nil
        if next(store.oneforall) == nil then store.oneforall = nil end
        Tidy()
    end
    local prefix, ids = LandmarkId(profile, ""), {}
    for _, known in ipairs({ ns:Ours(KEY, true), ns:Kept(KEY, true) }) do
        for id in pairs(known) do
            if id:sub(1, #prefix) == prefix then ids[#ids + 1] = id end
        end
    end
    if #ids == 0 then return end -- (and no ledger is made for it)
    local ledger = ns:Ledger(KEY, true)
    for _, id in ipairs(ids) do ledger:Settle(id, "drop") end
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
        Part("openmap", RestoreCoordinates, store)
        Part("openmap", RestoreOpenMap, store)
        Part("oneforall", RestoreOneForAll, store)
        Part("nameplates", RestoreNameplates, store)
        Part("questie", RestoreQuestie, store)
        if not store.questie and not store.nameplates then store.questieProfile = nil end
    end
    RestoreOwnUnexplored(state.backup)
    Part("tracking", RestoreTracking, state.backup or {})
    if store then
        Part("shortestpath", RestoreGuidance, store)
        Part("shortestpath", RestoreShortestPath, store)
        Tidy()
    end

    if #stuck > 0 then
        return false, "these could not be set back: " .. table.concat(stuck, ", ")
    end
    ns:Forget(KEY) -- the account's parts are no longer LittleTurtle's
    return true, "the marks on the map and the minimap are drawn as they were before."
end

-- What the feature works with that can come and go: Questie, the game's tracking functions,
-- OneForAll and the profile in use, OpenMap, whether OpenMap draws the entrances, and whether
-- OneForAll draws the quest marks on nameplates. When one of them is not what it was when the
-- feature was last applied here, the pass after login looks at the feature again
-- (Core\Setup.lua): a part whose addon has arrived is set, another OneForAll profile gets its
-- landmarks, and the entrances and the nameplate marks go to whoever draws them now.
function M:Surroundings()
    local state = ns:FeatureState(KEY)
    local store, around = Store(), {}
    if QuestieConfig() then around[#around + 1] = "questie" end
    if Tracking() then around[#around + 1] = "tracking" end
    if type(OneForAllDB) == "table" then around[#around + 1] = "oneforall:" .. OneForAllProfile() end
    if OpenMapSettings() then around[#around + 1] = "openmap" end
    if TrackerHost() then around[#around + 1] = "journey-tracker" end
    for _, line in ipairs(ns.mapMarks.coordinates or {}) do
        local name = line[1]
        if HeldCoordinates()[name] ~= nil then around[#around + 1] = name .. ":held" end
    end
    for _, mark in ipairs(ns.mapMarks.oneForAllWithOpenMap) do
        if store and OpenMapDraws(store, state and state.parts and state.parts.openmap, mark.openMap) then
            around[#around + 1] = "draws:" .. mark.openMap
        end
    end
    if QuestieProfile() then
        for _, line in ipairs(ns.mapMarks.questieWithOneForAll) do
            if OneForAllOn(line.oneForAll) then around[#around + 1] = "ofa:" .. line.oneForAll end
        end
    end
    return table.concat(around, " ")
end

-- What the release v2 set (Core\Setup.lua), by the names the ledger has for them: for the
-- account every line of v2's data file (OneForAll's landmarks in the profile in use), for the
-- character its minimap tracking. A part v2 never set here is not taken over at all: it has no
-- backup table, and is applied as new.
function M:Baseline(shared)
    local base, values = ns.baseline.mapMarks, {}
    if not shared then
        for _, kind in ipairs(base.tracking) do values["t." .. kind[1]] = kind[2] end
        return values
    end
    values["sp.level"] = base.shortestPath.level
    for _, kind in ipairs(base.shortestPath.kinds) do values["sp." .. kind[1]] = kind[2] end
    for _, pin in ipairs(base.questie) do values["q." .. pin[1]] = pin[2] end
    for _, line in ipairs(base.openMap) do values["om." .. line[1]] = line[2] end
    if type(OneForAllDB) == "table" then
        local profile = OneForAllProfile()
        for _, marks in ipairs({ base.oneForAll, base.oneForAllWithOpenMap }) do
            for _, mark in ipairs(marks) do values[LandmarkId(profile, mark[1])] = mark[2] end
        end
    end
    return values
end

-- "a", "a and b", "a, b and c"
local function Join(words)
    if #words < 2 then return words[1] or "nothing" end
    return table.concat(words, ", ", 1, #words - 1) .. " and " .. words[#words]
end

-- The sources in which the player has changed something by hand since, which is left as they
-- have it: their names, in the order of the parts. OneForAll only for the profile in use.
function M:Own()
    local found = {}
    local profile = type(OneForAllDB) == "table" and LandmarkId(OneForAllProfile(), "")
    for id in pairs(ns:Kept(KEY)) do
        if id:find("^sp%.") or id:find("^sps%.") then found.shortestpath = true
        elseif id:find("^t%.") then found.tracking = true
        elseif id:find("^q%.") or id:find("^qn%.") or id:find("^qs%.") then found.questie = true
        elseif id:find("^om%.") then found.openmap = true
        elseif profile and id:sub(1, #profile) == profile then found.oneforall = true end
    end
    local names = {}
    for _, name in ipairs(PARTS) do
        if found[name] then names[#names + 1] = NAMES[name] end
    end
    return names
end

-- Its page in the help window (how the pages are written: Core\IntroWindow.lua): who draws
-- what, in one list, and under it what could not be set and what was left as the player has it.
-- What each addon is set to for that is in the README.
function M:Describe(state)
    local data = ns.mapMarks
    local parts = state and state.status == "applied" and state.parts
    local store = Store()
    -- OpenMap draws its map while it is loaded with the map switched on. The dungeon and raid
    -- entrances are OpenMap's with it; once the feature is applied, only while OpenMap really
    -- draws them (its part set, and its own switch for them on: a player who has switched that
    -- off keeps it off, and OneForAll draws them). Nobody's, where OneForAll's are still off for
    -- an OpenMap that does not draw them (any more).
    local loaded = OpenMapSettings() ~= nil
    local mapOn = OpenMapOn()
    local entrances = mapOn and #data.oneForAllWithOpenMap > 0
    if parts and entrances then
        for _, mark in ipairs(data.oneForAllWithOpenMap) do
            if not (store and OpenMapDraws(store, parts.openmap, mark.openMap)) then entrances = false end
        end
    end
    local nobody = NobodyDraws(store, parts and parts.openmap)
    -- Quest marks on nameplates: OneForAll's, as the feature leaves them; once it is applied,
    -- whoever draws them now.
    local ofa, questie = true, false
    if parts then ofa, questie = NameplateMarks() end

    -- Quest marks on the map: Questie's, all of them, unless the game draws the objectives
    -- (the "Blizzard Objectives" answer to Questie's first question), or both do, or neither.
    -- Questie's turn-in icons are a setting of their own, off with the feature since 2026-12-03:
    -- the game's quest markers (questPOI) draw the turn-ins as well as the objective areas. Said
    -- in the same line: the page has no line to spare.
    local quests = "- Quests on the map and minimap: Questie"
    local fromQuestie, fromGame, turnIns = QuestObjectives()
    local off = turnIns == false
    if fromQuestie and fromGame then
        quests = off and "- Quests: Questie, with the game's own turn-ins and objectives"
            or "- Quests: Questie, and the game draws objectives too"
    elseif fromGame then
        quests = off and "- Quests: Questie (givers), the game (turn-ins, objectives)"
            or "- Quests: Questie (givers, turn-ins), the game (objectives)"
    elseif fromQuestie == false then
        quests = off and "- Quests: Questie (givers). Turn-ins and objectives are off"
            or "- Quests: Questie (givers, turn-ins). Objectives are off"
    elseif off then
        quests = "- Quests: Questie (givers, objectives). Turn-ins are off"
    end

    local lines = {
        "One addon draws each kind of mark, so nothing shows twice:",
        ("- Town services: %s"):format(NAMES.shortestpath),
        false, -- (Nearby services, below)
        ("- Flight masters: %s (map), the game (minimap)"):format(NAMES.shortestpath),
        quests,
    }
    -- Shortest Path's button on the map is off: its tab beside the map is the way in.
    local sp = ShortestPath()
    if sp and sp.nearbyMapButton == false then
        lines[3] = "- Nearby services: the tab on the map's right side"
    else
        table.remove(lines, 3)
    end
    if self:QuestsOnTop() then lines[#lines + 1] = "- Quests draw on top of other marks" end
    lines[#lines + 1] = "- Low-level quests are shown too"
    if ofa or questie then
        lines[#lines + 1] = "- Quest progress on nameplates: " .. (ofa and questie and "OneForAll and Questie" or ofa and "OneForAll" or "Questie")
    end
    if nobody then
        lines[#lines + 1] = "- Dungeon entrances: nobody until your next login or /lt mapmarks"
    elseif entrances then
        lines[#lines + 1] = "- Dungeon entrances and the map itself: OpenMap"
    elseif mapOn then
        lines[#lines + 1] = "- Dungeon entrances: OneForAll"
    end
    if mapOn and not entrances then lines[#lines + 1] = "- The map itself: OpenMap" end
    lines[#lines + 1] = "- Everything else: OneForAll"
    -- Shortest Path plans a journey on Alt-click, as the feature sets it (the owner, 2026-12-03).
    -- A quest icon on the minimap takes Alt-click itself; Questie's Ctrl-click on it reaches
    -- Shortest Path through the TomTom stand-in. While the key is another, nothing is said. Two
    -- lines of the list, not a block of its own: the page has no room for a heading.
    if sp and sp.journeyKey == "alt" then
        lines[#lines + 1] = "- Plan a journey: Alt-click a quest icon or any spot on the map"
        lines[#lines + 1] = "- On the minimap: Ctrl-click a quest icon"
    end
    local blocks = { table.concat(lines, "\n") }
    -- What OpenMap sends to other players with these settings: said in full, with the way out,
    -- like "Share where you are" on the Other addons' page. As the settings are right now.
    local map = OpenMapSettings()
    local sends, adds = mapOn and map and map.pinsShareGroup == true, mapOn and map and map.pinsGroupAdd == true
    if sends or adds then
        -- (each of these is one line of the page)
        local what = sends and adds and "sends your pins and their notes to your group, and adds theirs"
            or sends and "sends your pins and their notes to your party or raid"
            or "adds the pins your party or raid sends, without asking"
        blocks[#blocks + 1] = "OpenMap " .. what .. ".\n- Switch it off: OpenMap's menu > More > Sharing."
    end

    -- Applied, and what it can't do without has gone since: the town marks are missing.
    local missing = self:Missing()
    if missing and parts then
        table.insert(blocks, 1, ("|cffffd100The town marks are missing: this %s.|r\n- Enable it again, or switch Map marks off."):format(missing))
    end

    -- OpenMap is optional, so a record can be without a part for it: it was not loaded when
    -- Map marks was applied here, or the record is older than this part. Where OpenMap is there
    -- by now, what stands in for the part says where things are.
    local openmap = parts and parts.openmap
    if parts and not openmap and loaded then
        openmap = store and store.openmap and { "kept", OpenMapRemark() } or { "later" }
    end

    -- What could not be set, part by part, and what a part says of itself. A character's own
    -- choice for unexplored areas is the player's: it goes with what was left as they have it.
    -- A failure's reason is cut short (it was said in full in chat): the page has to fit.
    local unset, left, failed = {}, {}, false
    local function Part(name, part)
        local kind, remark = part and part[1], part and part[2]
        local short = name == "tracking" and "Minimap tracking" or NAMES[name]
        if kind == "failed" then
            unset[#unset + 1] = ("%s: failed (%s)."):format(short, ns.Cut(remark, 36))
            failed = true
        elseif kind == "absent" then
            unset[#unset + 1] = name == "tracking" and "Minimap tracking: this client has none that can be set." or (short .. ": not loaded.")
        elseif kind == "later" then
            unset[#unset + 1] = short .. ": follows at your next login, or with /lt mapmarks."
        elseif kind == "waiting" then
            unset[#unset + 1] = short .. ": waiting for the game to load it."
        elseif kind == "profile" then
            -- (a few seconds on most logins; Other addons' setup switches the profile)
            unset[#unset + 1] = short .. ": follows once Questie has started."
        elseif kind == "ownprofile" then
            if name == "questie" then left[#left + 1] = "Questie: this character is on another Questie profile." end
        elseif remark then
            for piece in (remark .. "; "):gmatch("(.-); ") do
                local own = piece:match("^this character's own choice keeps unexplored areas (.+)$")
                if own then
                    left[#left + 1] = ("Unexplored areas stay %s: this character's own OpenMap choice."):format(own)
                else
                    unset[#unset + 1] = ("%s: %s."):format(short, piece)
                end
            end
        end
    end
    if parts then
        for _, name in ipairs(PARTS) do
            if name == "openmap" then Part(name, openmap) else Part(name, parts[name]) end
        end
    end
    -- (The page has to fit its window. While the block on pins is there, fewer lines of this,
    -- with the way to try again kept in sight after them.)
    if sends or adds then
        local listed = ns.Listed("Not set:", unset, 2)
        blocks[#blocks + 1] = listed and failed and (listed .. "\n- /lt mapmarks tries again.") or listed
    else
        if failed then unset[#unset + 1] = "/lt mapmarks tries again." end
        blocks[#blocks + 1] = ns.Listed("Not set:", unset, 6)
    end

    -- What the player has changed by hand since, which is left as they have it: named by its addon.
    local own = self:Own()
    if #own > 0 then table.insert(left, 1, "Your changes in " .. Join(own) .. ".") end
    blocks[#blocks + 1] = ns.Listed("Left as you have it:", left)
    return table.concat(blocks, "\n\n")
end

ns:RegisterFeature({
    key = KEY, order = 5,
    module = M,
    title = M.title,
    help = "set the map marks again",
    -- 2: Shortest Path's journey key and Questie's turn-in icons, which Questie is told of
    -- (2026-12-03)
    revision = 2,
    targets = function() return ns.mapMarks end,
    baseline = function(shared) return M:Baseline(shared) end,
    surroundings = function() return M:Surroundings() end,
    needs = function() return M:Missing() end,
    apply = function(state, force) return M:Apply(state, force) end,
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
    -- Applied here in an earlier session: Questie's quest icons go over the other marks again.
    if parts then self:QuestOrder(true) end
end

-- Off: Questie's quest icons get Questie's own levels again, at once (also in combat, where
-- the settings wait for the fight to end: this writes none).
function M:OnDisable()
    self:QuestOrder(false)
end
