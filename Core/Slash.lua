-- LittleTurtle: /lt and /littleturtle.
local _, ns = ...

local function ListModules()
    ns:Print("modules:")
    for _, module in ipairs(ns.moduleOrder) do
        local state = module.enabled and "|cff40ff40on|r" or "|cffff4040off|r"
        print(("   %s [%s] - %s"):format(module.name, state, module.desc))
    end
end

local function Help()
    ns:Print("version", ns.version)
    print("   /lt - open options")
    print("   /lt list - show modules")
    print("   /lt enable <module> | disable <module> | toggle <module>")
    print("   /lt debug - toggle debug messages")
    print("   /lt setup - apply everything below in one go")
    for name, entry in pairs(ns.commands) do
        print(("   /lt %s - %s"):format(name, entry.help or ""))
    end
end

-- Modules add their own subcommands here, usually in OnEnable, and remove them in OnDisable.
ns.commands = {}

-- Pass setupOrder (a number) to have /lt setup run the command too, lowest first.
function ns:RegisterCommand(name, fn, help, setupOrder)
    self.commands[name:lower()] = { fn = fn, help = help, setupOrder = setupOrder }
end

-- Runs every setup step (layout, keybinds, settings) in order.
local function Setup()
    local steps = {}
    for name, entry in pairs(ns.commands) do
        if entry.setupOrder then steps[#steps + 1] = { name = name, entry = entry } end
    end
    if #steps == 0 then
        ns:Print("nothing to set up: the setup modules are disabled. See /lt list.")
        return
    end
    if InCombatLockdown and InCombatLockdown() then
        ns:Print("can't run setup in combat. Try again afterwards.")
        return
    end
    table.sort(steps, function(a, b) return a.entry.setupOrder < b.entry.setupOrder end)
    for _, step in ipairs(steps) do
        step.entry.fn("")
    end
    ns:Print("setup finished. /reload to make sure everything shows correctly.")
end

function ns:UnregisterCommand(name)
    self.commands[name:lower()] = nil
end

local function SetByName(name, value)
    local module = ns:GetModule(name)
    if not module then
        ns:Print("no module named '" .. tostring(name) .. "'. Try /lt list.")
        return
    end
    if value == nil then value = not module.enabled end
    ns:SetModuleEnabled(module, value)
    ns:Print(module.title, value and "enabled." or "disabled.")
end

SLASH_LITTLETURTLE1 = "/lt"
SLASH_LITTLETURTLE2 = "/littleturtle"
SlashCmdList["LITTLETURTLE"] = function(message)
    local command, rest = (message or ""):match("^%s*(%S*)%s*(.-)%s*$")
    command = command:lower()

    if command == "" or command == "options" or command == "config" then
        ns:OpenSettings()
    elseif command == "list" then
        ListModules()
    elseif command == "enable" then
        SetByName(rest, true)
    elseif command == "disable" then
        SetByName(rest, false)
    elseif command == "toggle" then
        SetByName(rest, nil)
    elseif command == "debug" then
        ns.db.debug = not ns.db.debug
        ns:Print("debug messages", ns.db.debug and "on." or "off.")
    elseif command == "setup" then
        Setup()
    elseif ns.commands[command] then
        ns.commands[command].fn(rest)
    else
        Help()
    end
end
