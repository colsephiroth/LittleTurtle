-- LittleTurtle: startup sequence. Listed last in the .toc so every module is registered.
local addonName, ns = ...

local boot = {}

-- SavedVariables exist once ADDON_LOADED fires for this addon.
ns:RegisterEvent(boot, "ADDON_LOADED", function(_, _, loadedName)
    if loadedName ~= addonName then return end
    ns:UnregisterEvent(boot, "ADDON_LOADED")
    ns:InitDatabase()
    ns:InitModules()
    ns:InitSettings()
end)

-- Game data is ready at PLAYER_LOGIN, so modules switch on here.
ns:RegisterEvent(boot, "PLAYER_LOGIN", function()
    ns:UnregisterEvent(boot, "PLAYER_LOGIN")
    ns:EnableSavedModules()
    ns:ShowSetupOnFirstRun()
    ns:Debug("loaded version", ns.version)
end)
