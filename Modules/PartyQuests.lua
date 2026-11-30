-- LittleTurtle module: leveling with friends. While party sharing is on and you are in a party,
-- every quest you accept is offered to the party with one click.
--
-- Why one click and not fully automatic: on Forever the game only lets an addon share a quest
-- directly from a mouse click, never from an event or a timer, and never in combat. So accepted
-- quests are queued and a small "Share" button appears; each click shares one quest.
--
-- Minimap button: left-click toggles party sharing, Shift-click queues every shareable quest in
-- your log, right-click opens the options. Commands: /lt party, /lt share.
local _, ns = ...

local M = ns:NewModule("PartyQuests", {
    title = "Party quest sharing",
    desc = "Leveling with friends: offers each quest you accept to your party with one click.",
    defaultEnabled = true,
    options = {
        { key = "active", name = "Share quests while in a party", tooltip = "Queue every quest you accept for sharing while you are in a party. Also toggled by left-clicking the minimap button.", default = true },
        { key = "minimap", name = "Minimap button", tooltip = "Show the LittleTurtle button on the minimap.", default = true },
    },
})

local ICON = "Interface\\Icons\\Ability_Hunter_Pet_Turtle"
local PENDING_LIFETIME = 300 -- seconds a queued quest waits for a click before it is dropped

local pending = {} -- { { id = questID, at = time }, ... } oldest first
local prompt, minimapButton

------------------------------------------------------------------------------------------------
-- Helpers

local function Now()
    return (GetTime and GetTime()) or 0
end

local function InParty()
    return IsInGroup and IsInGroup() and not (IsInRaid and IsInRaid())
end

local function QuestTitle(questID)
    local title = C_QuestLog and C_QuestLog.GetTitleForQuestID and C_QuestLog.GetTitleForQuestID(questID)
    return title or ("Quest " .. tostring(questID))
end

local function IsShareable(questID)
    if not (C_QuestLog and C_QuestLog.IsPushableQuest) then return true end
    local ok, pushable = pcall(C_QuestLog.IsPushableQuest, questID)
    return not ok or pushable == true
end

-- True when at least one party member does not have the quest (or we cannot tell).
local function SomeoneNeeds(questID)
    if not (C_QuestLog and C_QuestLog.IsUnitOnQuest and GetNumSubgroupMembers) then return true end
    local members = GetNumSubgroupMembers()
    if not members or members == 0 then return true end
    for i = 1, members do
        local ok, onQuest = pcall(C_QuestLog.IsUnitOnQuest, "party" .. i, questID)
        if not ok or onQuest ~= true then return true end
    end
    return false
end

local function IsQueued(questID)
    for _, entry in ipairs(pending) do
        if entry.id == questID then return true end
    end
    return false
end

------------------------------------------------------------------------------------------------
-- The share prompt: a standard button near the top of the screen

local UpdatePrompt -- forward declaration

local function DropStale()
    local now = Now()
    for i = #pending, 1, -1 do
        if now - pending[i].at > PENDING_LIFETIME then table.remove(pending, i) end
    end
end

-- Runs straight from the button click, which is what the game requires for sharing.
local function ShareNext()
    DropStale()
    local entry = pending[1]
    if not entry then UpdatePrompt() return end
    if InCombatLockdown and InCombatLockdown() then
        M:Print("quests can't be shared in combat. Click again afterwards.")
        return
    end
    if not InParty() then
        pending = {}
        UpdatePrompt()
        return
    end
    table.remove(pending, 1)
    if QuestLogPushQuest and C_QuestLog and C_QuestLog.SetSelectedQuest then
        local previous = C_QuestLog.GetSelectedQuest and C_QuestLog.GetSelectedQuest()
        C_QuestLog.SetSelectedQuest(entry.id)
        QuestLogPushQuest()
        if previous and previous ~= 0 then C_QuestLog.SetSelectedQuest(previous) end
        M:Print("shared " .. QuestTitle(entry.id) .. ".")
    else
        M:Print("quest sharing is not available on this client.")
    end
    UpdatePrompt()
end

