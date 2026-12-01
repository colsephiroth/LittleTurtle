-- LittleTurtle setup feature: the bundled Edit Mode layout, installed as an account layout named
-- "LittleTurtle" and made the active one.
--
-- Applied once per character and then kept up to date (Core\Setup.lua). The layout that was
-- active before is remembered, and switching the feature off goes back to it; the LittleTurtle
-- layout stays in Edit Mode's list. An installed LittleTurtle layout is not replaced when another
-- character is set up, so tweaks made to it in Edit Mode last. When LittleTurtle brings a newer
-- layout, the installed one is replaced only if it is still exactly what LittleTurtle installed;
-- one the player has changed is left, and the help window says so. /lt layout puts it back to
-- the bundled version.
--
-- The feature's ledger (Core\Setup.lua): for the account, "layout", the installed layout as a
-- signature of what the game gave back for it right after it was installed, and "bundle", the
-- signature of the bundled text it came from; for the character, "active": that the
-- LittleTurtle layout is the active one.
local _, ns = ...

local KEY = "layout"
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

-- A saved layout as a short text that changes when the layout does. "Still exactly what
-- LittleTurtle installed" is measured by this. Where the game can write a layout out as the text
-- players share (Edit Mode > Share), that text is what counts: it is the game's own idea of what
-- a layout is, with positions to one decimal. Otherwise it is everything in the layout's table
-- but its name and type, with numbers to one decimal (the game keeps positions as fractions, and
-- gives them back a hair off).
local function Rounded(value, top)
    if type(value) == "number" then return math.floor(value * 10 + 0.5) / 10 end
    if type(value) ~= "table" then return value end
    local copy = {}
    for key, inner in pairs(value) do
        if not (top and (key == "layoutName" or key == "layoutType")) then
            copy[key] = Rounded(inner)
        end
    end
    return copy
end

local function Print(layout)
    if C_EditMode.ConvertLayoutInfoToString then
        local ok, text = pcall(C_EditMode.ConvertLayoutInfoToString, layout)
        if ok and type(text) == "string" and text ~= "" then return ns.Signature(text) end
    end
    return ns.Signature(Rounded(layout, true))
end

-- The signature of the bundled layout text.
local function Bundle()
    return ns.Signature(ns.layoutString)
end

function M:Apply(state, force)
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

    local shared, mine = ns:Ledger(KEY, true), ns:Ledger(KEY, false)

    -- This character: switched to the layout when that is new to it or the player asked. One
    -- that the player has put on another layout since stays there.
    local active = index ~= nil and data.activeLayout == presets + index
    local verdict = mine:Judge(mine:How(force), "active", active, true)
    local activate = force or verdict == "set"

    -- The bundled layout, read once, and only when it is needed.
    local bundled, bundledPrint
    local function Bundled()
        if bundled then return true end
        local ok, layout = pcall(C_EditMode.ConvertStringToLayoutInfo, ns.layoutString)
        if not ok or type(layout) ~= "table" then
            ns:Debug(tostring(layout))
            return false
        end
        layout.layoutName, layout.layoutType = LAYOUT_NAME, account
        bundled, bundledPrint = layout, Print(layout)
        return true
    end
    local unreadable = "the bundled layout could not be read by this game version"

    -- The installed layout: put in when there is none and this character is to go on it,
    -- replaced when the player asked. Otherwise it is the player's by now, and is only replaced
    -- by a newer bundled one while it is still exactly what LittleTurtle installed. One that
    -- LittleTurtle has no note of (installed by an earlier version, or made by the player under
    -- that name) counts as LittleTurtle's when it is the same as the bundled one.
    local install, layoutVerdict
    if not index then
        if activate then
            install = "new"
        elseif shared:Known("layout") then
            layoutVerdict = "keep" -- the player has deleted it: not put back by itself
        end
    elseif force then
        install = "replace"
    else
        if not Bundled() then return false, unreadable end
        layoutVerdict = shared:Judge(not shared:Known("layout") and "adopt", "layout", Print(layouts[index]), bundledPrint)
        if layoutVerdict == "set" then install, layoutVerdict = "replace", nil end
    end
    if install then
        if not Bundled() then return false, unreadable end
        if install == "new" and accountCount >= MaxPerType() then
            return false, ("you already have %d account layouts, which is the limit. Delete one in Edit Mode, then /lt layout"):format(accountCount)
        end
    end

    -- From here on things change, so what was active before is saved first: once, never again.
    local backup = state.backup
    if backup.index == nil and (install or activate) then
        backup.index, backup.name, backup.layoutType = previous.index, previous.name, previous.layoutType
    end

    local message = "switched to the '%s' layout."
    if install then
        if install == "replace" then
            layouts[index] = bundled
            message = "layout '%s' put back to the bundled version and activated."
        else
            table.insert(layouts, insertAt, bundled)
            index = insertAt
            message = "layout '%s' installed and activated."
        end
        if activate then data.activeLayout = presets + index end
        C_EditMode.SaveLayouts(data)
        -- What LittleTurtle installed, as the game gives it back: a later look compares with this.
        local now = ReadLayouts()
        local at = now and Find(now.layouts, LAYOUT_NAME, account)
        shared:Settle("layout", "set", at and Print(now.layouts[at]) or bundledPrint)
        shared:Settle("bundle", "same", Bundle())
    elseif layoutVerdict == "same" then
        shared:Settle("layout", "same", bundledPrint)
        shared:Settle("bundle", "same", Bundle())
    elseif layoutVerdict then
        shared:Settle("layout", layoutVerdict)
        -- Taken over from v1 or v2 as the player's own: it came from the layout those bundled,
        -- so a newer bundled one is known to be newer (the help page says so).
        local from = layoutVerdict == "theirs" and shared:Before("bundle")
        if from then shared:Settle("bundle", "same", from) end
    end

    if activate then
        C_EditMode.SetActiveLayout(presets + index)
        mine:Settle("active", active and "same" or "set", true)
    else
        mine:Settle("active", verdict, true)
    end

    return true, message:format(LAYOUT_NAME) .. " If anything looks out of place, /reload."
