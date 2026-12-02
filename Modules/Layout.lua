-- LittleTurtle setup feature: the bundled Edit Mode layout, installed as an account layout named
-- "LittleTurtle" and made the active one.
--
-- Applied once per character and then kept up to date (Core\Setup.lua). The layout that was
-- active before is remembered, and switching the feature off goes back to it; the LittleTurtle
-- layout stays in Edit Mode's list. An installed LittleTurtle layout is not replaced when another
-- character is set up, so tweaks made to it in Edit Mode last. When LittleTurtle brings a newer
-- layout, the installed one is replaced only if it is still exactly what LittleTurtle installed;
-- one the player has changed is left, and the help window says so. /lt layout puts it back to
-- the bundled version. (A layout of that name that was there before LittleTurtle, on a first
-- run: replaced, saved whole first and put back by the switch; see Apply.)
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
    desc = "Arranges the action bars and frames on your screen. Off: back to the layout you had before.",
    defaultEnabled = true,
})

-- Edit Mode's layouts arrive from the server during login, and the game announces them with an
-- event. Before that the list may be incomplete, and saving it could lose the player's layouts,
-- so the pass after login waits for the announcement and gives up on the layout if it never
-- comes (the feature's `ready`). On a client without the event there is nothing to wait for.
local announced = false
do
    local frame = CreateFrame("Frame")
    if pcall(frame.RegisterEvent, frame, "EDIT_MODE_LAYOUTS_UPDATED") then
        frame:SetScript("OnEvent", function()
            announced = true
            if M.enabled then M:RefreshLootRolls() end
        end)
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

local function Copy(value)
    if type(value) ~= "table" then return value end
    local out = {}
    for k, v in pairs(value) do out[k] = Copy(v) end
    return out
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

------------------------------------------------------------------------------------------------
-- Group loot rolls
--
-- The owner (2026-12-02): "better loot roll placement (currently on top of action bars)". The
-- roll frames are not an Edit Mode system, so the layout text can't move them: the game stacks
-- them upward from the bottom centre (GroupLootContainer_Update), above the first bar it finds
-- in its default place, and the bundled layout has moved those bars. So a hook after that
-- function puts each roll frame in a column above the player frame instead (ns.layoutLootRolls
-- in LayoutData.lua: the player frame's place in the layout, ten units higher, a hundred apart).
--
-- Only while the feature is on and the layout in use is the LittleTurtle one: with any other
-- layout the bars are where the game expects them, and the frames are left where it puts
-- them. The hook goes in once and stays; switched off, it does nothing, and the game's own
-- function is asked to place the frames again. The frames are plain ones, so the hook also
-- moves them in combat; LittleTurtle's own call of the game's function waits for combat to
-- end. Nothing is saved. See docs\notes\bundled-data.md.

local lootHooked = false

-- True while the LittleTurtle layout LittleTurtle installed is the one in use.
local function OwnLayoutActive()
    if not (C_EditMode and C_EditMode.GetLayouts) or ns:Ours(KEY, true).layout == nil then return false end
    local data = ReadLayouts()
    local active = data and data.layouts[data.activeLayout - NumPresets()]
    return type(active) == "table" and active.layoutName == LAYOUT_NAME
end

local function PositionLootRolls(container)
    local position = ns.layoutLootRolls
    if not M.enabled or type(position) ~= "table" or not UIParent or container == nil or container ~= GroupLootContainer
        or type(container.rollFrames) ~= "table" or not OwnLayoutActive() then return end
    -- (the game keeps them by slot number, with gaps)
    for index, frame in pairs(container.rollFrames) do
        if type(index) == "number" and type(frame) == "table" and type(frame.ClearAllPoints) == "function" and type(frame.SetPoint) == "function" then
            frame:ClearAllPoints()
            frame:SetPoint("BOTTOM", UIParent, "TOP", position.x, position.y + position.spacing * (index - 1))
        end
    end
end

-- Puts the hook in (once, while the feature is on) and has the game place the roll frames that
-- are up right now again, which runs the hook.
function M:RefreshLootRolls()
    if type(GroupLootContainer_Update) ~= "function" or type(GroupLootContainer) ~= "table" then return end
    if not lootHooked and self.enabled and type(hooksecurefunc) == "function" then
        lootHooked = pcall(hooksecurefunc, "GroupLootContainer_Update", function(container)
            pcall(PositionLootRolls, container)
        end)
    end
    if InCombatLockdown and InCombatLockdown() then return end -- the game's function is not called in combat
    if lootHooked and type(GroupLootContainer.rollFrames) == "table" and next(GroupLootContainer.rollFrames) then
        pcall(GroupLootContainer_Update, GroupLootContainer)
    end
end

function M:OnEnable()
    pcall(self.RegisterEvent, self, "PLAYER_REGEN_ENABLED", "RefreshLootRolls")
    self:RefreshLootRolls()
end

function M:OnDisable()
    self:RefreshLootRolls()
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
    -- On a first run (Core\Setup.lua) a layout of that name that LittleTurtle has no note of is
    -- the player's own, or what an earlier install left behind: when it is not the bundled one
    -- it is replaced, and saved whole first (LittleTurtleDB.account.layout.replaced), so that
    -- the switch puts it back.
    local takeover = index ~= nil and not shared:Known("layout") and not shared.was and ns:FirstRun(true)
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
        if layoutVerdict == "set" or (takeover and layoutVerdict ~= "same") then install, layoutVerdict = "replace", nil end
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
            if takeover and Print(layouts[index]) ~= bundledPrint then
                local saved = ns.db.account
                if type(saved.layout) ~= "table" then saved.layout = {} end
                if saved.layout.replaced == nil then saved.layout.replaced = Copy(layouts[index]) end
            end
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
        -- Taken over from v1 or v2 as the player's own: it came from the layout those bundled,
        -- so a newer bundled one is known to be newer (the help page says so).
        local from = layoutVerdict == "theirs" and shared:Before("bundle")
        -- The player's own by now. Whether an update is waiting for it is told by the bundle:
        -- the one it came from against the one LittleTurtle has now (Core\Setup.lua).
        shared:Settle("layout", layoutVerdict, nil, Bundle(), from or shared:Value("bundle"))
        if from then shared:Settle("bundle", "same", from) end
    end

    if activate then
        C_EditMode.SetActiveLayout(presets + index)
        mine:Settle("active", active and "same" or "set", true)
    else
        mine:Settle("active", verdict, true)
    end
    if GroupLootContainer and C_Timer and C_Timer.After then
        C_Timer.After(0, function() self:RefreshLootRolls() end)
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
    -- The layout a first run replaced (see Apply) comes back whole, once, from whichever
    -- character switches the feature off first; one the player has deleted since stays gone.
    local saved = ns.db.account.layout
    if type(saved) == "table" then
        if type(saved.replaced) == "table" then
            if not Available() then return false, "Edit Mode is not available on this client" end
            local data = ReadLayouts()
            if not data then return false, "Edit Mode's layouts could not be read" end
            local index = Find(data.layouts, LAYOUT_NAME, AccountType())
            if index then
                local layout = Copy(saved.replaced)
                layout.layoutName, layout.layoutType = LAYOUT_NAME, AccountType()
                data.layouts[index] = layout
                C_EditMode.SaveLayouts(data)
            end
        end
        ns.db.account.layout = nil
    end
    local done, message = PutBack(state)
    if done then
        ns:Forget(KEY)
        self:RefreshLootRolls()
    end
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

-- Its page in the help window (how the pages are written: Core\IntroWindow.lua).
function M:Describe(state)
    local applied = state and state.status == "applied"
    local blocks = { table.concat({
        ("%s to the \"%s\" layout in Edit Mode."):format(applied and "Switched" or "Switches", LAYOUT_NAME),
        "- Your own layouts are still there.",
        "- Frames may sit a little differently on your screen size. Move them in Edit Mode.",
        "- Reset it with /lt layout.",
    }, "\n") }
    -- What is kept as the player has it: a layout they have changed, another layout in use.
    local kept, own = ns:Kept(KEY), {}
    if kept.layout then
        local installed = ns:Ours(KEY, true).bundle
        if installed ~= nil and installed ~= Bundle() then
            own[#own + 1] = "The layout: you changed it in Edit Mode. /lt layout installs the newer one."
        else
            own[#own + 1] = "The layout: you changed or removed it in Edit Mode."
        end
    end
    if kept.active then
        own[#own + 1] = "This character is on another layout."
    end
    blocks[#blocks + 1] = ns.Listed("Left as you have it:", own)
    return table.concat(blocks, "\n\n")
end

ns:RegisterFeature({
    key = "layout", order = 1,
    module = M,
    title = M.title,
    help = "apply the layout again, reset to the bundled one",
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
    -- (what /lt reconcile does here: the whole layout, as /lt layout would)
    reconciles = function() return "replaces your LittleTurtle layout with the new one; your edits to it go" end,
})
