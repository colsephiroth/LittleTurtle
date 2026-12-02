-- LittleTurtle: a round button on the minimap's rim, the same size and ring as other addons'
-- minimap buttons. Dragging moves it around the rim. Two modules have one: Minimap buttons (the
-- turtle) and Party quest sharing (the yellow question mark).
--
--   local button = ns:NewRimButton({
--       name = "LittleTurtleMinimapButton",
--       icon = "Interface\\AddOns\\LittleTurtle\\Media\\LogoRound",
--       iconSize = 18,                                  -- optional
--       angle = function() return 247 end,              -- where it sits, in degrees (0 right, 90 up)
--       moved = function(degrees) end,                  -- a drag: keep the new angle
--       click = function(button, mouseButton) end,      -- "LeftButton" or "RightButton"
--       tooltip = function(button) end,                 -- fills and shows GameTooltip, where there is one
--   })
--   button:Place()                                      -- puts it on the rim at its angle
local _, ns = ...

local RING = "Interface\\Minimap\\MiniMap-TrackingBorder"
local DISC = "Interface\\Minimap\\UI-Minimap-Background"
local GLOW = "Interface\\Minimap\\UI-Minimap-ZoomButton-Highlight"

function ns:NewRimButton(info)
    local b = CreateFrame("Button", info.name, Minimap)
    b:SetSize(31, 31)
    b:SetFrameStrata("MEDIUM")
    b:SetFrameLevel(8)
    b:RegisterForClicks("LeftButtonUp", "RightButtonUp")
    b:RegisterForDrag("LeftButton")
    b:SetHighlightTexture(GLOW)

    local background = b:CreateTexture(nil, "BACKGROUND")
    background:SetSize(20, 20)
    background:SetTexture(DISC)
    background:SetPoint("TOPLEFT", 7, -5)

    local size = info.iconSize or 18
    b.icon = b:CreateTexture(nil, "ARTWORK")
    b.icon:SetSize(size, size)
    b.icon:SetTexture(info.icon)
    b.icon:SetPoint("CENTER", b, "TOPLEFT", 16, -15)

    local border = b:CreateTexture(nil, "OVERLAY")
    border:SetSize(53, 53)
    border:SetTexture(RING)
    border:SetPoint("TOPLEFT")

    function b:Place()
        local angle = math.rad(info.angle())
        local radius = ((Minimap and Minimap.GetWidth and Minimap:GetWidth()) or 140) / 2 + 5
        self:ClearAllPoints()
        self:SetPoint("CENTER", Minimap, "CENTER", math.cos(angle) * radius, math.sin(angle) * radius)
    end

    b:SetScript("OnClick", function(self, mouseButton)
        info.click(self, mouseButton)
        -- the tooltip that is up says how things stand now
        if GameTooltip and GameTooltip.IsOwned and GameTooltip:IsOwned(self) then info.tooltip(self) end
    end)
    b:SetScript("OnEnter", function(self) info.tooltip(self) end)
    b:SetScript("OnLeave", function() if GameTooltip then GameTooltip:Hide() end end)

    -- Dragging moves the button around the edge of the minimap.
    b:SetScript("OnDragStart", function(self)
        self:SetScript("OnUpdate", function()
            local mx, my = Minimap:GetCenter()
            local cx, cy = GetCursorPosition()
            local scale = Minimap:GetEffectiveScale()
            if not (mx and my and cx and cy and scale) then return end
            info.moved(math.deg(math.atan2(cy / scale - my, cx / scale - mx)))
            self:Place()
        end)
    end)
    b:SetScript("OnDragStop", function(self) self:SetScript("OnUpdate", nil) end)
    return b
end
