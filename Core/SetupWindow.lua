-- LittleTurtle: the setup window. A short step-by-step flow in a standard Blizzard-style frame.
-- Opens once on first login and any time with /lt setup.
--
-- Each step gets a page with a checkbox (ticked by default). Paging changes nothing; the last
-- page lists the choices and one "Apply selected" click runs the ticked steps in order.
--
-- Modules add a step with:
--   ns:RegisterSetupStep({
--       key = "layout", order = 1,
--       title = "Interface layout",
--       text = "What this step does, in a sentence or two.",
--       label = "Use the LittleTurtle layout",   -- the checkbox text
--       apply = function() return true end,   -- return true when it worked
--
--       -- Optional: the step's own controls, shown on its page between the text and the checkbox.
--       controlsHeight = 100,                  -- the room they need
--       build = function(parent) end,          -- called once; create the controls as children of `parent`
--       refresh = function(parent) end,        -- called each time the page is shown
--       open = function() end,                 -- called each time the setup window opens
--   })
local _, ns = ...

ns.setupSteps = {} -- by key

function ns:RegisterSetupStep(step)
    self.setupSteps[step.key] = step
end

function ns:UnregisterSetupStep(key)
    self.setupSteps[key] = nil
end

local WIDTH, HEIGHT = 440, 450
local GREEN, RED, GREY = "|cff40ff40", "|cffff4040", "|cff999999"

local frame          -- built on first use
local pages          -- welcome, one per step, finish
local pageIndex = 1
local checked = {}   -- checked[key] = true when the step's box is ticked
local containers = {} -- containers[key] = the frame holding that step's own controls
local results = {}   -- results[key] = "applied" | "skipped" | "failed"
local done = false   -- true once "Apply selected" has run

