-- LittleTurtle module: installs the bundled Edit Mode layout as an account layout
-- named "LittleTurtle" and switches to it. Run with /lt layout.
-- Nothing happens automatically, so later tweaks made in Edit Mode are never overwritten
-- unless the command is run again.
local _, ns = ...

local LAYOUT_NAME = "LittleTurtle"

local M = ns:NewModule("Layout", {
    title = "Layout",
    desc = "Adds the /lt layout command, which installs the LittleTurtle Edit Mode layout and switches to it.",
    defaultEnabled = true,
    section = "Setup",
    order = 10,
})

local function AccountType()
    return (Enum and Enum.EditModeLayoutType and Enum.EditModeLayoutType.Account) or 1
end

-- Built-in presets (Modern, Classic) come before saved layouts when counting the active index.
local function NumPresets()
    return (Enum and Enum.EditModePresetLayoutsMeta and Enum.EditModePresetLayoutsMeta.NumValues) or 2
end

local function MaxPerType()
    return (Constants and Constants.EditModeConsts and Constants.EditModeConsts.EditModeMaxLayoutsPerType) or 5
end

function M:Install()
    if not (C_EditMode and C_EditMode.ConvertStringToLayoutInfo and C_EditMode.GetLayouts
            and C_EditMode.SaveLayouts and C_EditMode.SetActiveLayout) then
        self:Print("Edit Mode is not available on this client.")
        return false
    end
    if InCombatLockdown and InCombatLockdown() then
        self:Print("can't change layouts in combat. Try again afterwards.")
        return false
    end

    local ok, layout = pcall(C_EditMode.ConvertStringToLayoutInfo, ns.layoutString)
    if not ok or type(layout) ~= "table" then
        self:Print("the bundled layout could not be read by this game version.")
        ns:Debug(tostring(layout))
        return false
    end
    local account = AccountType()
    layout.layoutName = LAYOUT_NAME
    layout.layoutType = account

    local data = C_EditMode.GetLayouts()
    local layouts = data.layouts

    -- Replace an existing LittleTurtle layout; otherwise add after the last account layout
    -- (the game keeps account layouts ahead of character layouts).
    local index, accountCount, insertAt = nil, 0, 1
    for i, existing in ipairs(layouts) do
        if existing.layoutType == account then
            accountCount = accountCount + 1
            insertAt = i + 1
            if existing.layoutName == LAYOUT_NAME then index = i end
        end
    end

    local replaced = index ~= nil
    if replaced then
        layouts[index] = layout
    else
        if accountCount >= MaxPerType() then
            self:Print(("you already have %d account layouts, which is the limit. Delete one in Edit Mode and run /lt layout again."):format(accountCount))
            return false
        end
        table.insert(layouts, insertAt, layout)
        index = insertAt
    end

    local active = NumPresets() + index
    data.activeLayout = active
    C_EditMode.SaveLayouts(data)
    C_EditMode.SetActiveLayout(active)

    self:Print((replaced and "layout '%s' reset to the bundled version and activated." or "layout '%s' installed and activated."):format(LAYOUT_NAME),
        "If anything looks out of place, /reload.")
    return true
end

function M:OnEnable()
    ns:RegisterCommand("layout", function() M:Install() end, "install and switch to the LittleTurtle Edit Mode layout")
    ns:RegisterSetupStep({
        key = "layout", order = 1,
        title = "Interface layout",
        label = "Use the LittleTurtle layout",
        text = "Adds the LittleTurtle layout to Edit Mode and switches to it. This moves your action bars, unit frames and other interface elements.\n\nYour existing layouts are kept, so you can switch back in Edit Mode at any time.",
        apply = function() return M:Install() end,
    })
end

function M:OnDisable()
    ns:UnregisterCommand("layout")
    ns:UnregisterSetupStep("layout")
end
