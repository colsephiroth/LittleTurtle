-- LittleTurtle module: the turtle button on the minimap's rim, and the other addons' minimap
-- buttons behind it.
--
-- The owner, 2026-12-01: "we definitely also need a minimap addon button collector", then "i
-- would like it to be on the minimap border and for right click to open our settings".
--
-- The turtle button: left-click shows or hides a bar with the collected buttons, right-click
-- opens LittleTurtle's options, dragging moves it around the rim. It is made at login whether
-- the module is on or off; "Turtle button on the minimap" in the options hides it.
-- Collecting is the module's switch. It only happens while the switch is on, the turtle button
-- is shown and no other addon collects the buttons (OtherCollector). Otherwise every button is
-- where its addon put it, and both clicks on the turtle open the options.
--
-- A collected button is re-parented into the bar. What it had before is written down first
-- (Remember) and given back when it is let go (Release): parent, every anchor, scale, strata,
-- level, the two "fixed" flags, alpha, its drag scripts (taken off in the bar, where a drag
-- would write a place on the rim into its addon's settings). Whether it is shown is never touched:
-- that stays its addon's business, and a hidden button takes no place in the bar.
-- While a button is held, what its addon does to it is noticed (Watch): a new anchor, parent,
-- alpha, strata, level or scale is what the addon wants it to have, so it is written down as
-- what to give back, and the button is put back in its place in the bar. A button its addon
-- moves to some other frame is let go.
--
-- Every call on another addon's frame goes through Try or Ask, which trap errors, and every
-- entry point is run through Guarded: a misbehaving button must never raise an error here.
-- What is collected and what is not, the bar's measures and the timings: MinimapButtonsData.lua.
-- No other addon's code was copied (the dependencies are GPL, this is MIT).
local _, ns = ...

local D = ns.minimapButtons

local M = ns:NewModule("MinimapButtons", {
    title = "Minimap buttons",
    -- On the options page its switch sits under the turtle's checkbox: without the turtle
    -- nothing is collected.
    label = "Keep other buttons behind it",
    desc = "Tidies the other addons' minimap buttons away behind the turtle. Left-click the turtle to see them. Off: every button goes back to where it was.",
    defaultEnabled = true,
    options = {
        { key = "button", name = "Turtle button", tooltip = "Shows the turtle button on the minimap. Right-click it to open this page.", default = true },
    },
})

local ICON = "Interface\\AddOns\\LittleTurtle\\Media\\LogoRound"
-- Where the turtle sits until it is dragged, in degrees (0 is right, 90 is up, as in
-- Core\RimButton.lua): the bottom left of the minimap (the owner, 2026-12-01: "the minimap
-- button should also be in the bottom left corner of the minimap"). Not the corner itself,
-- 225: there the game shows its Group Finder eye while the player is queued (QueueStatusButton,
-- 45 wide, at -68, -68 from the minimap's centre, also in the bundled layout). 247 is the
-- nearest place below it that does not touch it. Until then the default was 215, where the old
-- button was; that one touched the eye too.
local DEFAULT_ANGLE = 247
local OLD_DEFAULT_ANGLE = 215

local turtle, bar
local held = {}      -- held[button] = what it had before, and where it sits in the bar
local watched = {}   -- watched[button] = true once its methods are hooked (hooks can't be taken off)
local slots = {}     -- the held buttons that are shown, in the bar's order
local ours = 0       -- above 0 while LittleTurtle itself is moving a button: the hooks stand back
local idle, sinceCheck = 0, 0
local queued = false -- a scan is waiting on a timer
local combat = {}    -- owner of the PLAYER_REGEN_ENABLED registration
local libraryHeard   -- the LibDBIcon table whose callback is registered

------------------------------------------------------------------------------------------------
-- Calls on other addons' frames, with errors trapped

local function Invoke(object, method, ...)
    return object[method](object, ...)
end

-- True and what the method returned, or false.
local function Try(object, method, ...)
    return pcall(Invoke, object, method, ...)
end

-- What the method returned (up to five values), or nothing when it raised an error.
local function Ask(object, method, ...)
    local ok, a, b, c, d, e = pcall(Invoke, object, method, ...)
    if ok then return a, b, c, d, e end
end

-- Runs one of this module's entry points. An error is kept for /lt debug and goes no further.
local function Guarded(fn, ...)
    local ok, result = pcall(fn, ...)
    if ok then return result end
    M.lastError = tostring(result)
    ns:Debug("minimap buttons:", M.lastError)
end

local function InCombat()
    return InCombatLockdown and InCombatLockdown() and true or false
end

-- True when the game would refuse to move this frame now.
local function Locked(frame)
    return InCombat() and Ask(frame, "IsProtected") and true or false
end

------------------------------------------------------------------------------------------------
-- Is the collector at work, and if not, why

local function AddonLoaded(name)
    if not (C_AddOns and C_AddOns.IsAddOnLoaded) then return false end
    local ok, loaded = pcall(C_AddOns.IsAddOnLoaded, name)
    return ok and loaded == true
end

-- The name of another addon that collects the minimap buttons right now, or nil.
function M:OtherCollector()
    -- OneForAll's own collector: a setting of its profile, off in the bundled one
    if ns:OneForAllHandles("mmCollect") then return "OneForAll" end
    local theirs = _G.OneForAllMinimapCollector
    if type(theirs) == "table" and Ask(theirs, "IsShown") then return "OneForAll" end
    for _, name in ipairs(D.collectors) do
        if AddonLoaded(name) then return name end
    end
    for _, entry in ipairs(D.collectorSettings) do
        local saved = _G[entry.saved]
        if AddonLoaded(entry.addon) and type(saved) == "table" and saved[entry.key] == entry.on then return entry.name end
    end
    return nil
end

-- nil while buttons are collected. Otherwise "off" (the switch), "hidden" (the turtle button is
-- unticked or can't be made) or "other", with the other collector's name.
function M:Standing()
    if not self.enabled then return "off" end
    if not (self.db and self.db.button and turtle) then return "hidden" end
    local other = self:OtherCollector()
    if other then return "other", other end
    return nil
end

function M:Collecting()
    return self:Standing() == nil
end

------------------------------------------------------------------------------------------------
-- What a button had before, and giving it back

local SCRIPTS = { "OnDragStart", "OnDragStop" }

-- Everything that holding a button changes, as it is now. nil when it can't all be read: such a
-- button is left alone, because it could not be put back exactly.
local function Remember(button, name)
    local count = Ask(button, "GetNumPoints")
    if type(count) ~= "number" then return nil end
    local points = {}
    for i = 1, count do
        local ok, point, to, toPoint, x, y = Try(button, "GetPoint", i)
        if not ok or type(point) ~= "string" then return nil end
        points[i] = { n = 5, point, to, toPoint, x, y }
    end
    local ok, parent = Try(button, "GetParent")
    if not ok then return nil end
    local sort = name
    for _, prefix in ipairs(D.sortPrefixes) do
        if sort:sub(1, #prefix) == prefix then sort = sort:sub(#prefix + 1) end
    end
    return {
        name = name, sort = sort:lower(),
        parent = parent, points = points,
        scale = Ask(button, "GetScale"), alpha = Ask(button, "GetAlpha"),
        strata = Ask(button, "GetFrameStrata"), level = Ask(button, "GetFrameLevel"),
        fixedStrata = Ask(button, "HasFixedFrameStrata") and true or false,
        fixedLevel = Ask(button, "HasFixedFrameLevel") and true or false,
        scripts = {},
    }
end

-- No dragging in the bar: a drag would write a place on the rim into its addon's settings. The
-- drag scripts are taken off and kept; the ones its addon set last come back when it is let go.
local function NoDragging(button, rec)
    for _, script in ipairs(SCRIPTS) do
        local ok, fn = Try(button, "GetScript", script)
        if ok and fn ~= nil then
            rec.scripts[script] = fn
            Try(button, "SetScript", script, nil)
        end
    end
end

-- A "show on mouseover" button fades to nothing beside the minimap. In the bar it is solid.
local function Solid(button)
    ours = ours + 1
    local ok, fade = pcall(function() return button.fadeOut end) -- LibDBIcon's fade, when it has one
    if ok and type(fade) == "table" then Try(fade, "Stop") end
    Try(button, "SetAlpha", 1)
    ours = ours - 1
end

-- Into the bar: parent, strata and level (a fixed strata or level would keep it behind the
-- bar), scale 1 so the grid fits, solid. True when it is the bar's child afterwards.
local function Hold(button)
    ours = ours + 1
    Try(button, "SetFixedFrameStrata", false)
    Try(button, "SetFixedFrameLevel", false)
    Try(button, "SetParent", bar)
    Try(button, "SetFrameStrata", D.strata)
    Try(button, "SetFrameLevel", (bar:GetFrameLevel() or 1) + 3)
    Try(button, "SetScale", 1)
    ours = ours - 1
    Solid(button)
    return Ask(button, "GetParent") == bar
end

-- Its place in the bar: the middle of its slot, or the bar's middle while it is hidden.
local function Slot(button)
    local rec = held[button]
    if not rec then return end
    ours = ours + 1
    Try(button, "ClearAllPoints")
    if rec.slot then
        local column, row = (rec.slot - 1) % D.perRow, math.floor((rec.slot - 1) / D.perRow)
        Try(button, "SetPoint", "CENTER", bar, "TOPLEFT", D.pad + (column + 0.5) * D.slot, -(D.pad + (row + 0.5) * D.slot))
    else
        Try(button, "SetPoint", "CENTER", bar, "CENTER", 0, 0)
    end
    ours = ours - 1
end

local WaitForCombat -- forward declaration

-- Out of the bar, exactly as it was. `taken`: its addon has already given it another parent,
-- which stays. False when it has to wait for combat to end.
local function Release(button, taken)
    local rec = held[button]
    if not rec then return true end
    if Locked(button) then
        WaitForCombat()
        return false
    end
    held[button] = nil
    ours = ours + 1
    if not taken then Try(button, "SetParent", rec.parent) end
    Try(button, "ClearAllPoints")
    for _, point in ipairs(rec.points) do
        Try(button, "SetPoint", unpack(point, 1, point.n))
    end
    if rec.scale then Try(button, "SetScale", rec.scale) end
    if rec.strata then Try(button, "SetFrameStrata", rec.strata) end
    if rec.level then Try(button, "SetFrameLevel", rec.level) end
    if rec.fixedStrata then Try(button, "SetFixedFrameStrata", true) end
    if rec.fixedLevel then Try(button, "SetFixedFrameLevel", true) end
    if rec.alpha then Try(button, "SetAlpha", rec.alpha) end
    -- its drag scripts, unless its addon has set others since the last look
    for script, fn in pairs(rec.scripts) do
        local ok, now = Try(button, "GetScript", script)
        if ok and now == nil then Try(button, "SetScript", script, fn) end
    end
    ours = ours - 1
    return true
end

------------------------------------------------------------------------------------------------
-- The bar's layout

-- The shown buttons in rows, sorted by name so that the order is the same every time. A button
-- its addon has hidden gets no slot, so there are no gaps.
local function Layout()
    if not bar then return end
    local list = {}
    for button, rec in pairs(held) do
        rec.slot = nil
        if Ask(button, "IsShown") then list[#list + 1] = button end
    end
    table.sort(list, function(a, b)
        local x, y = held[a], held[b]
        if x.sort ~= y.sort then return x.sort < y.sort end
        return x.name < y.name
    end)
    slots = list
    local columns = math.max(1, math.min(#list, D.perRow))
    local rows = math.max(1, math.ceil(#list / D.perRow))
    local barLocked = Locked(bar)
    if not barLocked then
        bar:SetSize(2 * D.pad + columns * D.slot, 2 * D.pad + rows * D.slot)
    end
    for index, button in ipairs(list) do
        held[button].slot = index
    end
    for button in pairs(held) do
        if barLocked or Locked(button) then WaitForCombat() else Slot(button) end
    end
    if #list == 0 and bar:IsShown() and not barLocked then bar:Hide() end
end

------------------------------------------------------------------------------------------------
-- Noticing what a held button's addon does to it

local function IsSource(frame)
    for _, name in ipairs(D.parents) do
        if frame == _G[name] then return true end
    end
    return false
end

local reactions = {}

-- Back to the minimap (LibDBIcon and others do this at start-up): the collector takes it again.
-- To any other frame, or to none: its addon wants it elsewhere, and it is let go.
function reactions.SetParent(button, rec, parent)
    if parent == bar then return end
    if parent ~= nil and (parent == rec.parent or IsSource(parent)) then
        rec.parent = parent
        if Locked(button) then WaitForCombat() else Hold(button) end
    else
        Release(button, true)
        Layout()
    end
end

function reactions.ClearAllPoints(button, rec)
    rec.points = {}
    if Locked(button) then WaitForCombat() else Slot(button) end
end

-- An anchor from its addon (at start-up, on a drag, when its options change): that is where it
-- belongs once it is let go. In the bar it stays in its slot.
function reactions.SetPoint(button, rec, ...)
    local point = { n = select("#", ...), ... }
    local at = #rec.points + 1
    for i, old in ipairs(rec.points) do
        if old[1] == point[1] then at = i end
    end
    rec.points[at] = point
    if Locked(button) then WaitForCombat() else Slot(button) end
end

function reactions.SetAlpha(button, rec, alpha)
    rec.alpha = alpha
    Solid(button)
end

function reactions.SetFrameStrata(button, rec, strata)
    rec.strata = strata
    ours = ours + 1
    Try(button, "SetFrameStrata", D.strata)
    ours = ours - 1
end

function reactions.SetFrameLevel(button, rec, level)
    rec.level = level
    ours = ours + 1
    Try(button, "SetFrameLevel", (bar:GetFrameLevel() or 1) + 3)
    ours = ours - 1
end

function reactions.SetScale(button, rec, scale)
    rec.scale = scale
    ours = ours + 1
    Try(button, "SetScale", 1)
    ours = ours - 1
end

-- Hooks the button's methods, once. The hooks do nothing unless the button is held and the
-- call was not LittleTurtle's own.
local function Watch(button)
    if watched[button] then return end
    watched[button] = true
    for method, reaction in pairs(reactions) do
        -- (trapped: a client without hooksecurefunc, a frame without the method)
        pcall(hooksecurefunc, button, method, function(self, ...)
            local rec = held[self]
            if ours > 0 or not rec then return end
            Guarded(reaction, self, rec, ...)
        end)
    end
    -- shown or hidden by its addon: the bar closes the gap, or makes room
    for _, script in ipairs({ "OnShow", "OnHide" }) do
        Try(button, "HookScript", script, function(self)
            if ours > 0 or not held[self] then return end
            if script == "OnShow" then Guarded(Solid, self) end
            Guarded(Layout)
        end)
    end
end

-- A look at every held button, for what no hook tells: a button that has become protected (it
-- is let go, so that the bar can always be opened and closed), a parent or a fixed strata or
-- level that changed unseen, an alpha that an animation faded.
local function Check()
    local changed = false
    for button, rec in pairs(held) do
        if Ask(button, "IsProtected") then
            if Release(button) then changed = true end
        else
            local ok, parent = Try(button, "GetParent")
            if ok and parent ~= bar then
                reactions.SetParent(button, rec, parent)
            elseif ok then
                local fixedStrata, fixedLevel = Ask(button, "HasFixedFrameStrata"), Ask(button, "HasFixedFrameLevel")
                if fixedStrata or fixedLevel then
                    rec.fixedStrata, rec.fixedLevel = rec.fixedStrata or fixedStrata and true, rec.fixedLevel or fixedLevel and true
                    ours = ours + 1
                    Try(button, "SetFixedFrameStrata", false)
                    Try(button, "SetFixedFrameLevel", false)
                    Try(button, "SetFrameStrata", D.strata)
                    Try(button, "SetFrameLevel", (bar:GetFrameLevel() or 1) + 3)
                    ours = ours - 1
                end
                local alpha = Ask(button, "GetAlpha")
                if type(alpha) == "number" and alpha < 1 then Solid(button) end
                NoDragging(button, rec) -- its addon may have set its drag scripts again
                -- anchored somewhere else than in the bar: back into its slot
                local _, to = Ask(button, "GetPoint", 1)
                if Ask(button, "GetNumPoints") ~= 1 or to ~= bar then Slot(button) end
            end
        end
    end
    if changed then Layout() end
end

------------------------------------------------------------------------------------------------
-- Finding buttons

local function Library()
    local ok, library = pcall(_G.LibStub, D.library, true) -- (trapped: no LibStub, no such library)
    return ok and type(library) == "table" and library or nil
end

-- The buttons LibDBIcon has made, as a set. Empty when no addon has loaded it.
local function LibraryButtons(library)
    local found = {}
    if not library then return found end
    local names = Ask(library, "GetButtonList")
    if type(names) ~= "table" then return found end
    for _, name in pairs(names) do
        local button = Ask(library, "GetMinimapButton", name)
        if type(button) == "table" then found[button] = true end
    end
    return found
end

local function Children(parent)
    local list = { pcall(Invoke, parent, "GetChildren") }
    if not table.remove(list, 1) then return {} end
    return list
end

local function SkippedByName(name)
    if D.skipNames[name] then return true end
    for _, prefix in ipairs(D.skipPrefixes) do
        if name:sub(1, #prefix) == prefix then return true end
    end
    for _, word in ipairs(D.skipWords) do
        if name:find(word, 1, true) then return true end
    end
    return false
end

-- The frame's name when it is an addon's minimap button, or nil. A LibDBIcon button always is
-- one. Any other has to be a named Button, about square and the size of a minimap button, and
-- not one of the game's own parts or an addon's map pin. Never: an unnamed frame, a protected
-- one (it would make the whole bar protected), the turtle, the bar.
local function AddonButton(frame, fromLibrary)
    if type(frame) ~= "table" or frame == turtle or frame == bar then return nil end
    local name = Ask(frame, "GetName")
    if type(name) ~= "string" or name == "" then return nil end
    local asked, isProtected = Try(frame, "IsProtected")
    if not asked or isProtected then return nil end
    if fromLibrary[frame] then return name end
    for _, prefix in ipairs(D.sortPrefixes) do -- LibDBIcon's names, also when it can't be asked
        if name:sub(1, #prefix) == prefix then return name end
    end
    if SkippedByName(name) then return nil end
    if Ask(frame, "IsObjectType", "Button") ~= true then return nil end
    local width, height = Ask(frame, "GetWidth"), Ask(frame, "GetHeight")
    if type(width) ~= "number" or type(height) ~= "number" then return nil end
    if width < D.minSize or width > D.maxSize or height < D.minSize or height > D.maxSize then return nil end
    if math.abs(width - height) > D.squareSlack then return nil end
    return name
end

local function Collect(button, name)
    local rec = Remember(button, name)
    if not rec then return false end
    Watch(button)
    held[button] = rec
    if not Hold(button) then
        Release(button)
        return false
    end
    NoDragging(button, rec)
    return true
end

-- Every button back where it was. The bar, empty then, closes.
local function ReleaseAll()
    for button in pairs(held) do Release(button) end
    Layout()
end

local function Scan()
    if not M:Collecting() then
        ReleaseAll()
        return
    end
    local library = Library()
    -- a button LibDBIcon makes later is picked up when it is made
    if library and library ~= libraryHeard and type(library.RegisterCallback) == "function" then
        if pcall(library.RegisterCallback, M, D.libraryEvent, function() M:ScanSoon(0) end) then libraryHeard = library end
    end
    Check()
    local fromLibrary = LibraryButtons(library)
    for _, parentName in ipairs(D.parents) do
        local parent = _G[parentName]
        if type(parent) == "table" then
            for _, child in ipairs(Children(parent)) do
                local name = AddonButton(child, fromLibrary)
                if name then Collect(child, name) end
            end
        end
    end
    Layout()
end

-- Looks for buttons now: collects the new ones, and lets every button go when the collector is
-- not at work.
function M:Scan()
    Guarded(Scan)
end

-- The same after `delay` seconds; a scan that is already waiting is enough.
function M:ScanSoon(delay)
    if queued then return end
    if not (C_Timer and C_Timer.After) then return self:Scan() end
    queued = true
    C_Timer.After(delay or 0, function()
        queued = false
        M:Scan() -- (switched off meanwhile: a scan then only lets go)
    end)
end

-- A protected button can't be moved in combat. Whatever was left undone is done when it ends.
function WaitForCombat()
    ns:RegisterEvent(combat, "PLAYER_REGEN_ENABLED", function()
        ns:UnregisterEvent(combat, "PLAYER_REGEN_ENABLED")
        M:Scan()
    end)
end

-- The names of the buttons in the bar, in its order.
function M:Held()
    local names = {}
    for i, button in ipairs(slots) do names[i] = held[button] and held[button].name or "?" end
    return names
end

------------------------------------------------------------------------------------------------
-- The bar

local CloseBar -- forward declaration

local function MouseOver(frame)
    return frame and Ask(frame, "IsMouseOver") and true or false
end

local function OnBarUpdate(_, elapsed)
    elapsed = tonumber(elapsed) or 0
    sinceCheck = sinceCheck + elapsed
    if sinceCheck >= D.checkEvery then
        sinceCheck = 0
        if not M:Collecting() then return ReleaseAll() end -- another collector was switched on meanwhile
        Check()
    end
    if not D.autoClose or D.autoClose <= 0 then return end
    if MouseOver(bar) or MouseOver(turtle) then
        idle = 0
    else
        idle = idle + elapsed
        if idle >= D.autoClose then CloseBar() end
    end
end

local function CreateBar()
    -- the game's tooltip border and background
    local ok, f = pcall(CreateFrame, "Frame", "LittleTurtleMinimapBar", UIParent, "BackdropTemplate")
    if not ok or not f then f = CreateFrame("Frame", "LittleTurtleMinimapBar", UIParent) end
    if f.SetBackdrop then
        f:SetBackdrop({
            bgFile = "Interface\\Tooltips\\UI-Tooltip-Background",
            edgeFile = "Interface\\Tooltips\\UI-Tooltip-Border",
            tile = true, tileSize = 16, edgeSize = 16,
            insets = { left = 4, right = 4, top = 4, bottom = 4 },
        })
        if f.SetBackdropColor then f:SetBackdropColor(0, 0, 0, 0.85) end
    end
    f:SetFrameStrata(D.strata)
    f:SetClampedToScreen(true) -- the game keeps it on the screen
    f:EnableMouse(true)
    f:Hide()
    -- Escape closes it, like other Blizzard windows.
    if UISpecialFrames then
        table.insert(UISpecialFrames, "LittleTurtleMinimapBar")
    end
    f:SetScript("OnUpdate", function(self, elapsed) Guarded(OnBarUpdate, self, elapsed) end)
    return f
end

-- The bar opens towards the middle of the screen from wherever the turtle sits: its corner
-- nearest the screen's edge goes beside the turtle. It takes the minimap's scale, so the
-- buttons are the size they are on the rim.
local function Anchor()
    local x, y = turtle:GetCenter()
    local scale = turtle:GetEffectiveScale()
    local width, height, uiScale = UIParent:GetWidth(), UIParent:GetHeight(), UIParent:GetEffectiveScale()
    local right, top = true, true -- where the minimap is unless it was moved
    if x and y and scale and width and height and uiScale and uiScale > 0 then
        right = x * scale >= width * uiScale / 2
        top = y * scale >= height * uiScale / 2
        bar:SetScale(scale / uiScale)
    end
    local vertical = top and "TOP" or "BOTTOM"
    bar:ClearAllPoints()
    bar:SetPoint(vertical .. (right and "RIGHT" or "LEFT"), turtle, vertical .. (right and "LEFT" or "RIGHT"), right and -2 or 2, 0)
end

function CloseBar()
    if not bar or not bar:IsShown() then return end
    if Locked(bar) then
        WaitForCombat()
        return
    end
    bar:Hide()
end

local function OpenBar()
    Scan() -- buttons that came since the last look
    if #slots == 0 then
        M:Print("no addon buttons to show.")
        return
    end
    if Locked(bar) then
        M:Print("the bar can't be opened in combat right now. Try again afterwards.")
        return
    end
    Anchor()
    idle, sinceCheck = 0, 0
    bar:Show()
    bar:Raise()
end

-- The turtle's left-click.
function M:ToggleBar()
    if bar and bar:IsShown() then Guarded(CloseBar) else Guarded(OpenBar) end
end

function M:BarShown()
    return bar ~= nil and bar:IsShown() and true or false
end

------------------------------------------------------------------------------------------------
-- The turtle button

-- Where the turtle sits on the rim, in degrees. The party quest button's first place is next to it.
function M:Angle()
    return (self.db and tonumber(self.db.angle)) or DEFAULT_ANGLE
end

-- What the two clicks do, and how many buttons it holds.
local function ShowTooltip(self)
    if not GameTooltip then return end
    M:Scan() -- the count is right, and a collector that was switched on elsewhere is noticed
    GameTooltip:SetOwner(self, "ANCHOR_LEFT")
    GameTooltip:AddLine("LittleTurtle")
    local standing, other = M:Standing()
    if not standing then
        local count = #slots
        GameTooltip:AddLine(count == 0 and "Holds no addon buttons" or ("Holds %d addon button%s"):format(count, count == 1 and "" or "s"), 1, 1, 1)
        if count > 0 then
            GameTooltip:AddLine(M:BarShown() and "Left-click: hide them" or "Left-click: show them", 0.8, 0.8, 0.8)
        end
        GameTooltip:AddLine("Right-click: options", 0.8, 0.8, 0.8)
    else
        if standing == "other" then
            GameTooltip:AddLine("Minimap buttons: left to " .. other, 1, 1, 1)
        end
        GameTooltip:AddLine("Click: options", 0.8, 0.8, 0.8)
    end
    GameTooltip:AddLine("Drag: move the button", 0.8, 0.8, 0.8)
    GameTooltip:Show()
end

local function CreateTurtle()
    return ns:NewRimButton({
        name = "LittleTurtleMinimapButton",
        icon = ICON,
        angle = function() return M:Angle() end,
        moved = function(degrees) M.db.angle = degrees end,
        click = function(_, mouseButton)
            if mouseButton ~= "RightButton" and M:Collecting() then
                M:ToggleBar()
            else
                ns:OpenSettings()
            end
        end,
        tooltip = ShowTooltip,
    })
end

-- The turtle is there while "Turtle button on the minimap" is ticked, whether the collector is
-- on or off: its right-click opens the options either way.
local function UpdateTurtle()
    local wanted = M.db and M.db.button and Minimap ~= nil
    if not wanted then
        if turtle then turtle:Hide() end
        return
    end
    if not turtle then
        turtle = CreateTurtle()
        bar = CreateBar()
        turtle:Place()
    end
    turtle:Show()
end

------------------------------------------------------------------------------------------------
-- Lifecycle

function M:OnOptionChanged(key)
    if key == "button" then
        Guarded(UpdateTurtle)
        self:Scan() -- without the turtle nothing is collected: every button goes back
        ns:RefreshIntro()
    end
end

-- Its page in the help window (how the pages are written: Core\IntroWindow.lua).
ns:RegisterIntroPage({
    key = "buttons", order = 45,
    title = M.title,
    status = function()
        local standing, other = M:Standing()
        if not standing then return "applied", "On" end
        if standing == "other" then return "needs", "Left to " .. other end
        return "off", "Off"
    end,
    text = function()
        local standing, other = M:Standing()
        local lines = {}
        if not standing then
            lines[#lines + 1] = "- The turtle button on the minimap holds the other addons' minimap buttons."
            lines[#lines + 1] = "- Left-click it to show or hide them."
            lines[#lines + 1] = "- Right-click it to open the options."
            lines[#lines + 1] = "- Drag it to move it around the minimap."
            return table.concat(lines, "\n")
        end
        if standing == "other" then
            lines[#lines + 1] = "|cffffd100Left to " .. other .. ".|r"
            lines[#lines + 1] = "- " .. other .. " collects the minimap buttons, so LittleTurtle leaves them alone."
            lines[#lines + 1] = other == "OneForAll" and "- Switch its collector off to use LittleTurtle's." or "- Disable it to use LittleTurtle's."
        elseif standing == "hidden" then
            lines[#lines + 1] = "|cff999999Off.|r The turtle button is hidden. Show it in the options."
            lines[#lines + 1] = "- Every addon's button is on the minimap, where it was."
        else
            lines[#lines + 1] = "|cff999999Off.|r Switch it on in the options."
            lines[#lines + 1] = "- Every addon's button is on the minimap, where it was."
        end
        if M.db.button then lines[#lines + 1] = "- Right-click the turtle button to open the options." end
        return table.concat(lines, "\n")
    end,
})

local function ListHeld()
    local standing, other = M:Standing()
    if standing == "other" then
        M:Print("left to " .. other .. ".")
        return
    end
    M:Scan()
    local names = M:Held()
    if #names == 0 then
        M:Print("no addon buttons held.")
        return
    end
    M:Print(("%d addon button%s held:"):format(#names, #names == 1 and "" or "s"))
    for _, name in ipairs(names) do print("   " .. name) end
end

-- The turtle does not wait for the module to be switched on: it is made at login, also while
-- the collector is off. The angle of the one minimap button LittleTurtle had before (Party quest
-- sharing kept it) is the turtle's: that button was the turtle.
local atLogin = {}
function M:OnInitialize()
    local sharing = ns.db.modules.PartyQuests
    if type(sharing) == "table" and sharing.minimapAngle ~= nil then
        if self.db.angle == nil and type(sharing.minimapAngle) == "number" then self.db.angle = sharing.minimapAngle end
        sharing.minimapAngle = nil
    end
    -- A saved angle that is exactly the old default was not chosen by dragging (a drag saves
    -- where the mouse was, to many decimals): it follows the default to its new place.
    if tonumber(self.db.angle) == OLD_DEFAULT_ANGLE then self.db.angle = nil end
    ns:RegisterEvent(atLogin, "PLAYER_LOGIN", function()
        ns:UnregisterEvent(atLogin, "PLAYER_LOGIN")
        Guarded(UpdateTurtle)
    end)
end

function M:OnEnable()
    Guarded(UpdateTurtle)
    ns:RegisterCommand("buttons", ListHeld, "list the minimap buttons the turtle button holds")
    -- an addon that loads later may bring a button
    self:RegisterEvent("ADDON_LOADED", function() M:ScanSoon(D.addonDelay) end)
    self:Scan()
    if C_Timer and C_Timer.After then
        for _, delay in ipairs(D.scanDelays) do
            C_Timer.After(delay, function() M:Scan() end)
        end
    end
    ns:RefreshIntro()
end

function M:OnDisable()
    ns:UnregisterCommand("buttons")
    self:Scan() -- not collecting any more: every button goes back, the bar closes
    ns:RefreshIntro()
end
