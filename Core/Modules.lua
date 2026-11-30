-- LittleTurtle: module registry.
--
-- A feature lives in one file under Modules\ and looks like this:
--
--   local _, ns = ...
--   local M = ns:NewModule("Example", {
--       title = "Example",
--       desc = "What it does, shown as the tooltip in settings.",
--       defaultEnabled = true,
--       options = {
--           { key = "loud", name = "Be loud", tooltip = "...", default = false },
--       },
--   })
--   function M:OnEnable() self:RegisterEvent("PLAYER_ENTERING_WORLD", "Hello") end
--   function M:OnDisable() end            -- optional; events are removed for you
--   function M:Hello() if self.db.loud then self:Print("HELLO") end end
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
            if module.db[option.key] == nil then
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

-- Saves the choice and applies it immediately.
function ns:SetModuleEnabled(module, enabled)
    enabled = not not enabled
    self.db.enabled[module.name] = enabled
    if enabled then
        self:EnableModule(module)
    else
        self:DisableModule(module)
    end
end

function ns:EnableSavedModules()
    for _, module in ipairs(self.moduleOrder) do
        if self.db.enabled[module.name] then
            self:EnableModule(module)
        end
    end
end
