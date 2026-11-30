import sys, lupa.lua51 as l
root=sys.argv[1]; lua=l.LuaRuntime()
lua.execute(r'''
registered = {}; timers = {}
local function mock(name)
  local o = { _name=name, _scripts={}, _shown=true }
  return setmetatable(o, { __index = function(t,k)
    if k=="SetScript" then return function(s,ev,fn) s._scripts[ev]=fn end end
    if k=="RegisterEvent" then return function(s,e) registered[e]=s end end
    if k=="UnregisterEvent" then return function(s,e) registered[e]=nil end end
    if k=="SetText" then return function(s,v) s._text=v end end
    if k=="Show" then return function(s) s._shown=true end end
    if k=="Hide" then return function(s) s._shown=false end end
    if k=="SetShown" then return function(s,v) s._shown=not not v end end
    if k=="CreateFontString" or k=="CreateTexture" then return function() return mock(k) end end
    if k=="IsShown" then return function(s) return s._shown end end
    if k=="SetAttribute" then return function(s,a,v) s["_attr_"..a]=v end end
    if k=="Click" then return function(s) s._scripts.OnClick(s) end end
    if k=="SetChecked" then return function(s,v) s._checked=not not v end end
    if k=="GetChecked" then return function(s) return s._checked end end
    if k=="TitleText" or k=="TitleContainer" or k=="StartMoving" or k=="StopMovingOrSizing" or k=="Text" or k=="text" then return nil end
    return function() end
  end })
end
frames = {}
function CreateFrame(kind, name, parent, template) local f = mock(name or kind) f._template=template f._parent=parent if name then frames[name]=f end return f end
function fire(e, ...) local f=registered[e] if f then f._scripts.OnEvent(f, e, ...) end end
UIParent = mock("UIParent"); UISpecialFrames = {}
C_Timer = { After = function(_, fn) timers[#timers+1]=fn end }
securecallfunction = function(fn, ...) return fn(...) end
SlashCmdList = {}
C_AddOns = { GetAddOnMetadata = function() return "0.1.0" end }
Settings = { VarType = { Boolean = "boolean" } }
-- The options panel: what its layout holds, in the order it was added. A header is
-- { kind="header", name }, a checkbox { kind="checkbox", name, variable, tooltip, setting }.
panel = {}
local layout = { AddInitializer = function(_, initializer) panel[#panel+1] = initializer end }
function Settings.RegisterVerticalLayoutCategory(n) return { GetID=function() return 7 end }, layout end
function Settings.RegisterAddOnSetting(category, variable, key, tbl, kind, name, default)
  return { variable=variable, key=key, tbl=tbl, name=name, default=default, SetValueChangedCallback=function(s, fn) s.changed=fn end }
end
-- as in the game, a checkbox is added to its category's layout when it is created
function Settings.CreateCheckbox(category, setting, tooltip)
  layout:AddInitializer({ kind="checkbox", name=setting.name, variable=setting.variable, tooltip=tooltip, setting=setting })
end
function Settings.RegisterAddOnCategory() end
function CreateSettingsListSectionHeaderInitializer(name) return { kind="header", name=name } end
Enum = { EditModeLayoutType = { Account = 1 } }
saved = { activeLayout = 1, layouts = {} }
C_EditMode = { ConvertStringToLayoutInfo=function() return {} end, GetLayouts=function() return saved end, SaveLayouts=function(d) saved=d end, SetActiveLayout=function(i) activeSet=i end }
bound = {}       -- bound[key] = command, or "U" once a key has been unbound
overrides = {}   -- overrides[key] = command (override bindings, never saved)
SetBinding = function(k,c) bound[k]=c or "U" return true end
GetBindingKey = function(command) local keys = {} for k, c in pairs(bound) do if c == command then keys[#keys+1] = k end end table.sort(keys) return unpack(keys) end
SetOverrideBinding = function(owner, priority, k, c) overrides[k] = c end
ClearOverrideBindings = function(owner) overrides = {} end
saves = 0
SaveBindings = function() saves = saves + 1 end
modclicks = {}
SetModifiedClick = function(action, modifier) modclicks[action] = modifier end
playerClass = "WARRIOR"
UnitClass = function() return playerClass, playerClass end
bindingCommands = { "ACTIONBUTTON1", "BONUSACTIONBUTTON1", "SHAPESHIFTBUTTON1" } -- no totem bar on this client
GetNumBindings = function() return #bindingCommands end
GetBinding = function(i) return bindingCommands[i] end
cv = {}
C_CVar = { SetCVar=function(k,v) cv[k]=v return true end, GetCVar=function(k) return cv[k] end }
ReloadUI = function() reloaded = true end
ns = {}
function loadfile_ns(path) local f = assert(loadfile(path)) f("LittleTurtle", ns) end
''')
for ln in open(f"{root}/LittleTurtle.toc"):
    ln=ln.strip()
    if ln and not ln.startswith("#"): lua.globals().loadfile_ns(f"{root}/{ln.replace(chr(92),'/')}")
