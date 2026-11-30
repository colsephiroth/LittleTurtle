-- LittleTurtle: builds the panel under Options > AddOns from the module list.
-- Each module gets an on/off checkbox, followed by the options it declared.
local _, ns = ...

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

function ns:InitSettings()
    -- The modern Settings API is expected on Forever; without it, /lt still works.
    if not (Settings and Settings.RegisterVerticalLayoutCategory and Settings.RegisterAddOnSetting) then
        self:Debug("Settings API not available; options panel skipped")
        return
    end

    local category = Settings.RegisterVerticalLayoutCategory("LittleTurtle")

    for _, module in ipairs(self.moduleOrder) do
        AddCheckbox(category, VariableName(module.name, "enabled"), module.name, self.db.enabled,
            module.title, module.desc, module.defaultEnabled,
            function(value) ns:SetModuleEnabled(module, value) end)

        for _, option in ipairs(module.options) do
            -- Only on/off options for now; sliders and dropdowns can be added here later.
            AddCheckbox(category, VariableName(module.name, option.key), option.key, module.db,
                module.title .. ": " .. (option.name or option.key), option.tooltip, option.default,
                function(value)
                    if module.OnOptionChanged then
                        module:OnOptionChanged(option.key, value)
                    end
                end)
        end
    end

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
