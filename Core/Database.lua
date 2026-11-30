-- LittleTurtle: saved settings (account-wide, stored in LittleTurtleDB).
local _, ns = ...

local DB_VERSION = 1

local defaults = {
    version = DB_VERSION,
    debug = false,
    enabled = {}, -- enabled[moduleName] = boolean
    modules = {}, -- modules[moduleName] = that module's own settings
}

-- Called once from Boot.lua after SavedVariables are available.
function ns:InitDatabase()
    if type(LittleTurtleDB) ~= "table" then
        LittleTurtleDB = {}
    end
    local db = LittleTurtleDB

    -- Future migrations go here: if (db.version or 0) < 2 then ... end
    ns.ApplyDefaults(db, defaults)
    db.version = DB_VERSION

    self.db = db
end
