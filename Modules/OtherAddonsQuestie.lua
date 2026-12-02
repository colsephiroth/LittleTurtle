local _, ns = ...

-- Questie attaches defaults and runs its redraw callbacks when AceDB switches profiles.
-- The profile is account-wide; the previous profile name belongs to each character.
local Q = { name = "LittleTurtle" }
ns.questieSetup = Q

local KEY = "addons"
local ACTIVE = "qp.active"
local CREATED = "qp.created"

local function Database()
    local db = type(Questie) == "table" and Questie.db
    if type(db) == "table" and type(db.profile) == "table"
        and type(db.GetCurrentProfile) == "function" and type(db.SetProfile) == "function" then
        return db
    end
end

local function Profiles(db)
    local saved = db.sv or QuestieConfig
    if type(saved) == "table" and type(saved.profiles) == "table" then return saved.profiles end
end

local function Current(db)
    local ok, name = pcall(db.GetCurrentProfile, db)
    if ok and type(name) == "string" then return name end
end

function Q.Available()
    return Database() ~= nil
end

function Q.Profile(name)
    local db = Database()
    if not db then return end
    if Current(db) == name then return db.profile end
    local profiles = Profiles(db)
    local profile = profiles and profiles[name]
    if type(profile) == "table" then return profile end
end

function Q.OnProfile()
    local db = Database()
    return db ~= nil and Current(db) == Q.name
end

function Q.Ready()
    return not Q.Available() or Questie.started == true
end

local function Switch(db, name)
    if Questie.started ~= true or (InCombatLockdown and InCombatLockdown()) then return false end
    pcall(db.SetProfile, db, name)
    return Current(db) == name
end

local function CallModule(name, method)
    if type(QuestieLoader) ~= "table" or type(QuestieLoader.ImportModule) ~= "function" then return end
    local ok, module = pcall(QuestieLoader.ImportModule, QuestieLoader, name)
    if ok and type(module) == "table" and type(module[method]) == "function" then
        pcall(module[method], module)
    end
end

local function TellQuestie(changed)
    if changed then
        if type(Questie.RefreshConfig) == "function" then pcall(Questie.RefreshConfig, Questie) end
        CallModule("QuestieTracker", "UpdateFormatting")
    end
    if Questie.db.profile.mapCoordinatesEnabled == false then
        CallModule("QuestieCoords", "ResetMapText")
    end
end

-- Clean up values earlier betas wrote directly into the player's old profile. Its defaults
-- can be stripped by AceDB on switch, so judge them before switching and write back afterwards.
local function OldSettings(profile)
    local backup = ns.db.account.addons or {}
    local ledger = ns:Ledger(KEY, true)
    local entries = {}
    for id, past in pairs(backup) do
        local key = type(id) == "string" and id:match("^qtk%.(.+)$")
        if id == "q.iconTheme" then key = "iconTheme" end
        if id == "q.enableObjectives" then key = "enableObjectives" end
        if key and type(past) == "table" then
            entries[#entries + 1] = { id = id, key = key, old = past.was,
                restore = ledger:Judge(false, id, profile[key], nil) == "back" }
        end
    end
    return function()
        for _, entry in ipairs(entries) do
            if entry.restore then profile[entry.key] = entry.old end
            backup[entry.id] = nil
            ledger:Settle(entry.id, entry.restore and "back" or "drop")
        end
    end
end

function Q.Apply(state, force)
    local db = Database()
    if not db then return end
    if not Q.Ready() or (InCombatLockdown and InCombatLockdown()) then return nil, "waiting for Questie" end
    local profiles, previous = Profiles(db), Current(db)
    if not profiles or not previous then return nil, "Questie's profiles could not be read" end

    local mine = ns:Ledger(KEY, false)
    local verdict = mine:Judge(mine:How(force), ACTIVE, previous == Q.name, true)
    if not force and (verdict == "keep" or verdict == "theirs") then
        mine:Settle(ACTIVE, verdict)
        return
    end

    local data = ns.otherAddons.questieProfile
    local shared = ns:Ledger(KEY, true)
    local bundle = profiles[Q.name]
    local created = bundle == nil
    if not created and type(bundle) ~= "table" then return nil, "the LittleTurtle profile is unreadable" end
    local other = previous ~= Q.name
    local original = db.profile
    local giveBack = other and OldSettings(original)
    local marks = ns.modules.MapMarks
    local migrateMarks = other and marks and marks:PrepareQuestieProfileChange(original, previous)

    if created then
        bundle = { migrationVersion = original.migrationVersion }
        for key, value in pairs(data) do
            if original[key] ~= nil then bundle[key] = value end
        end
        profiles[Q.name] = bundle
    end
    if other then
        if not Switch(db, Q.name) then
            if created and Current(db) ~= Q.name then profiles[Q.name] = nil end
            if Current(db) ~= previous then state.backup[ACTIVE] = state.backup[ACTIVE] or previous end
            return nil, "Questie could not switch profiles"
        end
        state.backup[ACTIVE] = state.backup[ACTIVE] or previous
        giveBack()
        if migrateMarks then migrateMarks() end
    end
    mine:Settle(ACTIVE, other and "set" or "same", true)

    local changed = false
    if created then shared:Settle(CREATED, "same", true) end
    if created or shared:Value(CREATED) == true or force then
        for key, value in pairs(data) do
            local live = db.profile[key]
            if live ~= nil then
                shared:Manage(shared:How(force), "qp." .. key, live, value, function(target)
                    db.profile[key] = target
                    changed = true
                end)
            end
        end
    end
    if other or changed then TellQuestie(changed) end
    if marks then marks:RefreshManagedQuestie(force) end
    return other or created or changed
end

function Q.Restore(state)
    local previous = state.backup[ACTIVE]
    if not previous then return true end
    local db = Database()
    local current = db and Current(db)
    if not current then return false, "Questie's profiles could not be read" end
    if current == Q.name then
        local profiles = Profiles(db)
        if not profiles then return false, "Questie's profiles could not be read" end
        if type(profiles[previous]) ~= "table" then previous = "Default" end
        if not Switch(db, previous) then return false, "Questie could not switch back" end
        TellQuestie()
    end
    state.backup[ACTIVE] = nil
    return true
end
