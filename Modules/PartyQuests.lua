-- LittleTurtle module: leveling with friends. While party sharing is on and you are in a party,
-- every quest you accept is offered to the party with one click.
--
-- Why one click and not fully automatic: on Forever the game only lets an addon share a quest
-- directly from a mouse click, never from an event or a timer, and never in combat. So accepted
-- quests are queued and a small "Share" button appears; each click shares one quest.
--
-- Sharing is the module's own switch: "Share quests with my party" in the options, and the
-- right-click on its minimap button (the owner, 2026-12-01: "the minimap button for party quest
-- sharing should toggle whether it's active on right click"). Both write the same saved value,
-- which is one for the account like every module's.
-- Its minimap button wears the game's yellow quest question mark (the owner, 2026-12-01: "the
-- party quest icon should be the yellow question mark"). Left-click offers your quests to the
-- party (shares the next waiting quest, or queues the shareable quests in your log), right-click
-- switches sharing on or off. Which quests: those for the area you are in, unless "Only quests
-- for this area" is unticked (the owner, 2026-12-01: "lets also make the quest sharing limited
-- to the current area too"; a full log of 28 quests across many zones floods the party). The
-- Share button for a quest you have just accepted is not limited. While it is off the button stays, dimmed, and a left-click only
-- says so; "Minimap button" in the options hides the button itself. Command: /lt share.
-- It is an ordinary minimap button: the Minimap buttons module collects it behind the turtle
-- button like any other addon's, and with that module off it sits on the minimap's rim. (Until
-- 2026-12-01 it was the turtle itself; the turtle is now Modules\MinimapButtons.lua.)
local _, ns = ...

local M = ns:NewModule("PartyQuests", {
    title = "Party quest sharing",
    label = "Share quests with my party",
    desc = "Offers the quests you accept to your party with one click. Right-clicking its question mark button switches it on or off too.",
    defaultEnabled = true,
    options = {
        { key = "active", name = "Share button on new quests", tooltip = "In a party, show a Share button for each quest you accept. Off: only the question mark button and /lt share offer quests.", default = true },
        { key = "area", name = "Only quests for this area", tooltip = "The question mark button and /lt share offer only the quests for the area you are in. Off: all your quests.", default = true },
        { key = "minimap", name = "Question mark button", tooltip = "Shows the yellow question mark button on the minimap. It stays, dimmed, while sharing is off.", default = true },
    },
})

-- The game's own yellow quest question mark, the one a quest giver shows for a quest that is
-- ready to hand in. The game's code on Forever uses this file itself (QuestUtil.GetQuestIconActive).
local ICON = "Interface\\GossipFrame\\ActiveQuestIcon"
-- The same question mark as the game draws it on the map, which is larger art: used beside the
-- title of the help window's page where the client has it (the file above is 16 pixels).
local ICON_ATLAS = "QuestTurnin"
-- Its first place on the rim, in degrees from the turtle button: clockwise of it, far enough
-- that the two sit either side of the minimap's bottom left corner, which the game keeps for its
-- Group Finder eye (the turtle's default is 247, this is then 203; Modules\MinimapButtons.lua).
local ANGLE_FROM_TURTLE = -44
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

------------------------------------------------------------------------------------------------
-- The area the player is in, and which quests are for it
--
-- Two things say that a quest is for this area, and either is enough:
--   its header in the quest log, which is the zone the quest is filed under, is the name of
--     the zone the player is in (the game's zone text, or the name of the map the player is on
--     or of a zone above it: a city or a cave inside a zone counts as that zone too);
--   the game says the quest has something to do on the map the player is on, or on a zone
--     above it (C_QuestLog.GetQuestsOnMap): a quest that is filed under another zone and has
--     its objective here.
-- Class and profession quests are filed under their category, which is no zone: they are left
-- out, unless the game puts their objective on this map.
-- Where this client can't say where the player is, or which quests are where, every quest is
-- offered as before: better too many than an error or nothing.

local function Try(fn, ...)
    if type(fn) ~= "function" then return nil end
    local ok, a = pcall(fn, ...)
    if ok then return a end
end

-- The names the area goes by (lower case, as a set) and the maps it is on, innermost first.
local function Area()
    local names, maps = {}, {}
    local function Name(text)
        if type(text) == "string" and text ~= "" then names[text:lower()] = true end
    end
    Name(Try(GetRealZoneText))
    Name(Try(GetZoneText))
    if C_Map then
        local zone = (Enum and Enum.UIMapType and Enum.UIMapType.Zone) or 3
        local id = Try(C_Map.GetBestMapForUnit, "player")
        -- the map the player is on, then the maps above it while they are still zones (not the
        -- continent or the world)
        while type(id) == "number" and id > 0 and #maps < 6 do
            local info = Try(C_Map.GetMapInfo, id)
            info = type(info) == "table" and info or nil
            if #maps > 0 and not (info and type(info.mapType) == "number" and info.mapType >= zone) then break end
            maps[#maps + 1] = id
            if info then Name(info.name) end
            id = info and info.parentMapID
        end
    end
    return names, maps
end

-- The quests the game puts on these maps, as a set; nil when this client can't say.
local function QuestsOnMaps(maps)
    if not (C_QuestLog and type(C_QuestLog.GetQuestsOnMap) == "function") or #maps == 0 then return nil end
    local here, answered = {}, false
    for _, id in ipairs(maps) do
        local ok, list = pcall(C_QuestLog.GetQuestsOnMap, id)
        if ok then
            answered = true -- (the game returns nothing at all for a map without quests)
            if type(list) == "table" then
                for _, entry in ipairs(list) do
                    if type(entry) == "table" and type(entry.questID) == "number" then here[entry.questID] = true end
                end
            end
        end
    end
    return answered and here or nil
end

-- The quests in the log, each with the title of the header it is under: { { id, header }, ... }.
local function LogQuests()
    local quests, header, headers = {}, nil, 0
    local count = (C_QuestLog and C_QuestLog.GetNumQuestLogEntries and C_QuestLog.GetNumQuestLogEntries()) or 0
    for index = 1, count do
        local info = C_QuestLog.GetInfo(index)
        if info and info.isHeader then
            header = type(info.title) == "string" and info.title ~= "" and info.title:lower() or nil
            if header then headers = headers + 1 end -- (a header without a name tells nothing)
        elseif info and not info.isHidden and info.questID then
            quests[#quests + 1] = { id = info.questID, header = header }
        end
    end
    return quests, headers
end

-- The quests of the log that are for the area the player is in; the second value is false
-- when that can't be told on this client, and then they are all of them.
local function ForThisArea(quests, headers)
    local names, maps = Area()
    local here = QuestsOnMaps(maps)
    local byHeader = next(names) ~= nil and headers > 0
    if not (byHeader or here) then return quests, false end
    local mine = {}
    for _, quest in ipairs(quests) do
        if (byHeader and quest.header and names[quest.header]) or (here and here[quest.id]) then
            mine[#mine + 1] = quest
        end
    end
    return mine, true
end

-- Queues the quests in the log that can be shared and that someone in the party lacks: those
-- for the area the player is in, or all of them with "Only quests for this area" unticked.
function M:QueueAll()
    if not InParty() then
        self:Print("you are not in a party.")
        return 0
    end
    local quests, headers = LogQuests()
    local limited = false
    if self.db.area and #quests > 0 then
        local ok, mine, told = pcall(ForThisArea, quests, headers)
        if ok and told then
            quests, limited = mine, true
            if #quests == 0 and #pending == 0 then
                self:Print("none of your quests are for this area.")
                return 0
            end
        end
    end
    local added = 0
    for _, quest in ipairs(quests) do
        if IsShareable(quest.id) and SomeoneNeeds(quest.id) then
            if Queue(quest.id) then added = added + 1 end
        end
    end
    UpdatePrompt()
    local area = limited and " for this area" or ""
    if #pending == 0 then
        self:Print(limited and "nothing to share: your party already has every quest for this area that you can share."
            or "nothing to share: your party already has every quest you can share.")
    else
        self:Print(("%d quest%s%s ready. Click the Share button once for each."):format(#pending, #pending == 1 and "" or "s", area))
    end
    return added
end

function M:OnGroupChanged()
    if not InParty() and #pending > 0 then
        pending = {}
        UpdatePrompt()
    end
end

local UpdateMinimapButton -- forward declaration

------------------------------------------------------------------------------------------------
-- Minimap button (the standard round button of Core\RimButton.lua, with the question mark)

-- Where it sits on the rim, in degrees: where the player dragged it, or beside the turtle button.
local function Angle()
    if type(M.db.buttonAngle) == "number" then return M.db.buttonAngle end
    local buttons = ns.modules.MinimapButtons
    return (buttons and buttons.Angle and buttons:Angle() or 247) + ANGLE_FROM_TURTLE
end

-- The state and what the two clicks do. While sharing is off a left-click does nothing, so only
-- the right-click is named.
local function ShowTooltip(self)
    if not GameTooltip then return end
    GameTooltip:SetOwner(self, "ANCHOR_LEFT")
    GameTooltip:AddLine("LittleTurtle")
    GameTooltip:AddLine(M.title .. ": " .. (M.enabled and "|cff40ff40On|r" or "|cff999999Off|r"), 1, 1, 1)
    if M.enabled then
        GameTooltip:AddLine(M.db.area and "Left-click: offer this area's quests" or "Left-click: offer all your quests", 0.8, 0.8, 0.8)
        GameTooltip:AddLine("Right-click: switch sharing off", 0.8, 0.8, 0.8)
    else
        GameTooltip:AddLine("Right-click: switch sharing on", 0.8, 0.8, 0.8)
    end
    GameTooltip:AddLine("Drag: move the button", 0.8, 0.8, 0.8)
    GameTooltip:Show()
end

-- For a left-click and /lt share while sharing is off.
local function SayOff()
    M:Print(M.db.minimap and "sharing is off. Right-click the question mark button to switch it on."
        or "sharing is off. Switch it on in the options (/lt).")
end

-- The right-click: the module's switch, the same one as "Share quests with my party" in the
-- options (an open options page follows: ns:SetModuleEnabled). One line in chat says where it
-- stands now.
function M:Toggle()
    ns:SetModuleEnabled(self, not self.enabled)
    self:Print(self.enabled and "switched on." or "switched off.")
end

-- The left-click and /lt share: offers the quests in the log, or shares the next one that waits.
-- `clicked` says that this runs straight from a mouse click, which the game requires for sharing.
function M:Offer(clicked)
    if not self.enabled then
        SayOff()
    elseif clicked and #pending > 0 then
        ShareNext()
    else
        self:QueueAll()
    end
end

local function CreateMinimapButton()
    return ns:NewRimButton({
        name = "LittleTurtlePartyQuestButton",
        icon = ICON,
        iconSize = 16,
        angle = Angle,
        moved = function(degrees) M.db.buttonAngle = degrees end,
        click = function(_, mouseButton)
            if mouseButton == "RightButton" then
                M:Toggle()
            else
                M:Offer(true) -- a click on this button counts as the click the game requires
            end
        end,
        tooltip = ShowTooltip,
    })
end

-- The button is there while "Minimap button" is ticked, whether sharing is on or off: it is
-- what switches sharing on again. Off, its icon is grey and dimmed, the way the game shows a
-- button that is not active.
function UpdateMinimapButton()
    local wanted = M.db and M.db.minimap and Minimap ~= nil
    if not wanted then
        if minimapButton then minimapButton:Hide() end
        return
    end
    local made = not minimapButton
    if made then
        minimapButton = CreateMinimapButton()
        minimapButton:Place()
    end
    local icon, dim = minimapButton.icon, M.enabled and 1 or 0.6
    if icon.SetDesaturated then icon:SetDesaturated(not M.enabled) end
    if icon.SetVertexColor then icon:SetVertexColor(dim, dim, dim) end
    minimapButton:Show()
    -- a new minimap button: the collector takes it at once, where it is at work
    local buttons = ns.modules.MinimapButtons
    if made and buttons and buttons.Scan then buttons:Scan() end
end

------------------------------------------------------------------------------------------------
-- Lifecycle

function M:OnOptionChanged(key, value)
    if key == "minimap" then
        UpdateMinimapButton()
    elseif key == "active" and not value then
        pending = {}
        UpdatePrompt()
    end
end

-- Its page in the help window (how the pages are written: Core\IntroWindow.lua). Why sharing a
-- quest takes a click is in the README.
ns:RegisterIntroPage({
    key = "party", order = 50,
    title = M.title,
    icon = ICON, iconAtlas = ICON_ATLAS, -- beside the page's title: about quests, not the turtle
    status = function()
        if M.enabled then return "applied", "On" end
        return "off", "Off"
    end,
    text = function()
        local lines = {}
        if not M.enabled then
            lines[#lines + 1] = "|cff999999Off.|r " .. (M.db.minimap and "Right-click the question mark button to switch it on." or "Switch it on in the options.")
            lines[#lines + 1] = ""
        end
        lines[#lines + 1] = M.db.active and "- In a party, accepting a quest shows a Share button. One click offers it to your group."
            or "- The Share button for accepted quests is switched off in the options."
        if M.db.minimap then
            local buttons = ns.modules.MinimapButtons
            lines[#lines + 1] = M.db.area and "- Left-click the yellow question mark button to offer the quests for the area you are in."
                or "- Left-click the yellow question mark button to offer all your quests."
            lines[#lines + 1] = "- Right-click it to switch sharing on or off."
            lines[#lines + 1] = buttons and buttons:Collecting() and "- It is with the other addon buttons, behind the turtle button."
                or "- It is on the minimap."
        else
            lines[#lines + 1] = M.db.area and "- /lt share offers the quests for the area you are in." or "- /lt share offers all your quests."
            lines[#lines + 1] = "- The question mark button is hidden. Show it in the options."
        end
        return table.concat(lines, "\n")
    end,
})

-- /lt share stays while sharing is off, and then says so, like the left-click.
ns:RegisterCommand("share", function() M:Offer(false) end, "offer my quests to the party (those for this area, or all: see the options)")

-- The minimap button does not wait for the module to be switched on: it is made at login, also
-- while sharing is off.
local atLogin = {}
function M:OnInitialize()
    ns:RegisterEvent(atLogin, "PLAYER_LOGIN", function()
        ns:UnregisterEvent(atLogin, "PLAYER_LOGIN")
        UpdateMinimapButton()
    end)
end

function M:OnEnable()
    self:RegisterEvent("QUEST_ACCEPTED", "OnQuestAccepted")
    self:RegisterEvent("GROUP_ROSTER_UPDATE", "OnGroupChanged")
    UpdateMinimapButton()
end

function M:OnDisable()
    pending = {}
    UpdatePrompt()
    UpdateMinimapButton()
end
