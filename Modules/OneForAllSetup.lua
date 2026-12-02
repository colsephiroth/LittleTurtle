-- LittleTurtle setup feature: OneForAll on the bundled profile (OneForAllData.lua).
--
-- OneForAll has no public import function, so this writes its saved data the same way its own
-- "switch profile" does: save the settings in use into the profile being left, point this
-- character at the new profile, and set the live settings to match it. OneForAll loads a
-- character's profile into the live settings when it starts and saves them back at logout and
-- /reload, so the change takes effect after a reload.
-- Written against OneForAll 6.4.0 and 6.5.0. If OneForAll changes how it stores profiles, update
-- this file.
--
-- Applied once per character and then kept up to date (Core\Setup.lua). The profile the
-- character was on is remembered, and switching the feature off switches back to it the same
-- way; the LittleTurtle profile stays in OneForAll's list. (A profile of that name that was
-- there before LittleTurtle, on a first run: replaced, saved whole first and put back by the
-- switch; see Apply.) A stored LittleTurtle profile is not
-- replaced when another character is set up or when the bundled profile changes: it is brought
-- up to date value by value, and only where a value is still what LittleTurtle wrote. What
-- OneForAll added to the profile itself and what the player changed in it are left.
-- /lt oneforall puts it back to the bundled one.
--
-- The feature's ledger (Core\Setup.lua): for the account, every value LittleTurtle wrote into
-- its profile, by where it sits ("qol.autoAccept", "browse.hiddenBrackets", "windowAlpha"); for
-- the character, "profile": that it is on the LittleTurtle profile.
local _, ns = ...

local KEY = "oneforall"

local TESTED_MAJOR = "6"
local DEFAULT_PROFILE = "Default" -- what OneForAll calls the profile of a character that has not picked one

-- The account-wide settings a OneForAll profile carries besides the qol table.
local SCALARS = { "versionNotice", "dungeonRecipes", "nearbyAlertsEnabled", "dungeonMapKey",
    "petTeachAlerts", "recipeShowOffline", "recipeShareChannel" }
local BROWSE = { "hiddenBrackets", "onlyFit", "highFirst" }

