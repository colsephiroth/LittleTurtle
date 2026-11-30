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
function CreateFrame(kind, name, parent, template) local f = mock(name or kind) f._template=template if name then frames[name]=f end return f end
function fire(e, ...) local f=registered[e] if f then f._scripts.OnEvent(f, e, ...) end end
UIParent = mock("UIParent"); UISpecialFrames = {}
C_Timer = { After = function(_, fn) timers[#timers+1]=fn end }
securecallfunction = function(fn, ...) return fn(...) end
SlashCmdList = {}
C_AddOns = { GetAddOnMetadata = function() return "0.1.0" end }
Settings = { VarType = { Boolean = "boolean" } }
function Settings.RegisterVerticalLayoutCategory(n) return { GetID=function() return 7 end } end
function Settings.RegisterAddOnSetting() return { SetValueChangedCallback=function() end } end
function Settings.CreateCheckbox() end
function Settings.RegisterAddOnCategory() end
Enum = { EditModeLayoutType = { Account = 1 } }
saved = { activeLayout = 1, layouts = {} }
C_EditMode = { ConvertStringToLayoutInfo=function() return {} end, GetLayouts=function() return saved end, SaveLayouts=function(d) saved=d end, SetActiveLayout=function(i) activeSet=i end }
bound = {}
SetBinding = function(k,c) bound[k]=c or "U" return true end
SaveBindings = function() end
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