local function CreatePrompt()
    local f = CreateFrame("Frame", "LittleTurtleSharePrompt", UIParent)
    f:SetSize(300, 28)
    f:SetPoint("TOP", UIParent, "TOP", 0, -150)
    f:SetFrameStrata("HIGH")
    f:Hide()

    f.button = CreateFrame("Button", nil, f, "UIPanelButtonTemplate")
    f.button:SetSize(270, 26)
    f.button:SetPoint("LEFT", 0, 0)
    f.button:SetScript("OnClick", ShareNext)

    f.close = CreateFrame("Button", nil, f, "UIPanelCloseButton")
    f.close:SetSize(26, 26)
    f.close:SetPoint("LEFT", f.button, "RIGHT", 2, 0)
    f.close:SetScript("OnClick", function()
        pending = {}
        UpdatePrompt()
    end)
    return f
end

function UpdatePrompt()
    DropStale()
    if #pending == 0 then
        if prompt then prompt:Hide() end
        return
    end
    if not prompt then prompt = CreatePrompt() end
    local label = "Share: " .. QuestTitle(pending[1].id)
    if #pending > 1 then
        label = label .. (" (+%d more)"):format(#pending - 1)
    end
    prompt.button:SetText(label)
    prompt:Show()
end

local function Queue(questID)
    if IsQueued(questID) then return false end
    pending[#pending + 1] = { id = questID, at = Now() }
    return true
end

------------------------------------------------------------------------------------------------
-- Queueing

function M:OnQuestAccepted(_, ...)
    if not self.db.active or not InParty() then return end
    -- Mainline sends (questID); older clients send (questLogIndex, questID).
    local questID = select("#", ...) >= 2 and select(2, ...) or (...)
    if type(questID) ~= "number" then return end
    if not IsShareable(questID) or not SomeoneNeeds(questID) then return end
    if Queue(questID) then UpdatePrompt() end
end

-- Queues every quest in the log that can be shared and that someone in the party lacks.
function M:QueueAll()
    if not InParty() then
        self:Print("you are not in a party.")
        return 0
    end
    local added = 0
    local count = (C_QuestLog and C_QuestLog.GetNumQuestLogEntries and C_QuestLog.GetNumQuestLogEntries()) or 0
    for index = 1, count do
        local info = C_QuestLog.GetInfo(index)
        if info and not info.isHeader and not info.isHidden and info.questID
                and IsShareable(info.questID) and SomeoneNeeds(info.questID) then
            if Queue(info.questID) then added = added + 1 end
        end
    end
    UpdatePrompt()
    if #pending == 0 then
        self:Print("nothing to share: your party already has every quest you can share.")
    else
        self:Print(("%d quest%s ready. Click the Share button once for each."):format(#pending, #pending == 1 and "" or "s"))
    end
    return added
end

function M:OnGroupChanged()
    if not InParty() and #pending > 0 then
        pending = {}
        UpdatePrompt()
    end
end

------------------------------------------------------------------------------------------------
-- Toggle

local UpdateMinimapButton -- forward declaration

function M:SetActive(active)
    self.db.active = not not active
    if not self.db.active then
        pending = {}
        UpdatePrompt()
    end
    UpdateMinimapButton()
    self:Print("party quest sharing " .. (self.db.active and "on." or "off."))
end

------------------------------------------------------------------------------------------------
-- Minimap button (standard round button, same size and border as other addons' buttons)

local function PlaceMinimapButton()
    local angle = math.rad(M.db.minimapAngle or 215)
    local radius = ((Minimap and Minimap.GetWidth and Minimap:GetWidth()) or 140) / 2 + 5
    minimapButton:ClearAllPoints()
    minimapButton:SetPoint("CENTER", Minimap, "CENTER", math.cos(angle) * radius, math.sin(angle) * radius)
end

local function ShowTooltip(self)
    if not GameTooltip then return end
    GameTooltip:SetOwner(self, "ANCHOR_LEFT")
    GameTooltip:AddLine("LittleTurtle")
    GameTooltip:AddLine("Party quest sharing: " .. (M.db.active and "|cff40ff40on|r" or "|cffff4040off|r"), 1, 1, 1)
    GameTooltip:AddLine("Left-click: turn sharing on or off", 0.8, 0.8, 0.8)
    GameTooltip:AddLine("Shift-click: offer all my quests to the party", 0.8, 0.8, 0.8)
    GameTooltip:AddLine("Right-click: options", 0.8, 0.8, 0.8)
    GameTooltip:AddLine("Drag: move this button", 0.8, 0.8, 0.8)
    GameTooltip:Show()
end

local function CreateMinimapButton()
    local b = CreateFrame("Button", "LittleTurtleMinimapButton", Minimap)
    b:SetSize(31, 31)
    b:SetFrameStrata("MEDIUM")
    b:SetFrameLevel(8)
    b:RegisterForClicks("LeftButtonUp", "RightButtonUp")
    b:RegisterForDrag("LeftButton")
    b:SetHighlightTexture("Interface\\Minimap\\UI-Minimap-ZoomButton-Highlight")

    local background = b:CreateTexture(nil, "BACKGROUND")
    background:SetSize(20, 20)
    background:SetTexture("Interface\\Minimap\\UI-Minimap-Background")
    background:SetPoint("TOPLEFT", 7, -5)

    b.icon = b:CreateTexture(nil, "ARTWORK")
    b.icon:SetSize(18, 18)
    b.icon:SetTexture(ICON)
    b.icon:SetTexCoord(0.05, 0.95, 0.05, 0.95)
    b.icon:SetPoint("TOPLEFT", 7, -6)

    local border = b:CreateTexture(nil, "OVERLAY")
    border:SetSize(53, 53)
    border:SetTexture("Interface\\Minimap\\MiniMap-TrackingBorder")
    border:SetPoint("TOPLEFT")

    b:SetScript("OnClick", function(_, mouseButton)
        if mouseButton == "RightButton" then
            ns:OpenSettings()
        elseif IsShiftKeyDown and IsShiftKeyDown() then
            M:QueueAll()
        else
            M:SetActive(not M.db.active)
        end
    end)
    b:SetScript("OnEnter", ShowTooltip)
    b:SetScript("OnLeave", function() if GameTooltip then GameTooltip:Hide() end end)

    -- Dragging moves the button around the edge of the minimap.
    b:SetScript("OnDragStart", function(self)
        self:SetScript("OnUpdate", function()
            local mx, my = Minimap:GetCenter()
            local cx, cy = GetCursorPosition()
            local scale = Minimap:GetEffectiveScale()
            M.db.minimapAngle = math.deg(math.atan2(cy / scale - my, cx / scale - mx))
            PlaceMinimapButton()
        end)
    end)
    b:SetScript("OnDragStop", function(self) self:SetScript("OnUpdate", nil) end)
    return b
end

function UpdateMinimapButton()
    local wanted = M.enabled and M.db.minimap and Minimap ~= nil
    if not wanted then
        if minimapButton then minimapButton:Hide() end
        return
    end
    if not minimapButton then minimapButton = CreateMinimapButton() end
    PlaceMinimapButton()
    if minimapButton.icon.SetDesaturated then
        minimapButton.icon:SetDesaturated(not M.db.active)
    end
    minimapButton:Show()
end

------------------------------------------------------------------------------------------------
-- Lifecycle

function M:OnOptionChanged(key, value)
    if key == "minimap" then
        UpdateMinimapButton()
    elseif key == "active" then
        if not value then
            pending = {}
            UpdatePrompt()
        end
        UpdateMinimapButton()
    end
end

function M:OnEnable()
    self:RegisterEvent("QUEST_ACCEPTED", "OnQuestAccepted")
    self:RegisterEvent("GROUP_ROSTER_UPDATE", "OnGroupChanged")
    ns:RegisterCommand("party", function() M:SetActive(not M.db.active) end, "turn party quest sharing on or off")
    ns:RegisterCommand("share", function() M:QueueAll() end, "offer all my quests to the party")
    UpdateMinimapButton()
end

function M:OnDisable()
    ns:UnregisterCommand("party")
    ns:UnregisterCommand("share")
    pending = {}
    UpdatePrompt()
    UpdateMinimapButton()
end
