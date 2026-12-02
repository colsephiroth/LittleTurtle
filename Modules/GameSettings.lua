-- LittleTurtle setup feature: the bundled game settings (GameSettingsData.lua) and the two extra
-- bottom action bars.
--
-- Applied once and then kept up to date (Core\Setup.lua). Before a setting is changed its value
-- is saved, and switching the feature off sets every one of them back. A setting that already
-- has the bundled value is left alone and has nothing to put back.
--
-- Each setting and each bar is one thing in the feature's ledger: a setting by its name, a bar
-- as "bar2". What the game keeps per character is in the character's ledger, the rest in the
-- account's. A setting the player has changed by hand since is left as it is, until /lt settings.
local _, ns = ...

local KEY = "settings"

local M = ns:NewModule("GameSettings", {
    title = "Game settings",
    desc = "Shows action bars 2 and 3 and turns on handy options such as auto-loot. Off: the values you had before come back.",
    defaultEnabled = true,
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
    if ok and value ~= nil then
        if name == "Sound_MusicVolume" or name == "Sound_AmbienceVolume" then
            return tostring(tonumber(value) or value)
        end
        return tostring(value)
    end
end

local function FishingVolume(name)
    return (name == "Sound_MusicVolume" or name == "Sound_AmbienceVolume") and ns:IsFishingMixActive()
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

function M:Apply(state, force)
    local backup, account = state.backup, ns.db.account
    backup.cvars = backup.cvars or {} -- cvars[name] = the value before, for per-character settings
    backup.bars = backup.bars or {}   -- bars[index] = whether the bar was shown before
    local mine, shared = ns:Ledger(KEY, false), ns:Ledger(KEY, true)
    local how, sharedHow = mine:How(force), shared:How(force)

    local applied, kept, missing, wanted, waiting = 0, 0, {}, {}, false
    local function Count(verdict, text)
        if verdict == "failed" then
            missing[#missing + 1] = text
        elseif verdict == "keep" or verdict == "theirs" then
            kept = kept + 1 -- the player's own by now, and left as it is
        else
            applied = applied + 1
        end
    end

    for _, entry in ipairs(ns.gameSettings) do
        local name, value = entry[1], entry[2]
        local fishing = FishingVolume(name)
        local current = not fishing and GetVar(name) or nil
        wanted[name] = true
        if fishing then
            waiting = true
        elseif current == nil then
            missing[#missing + 1] = entry[3] or name
        else
            -- A setting the account shares was set from another character, if at all: it is only
            -- changed here when it is still as LittleTurtle set it (or the player asked).
            local ledger, mode, store = mine, how, backup.cvars
            if not PerCharacter(name) then
                account.cvars = account.cvars or {}
                ledger, mode, store = shared, sharedHow, account.cvars
            end
            Count(ledger:Manage(mode, name, current, value, function(new) return SetVar(name, new) end, store, name), entry[3] or name)
        end
    end

    for _, index in ipairs(ns.gameSettingsActionBars or {}) do
        wanted["bar" .. index] = true
        Count(mine:Manage(how, "bar" .. index, BarShown(index), true, function(show) return ShowBar(index, show) end, backup.bars, index),
            "action bar " .. index)
    end

    -- What LittleTurtle used to set and no longer does: given back where it is still as
    -- LittleTurtle set it, and left alone where the player has changed it.
    local function LetGo(ledger, store)
        for _, id in ipairs(ledger:Ids()) do
            if not wanted[id] then
                local index = tonumber(id:match("^bar(%d+)$"))
                if index then
                    ledger:Release(id, BarShown(index), function(show) return ShowBar(index, show) end, backup.bars, index)
                else
                    ledger:Release(id, GetVar(id), function(old) return SetVar(id, old) end, store, id)
                end
            end
        end
    end
    LetGo(mine, backup.cvars)
    LetGo(shared, account.cvars or {})

    if account.cvars and next(account.cvars) == nil then account.cvars = nil end

    if applied + kept == 0 then
        return false, "none of the settings exist on this client"
    end
    local message = ("%d settings in place."):format(applied)
    if kept > 0 then
        message = message .. (" %d left as you have set %s."):format(kept, kept == 1 and "it" or "them")
    end
    if waiting then message = message .. " Music and ambience follow at your next login outside the fishing mix." end
    if #missing > 0 then
        local list = table.concat(missing, ", ")
        return true, message .. " Not available on this client: " .. list .. ".", "not on this client: " .. list
    end
    return true, message .. " Some only show after a /reload.", waiting and "waiting for the fishing sound mix to end" or nil
end

function M:Restore(state)
    local backup, account = state.backup or {}, ns.db.account
    local restored, stuck = 0, {}

    -- An entry is dropped once its value is back, so a second try only does what is left.
    local function PutBack(cvars)
        for name, old in pairs(cvars or {}) do
            if not FishingVolume(name) and SetVar(name, old) then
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
    ns:Forget(KEY) -- the account's settings are no longer LittleTurtle's
    return true, ("%d settings are back on what they were before. Some only show after a /reload."):format(restored)
end

-- The settings this client does not have, by name. They are the feature's surroundings: one that
-- a later version of the game brings is then set by itself.
function M:Surroundings()
    local missing = {}
    if ns:IsFishingMixActive() then missing[#missing + 1] = "fishing mix" end
    for _, entry in ipairs(ns.gameSettings) do
        if GetVar(entry[1]) == nil then missing[#missing + 1] = entry[1] end
    end
    return table.concat(missing, " ")
end

-- What the release v2 set (Core\Setup.lua), for the account or for the character: each of its
-- settings by name, and its two action bars.
function M:Baseline(shared)
    local values = {}
    for _, entry in ipairs(ns.baseline.gameSettings) do
        if PerCharacter(entry[1]) ~= shared then values[entry[1]] = entry[2] end
    end
    if not shared then
        for _, index in ipairs(ns.baseline.gameSettingsActionBars) do values["bar" .. index] = true end
    end
    return values
end

-- Its page in the help window (how the pages are written: Core\IntroWindow.lua): the short list
-- from the data file, then what this client lacks and what was left as the player has it.
function M:Describe()
    local set, missing = {}, {}
    for _, entry in ipairs(ns.gameSettings) do
        if GetVar(entry[1]) == nil then missing[#missing + 1] = entry[3] or entry[1] else set[entry[1]] = true end
    end
    -- True while one of the settings a line of the help list stands for is set on this client.
    local function Shown(line)
        for i = 2, #line do
            if set[line[i]] then return true end
        end
        return false
    end

    local bars = {}
    for _, index in ipairs(ns.gameSettingsActionBars or {}) do bars[#bars + 1] = tostring(index) end
    local lines = { #bars > 0 and ("Shows action %s %s and turns on:"):format(#bars == 1 and "bar" or "bars", table.concat(bars, " and ")) or "Turns on:" }
    for _, line in ipairs(ns.gameSettingsHelp or {}) do
        if Shown(line) then lines[#lines + 1] = "- " .. line[1] end
    end
    local blocks = { table.concat(lines, "\n") }

    blocks[#blocks + 1] = ns.Listed("Not on this client:", missing)
    local kept, mine = ns:Kept(KEY), {}
    for _, entry in ipairs(ns.gameSettings) do
        if kept[entry[1]] then mine[#mine + 1] = entry[3] or entry[1] end
    end
    for _, index in ipairs(ns.gameSettingsActionBars or {}) do
        if kept["bar" .. index] then mine[#mine + 1] = "action bar " .. index end
    end
    blocks[#blocks + 1] = ns.Listed("Left as you have it:", mine)
    return table.concat(blocks, "\n\n")
end

ns:RegisterFeature({
    key = "settings", order = 3,
    module = M,
    title = M.title,
    help = "set the game settings again and show action bars 2 and 3",
    reload = true,
    revision = 1,
    targets = function() return ns.gameSettings, ns.gameSettingsActionBars end,
    baseline = function(shared) return M:Baseline(shared) end,
    surroundings = function() return M:Surroundings() end,
    apply = function(state, force) return M:Apply(state, force) end,
    restore = function(state) return M:Restore(state) end,
    describe = function() return M:Describe() end,
})