end

local function PutBack(state)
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

-- The installed layout stays in Edit Mode's list, as the player's own from here on: the
-- account's ledger goes, and a later apply looks at the layout afresh.
function M:Restore(state)
    local done, message = PutBack(state)
    if done then ns:Forget(KEY) end
    return done, message
end

-- What the release v2 set (Core\Setup.lua): for the account the layout it installed, as the game
-- has it, and the bundled text that came from; for the character, that it is on that layout.
-- Nil when v2's layout can't be read here: an installed layout then counts as the player's.
function M:Baseline(shared)
    if not shared then return { active = true } end
    if not Available() then return nil end
    local text = ns.baseline.layoutString
    local ok, layout = pcall(C_EditMode.ConvertStringToLayoutInfo, text)
    if not ok or type(layout) ~= "table" then return nil end
    layout.layoutName, layout.layoutType = LAYOUT_NAME, AccountType()
    return { layout = Print(layout), bundle = ns.Signature(text) }
end

function M:Describe(state)
    local backup = state and state.backup
    local undo = "Switching Interface layout off goes back to the layout that was active before."
    if backup and backup.index then
        undo = ("Before, this character used %s. Switching Interface layout off goes back to it."):format(
            backup.name and ("the layout \"" .. backup.name .. "\"") or "one of the game's built-in layouts")
    end
    local lines = {
        ("Adds a layout called \"%s\" to Edit Mode and switches this character to it. It moves the action bars, unit frames and other parts of the interface. Your own layouts are kept."):format(LAYOUT_NAME),
        undo .. " The LittleTurtle layout stays in Edit Mode's list.",
        "The layout was made on one screen size, so some frames may sit a little differently on yours. Adjust them in Edit Mode; /lt layout puts the layout back to the bundled version.",
    }
    -- What is kept as the player has it: a layout they have changed, another layout in use.
    local kept, own = ns:Kept(KEY), {}
    if kept.layout then
        local installed = ns:Ours(KEY, true).bundle
        if installed ~= nil and installed ~= Bundle() then
            own[#own + 1] = "A newer LittleTurtle layout is available. Yours was changed in Edit Mode, so it was left as it is: /lt layout replaces it with the new one."
        else
            own[#own + 1] = "The LittleTurtle layout in Edit Mode is not the bundled one (it was changed there, or removed), so it is left as it is when LittleTurtle brings a newer one. /lt layout installs the bundled layout over it."
        end
    end
    if kept.active then
        own[#own + 1] = "This character is on another layout now, and stays on it."
    end
    if #own > 0 then lines[#lines + 1] = table.concat(own, " ") end
    return table.concat(lines, "\n\n")
end

ns:RegisterFeature({
    key = "layout", order = 1,
    module = M,
    title = M.title,
    help = "put the LittleTurtle Edit Mode layout back to the bundled version and switch to it",
    reload = true,
    revision = 1,
    targets = function() return ns.layoutString end,
    baseline = function(shared) return M:Baseline(shared) end,
    surroundings = function() return Available() and "edit mode" or "none" end,
    ready = LayoutsLoaded,
    notReady = "Edit Mode had not loaded its layouts yet. The next login tries again; /lt layout applies it now",
    apply = function(state, force) return M:Apply(state, force) end,
    restore = function(state) return M:Restore(state) end,
    describe = function(state) return M:Describe(state) end,
})
