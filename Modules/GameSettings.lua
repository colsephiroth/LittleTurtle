-- LittleTurtle setup feature: the bundled game settings (GameSettingsData.lua) and the two extra
-- bottom action bars.
--
-- Applied once (Core\Setup.lua). Before a setting is changed its value is saved, and switching
-- the feature off sets every one of them back. A setting that already has the bundled value is
-- left alone and has nothing to put back.
local _, ns = ...

local M = ns:NewModule("GameSettings", {
    title = "Game settings",
    desc = "The LittleTurtle game settings and the two extra bottom action bars. Switching it off puts back the values that were set before.",
    defaultEnabled = true,
    section = "Setup",
    order = 30,
})

local function SetVar(name, value)
    local setter = (C_CVar and C_CVar.SetCVar) or SetCVar
    if not setter then return false end
    local ok, result = pcall(setter, name, value)
    -- C_CVar.SetCVar returns false for unknown or locked variables; the old SetCVar returns nothing.
    return ok and result ~= false
end

-- The setting's value as text, or nil when this client has no such setting.
local function GetVar(name)
    local getter = (C_CVar and C_CVar.GetCVar) or GetCVar
    if not getter then return nil end
    local ok, value = pcall(getter, name)
    if ok and value ~= nil then return tostring(value) end
end

-- True when the game keeps this setting per character. The others are shared by the account,
-- and so is their backup (LittleTurtleDB.account.cvars): a second character must not save the
-- first one's LittleTurtle value as "what was there before". When the game can't say, the old
-- value stays with the character.
local function PerCharacter(name)
    if C_CVar and C_CVar.GetCVarInfo then
        -- value, default, kept with the account, kept with the character, ...
        local ok, _, _, _, character = pcall(C_CVar.GetCVarInfo, name)
        if ok then return character == true end
    end
    return true
end

-- The extra action bars. Bars 2-5 are bits 1, 2, 4, 8 of enableMultiActionBars; the game's own
-- settings ("PROXY_SHOW_ACTIONBAR_n") are used where they exist.
local function BarSetting(index)
    local proxy = "PROXY_SHOW_ACTIONBAR_" .. index
    if Settings and Settings.GetSetting and Settings.GetValue and Settings.SetValue then
        local ok, setting = pcall(Settings.GetSetting, proxy)
        if ok and setting then return proxy end
    end
end

local function BarBits(index)
    local flag = 2 ^ (index - 2)
    local current = tonumber(GetVar("enableMultiActionBars")) or 0
    return current, flag, current % (flag * 2) >= flag
end

local function BarShown(index)
    local proxy = BarSetting(index)
    if proxy then
        local ok, value = pcall(Settings.GetValue, proxy)
        if ok then return value == true end
    end
    local _, _, shown = BarBits(index)
    return shown
end

local function ShowBar(index, show)
    local proxy = BarSetting(index)
    if proxy then
        return (pcall(Settings.SetValue, proxy, show))
    end
    local current, flag, shown = BarBits(index)
    if shown == show then return true end
    return SetVar("enableMultiActionBars", tostring(current + (show and flag or -flag)))
end

function M:Apply(state, again)
    local backup, account = state.backup, ns.db.account
    backup.cvars = backup.cvars or {} -- cvars[name] = the value before, for per-character settings
    backup.bars = backup.bars or {}   -- bars[index] = whether the bar was shown before

    local applied, missing = 0, {}
    for _, entry in ipairs(ns.gameSettings) do
        local name, value = entry[1], entry[2]
        local current = GetVar(name)
        local store = backup.cvars
        local shared = current ~= nil and not PerCharacter(name)
        if shared then
            account.cvars = account.cvars or {}
            store = account.cvars
        end

        if current == nil then
            missing[#missing + 1] = entry[3] or name
        elseif current == value or (shared and store[name] ~= nil and not again) then
            -- It has the value already. Or it is shared, was set from another character, and
            -- whatever the player has made of it since stays.
            applied = applied + 1
        else
            local first = store[name] == nil
            if first then store[name] = current end -- saved before it changes, and only once
            if SetVar(name, value) then
                applied = applied + 1
            else
                if first then store[name] = nil end
                missing[#missing + 1] = entry[3] or name
            end
        end
    end

    if account.cvars and next(account.cvars) == nil then account.cvars = nil end

    for _, index in ipairs(ns.gameSettingsActionBars or {}) do
        if BarShown(index) then
            applied = applied + 1
        else
            if backup.bars[index] == nil then backup.bars[index] = false end
            if ShowBar(index, true) then
                applied = applied + 1
            else
                missing[#missing + 1] = "action bar " .. index
            end
        end
    end

    if applied == 0 then
        return false, "none of the settings exist on this client"
    end
    local message = ("%d settings in place."):format(applied)
    if #missing > 0 then
        local list = table.concat(missing, ", ")
        return true, message .. " Not available on this client: " .. list .. ".", "not on this client: " .. list
    end
    return true, message .. " Some only show after a /reload."
end

function M:Restore(state)
    local backup, account = state.backup or {}, ns.db.account
    local restored, stuck = 0, {}

    -- An entry is dropped once its value is back, so a second try only does what is left.
    local function PutBack(cvars)
        for name, old in pairs(cvars or {}) do
            if SetVar(name, old) then
                cvars[name] = nil
                restored = restored + 1
            else
                stuck[#stuck + 1] = name
            end
        end
    end
    PutBack(backup.cvars)
    PutBack(account.cvars)
    if account.cvars and next(account.cvars) == nil then account.cvars = nil end

    for index, shown in pairs(backup.bars or {}) do
        if ShowBar(index, shown) then
            backup.bars[index] = nil
            restored = restored + 1
        else
            stuck[#stuck + 1] = "action bar " .. index
        end
    end

    if #stuck > 0 then
        return false, "these could not be set back: " .. table.concat(stuck, ", ")
    end
    return true, ("%d settings are back on what they were before. Some only show after a /reload."):format(restored)
end

function M:Describe()
    local lines = { "Shows the two extra bottom action bars (2 and 3) and sets these game options:", "" }
    for _, entry in ipairs(ns.gameSettings) do
        lines[#lines + 1] = "- " .. (entry[3] or entry[1])
    end
    lines[#lines + 1] = ""
    lines[#lines + 1] = "Only what had another value was changed. Switching Game settings off sets those back and hides an action bar that was hidden before."
    return table.concat(lines, "\n")
end

ns:RegisterFeature({
    key = "settings", order = 3,
    module = M,
    title = M.title,
    help = "set the LittleTurtle game settings again and show the extra action bars",
    reload = true,
    apply = function(state, again) return M:Apply(state, again) end,
    restore = function(state) return M:Restore(state) end,
    describe = function() return M:Describe() end,
})
