-- LittleTurtle: the tooltip at the mouse goes away at once.
--
-- The owner (2026-12-01): "look into reducing the tooltip fade out delay, feels like it stays
-- forever right now especially in combination with it appearing by the cursor". The bundled
-- OneForAll profile puts the tooltip at the mouse (its "Tooltip at the mouse"). The game still
-- fades it as it does in its corner: about a second of holding, then a second of fading, while
-- it follows the pointer. Of the ways out the owner chose: hide it at once, but only while it
-- is at the mouse. In the game's corner (in dungeons and battlegrounds with the bundled
-- profile, or with OneForAll's option off) the game's fade stays.
--
-- How: the game starts every fade with GameTooltip:FadeOut() (when the mouse leaves a unit or
-- an object in the world, and when it leaves a unit frame). A hook that runs after it hides the
-- tooltip, unless its first anchor is the game's corner (GameTooltipDefaultContainer, where
-- GameTooltip_SetDefaultAnchor puts it). There is no delay, and no shorter fade: the fade's
-- length is the game's alone.
--
-- The hook is put in once and stays; the module's switch is a flag it looks at, so off is the
-- game's behaviour again at once. It reads nothing of the tooltip but its anchor, touches no
-- other tooltip, and never raises an error: whatever goes wrong, the game's fade is what is left.
-- The research is in docs\notes\tooltip.md.
local _, ns = ...

local M = ns:NewModule("Tooltip", {
    title = "Tooltip",
    label = "Hide the mouse tooltip at once",
    desc = "When the tooltip is at your mouse, it goes away as soon as you point elsewhere. Off: it fades slowly, as the game does.",
    defaultEnabled = true,
    options = {
        { key = "hideHealthBar", name = "Hide the tooltip's health bar", default = true },
    },
})

local hooked = false -- the hook is in: it is never put in twice

-- True when the tooltip sits in the game's corner, or where that can't be told: the fade is
-- then left alone.
local function InCorner(tooltip)
    if type(tooltip.GetPoint) ~= "function" then return true end
    local _, relativeTo = tooltip:GetPoint(1)
    if relativeTo == nil then return false end -- at the pointer by the game's own anchor
    return relativeTo == GameTooltipDefaultContainer or relativeTo == SharedTooltipDefaultContainer
end

local function AfterFadeOut(tooltip)
    if not M.enabled or tooltip == nil or tooltip ~= GameTooltip then return end
    if type(tooltip.Hide) ~= "function" or InCorner(tooltip) then return end
    tooltip:Hide()
end

local function Install()
    if hooked then return end
    if type(hooksecurefunc) ~= "function" or type(GameTooltip) ~= "table" then return end
    if type(GameTooltip.FadeOut) ~= "function" then return end
    -- (pcall twice: around the hooking, and around every run of the hook)
    hooked = pcall(hooksecurefunc, GameTooltip, "FadeOut", function(tooltip)
        pcall(AfterFadeOut, tooltip)
    end)
end

-- On a client that lacks one of the pieces nothing is hooked, and the next switch-on looks again.
function M:OnEnable()
    Install()
    self:UpdateHealthBar()
end

function M:UpdateHealthBar()
    local bar = GameTooltipStatusBar or (GameTooltip and GameTooltip.StatusBar)
    if bar and type(bar.SetAlpha) == "function" then
        pcall(bar.SetAlpha, bar, self.enabled and self.db.hideHealthBar and 0 or 1)
    end
end

function M:OnOptionChanged(key)
    if key == "hideHealthBar" then self:UpdateHealthBar() end
end

function M:OnDisable()
    self:UpdateHealthBar()
end
