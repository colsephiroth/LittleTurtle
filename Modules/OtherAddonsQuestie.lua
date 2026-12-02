-- LittleTurtle, Other addons' setup: Questie on a profile of its own.
-- A part of the Other addons feature (Modules\OtherAddons.lua calls ns.questieSetup from its
-- apply, restore, surroundings and help page), and Map marks asks it which profile is in use.
--
-- The owner (2026-12-02): "create LittleTurtle profile and switch to it". None of Questie's code
-- is here. What was read in its source (12.16.0 and 12.17.0), and where, is in
-- docs\notes\questie.md.
--
-- What Questie keeps (AceDB): QuestieConfig.profiles[name], one table per profile for the account,
-- and which profile each character is on. Questie.db:GetCurrentProfile() and :SetProfile(name)
-- are what its own Profiles tab calls; a switch redraws everything by itself.
--
-- What this does:
--   Once per account, the profile "LittleTurtle" is made: a plain table with the values of
--   ns.otherAddons.questieProfile that this Questie has a setting for, and the migrationVersion
--   of the profile the character is leaving. Without that number Questie would run every one of
--   its migrations on the new profile at the next login, and several of them write over these
--   values (the play buttons, the focus buttons, super tracking, the tracker's width).
--   Once per character, it is switched to the profile, and the name of the one it was on is
--   saved (backup["qp.active"]). Never before Questie.started is true, and never in combat:
--   before that, Questie's own handler for a profile change finds no tracker and reloads the UI.
--   A profile of that name that was there already: on a first run (Core\Setup.lua) its values
--   are LittleTurtle's from then on, each saved first ("qp.<setting>" in the account's backup)
--   and given back by the switch; on an account an earlier version set up it is used as it is.
--   After that, each value LittleTurtle wrote is kept up to date through the account's ledger
--   ("qp.<setting>"): one that is still as LittleTurtle wrote it follows the data file, one the
--   player changed is left.
--   What the betas of v3 wrote into the profile the character leaves (the tracker's seven
--   values, the chooser's two) goes back to what it was, where it still holds LittleTurtle's
--   value. AceDB strips a profile of its defaults when it is left, so each is judged before the
--   switch and written after it.
-- Switched off: a character that is still on the profile goes back to the one it was on
-- ("Default" when that is gone). The profile stays in Questie's list, as the player's own.
-- /lt addons sets every value again, and puts a character back on the profile.
--
-- The ledger (Core\Setup.lua): for the account, "qp.created" (LittleTurtle made the profile)
-- and "qp.<setting>"; for the character, "qp.active" (it was put on the profile).
local _, ns = ...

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

-- True while an apply of this session found Questie still starting (or the player in combat)
-- and the profile is still to be looked at. Other addons' setup watches for the end of that.
function Q.Waiting()
    return Q.owed == true
end

-- True when LittleTurtle put this character on the profile and the player has moved it to
-- another one since. Map marks then leaves Questie alone on this character.
function Q.Moved()
    return ns:Kept(KEY, false)[ACTIVE] == true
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
    -- Values written into the profile in use: Questie is told the way its own handler for a
    -- changed profile does it (the icons and quests again, then the tracker's lines and its
    -- frame). None of these is a public function: each runs in an error trap, and a Questie
    -- without one shows the values at its next redraw.
    if changed then
        if type(Questie.RefreshConfig) == "function" then pcall(Questie.RefreshConfig, Questie) end
        CallModule("QuestieTracker", "Update")
        CallModule("QuestieTracker", "UpdateFormatting")
    end
    -- (its coordinates on the map are text it only takes away in the option's own setter)
    if Questie.db.profile.mapCoordinatesEnabled == false then
        CallModule("QuestieCoords", "ResetMapText")
        CallModule("QuestieCoords", "ResetMiniWorldMapText")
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

-- The account's backup of the feature (LittleTurtleDB.account.addons), made when asked for.
local function Backup(create)
    local account = ns.db.account
    if create and type(account.addons) ~= "table" then account.addons = {} end
    return type(account.addons) == "table" and account.addons or nil
end

function Q.Apply(state, force)
    local db = Database()
    if not db then return end
    if not Q.Ready() or (InCombatLockdown and InCombatLockdown()) then
        Q.owed = true
        return nil, "waiting for Questie"
    end
    Q.owed = nil
    local profiles, previous = Profiles(db), Current(db)
    if not profiles or not previous then return nil, "Questie's profiles could not be read" end

    local data = ns.otherAddons.questieProfile
    -- (for a character on a profile of the player's own: a bundled profile that changes is an
    -- update that is waiting for it, Core\Setup.lua)
    local bundle = ns.Signature(data)
    local mine = ns:Ledger(KEY, false)
    local verdict = mine:Judge(mine:How(force), ACTIVE, previous == Q.name, true)
    if not force and (verdict == "keep" or verdict == "theirs") then
        mine:Settle(ACTIVE, verdict, true, bundle)
        return
    end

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
    mine:Settle(ACTIVE, other and "set" or "same", true, bundle)

    local changed = false
    if created then shared:Settle(CREATED, "same", true) end
    -- A profile of that name that LittleTurtle did not make. On a first run (Core\Setup.lua) it
    -- can only be the player's own, or what an earlier install left behind: LittleTurtle's
    -- values are filled into it, and what each held is saved first (the account's backup,
    -- "qp.<setting>"), so that the switch gives it back. It is LittleTurtle's profile from then
    -- on. On an account an earlier version set up it is used as it is, as before.
    local fill = not created and shared:Value(CREATED) ~= true and ns:FirstRun(true)
    if created or shared:Value(CREATED) == true or force or fill then
        local store = fill and Backup(true) or nil
        local how = shared:How(force)
        for key, value in pairs(data) do
            local live = db.profile[key]
            if live ~= nil then
                local id = "qp." .. key
                -- (a setting of another kind than the value: a later Questie; not written over)
                if not fill or type(live) == type(value) then
                    local verdict = shared:Judge(how, id, live, value)
                    if verdict == "set" then
                        if store and store[id] == nil then store[id] = { was = live } end
                        db.profile[key] = value
                        changed = true
                    end
                    shared:Settle(id, verdict, value)
                end
            end
        end
        if fill then shared:Settle(CREATED, "same", true) end
    end
    if other or changed then TellQuestie(changed) end
    if marks then marks:RefreshManagedQuestie(force) end
    return other or created or changed
end

-- What a first run saved of a profile that was there already ("qp.<setting>" in the account's
-- backup) goes back into the profile, where the value is still what LittleTurtle wrote. AceDB
-- takes a profile's defaults out of it as it is left, so each value is judged here, while the
-- character is on the profile, and the function this returns writes them into the stored
-- profile after the switch. From a character that is on another profile the stored table is all
-- there is: a value that is not in it is on Questie's default and can't be told, and is left.
local function Filled(db)
    local store, profiles = Backup(), Profiles(db)
    if not store or not profiles then return function() end end
    local on = Current(db) == Q.name
    local profile = on and db.profile or profiles[Q.name]
    local ledger = ns:Ledger(KEY, true)
    local work = {}
    for id, past in pairs(store) do
        local key = type(id) == "string" and id:match("^qp%.(.+)$")
        if key and type(past) == "table" then
            local mine, live = ledger:Value(id), nil
            if type(profile) == "table" then live = profile[key] end
            work[#work + 1] = { id = id, key = key, old = past.was, back = mine ~= nil and live ~= nil and ns.Fingerprint(live) == mine }
        end
    end
    return function()
        local stored = profiles[Q.name]
        for _, item in ipairs(work) do
            if item.back and type(stored) == "table" then
                stored[item.key] = item.old
                if Current(db) == Q.name then db.profile[item.key] = item.old end
            end
            store[item.id] = nil
            ledger:Settle(item.id, "drop")
        end
    end
end

function Q.Restore(state)
    local previous = state.backup[ACTIVE]
    local db = Database()
    if not previous then
        -- (not moved by LittleTurtle, or moved back already: what a first run filled into the
        -- profile still goes back, once, from whichever character gets here first)
        if db and Backup() then Filled(db)() end
        return true
    end
    local current = db and Current(db)
    if not current then return false, "Questie's profiles could not be read" end
    local giveBack = Filled(db)
    if current == Q.name then
        local profiles = Profiles(db)
        if not profiles then return false, "Questie's profiles could not be read" end
        if type(profiles[previous]) ~= "table" then previous = "Default" end
        if not Switch(db, previous) then return false, "Questie could not switch back" end
        giveBack()
        TellQuestie()
    else
        giveBack()
    end
    state.backup[ACTIVE] = nil
    return true
end
