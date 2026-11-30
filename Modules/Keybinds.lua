-- LittleTurtle module: the keybinding scheme. Run with /lt keybinds, or from the setup window,
-- whose keybinding page lets the player pick which modifier goes with which bar.
--
-- Real bindings are only written when the player applies the step. One part does run at login,
-- with the owner's approval (2026-11-30): a key can hold one binding, so the "extra" section's
-- keys are pointed at the bar the character's class uses (pet, stance or totem) with override
-- bindings. Those are never saved, are set again on each login once the step has been applied,
-- and are cleared when this module is switched off.
local _, ns = ...

local M = ns:NewModule("Keybinds", {
    title = "Keybinds",
    desc = "Adds the /lt keybinds command. Once you have applied the keybindings, it also keeps the pet, stance or totem bar keys pointed at the bar your character's class uses.",
    defaultEnabled = true,
    section = "Setup",
    order = 20,
})

local data = ns.keybindData
local extraKeys -- the extra section's keys, one per button of the pet, stance or totem bar
for _, section in ipairs(data.sections) do
    if section.extra then extraKeys = section.keys end
end
local owner -- the frame that owns the override bindings, created on first use

local function InCombat()
    return InCombatLockdown and InCombatLockdown()
end

-- "Q" with no modifier, otherwise "CTRL-Q", "SHIFT-Q", "ALT-Q".
local function KeyFor(modifier, key)
    if modifier == "NONE" then return key end
    return modifier .. "-" .. key
end

local function Defaults()
    local modifiers = {}
    for _, section in ipairs(data.sections) do
        modifiers[section.key] = section.default
    end
    return modifiers
end

-- True when every section has a known modifier and no two sections share one.
local function IsValid(modifiers)
    if type(modifiers) ~= "table" then return false end
    local known, used = {}, {}
    for _, modifier in ipairs(data.modifiers) do
        known[modifier] = true
    end
    for _, section in ipairs(data.sections) do
        local modifier = modifiers[section.key]
        if not known[modifier] or used[modifier] then return false end
        used[modifier] = true
    end
    return true
end

local function Copy(modifiers)
    local copy = {}
    for _, section in ipairs(data.sections) do
        copy[section.key] = modifiers[section.key]
    end
    return copy
end

-- The saved choice (modifiers[sectionKey] = "NONE" | "CTRL" | "SHIFT" | "ALT"), or the defaults.
function M:Modifiers()
    if IsValid(self.db.modifiers) then return Copy(self.db.modifiers) end
    return Defaults()
end

-- The choice being made on the setup page. It starts from the saved one and is only saved by Apply.
function M:Draft()
    if not self.draft then self.draft = self:Modifiers() end
    return self.draft
end

-- Gives a section a modifier. Each modifier belongs to one section, so the section that had it
-- takes this section's old one.
function M:SetDraftModifier(sectionKey, modifier)
    local draft = self:Draft()
    local old = draft[sectionKey]
    if not old or old == modifier then return end
    for key, value in pairs(draft) do
        if value == modifier then draft[key] = old end
    end
    draft[sectionKey] = modifier
end

local function CommandExists(command)
    if not (GetNumBindings and GetBinding) then return false end
    for i = 1, GetNumBindings() do
        if GetBinding(i) == command then return true end
    end
    return false
end

-- The bar the extra section's keys go to on this character.
function M:ExtraBar()
    local class = UnitClass and select(2, UnitClass("player"))
    local bar = data.extraBars[data.classExtraBar[class] or data.defaultExtraBar]
    if bar.fallback and not CommandExists(bar.command:format(1)) then
        bar = data.extraBars[bar.fallback]
    end
    return bar
end

