-- LittleTurtle module: applies the bundled keybindings. Run with /lt keybinds.
-- Nothing happens automatically, so bindings changed later are kept until the command is run again.
local _, ns = ...

local M = ns:NewModule("Keybinds", {
    title = "Keybinds",
    desc = "Adds the /lt keybinds command, which applies the LittleTurtle keybindings.",
    defaultEnabled = true,
})

function M:Apply()
    if InCombatLockdown and InCombatLockdown() then
        self:Print("can't change keybindings in combat. Try again afterwards.")
        return false
    end

    local applied, failed = 0, 0
    for _, entry in ipairs(ns.keybinds) do
        local key, command = entry[1], entry[2]
        local ok
        if command then
            ok = SetBinding(key, command)
        else
            ok = SetBinding(key)
        end
        if ok then
            applied = applied + 1
        else
            failed = failed + 1
            ns:Debug("binding failed:", key, tostring(command))
        end
    end

    if SetModifiedClick then
        for _, entry in ipairs(ns.modifiedClicks or {}) do
            SetModifiedClick(entry[1], entry[2])
        end
    end

    -- Save into whichever set this character uses (account-wide or character-specific).
    local set = (GetCurrentBindingSet and GetCurrentBindingSet()) or 1
    SaveBindings(set)

    if failed > 0 then
        self:Print(("%d keybindings applied, %d failed. Turn on /lt debug and run again to see which."):format(applied, failed))
    else
        self:Print(("%d keybindings applied and saved."):format(applied))
    end
    return failed == 0
end

function M:OnEnable()
    ns:RegisterCommand("keybinds", function() M:Apply() end, "apply the LittleTurtle keybindings")
    ns:RegisterSetupStep({
        key = "keybinds", order = 2,
        title = "Keybindings",
        label = "Use these keybindings",
        text = "Binds Q, E, R, F, Z, X, C and V to the main action bar, Ctrl with those keys to the bottom left bar, and Shift with those keys to the bottom right bar. The 5 to = keys are unbound.\n\nThis replaces whatever those keys do now.",
        apply = function() return M:Apply() end,
    })
end

function M:OnDisable()
    ns:UnregisterCommand("keybinds")
    ns:UnregisterSetupStep("keybinds")
end
