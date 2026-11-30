-- LittleTurtle module: applies the bundled game settings. Run with /lt settings.
-- Nothing happens automatically, so settings changed later are kept until the command is run again.
local _, ns = ...

local M = ns:NewModule("GameSettings", {
    title = "Game settings",
    desc = "Adds the /lt settings command, which applies the LittleTurtle game settings and shows the extra action bars.",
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

-- Shows one of the extra action bars. Bars 2-5 map to bits 1, 2, 4, 8 of enableMultiActionBars.
local function ShowActionBar(index)
    local proxy = "PROXY_SHOW_ACTIONBAR_" .. index
    if Settings and Settings.GetSetting and Settings.SetValue then
        local ok, setting = pcall(Settings.GetSetting, proxy)
        if ok and setting then
            return (pcall(Settings.SetValue, proxy, true))
        end
    end
    local getter = (C_CVar and C_CVar.GetCVar) or GetCVar
    local current = tonumber(getter and getter("enableMultiActionBars")) or 0
    local flag = 2 ^ (index - 2)
    if current % (flag * 2) >= flag then return true end
    return SetVar("enableMultiActionBars", tostring(current + flag))
end

function M:Apply()
    if InCombatLockdown and InCombatLockdown() then
        self:Print("can't change settings in combat. Try again afterwards.")
        return false
    end

    local applied, failed = 0, {}
    for _, entry in ipairs(ns.gameSettings) do
        if SetVar(entry[1], entry[2]) then
            applied = applied + 1
        else
            failed[#failed + 1] = entry[3] or entry[1]
        end
    end
    for _, index in ipairs(ns.gameSettingsActionBars or {}) do
        if ShowActionBar(index) then
            applied = applied + 1
        else
            failed[#failed + 1] = "action bar " .. index
        end
    end

    if #failed > 0 then
        self:Print(("%d settings applied. Not available on this client: %s."):format(applied, table.concat(failed, ", ")))
    else
        self:Print(("%d settings applied."):format(applied), "Some only show after a /reload.")
    end
    return #failed == 0
end

function M:OnEnable()
    ns:RegisterCommand("settings", function() M:Apply() end, "apply the LittleTurtle game settings")
    ns:RegisterSetupStep({
        key = "settings", order = 3,
        title = "Game settings",
        label = "Apply these game settings",
        text = "Turns on the two extra bottom action bars, auto-loot, enemy nameplates with class colours, health and mana text, experience bar text, target of target, cooldown numbers, combined bags, the swing timer and quest levels, and turns tutorials off.",
        apply = function() return M:Apply() end,
    })
end

function M:OnDisable()
    ns:UnregisterCommand("settings")
    ns:UnregisterSetupStep("settings")
end