-- Points the extra section's keys at this character's bar, or clears them when the module is off
-- or the keybinding step has never been applied. Bindings can't be changed in combat, so it waits.
function M:SyncOverrides()
    if InCombat() then
        ns:RegisterEvent(self, "PLAYER_REGEN_ENABLED", "SyncOverrides")
        return false
    end
    ns:UnregisterEvent(self, "PLAYER_REGEN_ENABLED")

    if owner and ClearOverrideBindings then ClearOverrideBindings(owner) end
    self.overrideBar = nil
    if not (self.enabled and self.db.applied and SetOverrideBinding) then return true end

    owner = owner or CreateFrame("Frame")
    local bar = self:ExtraBar()
    local modifier = self:Modifiers().extra
    for i = 1, math.min(bar.count, #extraKeys) do
        SetOverrideBinding(owner, false, KeyFor(modifier, extraKeys[i]), bar.command:format(i))
    end
    self.overrideBar = bar
    return true
end

-- Writes the bindings with the given modifiers (default: the saved choice) and saves them.
function M:Apply(modifiers)
    if InCombat() then
        self:Print("can't change keybindings in combat. Try again afterwards.")
        return false
    end
    modifiers = IsValid(modifiers) and Copy(modifiers) or self:Modifiers()

    local applied, failed = 0, 0
    local function Bind(key, command)
        local ok
        if command then
            ok = SetBinding(key, command)
        else
            ok = SetBinding(key)
        end
        if not ok then
            failed = failed + 1
            ns:Debug("binding failed:", key, tostring(command))
        elseif command then
            applied = applied + 1
        end
    end

    -- First, so that none of the keys written below is unbound again afterwards: the commands
    -- listed in the data, and the ones about to be given their new keys.
    if GetBindingKey then
        local function Unbind(command)
            for _, key in ipairs({ GetBindingKey(command) }) do
                Bind(key, false)
            end
        end
        for _, command in ipairs(data.unbindCommands) do
            Unbind(command)
        end
        for _, entry in ipairs(data.extraTail) do
            Unbind(entry[2])
        end
    end

    local taken = {} -- keys the extra layer's other bindings must leave alone
    for _, entry in ipairs(data.fixed) do
        Bind(entry[1], entry[2])
        taken[entry[1]] = true
    end

    for _, section in ipairs(data.sections) do
        local modifier = modifiers[section.key]
        if section.extra then
            -- The bar's keys are left unbound: an override binding takes them (SyncOverrides),
            -- and nothing stale should sit underneath it.
            for _, barKey in ipairs(section.keys) do
                local key = KeyFor(modifier, barKey)
                Bind(key, false)
                taken[key] = true
            end
            for _, entry in ipairs(data.extraTail) do
                local key = KeyFor(modifier, entry[1])
                if not taken[key] then
                    Bind(key, entry[2])
                end
            end
        else
            for i, key in ipairs(section.keys) do
                Bind(KeyFor(modifier, key), section.command:format(i))
            end
        end
    end

    if SetModifiedClick then
        for _, entry in ipairs(ns.modifiedClicks or {}) do
            SetModifiedClick(entry[1], entry[2])
        end
    end

    -- Save into whichever set this character uses (account-wide or character-specific).
    local set = (GetCurrentBindingSet and GetCurrentBindingSet()) or 1
    SaveBindings(set)

    self.db.modifiers = modifiers
    self.db.applied = true
    self.draft = nil
    self:SyncOverrides()

    local extra = ""
    if self.overrideBar then
        local modifier = modifiers.extra
        local keys = table.concat(extraKeys, " ")
        keys = modifier == "NONE" and (keys .. " with no modifier") or (data.modifierNames[modifier] .. " with " .. keys)
        extra = (" %s drives the %s on this character."):format(keys, self.overrideBar.label)
    end
    if failed > 0 then
        self:Print(("%d keybindings applied, %d failed. Turn on /lt debug and run again to see which.%s"):format(applied, failed, extra))
    else
        self:Print(("%d keybindings applied and saved.%s"):format(applied, extra))
    end
    return failed == 0
end

-- The setup page's controls: a row per section and a column per modifier, one radio button each.

local RADIO_TEXTURE = "Interface\\Buttons\\UI-RadioButton"

local function MakeRadio(parent)
    local ok, radio = pcall(CreateFrame, "CheckButton", nil, parent, "UIRadioButtonTemplate")
    if not ok or not radio then
        -- The same artwork the template uses: one sheet holding the empty, filled and highlight states.
        radio = CreateFrame("CheckButton", nil, parent)
        local function State(setter, getter, left, right)
            radio[setter](radio, RADIO_TEXTURE)
            local texture = radio[getter] and radio[getter](radio)
            if texture then texture:SetTexCoord(left, right, 0, 1) end
        end
        State("SetNormalTexture", "GetNormalTexture", 0, 0.25)
        State("SetCheckedTexture", "GetCheckedTexture", 0.25, 0.5)
        State("SetHighlightTexture", "GetHighlightTexture", 0.5, 0.75)
    end
    radio:SetSize(18, 18)
    return radio
end

local LABEL_WIDTH, COLUMN_WIDTH, ROW_HEIGHT, HEADER_HEIGHT = 176, 54, 22, 16
local PAGE_HEIGHT = HEADER_HEIGHT + #data.sections * ROW_HEIGHT + 18

function M:BuildPage(parent)
    self.radios = {}
    local function ColumnX(index)
        return LABEL_WIDTH + (index - 0.5) * COLUMN_WIDTH
    end

    for column, modifier in ipairs(data.modifiers) do
        local header = parent:CreateFontString(nil, "ARTWORK", "GameFontNormalSmall")
        header:SetPoint("TOP", parent, "TOPLEFT", ColumnX(column), 0)
        header:SetText(data.modifierNames[modifier])
    end

    for row, section in ipairs(data.sections) do
        local y = -HEADER_HEIGHT - (row - 1) * ROW_HEIGHT
        local label = parent:CreateFontString(nil, "ARTWORK", "GameFontHighlight")
        label:SetPoint("TOPLEFT", parent, "TOPLEFT", 0, y - 3)
        label:SetText(section.label)

        self.radios[section.key] = {}
        for column, modifier in ipairs(data.modifiers) do
            local radio = MakeRadio(parent)
            radio:SetPoint("TOP", parent, "TOPLEFT", ColumnX(column), y)
            radio:SetScript("OnClick", function()
                M:SetDraftModifier(section.key, modifier)
                M:RefreshPage()
                if PlaySound and SOUNDKIT then
                    PlaySound(SOUNDKIT.IG_MAINMENU_OPTION_CHECKBOX_ON)
                end
            end)
            self.radios[section.key][modifier] = radio
        end
    end

    local hint = parent:CreateFontString(nil, "ARTWORK", "GameFontDisableSmall")
    hint:SetPoint("TOPLEFT", parent, "TOPLEFT", 0, -HEADER_HEIGHT - #data.sections * ROW_HEIGHT - 4)
    hint:SetText("Each modifier is used once: choosing a taken one swaps the two rows.")
end

function M:RefreshPage()
    if not self.radios then return end
    local draft = self:Draft()
    for sectionKey, row in pairs(self.radios) do
        for modifier, radio in pairs(row) do
            radio:SetChecked(draft[sectionKey] == modifier)
        end
    end
end

function M:OnEnable()
    ns:RegisterCommand("keybinds", function() M:Apply() end, "apply the LittleTurtle keybindings")
    ns:RegisterSetupStep({
        key = "keybinds", order = 2,
        title = "Keybindings",
        label = "Use these keybindings",
        text = "Every action bar uses the same twelve keys, and on screen they read like the keyboard: 1 2 3 4 on the top row, Q E R F in the middle, Z X C V on the bottom. Pick each bar's modifier below. The last row follows your class on every character and uses 1 2 3 4 Q E R F.\n\nAlso: G interacts, A and D strafe, and the keys that flip action bar pages are unbound. With the last row's modifier, Z hides the interface, X sits, C is the character window, V toggles nameplates, G targets the last enemy and T replies.",
        controlsHeight = PAGE_HEIGHT,
        open = function() M.draft = nil end, -- each time the window opens, start from the saved choice
        build = function(parent) M:BuildPage(parent) end,
        refresh = function() M:RefreshPage() end,
        apply = function() return M:Apply(M:Draft()) end,
    })
    self:SyncOverrides()
end

function M:OnDisable()
    ns:UnregisterCommand("keybinds")
    ns:UnregisterSetupStep("keybinds")
    self:SyncOverrides() -- clears them, now or when combat ends
end