-- OneForAll's own notes in a profile's qol table, which are never LittleTurtle's to write, change
-- or take away: what the game's settings were on this machine before its node glow switched them
-- on, and that this was done (its UI\NodeGlow.lua, 6.7.1). The bundled profile carried the
-- owner's until 2026-12-02 (Modules\OneForAllData.lua). Since then:
--   a profile that has them keeps them as they are when the bundled profile no longer names
--   them (on the owner's machine they are that machine's own, and taking them away would make
--   OneForAll note the glow's own values as "before");
--   a stored profile that is written anew (/lt oneforall, /lt defaults, a first run over a
--   profile of that name) keeps the ones it had.
local NOTES = { "nodeGlowCVars", "nodeGlow621" }
local NOTE_IDS = {}
for _, key in ipairs(NOTES) do NOTE_IDS["qol." .. key] = true end

local M = ns:NewModule("OneForAllSetup", {
    title = "Quest and vendor helpers", -- until 2026-12-01 "OneForAll settings"; the key, the module and /lt oneforall keep their names
    desc = "Sets up the OneForAll addon: it accepts and turns in quests, sells junk and repairs. Off: back to the profile you had before.",
    defaultEnabled = true,
})

local function Copy(value)
    if type(value) ~= "table" then return value end
    local out = {}
    for k, v in pairs(value) do out[k] = Copy(v) end
    return out
end

-- Makes the live settings match a profile, so OneForAll saves the same thing back on reload.
local function SetLive(db, char, profile)
    db.qol = Copy(profile.qol)
    for _, key in ipairs(SCALARS) do
        db[key] = profile[key]
    end
    db.dungeonBrowse = type(db.dungeonBrowse) == "table" and db.dungeonBrowse or {}
    for _, key in ipairs(BROWSE) do
        db.dungeonBrowse[key] = Copy(profile.browse and profile.browse[key])
    end
    if type(db.window) == "table" or profile.windowAlpha then
        db.window = type(db.window) == "table" and db.window or {}
        db.window.alpha = profile.windowAlpha
    end
    char.tabs, char.tabOrder = Copy(profile.tabs), Copy(profile.tabOrder)
end

-- The live settings as they are now, in a profile's shape: the reverse of SetLive.
local function Live(db, char)
    local live = { qol = Copy(db.qol), tabs = Copy(char.tabs), tabOrder = Copy(char.tabOrder) }
    for _, key in ipairs(SCALARS) do
        live[key] = Copy(db[key])
    end
    if type(db.dungeonBrowse) == "table" then
        live.browse = {}
        for _, key in ipairs(BROWSE) do
            live.browse[key] = Copy(db.dungeonBrowse[key])
        end
    end
    if type(db.window) == "table" then
        live.windowAlpha = db.window.alpha
    end
    return live
end

-- The bundled profile as the values LittleTurtle writes: id -> value. The tables `qol` and
-- `browse` are taken apart, because OneForAll and the player change single settings in them;
-- every other value is one thing, also when it is a table. With `profile`, the same for another
-- profile: the one v2 bundled (ns.baseline).
local GROUPS = { qol = true, browse = true }
local function Targets(profile)
    local targets = {}
    for key, value in pairs(profile or ns.oneForAllProfile) do
        if GROUPS[key] and type(value) == "table" then
            for sub, inner in pairs(value) do targets[key .. "." .. sub] = inner end
        else
            targets[key] = value
        end
    end
    return targets
end

-- "qol.autoAccept" as "qol", "autoAccept"; "windowAlpha" as nil, "windowAlpha".
local function Split(id)
    local group, key = id:match("^(%l+)%.(.+)$")
    if group and GROUPS[group] then return group, key end
    return nil, id
end

-- A value in a stored profile.
local function StoredValue(profile, id)
    local group, key = Split(id)
    if not group then return profile[key] end
    if type(profile[group]) == "table" then return profile[group][key] end
end

local function SetStored(profile, id, value)
    local group, key = Split(id)
    if not group then
        profile[key] = Copy(value)
    else
        if type(profile[group]) ~= "table" then profile[group] = {} end
        profile[group][key] = Copy(value)
    end
end

-- The same value in OneForAll's live settings, which are where it is read and written while the
-- character is on the profile (see SetLive and Live).
local function LiveValue(db, char, id)
    local group, key = Split(id)
    if group == "qol" then
        if type(db.qol) == "table" then return db.qol[key] end
    elseif group == "browse" then
        if type(db.dungeonBrowse) == "table" then return db.dungeonBrowse[key] end
    elseif key == "windowAlpha" then
        if type(db.window) == "table" then return db.window.alpha end
    elseif key == "tabs" or key == "tabOrder" then
        return char[key]
    else
        return db[key]
    end
end

local function SetLiveValue(db, char, id, value)
    local group, key = Split(id)
    if group == "qol" then
        if type(db.qol) ~= "table" then db.qol = {} end
        db.qol[key] = Copy(value)
    elseif group == "browse" then
        if type(db.dungeonBrowse) ~= "table" then db.dungeonBrowse = {} end
        db.dungeonBrowse[key] = Copy(value)
    elseif key == "windowAlpha" then
        if type(db.window) ~= "table" then db.window = {} end
        db.window.alpha = value
    elseif key == "tabs" or key == "tabOrder" then
        char[key] = Copy(value)
    else
        db[key] = Copy(value)
    end
end

-- Other features keep OneForAll settings of their own on top of whichever profile is in use
-- (Map marks: two landmark switches). Replacing the live settings drops those, so they are told
-- and set them again.
local function LiveReplaced()
    local marks = ns.modules.MapMarks
    if marks and marks.OneForAllReplaced then
        marks:OneForAllReplaced()
    end
end

-- OneForAll's saved data, or nil and why not.
local function OneForAllData()
    local db, char = OneForAllDB, OneForAllCharDB
    if type(db) ~= "table" or type(char) ~= "table" then
        return nil, nil, "OneForAll's settings were not found. Is OneForAll installed and enabled?"
    end
    return db, char
end

function M:Apply(state, force)
    local db, char, problem = OneForAllData()
    if not db then
        return false, problem
    end
    -- Profiles arrived in OneForAll 6.0.1; older versions have neither of these.
    if type(db.profiles) ~= "table" and char.profile == nil then
        return false, "this OneForAll version has no profiles. Update OneForAll, then /lt oneforall"
    end

    local version = C_AddOns and C_AddOns.GetAddOnMetadata and C_AddOns.GetAddOnMetadata("OneForAll", "Version")
    -- Said when the feature is applied, not each time it is quietly brought up to date.
    if version and tostring(version):match("^(%d+)") ~= TESTED_MAJOR and (force or state.status ~= "applied") then
        self:Print(("made for OneForAll %s.x; you have %s. If its settings look wrong afterwards, switch this feature off or pick your old profile in OneForAll's Settings > Profiles."):format(TESTED_MAJOR, tostring(version)))
    end

    local name = ns.oneForAllProfileName
    local leaving = char.profile or DEFAULT_PROFILE
    local stored = type(db.profiles) == "table" and db.profiles[name]
    local have = type(stored) == "table" and type(stored.qol) == "table"
    local using = leaving == name
    local account, mine = ns:Ledger(KEY, true), ns:Ledger(KEY, false)
    local targets = Targets()
    -- (for a character on a profile of the player's own: a bundled profile that changes is an
    -- update that is waiting for it, Core\Setup.lua)
    local bundle = ns.Signature(ns.oneForAllProfileName, ns.oneForAllProfile)

    -- This character: put on the profile when that is new to it or the player asked. One that
    -- the player has moved to another profile since stays there.
    local verdict = mine:Judge(mine:How(force), "profile", using, true)
    -- A stored profile of that name that LittleTurtle has no note of. On a first run
    -- (Core\Setup.lua) it is the player's own, or what an earlier install left behind: the
    -- bundled one replaces it, also for a character that is on it already, and the whole
    -- profile is saved first (LittleTurtleDB.account.oneforall.stored), so that the switch puts
    -- it back. On an account an earlier version set up it is taken as it is, as before.
    local takeover = have and account.legacy and not account.was and ns:FirstRun(true)
    local switch = force or verdict == "set" or takeover

    -- The stored profile. It is written anew when the player asked, when there is none and
    -- this character is about to go on it, or on a first run (above).
    local fresh = force or (not have and switch) or takeover
    if takeover then
        local saved = ns.db.account
        if type(saved.oneforall) ~= "table" then saved.oneforall = {} end
        if saved.oneforall.stored == nil then saved.oneforall.stored = Copy(stored) end
    end
    if not have and not fresh then
        -- The player has deleted it in OneForAll. Nothing to bring up to date.
        mine:Settle("profile", verdict, true, bundle)
        return true, ("OneForAll's '%s' profile is gone from its list, so there is nothing to bring up to date. /lt oneforall puts it back."):format(name),
            "its profile is gone from OneForAll's list"
    end
    if not fresh then
        -- Brought up to date value by value. A stored LittleTurtle profile is the player's by
        -- now: only what is still as LittleTurtle wrote it is changed.
        local how = account:How(false, true)
        local function Value(id)
            if using then return LiveValue(db, char, id) end
            return StoredValue(stored, id)
        end
        local function Write(id, value)
            SetStored(stored, id, value)
            if using then SetLiveValue(db, char, id, value) end
        end
        for id, target in pairs(targets) do
            -- A value the profile does not have at all is new to it, also in a profile that an
            -- earlier version stored: LittleTurtle wrote every value it had then.
            local live, mode = Value(id), how
            if live == nil then mode = false end
            account:Manage(mode, id, live, target, function(value) Write(id, value) end)
        end
        -- A value LittleTurtle wrote and no longer has in its profile goes, when it is still
        -- what LittleTurtle wrote: OneForAll then uses its own default for it.
        for _, id in ipairs(account:Ids()) do
            if targets[id] == nil then
                local gone = account:Judge(false, id, Value(id), nil)
                -- (OneForAll's own notes stay in the profile: only the claim on them goes)
                if NOTE_IDS[id] then gone = "drop" end
                if gone == "back" then Write(id, nil) end
                account:Settle(id, gone)
            end
        end
    end

    if not switch then
        mine:Settle("profile", verdict, true, bundle)
        if using then
            return true, ("OneForAll is already on the '%s' profile."):format(name)
        end
        return true, ("OneForAll is on the '%s' profile on this character, and stays there."):format(tostring(leaving))
    end

    -- What this character was on, saved once: the profile's name, and the live settings in case
    -- that profile is no longer there when it is time to go back.
    local backup = state.backup
    if backup.live == nil then
        backup.profile = leaving
        backup.live = Live(db, char)
    end

    -- 1. Save the settings in use into the profile being left, as a switch in OneForAll does.
    db.profiles = db.profiles or {}
    if leaving ~= name then
        db.profiles[leaving] = Live(db, char)
    end

    -- 2. Store the profile and point this character at it.
    if fresh then
        -- (OneForAll's own notes of the profile that is replaced, or of the settings in use
        -- when the character is on it, are kept: see NOTES)
        local was = using and db.qol or (have and stored.qol) or nil
        stored = Copy(ns.oneForAllProfile)
        if type(was) == "table" and type(stored.qol) == "table" then
            for _, key in ipairs(NOTES) do
                if was[key] ~= nil and stored.qol[key] == nil then stored.qol[key] = Copy(was[key]) end
            end
        end
        db.profiles[name] = stored
        account:Reset()
        for id, target in pairs(targets) do account:Settle(id, "same", target) end
    end
    char.profile = name
    mine:Settle("profile", "same", true, bundle)

    -- 3. Make the live settings match.
    SetLive(db, char, stored)
    LiveReplaced()

    return true, ("OneForAll switched to the '%s' profile. It takes effect after a /reload."):format(name)
end

local function PutBack(state)
    local backup = state.backup
    if not backup or backup.live == nil then
        return true -- nothing was changed
    end
    local db, char, problem = OneForAllData()
    if not db then
        return false, problem
    end
    local name = ns.oneForAllProfileName

    -- Only when the character is still on the LittleTurtle profile: one the player has picked
    -- since is theirs to keep.
    if char.profile ~= name then
        return true, "OneForAll is on another profile now, so it is left as it is."
    end

    -- Switch back the way Apply switched: save the settings in use into the LittleTurtle profile,
    -- point the character at the earlier profile and make the live settings match it. The
    -- profile as OneForAll has it stored now is used (other characters may have changed it
    -- since). If it is gone, or was the LittleTurtle profile itself, the settings saved at the
    -- time are used; OneForAll stores them under that name at the next logout or reload.
    local previous = backup.profile or DEFAULT_PROFILE
    db.profiles = db.profiles or {}
    db.profiles[name] = Live(db, char)
    local stored = previous ~= name and db.profiles[previous]
    char.profile = previous
    SetLive(db, char, type(stored) == "table" and stored or backup.live)
    LiveReplaced()

    return true, ("OneForAll is back on the '%s' profile. It takes effect after a /reload."):format(tostring(previous))
end

-- The stored profile stays in OneForAll's list, as the player's own from here on: the account's
-- ledger goes, and a later apply looks at the profile afresh.
function M:Restore(state)
    local done, message = PutBack(state)
    if done then
        -- The profile a first run replaced (see Apply) comes back whole, once, from whichever
        -- character switches the feature off first.
        local saved = ns.db.account.oneforall
        if type(saved) == "table" then
            local db = OneForAllDB
            if type(db) ~= "table" then return false, "OneForAll's settings were not found. Is OneForAll installed and enabled?" end
            if type(saved.stored) == "table" then
                db.profiles = db.profiles or {}
                db.profiles[ns.oneForAllProfileName] = Copy(saved.stored)
                local marks = ns.modules.MapMarks
                if marks and marks.OneForAllProfileRestored then marks:OneForAllProfileRestored(ns.oneForAllProfileName) end
            end
            ns.db.account.oneforall = nil
        end
        ns:Forget(KEY)
    end
    return done, message
end

-- Whether OneForAll's saved data is there, and whether it has profiles: the feature's
-- surroundings. A feature that failed for want of them is tried again when they are there.
function M:Surroundings()
    local db, char = OneForAllDB, OneForAllCharDB
    if type(db) ~= "table" or type(char) ~= "table" then return "none" end
    return (type(db.profiles) == "table" or char.profile ~= nil) and "profiles" or "no profiles"
end

-- Its page in the help window (how the pages are written: Core\IntroWindow.lua): the short list
-- from the data file, then what was left as the player has it.
function M:Describe(state)
    local applied = state and state.status == "applied"
    local lines = { ("%s OneForAll to the \"%s\" profile:"):format(applied and "Switched" or "Switches", ns.oneForAllProfileName) }
    local qol = type(ns.oneForAllProfile.qol) == "table" and ns.oneForAllProfile.qol or {}
    for _, line in ipairs(ns.oneForAllHelp or {}) do
        for i = 2, #line do
            if qol[line[i]] == true then
                lines[#lines + 1] = "- " .. line[1]
                break
            end
        end
    end
    -- (LittleTurtle's own addition to OneForAll's tooltip at the mouse: Modules\Tooltip.lua)
    local tooltip = ns.modules.Tooltip
    if qol.tipMouse == true and tooltip and tooltip.enabled then
        lines[#lines + 1] = "- Tooltip at your mouse, hidden at once when you point elsewhere"
    end
    lines[#lines + 1] = "Your old profile is still in OneForAll."
    local blocks = { table.concat(lines, "\n") }

    -- What is kept as the player has it. The settings are counted, not named: their names are
    -- OneForAll's own, and some of them it changes by itself.
    local kept, count = ns:Kept(KEY), 0
    for id in pairs(kept) do
        if id ~= "profile" then count = count + 1 end
    end
    local own = {}
    if applied and state.note then -- (the only remark there is: the profile is gone from its list)
        own[#own + 1] = "The profile: you removed it in OneForAll. /lt oneforall puts it back."
    end
    if kept.profile then
        own[#own + 1] = "This character is on another profile."
    end
    if count > 0 then
        own[#own + 1] = ("%d %s you changed in OneForAll."):format(count, count == 1 and "setting" or "settings")
    end
    blocks[#blocks + 1] = ns.Listed("Left as you have it:", own)
    return table.concat(blocks, "\n\n")
end

ns:RegisterFeature({
    key = "oneforall", order = 4,
    module = M,
    title = M.title,
    help = "apply the OneForAll profile again, reset to the bundled one",
    reload = true,
    revision = 1,
    targets = function() return ns.oneForAllProfileName, ns.oneForAllProfile end,
    -- What the release v2 set (Core\Setup.lua): every value of the profile it bundled, and
    -- that the character is on that profile.
    baseline = function(shared)
        if not shared then return { profile = true } end
        return Targets(ns.baseline.oneForAllProfile)
    end,
    surroundings = function() return M:Surroundings() end,
    apply = function(state, force) return M:Apply(state, force) end,
    restore = function(state) return M:Restore(state) end,
    describe = function(state) return M:Describe(state) end,
    reconciles = function(missed)
        if missed.profile then return "puts this character on LittleTurtle's profile, with its new values" end
    end,
})
