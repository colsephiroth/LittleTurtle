-- LittleTurtle module: configures OneForAll with the bundled profile. Run with /lt oneforall
-- or from the setup window.
--
-- OneForAll has no public import function, so this writes its saved data the same way its own
-- "switch profile" does: store the profile, point this character at it, and set the live
-- settings to match. The change takes effect after a reload.
-- Written against OneForAll 6.4.0. If OneForAll changes how it stores profiles, update Apply().
local _, ns = ...

local TESTED_MAJOR = "6"

-- The account-wide settings a OneForAll profile carries besides the qol table.
local SCALARS = { "versionNotice", "dungeonRecipes", "nearbyAlertsEnabled", "dungeonMapKey",
    "petTeachAlerts", "recipeShowOffline", "recipeShareChannel" }
local BROWSE = { "hiddenBrackets", "onlyFit", "highFirst" }

local M = ns:NewModule("OneForAllSetup", {
    title = "OneForAll setup",
    desc = "Adds the /lt oneforall command, which switches OneForAll to the LittleTurtle profile.",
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

function M:Apply()
    local db, char = OneForAllDB, OneForAllCharDB
    if type(db) ~= "table" or type(char) ~= "table" then
        self:Print("OneForAll's settings were not found. Is OneForAll installed and enabled?")
        return false
    end
    if InCombatLockdown and InCombatLockdown() then
        self:Print("can't change OneForAll's profile in combat. Try again afterwards.")
        return false
    end
    -- Profiles arrived in OneForAll 6.0.1; older versions have neither of these.
    if type(db.profiles) ~= "table" and char.profile == nil then
        self:Print("this OneForAll version has no profiles. Update OneForAll and try again.")
        return false
    end

    local version = C_AddOns and C_AddOns.GetAddOnMetadata and C_AddOns.GetAddOnMetadata("OneForAll", "Version")
    if version and tostring(version):match("^(%d+)") ~= TESTED_MAJOR then
        self:Print(("made for OneForAll %s.x; you have %s. If its settings look wrong afterwards, switch back to your old profile in OneForAll's Settings > Profiles."):format(TESTED_MAJOR, tostring(version)))
    end

    local name, profile = ns.oneForAllProfileName, ns.oneForAllProfile

    -- 1. Store the profile and point this character at it.
    db.profiles = db.profiles or {}
    db.profiles[name] = Copy(profile)
    char.profile = name

    -- 2. Make the live settings match, so OneForAll saves the same thing back on reload.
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

    self:Print(("OneForAll switched to the '%s' profile. It takes effect after a /reload."):format(name))
    return true
end

function M:OnEnable()
    ns:RegisterCommand("oneforall", function() M:Apply() end, "switch OneForAll to the LittleTurtle profile")
    ns:RegisterSetupStep({
        key = "oneforall", order = 4,
        title = "OneForAll settings",
        label = "Use the LittleTurtle OneForAll profile",
        text = "Switches OneForAll to the LittleTurtle profile: automatic quest accept and turn-in, selling junk and repairing, the loot feed, quest markers, node glow, movable windows and the other quality-of-life options.\n\nYour current OneForAll profile is kept, and you can switch back in OneForAll's Settings > Profiles.",
        apply = function() return M:Apply() end,
    })
end

function M:OnDisable()
    ns:UnregisterCommand("oneforall")
    ns:UnregisterSetupStep("oneforall")
end
