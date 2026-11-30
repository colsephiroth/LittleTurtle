-- LittleTurtle: builds the panel under Options > AddOns from the module list.
-- The panel is split into sections under the game's own section headers. A module's on/off
-- checkbox and the options it declared sit together under the section the module names (one of
-- its own unless it sets `section`; see the template in Modules.lua). What belongs to no module
-- comes last, under "Advanced".
local _, ns = ...

local ADVANCED = "Advanced"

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

-- The modules grouped by section: { { name = "Setup", modules = { ... } }, ... }. Modules are
-- taken lowest `order` first (the .toc order breaks ties), and a section sits where its first
-- module does.
local function Sections()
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
    for _, module in ipairs(sorted) do
        local section = byName[module.section]
        if not section then
            section = { name = module.section, modules = {} }
            byName[module.section] = section
            sections[#sections + 1] = section
        end
        section.modules[#section.modules + 1] = module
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

    -- The headers are the game's own. On a client without them the panel is one flat list, in the
    -- same order, and every label names its module instead.
    local sectioned = type(CreateSettingsListSectionHeaderInitializer) == "function"
        and layout ~= nil and layout.AddInitializer ~= nil
    local function AddHeader(name)
        if sectioned then
            layout:AddInitializer(CreateSettingsListSectionHeaderInitializer(name))
        end
    end

    for _, section in ipairs(Sections()) do
        AddHeader(section.name)
        for _, module in ipairs(section.modules) do
            -- Under a header that is the module's own title, the labels don't repeat it.
            local own = sectioned and section.name == module.title

            AddCheckbox(category, VariableName(module.name, "enabled"), module.name, self.db.enabled,
                own and "Enable" or module.title, module.desc, module.defaultEnabled,
                function(value) ns:SetModuleEnabled(module, value) end)

            for _, option in ipairs(module.options) do
                -- Only on/off options for now; sliders and dropdowns can be added here later.
                local label = option.name or option.key
                AddCheckbox(category, VariableName(module.name, option.key), option.key, module.db,
                    own and label or (module.title .. ": " .. label), option.tooltip, option.default,
                    function(value)
                        if module.OnOptionChanged then
                            module:OnOptionChanged(option.key, value)
                        end
                    end)
            end
        end
    end

    AddHeader(ADVANCED)
    AddCheckbox(category, VariableName("debug"), "debug", self.db,
        "Debug messages", "Print extra information to chat. Useful while developing.", false)

    Settings.RegisterAddOnCategory(category)
    self.settingsCategory = category
end

function ns:OpenSettings()
    if self.settingsCategory and Settings and Settings.OpenToCategory then
        Settings.OpenToCategory(self.settingsCategory:GetID())
    else
        self:Print("Options panel is not available. Use /lt help.")
    end
end
