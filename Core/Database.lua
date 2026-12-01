-- LittleTurtle: saved settings (account-wide, stored in LittleTurtleDB).
local _, ns = ...

local DB_VERSION = 2

local defaults = {
    version = DB_VERSION,
    debug = false,
    enabled = {}, -- enabled[moduleName] = boolean
    modules = {}, -- modules[moduleName] = that module's own settings, and what it keeps for itself (Keybinds: the game's default keys, once looked up)
    chars = {},   -- chars["Name-Realm"] = what the setup features did on that character (Core\Setup.lua)
    account = {}, -- what was there before, for the things every character shares (bindings, settings, other addons' settings)
}

-- migrations[n] brings a database saved by version n - 1 up to version n.
local migrations = {
    -- 2 (2026-11-30): the setup window went away; the setup features are on by default and apply
    -- themselves once per character. Version 1 kept no per-character record, so every character
    -- counts as not yet set up and the new flow runs once on each. The modifiers the player chose
    -- (modules.Keybinds.modifiers) and the modules they switched off are kept.
    [2] = function(db)
        db.setupShown = nil
        local keybinds = type(db.modules) == "table" and db.modules.Keybinds
        if type(keybinds) == "table" then
            keybinds.applied = nil
        end
    end,
}

-- Called once from Boot.lua after SavedVariables are available.
function ns:InitDatabase()
    if type(LittleTurtleDB) ~= "table" then
        LittleTurtleDB = {}
    end
    local db = LittleTurtleDB

    for version = (tonumber(db.version) or 0) + 1, DB_VERSION do
        if migrations[version] then
            migrations[version](db)
        end
    end
    ns.ApplyDefaults(db, defaults)
    db.version = DB_VERSION

    self.db = db
end
