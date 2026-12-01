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

-- Game data is ready at PLAYER_LOGIN, so modules switch on here. The setup features are applied
-- a little later, once the world has loaded, and only where that has not been done yet; one that
-- is applied is brought up to date then, when LittleTurtle's setup or what is around it changed.
ns:RegisterEvent(boot, "PLAYER_LOGIN", function()
    ns:UnregisterEvent(boot, "PLAYER_LOGIN")
    ns:EnableSavedModules()
    ns:StartSetup()
    ns:Debug("loaded version", ns.version)
end)
