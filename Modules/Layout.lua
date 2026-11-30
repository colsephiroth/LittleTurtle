-- LittleTurtle setup feature: the bundled Edit Mode layout, installed as an account layout named
-- "LittleTurtle" and made the active one.
--
-- Applied once per character (Core\Setup.lua). The layout that was active before is remembered,
-- and switching the feature off goes back to it; the LittleTurtle layout stays in Edit Mode's
-- list. An installed LittleTurtle layout is not replaced when another character is set up, so
-- tweaks made to it in Edit Mode last. /lt layout puts it back to the bundled version.
local _, ns = ...

local LAYOUT_NAME = "LittleTurtle"

local M = ns:NewModule("Layout", {
    title = "Interface layout",
    desc = "Switches this character to the LittleTurtle layout in Edit Mode. Switching it off goes back to the layout that was active before; the LittleTurtle layout stays in Edit Mode's list.",
    defaultEnabled = true,
    section = "Setup",
    order = 10,
})

-- Edit Mode's layouts arrive from the server during login, and the game announces them with an
-- event. Before that the list may be incomplete, and saving it could lose the player's layouts,
-- so the pass after login waits for the announcement and gives up on the layout if it never
-- comes (the feature's `ready`). On a client without the event there is nothing to wait for.
local announced = false
do
    local frame = CreateFrame("Frame")
    if pcall(frame.RegisterEvent, frame, "EDIT_MODE_LAYOUTS_UPDATED") then
        frame:SetScript("OnEvent", function() announced = true end)
    else
        announced = true
    end
end

local function LayoutsLoaded()
    if announced then return true end
    -- In case the announcement came before this file was loaded: the game's own Edit Mode
    -- manager holds the layouts once they are in.
    local manager = EditModeManagerFrame
    return type(manager) == "table" and (manager.layoutInfo ~= nil or manager.accountSettings ~= nil)
end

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

local function Available()
    return C_EditMode and C_EditMode.ConvertStringToLayoutInfo and C_EditMode.GetLayouts
        and C_EditMode.SaveLayouts and C_EditMode.SetActiveLayout
end

-- The saved layouts and the number of the active one, or nil when the game gives something else.
local function ReadLayouts()
    local data = C_EditMode.GetLayouts()
    if type(data) == "table" and type(data.layouts) == "table" and type(data.activeLayout) == "number" then
        return data
    end
end

-- The position of a saved layout in the list, by name and type.
local function Find(layouts, name, layoutType)
    for i, layout in ipairs(layouts) do
        if layout.layoutName == name and (layoutType == nil or layout.layoutType == layoutType) then
            return i
        end
    end
end

function M:Apply(state, again)
    if not Available() then
        return false, "Edit Mode is not available on this client"
    end
    local data = ReadLayouts()
    if not data then
        return false, "Edit Mode's layouts could not be read"
    end
    local account, presets = AccountType(), NumPresets()
    local layouts = data.layouts

    -- What is active now: a saved layout is remembered by name, because its position in the list
    -- changes when another is added; a built-in preset has only its number.
    local previous = { index = data.activeLayout }
    local saved = layouts[data.activeLayout - presets]
    if saved then
        previous.name, previous.layoutType = saved.layoutName, saved.layoutType
    end

    -- Find an installed LittleTurtle layout; a new one goes after the last account layout (the
    -- game keeps account layouts ahead of character layouts).
    local index, accountCount, insertAt = nil, 0, 1
    for i, existing in ipairs(layouts) do
        if existing.layoutType == account then
            accountCount = accountCount + 1
            insertAt = i + 1
            if existing.layoutName == LAYOUT_NAME then index = i end
        end
    end

    local message = "switched to the '%s' layout."
    local bundled
    if not index or again then
        local ok, layout = pcall(C_EditMode.ConvertStringToLayoutInfo, ns.layoutString)
        if not ok or type(layout) ~= "table" then
            ns:Debug(tostring(layout))
            return false, "the bundled layout could not be read by this game version"
        end
        if not index and accountCount >= MaxPerType() then
            return false, ("you already have %d account layouts, which is the limit. Delete one in Edit Mode, then /lt layout"):format(accountCount)
        end
        layout.layoutName, layout.layoutType = LAYOUT_NAME, account
        bundled = layout
    end

    -- From here on things change, so what was active before is saved first: once, never again.
    local backup = state.backup
    if backup.index == nil then
        backup.index, backup.name, backup.layoutType = previous.index, previous.name, previous.layoutType
    end

    if bundled then
        if index then
            layouts[index] = bundled
            message = "layout '%s' put back to the bundled version and activated."
        else
            table.insert(layouts, insertAt, bundled)
            index = insertAt
            message = "layout '%s' installed and activated."
        end
        data.activeLayout = presets + index
        C_EditMode.SaveLayouts(data)
    end
    C_EditMode.SetActiveLayout(presets + index)

    return true, message:format(LAYOUT_NAME) .. " If anything looks out of place, /reload."
end

function M:Restore(state)
    local backup = state.backup
    if not backup or backup.index == nil then
        return true -- nothing was changed
    end
    if not Available() then
        return false, "Edit Mode is not available on this client"
    end
    local data = ReadLayouts()
    if not data then
        return false, "Edit Mode's layouts could not be read"
    end
    local presets = NumPresets()

    -- Only when the LittleTurtle layout is still the active one: a layout the player has chosen
    -- since is theirs to keep.
    local ours = Find(data.layouts, LAYOUT_NAME, AccountType())
    if not ours or data.activeLayout ~= presets + ours then
        return true, "another layout is active now, so it is left as it is."
    end

    local target = backup.index
    if backup.name then
        local index = Find(data.layouts, backup.name, backup.layoutType)
        if not index then
            C_EditMode.SetActiveLayout(1)
            return true, ("the layout that was active before, '%s', no longer exists, so the game's first built-in layout is active now. Pick another in Edit Mode."):format(backup.name)
        end
        target = presets + index
    end
    C_EditMode.SetActiveLayout(target)
    return true, ("back on the layout that was active before. The '%s' layout stays in Edit Mode's list."):format(LAYOUT_NAME)
end

function M:Describe(state)
    local backup = state and state.backup
    local undo = "Switching Interface layout off goes back to the layout that was active before."
    if backup and backup.index then
        undo = ("Before, this character used %s. Switching Interface layout off goes back to it."):format(
            backup.name and ("the layout \"" .. backup.name .. "\"") or "one of the game's built-in layouts")
    end
    return table.concat({
        ("Adds a layout called \"%s\" to Edit Mode and switches this character to it. It moves the action bars, unit frames and other parts of the interface. Your own layouts are kept."):format(LAYOUT_NAME),
        undo .. " The LittleTurtle layout stays in Edit Mode's list.",
        "The layout was made on one screen size, so some frames may sit a little differently on yours. Adjust them in Edit Mode; /lt layout puts the layout back to the bundled version.",
    }, "\n\n")
end

ns:RegisterFeature({
    key = "layout", order = 1,
    module = M,
    title = M.title,
    help = "put the LittleTurtle Edit Mode layout back to the bundled version and switch to it",
    reload = true,
    ready = LayoutsLoaded,
    notReady = "Edit Mode had not loaded its layouts yet. /lt layout applies it",
    apply = function(state, again) return M:Apply(state, again) end,
    restore = function(state) return M:Restore(state) end,
    describe = function(state) return M:Describe(state) end,
})
