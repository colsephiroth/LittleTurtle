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
-- Applied once per character (Core\Setup.lua). The profile the character was on is remembered,
-- and switching the feature off switches back to it the same way; the LittleTurtle profile stays
-- in OneForAll's list. A stored LittleTurtle profile is not replaced when another character is
-- set up, so changes made to it in OneForAll last. /lt oneforall puts it back to the bundled one.
local _, ns = ...

local TESTED_MAJOR = "6"
local DEFAULT_PROFILE = "Default" -- what OneForAll calls the profile of a character that has not picked one

-- The account-wide settings a OneForAll profile carries besides the qol table.
local SCALARS = { "versionNotice", "dungeonRecipes", "nearbyAlertsEnabled", "dungeonMapKey",
    "petTeachAlerts", "recipeShowOffline", "recipeShareChannel" }
local BROWSE = { "hiddenBrackets", "onlyFit", "highFirst" }

local M = ns:NewModule("OneForAllSetup", {
    title = "OneForAll settings",
    desc = "Switches OneForAll on this character to the LittleTurtle profile. Switching it off switches back to the profile that was in use before; the LittleTurtle profile stays in OneForAll's list.",
    defaultEnabled = true,
    section = "Setup",
    order = 40,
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

function M:Apply(state, again)
    local db, char, problem = OneForAllData()
    if not db then
        return false, problem
    end
    -- Profiles arrived in OneForAll 6.0.1; older versions have neither of these.
    if type(db.profiles) ~= "table" and char.profile == nil then
        return false, "this OneForAll version has no profiles. Update OneForAll, then /lt oneforall"
    end

    local version = C_AddOns and C_AddOns.GetAddOnMetadata and C_AddOns.GetAddOnMetadata("OneForAll", "Version")
    if version and tostring(version):match("^(%d+)") ~= TESTED_MAJOR then
        self:Print(("made for OneForAll %s.x; you have %s. If its settings look wrong afterwards, switch this feature off or pick your old profile in OneForAll's Settings > Profiles."):format(TESTED_MAJOR, tostring(version)))
    end

    local name = ns.oneForAllProfileName
    local leaving = char.profile or DEFAULT_PROFILE
    local stored = type(db.profiles) == "table" and db.profiles[name]
    -- A stored LittleTurtle profile is the player's by now, and is used as it is.
    local keep = type(stored) == "table" and type(stored.qol) == "table" and not again
    if keep and leaving == name then
        return true, ("OneForAll is already on the '%s' profile."):format(name)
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
    if not keep then
        stored = Copy(ns.oneForAllProfile)
        db.profiles[name] = stored
    end
    char.profile = name

    -- 3. Make the live settings match.
    SetLive(db, char, stored)
    LiveReplaced()

    return true, ("OneForAll switched to the '%s' profile. It takes effect after a /reload."):format(name)
end

function M:Restore(state)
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

function M:Describe(state)
    local backup = state and state.backup
    local undo = "Switching OneForAll settings off switches back to the profile that was in use before."
    if backup and backup.live ~= nil then
        undo = ("Before, this character used the profile \"%s\". Switching OneForAll settings off switches back to it."):format(
            tostring(backup.profile or DEFAULT_PROFILE))
    end
    return table.concat({
        ("Switches OneForAll on this character to the \"%s\" profile: automatic quest accept and turn-in, selling junk and repairing, the loot feed, quest markers, node glow, movable windows and its other quality-of-life options."):format(ns.oneForAllProfileName),
        undo .. " The LittleTurtle profile stays in OneForAll's Settings > Profiles, where you can also switch by hand.",
        "It takes effect after a reload. /lt oneforall puts the profile back to the bundled version.",
    }, "\n\n")
end

ns:RegisterFeature({
    key = "oneforall", order = 4,
    module = M,
    title = M.title,
    help = "put OneForAll's LittleTurtle profile back to the bundled version and switch to it",
    reload = true,
    apply = function(state, again) return M:Apply(state, again) end,
    restore = function(state) return M:Restore(state) end,
    describe = function(state) return M:Describe(state) end,
})
