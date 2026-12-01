-- LittleTurtle: module registry.
--
-- A feature lives in one file under Modules\ and looks like this:
--
--   local _, ns = ...
--   local M = ns:NewModule("Example", {
--       title = "Example",
--       desc = "What it does, shown as the tooltip in settings.",
--       defaultEnabled = true,
--       order = 60,                       -- optional: its place on the options panel, see below
--       options = {
--           { key = "loud", name = "Be loud", tooltip = "...", default = false },
--       },
--   })
--   function M:OnEnable() self:RegisterEvent("PLAYER_ENTERING_WORLD", "Hello") end
--   function M:OnDisable() end            -- optional; events are removed for you
--   function M:Hello() if self.db.loud then self:Print("HELLO") end end
--
-- An option is a checkbox, kept in the module's settings (self.db[key]); the module is told of a
-- change through OnOptionChanged(key, value) if it has that method. Two more fields:
--   choices  { { value, label }, ... } makes it a dropdown of those values instead.
--   get, set functions that read and write the value, for an option the module keeps itself
--            (get() returns it, set(value) takes the new one). Then nothing is put in self.db.
--
-- Where the module sits on the options panel (Core\Settings.lua), which is split into sections
-- under headers:
--   section  (for example section = "Setup") the header the module's on/off checkbox and its
--            options go under. Modules that name the same section share it. Left out, the module
--            gets a section of its own, headed by its title: its checkbox there reads "Enable"
--            and its options go by their own names. In a shared section the checkbox reads as the
--            title and each option as "Title: option", so a module with options is clearest in a
--            section of its own.
--   optionsSection  a header of their own for the module's options, when its checkbox sits in a
--            shared section. It comes right after the section the checkbox is in.
--   order    a number; modules are placed lowest first, and a section sits where its first
--            module does. Modules that share a number, or have none (they come last), keep the
--            order the .toc lists them in.
--
-- A module that changes something the game keeps (layout, bindings, settings) is a setup feature:
-- it also calls ns:RegisterFeature, and its on/off switch then applies it or puts back what was
-- there before. While it is on it is kept up to date by itself. See Core\Setup.lua.
local _, ns = ...

ns.modules = {}     -- by name
ns.moduleOrder = {} -- in registration order

local ModuleProto = {}
ModuleProto.__index = ModuleProto

function ModuleProto:RegisterEvent(event, handler) ns:RegisterEvent(self, event, handler) end
function ModuleProto:UnregisterEvent(event) ns:UnregisterEvent(self, event) end
function ModuleProto:IsEnabled() return self.enabled end
function ModuleProto:Print(...) ns:Print("|cffaaaaaa" .. self.title .. "|r -", ...) end

function ns:NewModule(name, info)
    assert(type(name) == "string" and name ~= "", "NewModule: name required")
    assert(not self.modules[name], "NewModule: duplicate module " .. name)
    info = info or {}

    local module = setmetatable({
        name = name,
        title = info.title or name,
        desc = info.desc or "",
        defaultEnabled = info.defaultEnabled ~= false,
        section = info.section or info.title or name,
        optionsSection = info.optionsSection,
        order = info.order or math.huge,
        options = info.options or {},
        enabled = false,
    }, ModuleProto)

    self.modules[name] = module
    self.moduleOrder[#self.moduleOrder + 1] = module
    return module
end

function ns:GetModule(name)
    if not name then return nil end
    if self.modules[name] then return self.modules[name] end
    local lowered = name:lower()
    for key, module in pairs(self.modules) do
        if key:lower() == lowered then return module end
    end
end

-- Gives each module its settings table and fills in declared defaults.
function ns:InitModules()
    for _, module in ipairs(self.moduleOrder) do
        local name = module.name
        if self.db.enabled[name] == nil then
            self.db.enabled[name] = module.defaultEnabled
        end
        if type(self.db.modules[name]) ~= "table" then
            self.db.modules[name] = {}
        end
        module.db = self.db.modules[name]
        for _, option in ipairs(module.options) do
            if not option.get and module.db[option.key] == nil then
                module.db[option.key] = option.default
            end
        end
        if module.OnInitialize then
            module:OnInitialize()
        end
    end
end

function ns:EnableModule(module)
    if module.enabled then return end
    module.enabled = true
    if module.OnEnable then module:OnEnable() end
    self:Debug("enabled", module.name)
end

function ns:DisableModule(module)
    if not module.enabled then return end
    module.enabled = false
    self:UnregisterAllEvents(module)
    if module.OnDisable then module:OnDisable() end
    self:Debug("disabled", module.name)
end

-- Saves the choice and applies it immediately. For a setup feature the switch is the feature:
-- on applies it, off puts back what was there before (Core\Setup.lua).
function ns:SetModuleEnabled(module, enabled)
    enabled = not not enabled
    self.db.enabled[module.name] = enabled
    if enabled then
        self:EnableModule(module)
    else
        self:DisableModule(module)
    end
    if module.feature then
        self:SyncFeature(module.feature, "switch")
    end
end

function ns:EnableSavedModules()
    for _, module in ipairs(self.moduleOrder) do
        if self.db.enabled[module.name] then
            self:EnableModule(module)
        end
    end
end
