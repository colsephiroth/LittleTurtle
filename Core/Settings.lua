-- LittleTurtle: builds the panel under Options > AddOns from the module list.
-- At the top is a button that opens the help window. Below it the panel is split into sections
-- under the game's own section headers. A module's on/off checkbox and the options it declared sit
-- under the section the module names (one of its own unless it sets `section`; its options can
-- have a header to themselves with `optionsSection`; see the template in Modules.lua). What
-- belongs to no module comes last, under "Advanced".
--
-- Everything beyond the checkboxes is the game's own too, and is left out on a client that lacks
-- it: the headers (the panel is then one flat list), the dropdowns and the button.
local _, ns = ...

local ADVANCED = "Advanced"

local dropdowns = {} -- { setting = ..., get = ... } for each dropdown on the panel
local switches = {}  -- switches[module name] = the setting behind that module's on/off checkbox

local function VariableName(...)
    return "LittleTurtle_" .. table.concat({ ... }, "_")
end

local function AddCheckbox(category, variable, key, tbl, label, tooltip, default, onChanged)
    local setting = Settings.RegisterAddOnSetting(
        category, variable, key, tbl, Settings.VarType.Boolean, label, default and true or false)
    if onChanged then
        setting:SetValueChangedCallback(function(_, value) onChanged(value) end)
    end
    Settings.CreateCheckbox(category, setting, tooltip)
    return setting
end

-- The game's dropdown needs all of these.
local function HasDropdowns()
    return type(Settings.CreateDropdown) == "function" and type(Settings.RegisterProxySetting) == "function"
        and type(Settings.CreateControlTextContainer) == "function" and Settings.VarType.String ~= nil
end

-- A dropdown of the option's `choices`. Its value is read and written through get and set, so
-- the module decides what a change does.
local function AddDropdown(category, variable, option, label, get, set)
    local setting = Settings.RegisterProxySetting(
        category, variable, Settings.VarType.String, label, option.default, get, set)
    local function Choices()
        local container = Settings.CreateControlTextContainer()
        for _, choice in ipairs(option.choices) do
            container:Add(choice[1], choice[2])
        end
        return container:GetData()
    end
    Settings.CreateDropdown(category, setting, Choices, option.tooltip)
    dropdowns[#dropdowns + 1] = { setting = setting, get = get }
    return setting
end

-- The panel's sections: { { name = "Setup", rows = { ... } }, ... }. A row is a module's on/off
-- checkbox ({ module = m }) or one of its options ({ module = m, option = o }). Modules are taken
-- lowest `order` first (the .toc order breaks ties), and a section sits where its first row does.
-- Dropdown options are left out when the client can't show them.
local function Sections(withDropdowns)
    local position, sorted = {}, {}
    for index, module in ipairs(ns.moduleOrder) do
        position[module] = index
        sorted[index] = module
    end
    table.sort(sorted, function(a, b)
        if a.order ~= b.order then return a.order < b.order end
        return position[a] < position[b]
    end)

    local sections, byName = {}, {}
    local function Rows(name)
        local section = byName[name]
        if not section then
            section = { name = name, rows = {} }
            byName[name] = section
            sections[#sections + 1] = section
        end
        return section.rows
    end
    for _, module in ipairs(sorted) do
        local rows = Rows(module.section)
        rows[#rows + 1] = { module = module }
        for _, option in ipairs(module.options) do
            if withDropdowns or not option.choices then
                rows = Rows(module.optionsSection or module.section)
                rows[#rows + 1] = { module = module, option = option }
            end
        end
    end
    return sections
end

function ns:InitSettings()
    -- The modern Settings API is expected on Forever; without it, /lt still works.
    if not (Settings and Settings.RegisterVerticalLayoutCategory and Settings.RegisterAddOnSetting) then
        self:Debug("Settings API not available; options panel skipped")
        return
    end

    local category, layout = Settings.RegisterVerticalLayoutCategory("LittleTurtle")
    local canAdd = layout ~= nil and layout.AddInitializer ~= nil
    dropdowns, switches = {}, {}

    -- Near the top: the window that explains what has been set up.
    if canAdd and type(CreateSettingsButtonInitializer) == "function" then
        layout:AddInitializer(CreateSettingsButtonInitializer("What LittleTurtle has set up", "Show",
            function() ns:ShowIntro() end,
            "Opens the window that explains what LittleTurtle changed on this character and how to undo it. Also /lt help.",
            true))
    end

    -- The headers are the game's own. On a client without them the panel is one flat list, in the
    -- same order, and every label names its module or its options' header instead.
    local sectioned = canAdd and type(CreateSettingsListSectionHeaderInitializer) == "function"
    local function AddHeader(name)
        if sectioned then
            layout:AddInitializer(CreateSettingsListSectionHeaderInitializer(name))
        end
    end

    for _, section in ipairs(Sections(HasDropdowns())) do
        AddHeader(section.name)
        for _, row in ipairs(section.rows) do
            local module, option = row.module, row.option
            if not option then
                -- Under a header that is the module's own title, the label doesn't repeat it.
                local own = sectioned and section.name == module.title
                switches[module.name] = AddCheckbox(category, VariableName(module.name, "enabled"), module.name, self.db.enabled,
                    own and "Enable" or module.title, module.desc, module.defaultEnabled,
                    function(value) ns:SetModuleEnabled(module, value) end)
            else
                local label = option.name or option.key
                if not (sectioned and (section.name == module.title or section.name == module.optionsSection)) then
                    label = (module.optionsSection or module.title) .. ": " .. label
                end
                local function Changed(value)
                    if module.OnOptionChanged then
                        module:OnOptionChanged(option.key, value)
                    end
                end
                if option.choices then
                    AddDropdown(category, VariableName(module.name, option.key), option, label,
                        option.get or function() return module.db[option.key] end,
                        option.set or function(value)
                            module.db[option.key] = value
                            Changed(value)
                        end)
                else
                    AddCheckbox(category, VariableName(module.name, option.key), option.key, module.db,
                        label, option.tooltip, option.default, Changed)
                end
            end
        end
    end

    AddHeader(ADVANCED)
    AddCheckbox(category, VariableName("debug"), "debug", self.db,
        "Debug messages", "Print extra information to chat. Useful while developing.", false)

    Settings.RegisterAddOnCategory(category)
    self.settingsCategory = category
end

-- Makes the panel's dropdowns show their current values. A module calls this when it changed one
-- from outside the panel, or when choosing one changed another.
function ns:RefreshOptions()
    for _, entry in ipairs(dropdowns) do
        local setting = entry.setting
        if setting.NotifyUpdate then
            setting:NotifyUpdate()
        elseif setting.SetValue then
            setting:SetValue(entry.get()) -- the value it already has, so nothing is applied twice
        end
    end
end

-- Makes a module's on/off checkbox show the saved value, after something other than the panel
-- has flipped the switch (the minimap button). The checkbox reads the same saved value, so a
-- panel that is opened later is right anyway; this is for one that is open.
function ns:RefreshSwitch(module)
    local setting = switches[module.name]
    if setting and setting.NotifyUpdate then setting:NotifyUpdate() end
end

function ns:OpenSettings()
    if self.settingsCategory and Settings and Settings.OpenToCategory then
        Settings.OpenToCategory(self.settingsCategory:GetID())
    else
        self:Print("Options panel is not available. /lt commands lists what you can type instead.")
    end
end