local function BuildPages()
    local steps = {}
    for _, step in pairs(ns.setupSteps) do
        steps[#steps + 1] = step
    end
    table.sort(steps, function(a, b) return (a.order or 99) < (b.order or 99) end)

    pages = { { kind = "welcome" } }
    for _, step in ipairs(steps) do
        pages[#pages + 1] = { kind = "step", step = step }
    end
    pages[#pages + 1] = { kind = "finish" }
    return #steps
end

local function Steps()
    local steps = {}
    for i = 2, #pages - 1 do
        steps[#steps + 1] = pages[i].step
    end
    return steps
end

local function MakeButton(parent, width)
    local button = CreateFrame("Button", nil, parent, "UIPanelButtonTemplate")
    button:SetSize(width, 24)
    return button
end

local function CreateWindow()
    -- Standard Blizzard window with a title bar, close button and inset.
    local ok, f = pcall(CreateFrame, "Frame", "LittleTurtleSetupFrame", UIParent, "BasicFrameTemplateWithInset")
    if not ok or not f then
        f = CreateFrame("Frame", "LittleTurtleSetupFrame", UIParent, "BackdropTemplate")
        if f.SetBackdrop then
            f:SetBackdrop({
                bgFile = "Interface\\DialogFrame\\UI-DialogBox-Background",
                edgeFile = "Interface\\DialogFrame\\UI-DialogBox-Border",
                tile = true, tileSize = 32, edgeSize = 32,
                insets = { left = 11, right = 12, top = 12, bottom = 11 },
            })
        end
    end
    f:SetSize(WIDTH, HEIGHT)
    f:SetPoint("CENTER", 0, 60)
    f:SetFrameStrata("DIALOG")
    f:SetMovable(true)
    f:EnableMouse(true)
    f:SetClampedToScreen(true)
    f:RegisterForDrag("LeftButton")
    f:SetScript("OnDragStart", f.StartMoving)
    f:SetScript("OnDragStop", f.StopMovingOrSizing)
    f:Hide()

    local titleText = f.TitleText or (f.TitleContainer and f.TitleContainer.TitleText)
    if not titleText then
        titleText = f:CreateFontString(nil, "OVERLAY", "GameFontNormal")
        titleText:SetPoint("TOP", 0, -6)
    end
    titleText:SetText("LittleTurtle Setup")

    -- Escape closes it, like other Blizzard windows.
    if UISpecialFrames then
        table.insert(UISpecialFrames, "LittleTurtleSetupFrame")
    end

    f.icon = f:CreateTexture(nil, "ARTWORK")
    f.icon:SetSize(40, 40)
    f.icon:SetPoint("TOPLEFT", 22, -40)
    f.icon:SetTexture("Interface\\AddOns\\LittleTurtle\\Media\\Logo")

    f.heading = f:CreateFontString(nil, "ARTWORK", "GameFontNormalLarge")
    f.heading:SetPoint("TOPLEFT", f.icon, "TOPRIGHT", 12, -2)
    f.heading:SetPoint("RIGHT", f, "RIGHT", -22, 0)
    f.heading:SetJustifyH("LEFT")

    f.progress = f:CreateFontString(nil, "ARTWORK", "GameFontDisableSmall")
    f.progress:SetPoint("TOPLEFT", f.heading, "BOTTOMLEFT", 0, -4)

    f.body = f:CreateFontString(nil, "ARTWORK", "GameFontHighlight")
    f.body:SetPoint("TOPLEFT", f.icon, "BOTTOMLEFT", 0, -16)
    f.body:SetPoint("RIGHT", f, "RIGHT", -22, 0)
    f.body:SetJustifyH("LEFT")
    f.body:SetJustifyV("TOP")
    f.body:SetSpacing(3)

    f.status = f:CreateFontString(nil, "ARTWORK", "GameFontHighlight")
    f.status:SetPoint("BOTTOMLEFT", 22, 48)
    f.status:SetPoint("RIGHT", f, "RIGHT", -22, 0)
    f.status:SetJustifyH("LEFT")

    -- The step's checkbox: the game's standard check button, with its label to the right.
    local okCheck, check = pcall(CreateFrame, "CheckButton", "LittleTurtleSetupCheck", f, "UICheckButtonTemplate")
    if not okCheck or not check then
        check = CreateFrame("CheckButton", "LittleTurtleSetupCheck", f)
        check:SetNormalTexture("Interface\\Buttons\\UI-CheckBox-Up")
        check:SetPushedTexture("Interface\\Buttons\\UI-CheckBox-Down")
        check:SetHighlightTexture("Interface\\Buttons\\UI-CheckBox-Highlight", "ADD")
        check:SetCheckedTexture("Interface\\Buttons\\UI-CheckBox-Check")
    end
    check:SetSize(26, 26)
    check:SetPoint("BOTTOMLEFT", 18, 44)
    local label = check.Text or check.text
    if not label then
        label = check:CreateFontString(nil, "ARTWORK", "GameFontHighlight")
        label:SetPoint("LEFT", check, "RIGHT", 2, 1)
    end
    label:SetFontObject("GameFontHighlight")
    check.label = label
    check:Hide()
    f.check = check

    f.back = MakeButton(f, 80)
    f.back:SetPoint("BOTTOMLEFT", 16, 14)
    f.back:SetText("Back")

    f.primary = MakeButton(f, 110)
    f.primary:SetPoint("BOTTOMRIGHT", -16, 14)

    f.secondary = MakeButton(f, 90)
    f.secondary:SetPoint("RIGHT", f.primary, "LEFT", -6, 0)

    -- Addons may not reload the interface themselves on Forever, so reloading goes through a
    -- secure button that runs /reload. It sits on the frame at the primary button's spot (a secure
    -- button cannot be anchored to an ordinary one) and is only shown on the last page.
    local okReload, reload = pcall(CreateFrame, "Button", "LittleTurtleSetupReload", f, "UIPanelButtonTemplate, SecureActionButtonTemplate")
    if okReload and reload then
        reload:SetSize(110, 24)
        reload:SetPoint("BOTTOMRIGHT", f, "BOTTOMRIGHT", -16, 14)
        reload:SetText("Reload UI")
        reload:RegisterForClicks("AnyUp", "AnyDown")
        reload:SetAttribute("type", "macro")
        reload:SetAttribute("macrotext", "/reload")
        reload:Hide()
        f.reload = reload
    end

    return f
end

-- A step's own controls live in a frame above the checkbox; it is built the first time the
-- step's page is shown.
local function StepControls(step)
    if not step.build then return nil end
    local container = containers[step.key]
    if not container then
        container = CreateFrame("Frame", nil, frame)
        container:SetPoint("BOTTOMLEFT", frame, "BOTTOMLEFT", 22, 76)
        container:SetPoint("BOTTOMRIGHT", frame, "BOTTOMRIGHT", -22, 76)
        container:SetHeight(step.controlsHeight or 100)
        containers[step.key] = container
        step.build(container)
    end
    return container
end

local Render -- forward declaration

local function InCombat()
    return InCombatLockdown and InCombatLockdown()
end

local function GoTo(index)
    -- The secure reload button can't be hidden in combat, so stay on the last page until it ends.
    if frame.reload and frame.reload:IsShown() and InCombat() then return end
    pageIndex = math.max(1, math.min(index, #pages))
    Render()
end

local function StatusLine(result)
    if result == "applied" then
        return GREEN .. "Applied.|r"
    elseif result == "failed" then
        return RED .. "Couldn't apply. The reason is in your chat window.|r"
    elseif result == "skipped" then
        return GREY .. "Skipped.|r"
    end
    return ""
end

local function AnyChecked()
    for _, step in ipairs(Steps()) do
        if checked[step.key] then return true end
    end
    return false
end

-- The one place anything is changed: runs the ticked steps in order.
local function ApplySelected()
    if InCombat() then
        frame.status:SetText(RED .. "You're in combat. Click Apply selected again when it ends.|r")
        return
    end
    for _, step in ipairs(Steps()) do
        if checked[step.key] then
            local ok, worked = pcall(step.apply)
            if not ok then ns:Print(step.title .. ": " .. tostring(worked)) end
            results[step.key] = (ok and worked) and "applied" or "failed"
        else
            results[step.key] = "skipped"
        end
    end
    done = true
    Render()
end

function Render()
    local page = pages[pageIndex]
    local stepCount = #pages - 2
    local f = frame

    f.back:SetShown(pageIndex > 1 and not done)
    f.check:Hide()
    for _, container in pairs(containers) do
        container:Hide()
    end
    f.primary:Show()
    if f.reload and f.reload:IsShown() and not InCombat() then f.reload:Hide() end
    f.status:SetText("")
    f.progress:SetText("")

    if page.kind == "welcome" then
        f.heading:SetText("Welcome to LittleTurtle")
        if stepCount == 0 then
            f.body:SetText("There is nothing to set up right now because the setup modules are switched off. Turn them on with /lt list and /lt enable, then open this window again with /lt setup.")
            f.primary:SetText("Close")
            f.primary:SetScript("OnClick", function() f:Hide() end)
            f.secondary:Hide()
        else
            f.body:SetText(("LittleTurtle gives you a better starting setup than the game's defaults. The next %d pages each show one change with a checkbox: untick anything you don't want. Nothing changes until you click Apply selected on the last page.\n\nYou can open this window again at any time with /lt setup."):format(stepCount))
            f.primary:SetText("Start")
            f.primary:SetScript("OnClick", function() GoTo(2) end)
            f.secondary:Show()
            f.secondary:SetText("Not now")
            f.secondary:SetScript("OnClick", function() f:Hide() end)
        end

    elseif page.kind == "step" then
        local step = page.step
        f.heading:SetText(step.title)
        f.progress:SetText(("Step %d of %d"):format(pageIndex - 1, stepCount))
        f.body:SetText(step.text)
        f.check.label:SetText(step.label or ("Include: " .. step.title))
        -- Let the label be clicked too, like the game's own options.
        f.check:SetHitRectInsets(0, -((f.check.label:GetStringWidth() or 0) + 4), 0, 0)
        f.check:SetChecked(checked[step.key])
        f.check:Show()
        local controls = StepControls(step)
        if controls then
            if step.refresh then step.refresh(controls) end
            controls:Show()
        end
        f.primary:SetText("Next")
        f.primary:SetScript("OnClick", function() GoTo(pageIndex + 1) end)
        f.secondary:Hide()

    elseif not done then -- last page: review the choices, then one click applies them
        f.heading:SetText("Ready to apply")
        local lines = {}
        for _, step in ipairs(Steps()) do
            lines[#lines + 1] = step.title .. ": " .. (checked[step.key] and (GREEN .. "will be applied|r") or (GREY .. "skipped|r"))
        end
        if AnyChecked() then
            lines[#lines + 1] = "\nNothing has changed yet. Click Apply selected to make these changes, or go Back to change your choices."
            f.primary:SetText("Apply selected")
            f.primary:SetScript("OnClick", ApplySelected)
        else
            lines[#lines + 1] = "\nEvery step is unticked, so nothing will change."
            f.primary:SetText("Close")
            f.primary:SetScript("OnClick", function() f:Hide() end)
        end
        f.body:SetText(table.concat(lines, "\n"))
        f.secondary:Hide()

    else -- applied: show what happened
        f.heading:SetText("All done")
        local lines, anyApplied = {}, false
        for _, step in ipairs(Steps()) do
            local result = results[step.key] or "skipped"
            if result == "applied" then anyApplied = true end
            lines[#lines + 1] = step.title .. ": " .. StatusLine(result)
        end
        local canReload = anyApplied and f.reload and not InCombat()
        if canReload then
            lines[#lines + 1] = "\nReload the interface so everything takes effect."
        elseif anyApplied then
            lines[#lines + 1] = "\nType /reload so everything takes effect."
        end
        f.body:SetText(table.concat(lines, "\n"))
        if canReload then
            f.primary:Hide()
            f.reload:Show()
        else
            f.primary:SetText("Close")
            f.primary:SetScript("OnClick", function() f:Hide() end)
        end
        f.secondary:SetShown(canReload)
        f.secondary:SetText("Close")
        f.secondary:SetScript("OnClick", function() f:Hide() end)
    end
end

function ns:ShowSetup()
    if not frame then
        frame = CreateWindow()
        frame.back:SetScript("OnClick", function() GoTo(pageIndex - 1) end)
        frame.check:SetScript("OnClick", function(button)
            local page = pages[pageIndex]
            if not page.step then return end
            local on = button:GetChecked() and true or false
            checked[page.step.key] = on
            if PlaySound and SOUNDKIT then
                PlaySound(on and SOUNDKIT.IG_MAINMENU_OPTION_CHECKBOX_ON or SOUNDKIT.IG_MAINMENU_OPTION_CHECKBOX_OFF)
            end
        end)
    end
    BuildPages()
    checked, results, done = {}, {}, false
    for _, step in ipairs(Steps()) do
        checked[step.key] = true -- the recommended setup, so every box starts ticked
        if step.open then step.open() end
    end
    pageIndex = 1
    Render()
    frame:Show()
    if self.db then self.db.setupShown = true end
end

-- Called at login: opens the window the first time LittleTurtle runs on this account.
function ns:ShowSetupOnFirstRun()
    if not self.db or self.db.setupShown then return end
    local function open()
        if InCombatLockdown and InCombatLockdown() then return end -- try again next login
        ns:ShowSetup()
    end
    if C_Timer and C_Timer.After then
        C_Timer.After(3, open) -- let the loading screen finish first
    else
        open()
    end
end