lua.execute(r'''
inGroup, inRaid, combat = true, false, false
IsInGroup = function() return inGroup end; IsInRaid = function() return inRaid end
InCombatLockdown = function() return combat end
GetNumSubgroupMembers = function() return 2 end
onQuest = {}
pushed = {}; selected = 99
C_QuestLog = {
  GetTitleForQuestID = function(id) return "Quest"..id end,
  IsPushableQuest = function(id) return id ~= 5 end,
  IsUnitOnQuest = function(unit, id) return onQuest[id] == true end,
  GetSelectedQuest = function() return selected end,
  SetSelectedQuest = function(id) selected = id end,
  GetNumQuestLogEntries = function() return 4 end,
  GetInfo = function(i) return ({ {isHeader=true}, {questID=1}, {questID=5}, {questID=7} })[i] end,
}
QuestLogPushQuest = function() pushed[#pushed+1] = selected end
Minimap = CreateFrame("Frame","Minimap")
clock = 100; GetTime = function() return clock end
fire("ADDON_LOADED","LittleTurtle"); fire("PLAYER_LOGIN")
-- options panel: sections under the game's own headers, a module's checkbox and its options together
do
  local function list(...)   -- strings and lists of strings, as one list
    local out = {}
    for i = 1, select("#", ...) do
      local v = select(i, ...)
      if type(v) == "table" then for _, s in ipairs(v) do out[#out+1] = s end else out[#out+1] = v end
    end
    return out
  end
  -- the panel's rows in order: "# Header", or "variable=label" for a checkbox
  local function rows()
    local out = {}
    for i, e in ipairs(panel) do out[i] = e.kind == "header" and ("# "..e.name) or (e.variable.."="..e.name) end
    return out
  end
  local function same(expected, what)
    local got = rows()
    for i = 1, math.max(#got, #expected) do
      assert(got[i] == expected[i], what..": row "..i.." is "..tostring(got[i])..", expected "..tostring(expected[i]))
    end
  end
  local function rebuild() panel = {} ns.settingsCategory = nil ns:InitSettings() end

  local layout, keybinds = "LittleTurtle_Layout_enabled=Layout", "LittleTurtle_Keybinds_enabled=Keybinds"
  local game, oneforall = "LittleTurtle_GameSettings_enabled=Game settings", "LittleTurtle_OneForAllSetup_enabled=OneForAll setup"
  local party = { "# Party quest sharing", "LittleTurtle_PartyQuests_enabled=Enable",
    "LittleTurtle_PartyQuests_active=Share quests while in a party", "LittleTurtle_PartyQuests_minimap=Minimap button" }
  local advanced = { "# Advanced", "LittleTurtle_debug=Debug messages" }
  local sectioned = list("# Setup", layout, keybinds, game, oneforall, party, advanced)

  -- as built at load
  same(sectioned, "the panel built at load")
  local headers = {}
  for _, e in ipairs(panel) do if e.kind == "header" then headers[#headers+1] = e.name end end
  assert(table.concat(headers, " > ") == "Setup > Party quest sharing > Advanced", "section headers in order, got "..table.concat(headers, " > "))

  -- every module's checkbox, and each of its options, is on the panel once, under the module's section
  local under, header, boxes = {}, nil, {}
  for _, e in ipairs(panel) do
    if e.kind == "header" then header = e.name else
      assert(not boxes[e.variable], e.variable.." is on the panel twice")
      boxes[e.variable] = e; under[e.variable] = header or "(no header)"
    end
  end
  local expectedSection = { Layout = "Setup", Keybinds = "Setup", GameSettings = "Setup", OneForAllSetup = "Setup", PartyQuests = "Party quest sharing" }
  for _, module in ipairs(ns.moduleOrder) do
    assert(module.section == expectedSection[module.name], module.name.." names section "..tostring(module.section))
    local variable = "LittleTurtle_"..module.name.."_enabled"
    assert(under[variable] == module.section, variable.." is under "..tostring(under[variable]))
    assert(boxes[variable].setting.tbl == ns.db.enabled and boxes[variable].setting.key == module.name and boxes[variable].tooltip == module.desc)
    for _, option in ipairs(module.options) do
      variable = "LittleTurtle_"..module.name.."_"..option.key
      assert(under[variable] == module.section, variable.." is under "..tostring(under[variable]))
      assert(boxes[variable].setting.tbl == module.db and boxes[variable].setting.key == option.key and boxes[variable].tooltip == option.tooltip)
    end
  end
  assert(under.LittleTurtle_debug == "Advanced" and boxes.LittleTurtle_debug.setting.tbl == ns.db)

  -- the checkboxes still do what they did in the flat list
  local P, K = ns.modules.PartyQuests, ns.modules.Keybinds
  local switch = boxes.LittleTurtle_PartyQuests_enabled.setting
  switch.changed(switch, false); assert(not P.enabled and ns.db.enabled.PartyQuests == false, "Enable switches the module off")
  switch.changed(switch, true); assert(P.enabled and ns.db.enabled.PartyQuests == true, "and on again")
  local changed
  local realChanged = P.OnOptionChanged
  P.OnOptionChanged = function(_, key, value) changed = key.."="..tostring(value) end
  boxes.LittleTurtle_PartyQuests_minimap.setting.changed(nil, false); assert(changed == "minimap=false", "an option tells its module")
  P.OnOptionChanged = realChanged

  -- a client without the game's header: the flat list as it was, every label naming its module
  local flatList = list(layout, keybinds, game, oneforall, "LittleTurtle_PartyQuests_enabled=Party quest sharing",
    "LittleTurtle_PartyQuests_active=Party quest sharing: Share quests while in a party",
    "LittleTurtle_PartyQuests_minimap=Party quest sharing: Minimap button", "LittleTurtle_debug=Debug messages")
  local realHeader = CreateSettingsListSectionHeaderInitializer
  CreateSettingsListSectionHeaderInitializer = nil
  rebuild(); same(flatList, "without the header function"); assert(ns.settingsCategory, "the panel is still registered")
  CreateSettingsListSectionHeaderInitializer = realHeader
  -- the same when the category comes back without a layout to add headers to
  local realRegister = Settings.RegisterVerticalLayoutCategory
  Settings.RegisterVerticalLayoutCategory = function(n) return (realRegister(n)) end
  rebuild(); same(flatList, "without a layout"); assert(ns.settingsCategory)
  Settings.RegisterVerticalLayoutCategory = realRegister

  -- the order is each module's `order`, not the .toc: a section sits where its first module does
  P.order, K.order = 5, 45
  rebuild(); same(list(party, "# Setup", layout, game, oneforall, keybinds, advanced), "party sharing first, keybinds last in Setup")
  local orders = {}
  for _, module in ipairs(ns.moduleOrder) do orders[module] = module.order; module.order = 1 end
  rebuild(); same(sectioned, "equal numbers keep the .toc order")
  for module, order in pairs(orders) do module.order = order end
  P.order, K.order = 50, 20

  -- modules added later: one naming neither field gets a section of its own after the rest; one
  -- joining Setup is slotted in by its number, and its option carries its title there
  local own = ns:NewModule("Scratch", { title = "Scratch feature" })
  local shared = ns:NewModule("Joiner", { title = "Joiner", section = "Setup", order = 15, options = { { key = "loud", name = "Be loud" } } })
  shared.db = {}
  assert(own.section == "Scratch feature" and own.order == math.huge)
  rebuild()
  same(list("# Setup", layout, "LittleTurtle_Joiner_enabled=Joiner", "LittleTurtle_Joiner_loud=Joiner: Be loud", keybinds, game, oneforall,
    party, "# Scratch feature", "LittleTurtle_Scratch_enabled=Enable", advanced), "with two more modules")
  ns.modules.Scratch, ns.modules.Joiner = nil, nil
  ns.moduleOrder[#ns.moduleOrder] = nil; ns.moduleOrder[#ns.moduleOrder] = nil
  assert(#ns.moduleOrder == 5)

  rebuild(); same(sectioned, "the same panel every time it is built")
  print("OPTIONS OK")
end
-- keybindings: a modifier per section chosen on the setup page, extra bar keys that follow the class
do
  local K = ns.modules.Keybinds
  -- an action bar's key for each button: the bundled layout fills its 4x3 bars from the bottom row
  -- up, so buttons 1-4 are the keyboard's bottom row and 9-12 its number row
  local keys = { "Z","X","C","V","Q","E","R","F","1","2","3","4" }
  -- the extra bar is a single row: its buttons take these keys left to right
  local extraKeys = { "1","2","3","4","Q","E","R","F" }
  local mods = { "NONE", "CTRL", "SHIFT", "ALT" }
  local sections = { "bar1", "bar2", "bar3", "extra" }
  local function count(t) local n = 0 for _ in pairs(t) do n = n + 1 end return n end
  -- the game's defaults that matter here
  local defaults = { Q="STRAFELEFT", E="STRAFERIGHT", R="REPLY", F="INTERACTTARGET", Z="TOGGLESHEATH", X="SITORSTAND",
    C="TOGGLECHARACTER0", V="NAMEPLATES", A="TURNLEFT", D="TURNRIGHT", G="TARGETLASTHOSTILE", T="ATTACKTARGET",
    ["SHIFT-UP"]="PREVIOUSACTIONPAGE", ["SHIFT-DOWN"]="NEXTACTIONPAGE",
    ["SHIFT-MOUSEWHEELUP"]="PREVIOUSACTIONPAGE", ["SHIFT-MOUSEWHEELDOWN"]="NEXTACTIONPAGE",
    ["ALT-Z"]="TOGGLEUI", ["SHIFT-R"]="REPLY2", ["CTRL-R"]="TOGGLEFPS", ["SHIFT-T"]="PETATTACK" }
  for i, k in ipairs({ "1","2","3","4","5","6","7","8","9","0","-","=" }) do defaults[k] = "ACTIONBUTTON"..i end
  for i = 1, 6 do defaults["SHIFT-"..i] = "ACTIONPAGE"..i end
  for i, k in ipairs({ "1","2","3","4","5","6","7","8","9","0" }) do defaults["CTRL-"..k] = "BONUSACTIONBUTTON"..i end
  local function reset() bound = {} for k, c in pairs(defaults) do bound[k] = c end end
  local function snapshot() local copy = { _saves = saves } for k, c in pairs(bound) do copy[k] = c end return copy end
  local function unchanged(snap)
    if saves ~= snap._saves or count(bound) ~= count(snap) - 1 then return false end
    for k, c in pairs(bound) do if snap[k] ~= c then return false end end
    return true
  end
  -- an action bar: all twelve keys, with this prefix
  local function bar(prefix, pattern) for i, key in ipairs(keys) do local k = prefix..key assert(bound[k] == pattern:format(i), k.." is "..tostring(bound[k])) end end
  -- the extra section: its bar on the first eight keys (overrides, nothing real underneath), then
  -- the displaced defaults on the rest of the layer, each on exactly one key
  local function extra(prefix, pattern, buttons)
    buttons = buttons or 8
    for i = 1, 8 do
      local k = prefix..extraKeys[i]
      assert(bound[k] == "U", k.." keeps no real binding under the override, is "..tostring(bound[k]))
      assert(overrides[k] == (i <= buttons and pattern:format(i) or nil), k.." override is "..tostring(overrides[k]))
    end
    assert(count(overrides) == buttons, "only the extra bar's keys are overridden, got "..count(overrides))
    local tail = { Z="TOGGLEUI", X="SITORSTAND", C="TOGGLECHARACTER0", V="NAMEPLATES", T="REPLY" }
    if prefix ~= "" then tail.G = "TARGETLASTHOSTILE" end
    for key, command in pairs(tail) do
      assert(bound[prefix..key] == command, prefix..key.." is "..tostring(bound[prefix..key]))
      assert(select("#", GetBindingKey(command)) == 1, command.." sits on one key only")
    end
    assert(bound.G == "INTERACTTARGET", "G interacts")
    if prefix == "" then assert(GetBindingKey("TARGETLASTHOSTILE") == nil, "bare G stays Interact, so last-hostile has no key") end
  end
  local function others()   -- what the step sets whatever the modifiers are
    assert(bound.G == "INTERACTTARGET" and bound.A == "STRAFELEFT" and bound.D == "STRAFERIGHT")
    for _, k in ipairs({ "5", "6", "7", "8", "9", "0", "-", "=" }) do assert(bound[k] == "U", k.." is freed") end
    for _, command in ipairs({ "ACTIONPAGE1", "ACTIONPAGE5", "ACTIONPAGE6", "PREVIOUSACTIONPAGE", "NEXTACTIONPAGE", "BONUSACTIONBUTTON1", "BONUSACTIONBUTTON10" }) do
      assert(GetBindingKey(command) == nil, command.." has no key left")
    end
    assert(GetBindingKey("TOGGLESHEATH") == nil, "sheathe stays unbound")
    assert(modclicks.SELFCAST == "NONE")
  end
  local function permutation(r)
    for _, section in ipairs(sections) do
      local n = 0 for _, m in ipairs(mods) do if r[section][m]._checked then n = n + 1 end end
      assert(n == 1, section.." has "..n.." modifiers")
    end
    for _, m in ipairs(mods) do
      local n = 0 for _, section in ipairs(sections) do if r[section][m]._checked then n = n + 1 end end
      assert(n == 1, m.." is used "..n.." times")
    end
  end
  local printed = {}
  local realPrint = ns.Print
  ns.Print = function(_, ...) printed[#printed+1] = table.concat({...}, " ") end

  reset()
  assert(count(overrides) == 0 and not K.db.applied, "no overrides before the step has been applied")
  SlashCmdList.LITTLETURTLE("disable keybinds"); SlashCmdList.LITTLETURTLE("enable keybinds")
  assert(count(overrides) == 0, "a login before the step has been applied sets nothing")

  -- the setup page: defaults, then apply with only the keybinding step ticked
  local w
  local function openAtKeybinds()
    SlashCmdList.LITTLETURTLE("setup")
    w = frames.LittleTurtleSetupFrame
    w.primary:Click(); w.check:SetChecked(false); w.check:Click()   -- layout: skip
    w.primary:Click(); assert(w.heading._text == "Keybindings" and w.check._checked == true)
  end
  local function applyFromKeybinds()
    local before = snapshot()
    w.primary:Click(); w.check:SetChecked(false); w.check:Click()   -- game settings: skip
    w.primary:Click(); w.check:SetChecked(false); w.check:Click()   -- oneforall: skip
    w.primary:Click(); assert(w.heading._text == "Ready to apply" and w.primary._text == "Apply selected")
    assert(unchanged(before), "nothing bound before the final click")
    w.primary:Click(); assert(w.heading._text == "All done" and w.body._text:find("Keybindings: |cff40ff40Applied", 1, true))
    assert(saves == before._saves + 1, "saved once")
  end
  openAtKeybinds()
  local r = K.radios
  local page = r.bar1.NONE._parent
  assert(page and page._shown, "the modifier grid is on the keybinding page")
  assert(r.bar1.NONE._checked and r.bar2.CTRL._checked and r.bar3.SHIFT._checked and r.extra.ALT._checked, "default modifiers")
  permutation(r)
  w.back:Click(); assert(w.heading._text == "Interface layout" and not page._shown, "the grid is only on its own page")
  w.primary:Click(); assert(page._shown)
  applyFromKeybinds()
  assert(not page._shown)
  bar("", "ACTIONBUTTON%d"); bar("CTRL-", "MULTIACTIONBAR1BUTTON%d"); bar("SHIFT-", "MULTIACTIONBAR2BUTTON%d")
  -- spelled out: the keyboard's bottom row is the bar's bottom row (buttons 1-4), its number row the top (9-12)
  assert(bound.Z == "ACTIONBUTTON1" and bound.V == "ACTIONBUTTON4" and bound.Q == "ACTIONBUTTON5" and bound["1"] == "ACTIONBUTTON9" and bound["4"] == "ACTIONBUTTON12")
  assert(bound["CTRL-Z"] == "MULTIACTIONBAR1BUTTON1" and bound["CTRL-Q"] == "MULTIACTIONBAR1BUTTON5" and bound["CTRL-1"] == "MULTIACTIONBAR1BUTTON9")
  assert(bound["SHIFT-X"] == "MULTIACTIONBAR2BUTTON2" and bound["SHIFT-F"] == "MULTIACTIONBAR2BUTTON8" and bound["SHIFT-4"] == "MULTIACTIONBAR2BUTTON12")
  extra("ALT-", "SHAPESHIFTBUTTON%d")   -- a warrior: the stance bar's first 8 buttons
  assert(overrides["ALT-1"] == "SHAPESHIFTBUTTON1" and overrides["ALT-4"] == "SHAPESHIFTBUTTON4" and overrides["ALT-Q"] == "SHAPESHIFTBUTTON5" and overrides["ALT-F"] == "SHAPESHIFTBUTTON8",
    "the extra bar is one row: its buttons stay in plain key order")
  others()
  assert(bound["SHIFT-R"] == "MULTIACTIONBAR2BUTTON7" and bound["CTRL-R"] == "MULTIACTIONBAR1BUTTON7" and bound.T == "ATTACKTARGET")
  assert(K.db.applied == true and K.db.modifiers.bar1 == "NONE" and K.db.modifiers.extra == "ALT")

  -- swapping two sections on the page: a draft until Apply. No reset here, so the first apply's
  -- bindings are what the second one has to clean up.
  local afterFirst = snapshot()
  openAtKeybinds()
  r.bar2.ALT:SetChecked(true); r.bar2.ALT:Click()
  assert(r.bar2.ALT._checked and r.extra.CTRL._checked and r.bar1.NONE._checked and r.bar3.SHIFT._checked, "bar 2 and the extra bar swap")
  permutation(r)
  r.bar2.ALT:SetChecked(false); r.bar2.ALT:Click(); assert(r.bar2.ALT._checked, "clicking the chosen one keeps it")
  w.primary:Click(); w.back:Click(); assert(r.bar2.ALT._checked and r.extra.CTRL._checked, "paging keeps the draft")
  assert(unchanged(afterFirst) and K.db.modifiers.bar2 == "CTRL" and overrides["ALT-1"] == "SHAPESHIFTBUTTON1", "a draft changes nothing")
  openAtKeybinds(); assert(r.bar2.CTRL._checked and r.extra.ALT._checked, "an unapplied draft is dropped when the window reopens")
  r.bar2.ALT:SetChecked(true); r.bar2.ALT:Click()
  applyFromKeybinds()
  bar("", "ACTIONBUTTON%d"); bar("ALT-", "MULTIACTIONBAR1BUTTON%d"); bar("SHIFT-", "MULTIACTIONBAR2BUTTON%d")
  extra("CTRL-", "SHAPESHIFTBUTTON%d")   -- the six displaced defaults moved to Ctrl with it
  others()
  assert(bound["ALT-G"] == "U" and bound["ALT-T"] == "U", "the old layer's leftovers are unbound")
  assert(K.db.modifiers.bar2 == "ALT" and K.db.modifiers.extra == "CTRL")
  openAtKeybinds(); assert(r.bar2.ALT._checked and r.extra.CTRL._checked, "the saved choice survives reopening")
  permutation(r)
  reset(); SlashCmdList.LITTLETURTLE("keybinds")   -- /lt keybinds uses the saved choice, here from the game's defaults
  bar("ALT-", "MULTIACTIONBAR1BUTTON%d"); extra("CTRL-", "SHAPESHIFTBUTTON%d"); others()
  -- with no modifier on the extra bar, the bare keys are the ones overridden and G stays Interact
  r.extra.NONE:SetChecked(true); r.extra.NONE:Click(); permutation(r)
  assert(r.bar1.CTRL._checked, "bar 1 takes the extra bar's old modifier")
  applyFromKeybinds()
  bar("CTRL-", "ACTIONBUTTON%d"); bar("ALT-", "MULTIACTIONBAR1BUTTON%d"); bar("SHIFT-", "MULTIACTIONBAR2BUTTON%d")
  extra("", "SHAPESHIFTBUTTON%d"); others()
  assert(bound["CTRL-G"] == "U" and bound["CTRL-T"] == "U", "the Ctrl layer's leftovers are unbound")
  K.db.modifiers = { bar1 = "ALT", bar2 = "ALT", bar3 = "SHIFT", extra = "NONE" }
  assert(K:Modifiers().bar1 == "NONE" and K:Modifiers().extra == "ALT", "a broken saved choice falls back to the defaults")
  K.db.modifiers = nil

  -- combat: nothing is bound
  reset(); combat = true
  local calm = snapshot()
  assert(K:Apply() == false and unchanged(calm) and printed[#printed]:find("combat"), "no binding in combat")
  combat = false

  -- the extra bar follows the class at each login (enabling the module is what login does)
  SlashCmdList.LITTLETURTLE("disable keybinds")
  assert(count(overrides) == 0 and ns.commands.keybinds == nil and ns.setupSteps.keybinds == nil, "cleared when the module is disabled")
  local function login(class) playerClass = class SlashCmdList.LITTLETURTLE("disable keybinds") SlashCmdList.LITTLETURTLE("enable keybinds") end
  login("HUNTER")
  assert(overrides["ALT-1"] == "BONUSACTIONBUTTON1" and overrides["ALT-F"] == "BONUSACTIONBUTTON8" and overrides["ALT-Z"] == nil and count(overrides) == 8, "hunter: pet bar")
  login("WARLOCK"); assert(overrides["ALT-Q"] == "BONUSACTIONBUTTON5", "warlock: pet bar")
  login("WARRIOR"); assert(overrides["ALT-Q"] == "SHAPESHIFTBUTTON5" and count(overrides) == 8, "warrior: stance bar")
  login("SHAMAN"); assert(overrides["ALT-1"] == "SHAPESHIFTBUTTON1" and count(overrides) == 8, "shaman without a totem bar: stance bar")
  bindingCommands[#bindingCommands+1] = "MULTICASTACTIONBUTTON1"
  login("SHAMAN"); assert(overrides["ALT-1"] == "MULTICASTACTIONBUTTON1" and overrides["ALT-F"] == "MULTICASTACTIONBUTTON8" and count(overrides) == 8, "shaman with a totem bar")
  bindingCommands[#bindingCommands] = nil
  assert(unchanged(calm), "the login overrides write no real bindings")
  -- in combat the overrides wait for it to end, both ways
  SlashCmdList.LITTLETURTLE("disable keybinds"); playerClass = "HUNTER"; combat = true
  SlashCmdList.LITTLETURTLE("enable keybinds"); assert(count(overrides) == 0, "not set in combat")
  combat = false; fire("PLAYER_REGEN_ENABLED"); assert(overrides["ALT-1"] == "BONUSACTIONBUTTON1", "set when combat ends")
  combat = true; SlashCmdList.LITTLETURTLE("disable keybinds"); assert(count(overrides) == 8, "not cleared in combat")
  combat = false; fire("PLAYER_REGEN_ENABLED"); assert(count(overrides) == 0, "cleared when combat ends")
  K.db.applied = nil; login("HUNTER"); assert(count(overrides) == 0, "nothing at login until the step has been applied")
  K.db.applied = true; playerClass = "WARRIOR"
  assert(K.enabled and ns.setupSteps.keybinds, "left enabled for the tests below")
  ns.Print = realPrint
  print("KEYS OK")
end
-- setup window: a checkbox per step (ticked by default), one "Apply selected" at the end
do
  local calls = {}
  local keys = {}
  for key, step in pairs(ns.setupSteps) do
    keys[#keys+1] = key
    step.apply = function() calls[#calls+1] = key return true end
  end
  assert(#keys == 4, "four setup steps registered, got "..#keys)
  local printed = {}
  local realPrint = ns.Print
  ns.Print = function(_, ...) printed[#printed+1] = table.concat({...}, " ") end
  ns.setupSteps.oneforall.apply = function() calls[#calls+1] = "oneforall" error("boom") end

  SlashCmdList.LITTLETURTLE("setup")
  local w = frames.LittleTurtleSetupFrame
  assert(w and w._shown and w.primary._text == "Start" and not w.check._shown)
  w.primary:Click()
  assert(w.heading._text == "Interface layout" and w.check._shown and w.check._checked == true, "ticked by default")
  assert(w.check.label._text == "Use the LittleTurtle layout")
  assert(w.primary._text == "Next" and not w.secondary._shown, "no Apply/Skip on step pages")
  w.primary:Click(); assert(w.heading._text == "Keybindings" and w.check._checked == true)
  w.check:SetChecked(false); w.check:Click()                  -- untick keybindings
  w.primary:Click(); assert(w.heading._text == "Game settings" and w.check._checked == true)
  w.back:Click(); assert(w.heading._text == "Keybindings" and w.check._checked == false, "paging keeps the choice")
  w.primary:Click(); w.primary:Click(); assert(w.heading._text == "OneForAll settings")
  w.primary:Click()
  assert(w.heading._text == "Ready to apply" and not w.check._shown and w.primary._text == "Apply selected")
  assert(w.body._text:find("Keybindings: |cff999999skipped", 1, true) and w.body._text:find("Interface layout: |cff40ff40will be applied", 1, true))
  assert(#calls == 0, "nothing applied while paging")

  combat = true; w.primary:Click()
  assert(#calls == 0 and w.status._text:find("combat"), "combat guard"); combat = false

  w.primary:Click()
  assert(#calls == 3 and calls[1] == "layout" and calls[2] == "settings" and calls[3] == "oneforall", "ticked steps applied in order")
  assert(w.heading._text == "All done" and not w.back._shown)
  assert(w.body._text:find("Keybindings: |cff999999Skipped", 1, true), "unticked step reported skipped")
  assert(w.body._text:find("OneForAll settings: |cffff4040Couldn't apply", 1, true) and printed[1]:find("boom"), "failure reported")
  assert(w.reload and w.reload._shown and w.reload._attr_macrotext == "/reload" and not w.primary._shown, "secure reload offered")
  w.secondary:Click(); assert(not w._shown)

  -- reopening starts fresh; unticking everything leaves nothing to apply
  calls = {}
  SlashCmdList.LITTLETURTLE("setup")
  assert(w._shown and w.heading._text == "Welcome to LittleTurtle" and not w.reload._shown)
  w.primary:Click()
  for _ = 1, 4 do assert(w.check._checked == true); w.check:SetChecked(false); w.check:Click(); w.primary:Click() end
  assert(w.heading._text == "Ready to apply" and w.primary._text == "Close" and w.body._text:find("nothing will change"))
  w.primary:Click(); assert(not w._shown and #calls == 0)
  ns.Print = realPrint
  print("SETUP OK")
end
local mm = frames.LittleTurtleMinimapButton; assert(mm and mm._shown)
fire("QUEST_ACCEPTED", 1)
local p = frames.LittleTurtleSharePrompt; assert(p and p._shown and p.button._text=="Share: Quest1")
assert(#pushed==0, "nothing shared without a click")
fire("QUEST_ACCEPTED", 5); fire("QUEST_ACCEPTED", 1); assert(p.button._text=="Share: Quest1", "unshareable and duplicate ignored")
onQuest[8]=true; fire("QUEST_ACCEPTED", 8); assert(p.button._text=="Share: Quest1", "skips when party has it")
fire("QUEST_ACCEPTED", 3, 7); assert(p.button._text=="Share: Quest1 (+1 more)")
combat = true; p.button:Click(); assert(#pushed==0 and p._shown); combat = false
p.button:Click(); assert(pushed[1]==1 and selected==99 and p.button._text=="Share: Quest7")
p.button:Click(); assert(pushed[2]==7 and not p._shown)
-- minimap left-click: queues all, then shares next
mm._scripts.OnClick(mm, "LeftButton"); assert(p._shown and p.button._text=="Share: Quest1 (+1 more)" and #pushed==2)
mm._scripts.OnClick(mm, "LeftButton"); assert(pushed[3]==1 and p.button._text=="Share: Quest7")
p.close:Click(); assert(not p._shown)
mm._scripts.OnClick(mm, "RightButton"); assert(ns.modules.PartyQuests.db.active==true)
ns.modules.PartyQuests.db.active=false; ns.modules.PartyQuests:OnOptionChanged("active", false)
fire("QUEST_ACCEPTED", 11); assert(not p._shown)
ns.modules.PartyQuests.db.active=true
assert(ns.commands.party==nil)
-- share all
SlashCmdList.LITTLETURTLE("share"); assert(p._shown and p.button._text=="Share: Quest1 (+1 more)")
inGroup=false; fire("GROUP_ROSTER_UPDATE"); assert(not p._shown)
fire("QUEST_ACCEPTED", 12); assert(not p._shown, "solo: nothing queued")
inGroup=true; inRaid=true; fire("QUEST_ACCEPTED", 12); assert(not p._shown); inRaid=false
fire("QUEST_ACCEPTED", 12); assert(p._shown); clock = 500; p.button:Click(); assert(#pushed==3 and not p._shown, "stale dropped")
SlashCmdList.LITTLETURTLE("disable partyquests"); assert(not mm._shown and not registered.QUEST_ACCEPTED)
print("PARTY OK")
''')
