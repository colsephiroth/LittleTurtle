"""Loads the addon under Lua 5.1 against a mocked game and checks its behaviour.

    pip install lupa
    python3 tests/harness.py .

The mock keeps a "world": what the game holds on to between sessions (saved bindings, settings
per account and per character, Edit Mode layouts, OneForAll's data, the other addons Map marks
works with (Shortest Path Forever, QuestieDB, Questie, OpenMap) and their settings, the minimap
tracking, LittleTurtle's saved variables). login(name)
starts a new session on a character: everything unsaved is dropped, the
saved variables go through a plain-data copy as they would through their file, and the addon is
loaded again from the .toc. That is what lets "the next login" and "a second character" be tested.

The bindings have the game's defaults behind them (LoadBindings brings them back), a list of
binding commands with their keys (GetNumBindings, GetBinding), the client's build (GetBuildInfo),
and customise() for a player who has changed, cleared and added keys, also to macros and other
addons' buttons.

newVersion(ns), when a test sets it, changes LittleTurtle's data files at every login from then
on: a later version of the addon, which the setup features have to follow by themselves.
legacy() strips the saved data down to what the releases v1 and v2 left behind, and asV2, as
newVersion, sets the data files back to those of v2: the two together are a setup v2 made.

The help window's pages are compared line by line with the text the owner agreed (reads), and
README.md and the CurseForge description are read too: what the short pages leave out has to be
in the README.

With world.prompts set, the other addons LittleTurtle installs behave at login as the real ones
do by their source: each decides at its own moment, from its own saved setting, whether to show
its first-time window, and `shown` counts what the player was shown. That is what the Other
addons feature is tested against. runTimers(upTo) runs only the timers that are due by then.
With world.questieProfiles set as well, Questie has AceDB's profiles, a start-up that ends after
the pass and its migrations at every load: what Questie's "LittleTurtle" profile is tested against.

A mock frame keeps its parent and children, anchors, scale, alpha, strata, level and scripts, and
the game's refusal to move a protected frame in combat (`blocked`). minimapSetup(o), when a test
sets it, fills the minimap with other addons' buttons, the game's own parts and LibDBIcon before
LittleTurtle loads: what the Minimap buttons module is tested against.

It prints OPTIONS OK, KEYS OK, SNAPSHOT OK, AUTO OK, RESTORE OK, INTRO OK, MARKS OK, UPDATE OK,
ADDONS OK, BUTTONS OK and PARTY OK (last). It is a mock: it proves logic and syntax, not that the real client
behaves the same.
"""
import sys, lupa.lua51 as l
root=sys.argv[1]; lua=l.LuaRuntime()
files=[ln.strip().replace(chr(92),'/') for ln in open(f"{root}/LittleTurtle.toc") if ln.strip() and not ln.strip().startswith("#")]

# ---------------------------------------------------------------------------------------------
# The mocked game
lua.execute(r'''
say = print                      -- the harness's own output
chat = {}                        -- what the addon printed to the chat window
print = function(...)
  local parts = {}
  for i = 1, select("#", ...) do parts[i] = tostring((select(i, ...))) end
  chat[#chat+1] = table.concat(parts, " ")
end
-- true when a chat line holds this text
function said(text) for _, line in ipairs(chat) do if line:find(text, 1, true) then return true end end return false end

function copy(v) if type(v) ~= "table" then return v end local o = {} for k, x in pairs(v) do o[k] = copy(x) end return o end
function count(t) local n = 0 for _ in pairs(t) do n = n + 1 end return n end
-- the first difference between two values, or nil
function diff(a, b, path)
  path = path or "value"
  if type(a) ~= "table" or type(b) ~= "table" then
    if a ~= b then return path..": "..tostring(a).." but expected "..tostring(b) end
    return nil
  end
  for k, v in pairs(a) do local d = diff(v, b[k], path.."."..tostring(k)) if d then return d end end
  for k, v in pairs(b) do if a[k] == nil then return path.."."..tostring(k)..": nil but expected "..tostring(v) end end
end
function equal(a, b) return diff(a, b) == nil end
function identical(a, b, what) local d = diff(a, b) if d then error((what or "not the same")..": "..tostring(d), 2) end end
-- what saved variables go through: only plain data survives a file
function plain(v, path)
  path = path or "saved"
  local t = type(v)
  if t == "table" then
    local o = {}
    for k, x in pairs(v) do
      assert(type(k) == "string" or type(k) == "number", path.." has a key of type "..type(k))
      o[k] = plain(x, path.."."..tostring(k))
    end
    return o
  end
  assert(t == "nil" or t == "boolean" or t == "number" or t == "string", path.." holds a "..t)
  return v
end

-- frames ---------------------------------------------------------------------------------------
registered = {}; timers = {}; frames = {}
unknownEvents = {}               -- events this client does not have: registering one is an error
failTemplates = {}               -- templates this client does not have: CreateFrame with one is an error
-- roughly what a wrapped font string measures: 15 pixels a line, 72 characters to a line
local function textHeight(text)
  local lines = 0
  for line in ((text or "").."\n"):gmatch("(.-)\n") do lines = lines + math.max(1, math.ceil(#line / 72)) end
  return lines * 15
end
-- A frame keeps what the Minimap buttons module reads and changes: its parent and children, its
-- anchors, scale, alpha, strata and level with the two "fixed" flags, and whether it is
-- protected. In combat the game refuses to move, show or hide a protected frame, or one with a
-- protected child: `blocked` lists what was refused.
blocked = {}
local function protected(s)
  if s._protected then return true end
  for _, child in ipairs(s._children or {}) do if protected(child) then return true end end
  return false
end
secure = false   -- true while the game's own code, or a frame's own secure code, is at work: nothing is refused then
local function denied(s, what)
  if not secure and combat and protected(s) then blocked[#blocked+1] = what.." "..tostring(s._name) return true end
  return false
end
-- SetPoint(point [, relativeTo] [, relativePoint] [, x, y]) as the game reads it
local function anchor(s, point, a, b, c, d)
  local to, toPoint, x, y = s._parent, point, 0, 0
  if type(a) == "number" then x, y = a, b
  else
    if a ~= nil then to = a end
    if type(b) == "number" then x, y = b, c else toPoint, x, y = b or point, c or 0, d or 0 end
  end
  return { point, to, toPoint, x, y }
end
local function mock(name)
  local o = { _name=name, _scripts={}, _shown=true }
  return setmetatable(o, { __index = function(t,k)
    if k=="SetScript" then return function(s,ev,fn) s._scripts[ev]=fn end end
    if k=="GetScript" then return function(s,ev) return s._scripts[ev] end end
    if k=="HookScript" then return function(s,ev,fn) local old = s._scripts[ev] s._scripts[ev] = function(...) if old then old(...) end fn(...) end end end
    if k=="GetName" then return function(s) return s._named end end
    if k=="GetObjectType" then return function(s) return s._kind end end
    if k=="IsObjectType" then return function(s,kind) return s._kind == kind or kind == "Frame" and s._kind == "Button" end end
    if k=="GetParent" then return function(s) return s._parent end end
    if k=="SetParent" then return function(s,p)
      if denied(s, "SetParent") then return end
      if s._parent and s._parent._children then for i, c in ipairs(s._parent._children) do if c == s then table.remove(s._parent._children, i) break end end end
      s._parent = p
      if p then
        p._children = rawget(p, "_children") or {}; p._children[#p._children+1] = s
        if not s._fixedStrata then s._strata = p:GetFrameStrata() end
        if not s._fixedLevel then s._level = p:GetFrameLevel() + 1 end
      end
    end end
    if k=="GetChildren" then return function(s) return unpack(s._children or {}) end end
    if k=="SetPoint" then return function(s,point,...)
      if denied(s, "SetPoint") then return end
      s._points = rawget(s, "_points") or {}
      local entry, at = anchor(s, point, ...), #s._points + 1
      for i, old in ipairs(s._points) do if old[1] == point then at = i end end
      s._points[at] = entry
    end end
    if k=="ClearAllPoints" then return function(s) if denied(s, "ClearAllPoints") then return end s._points = {} end end
    if k=="GetNumPoints" then return function(s) return #(s._points or {}) end end
    if k=="GetPoint" then return function(s,i) local e = (s._points or {})[i or 1] if e then return e[1], e[2], e[3], e[4], e[5] end end end
    if k=="SetScale" then return function(s,v) if denied(s, "SetScale") then return end s._scale=v end end
    if k=="GetScale" then return function(s) return s._scale or 1 end end
    if k=="SetAlpha" then return function(s,v) s._alpha=v end end
    if k=="GetAlpha" then return function(s) return s._alpha or 1 end end
    if k=="SetFrameStrata" then return function(s,v) if denied(s, "SetFrameStrata") then return end s._strata=v end end
    if k=="GetFrameStrata" then return function(s) return s._strata or "MEDIUM" end end
    if k=="SetFrameLevel" then return function(s,v) if denied(s, "SetFrameLevel") then return end s._level=v end end
    if k=="GetFrameLevel" then return function(s) return s._level or 1 end end
    if k=="SetFixedFrameStrata" then return function(s,v) s._fixedStrata=not not v end end
    if k=="HasFixedFrameStrata" then return function(s) return s._fixedStrata == true end end
    if k=="SetFixedFrameLevel" then return function(s,v) s._fixedLevel=not not v end end
    if k=="HasFixedFrameLevel" then return function(s) return s._fixedLevel == true end end
    if k=="IsProtected" then return function(s) return protected(s), s._protected == true end end
    if k=="IsMouseOver" then return function(s) return s._mouseOver == true end end
    if k=="SetClampedToScreen" then return function(s,v) s._clamped=not not v end end
    if k=="GetWidth" then return function(s) return s._width end end
    if k=="GetCenter" then return function(s) if s._center then return s._center[1], s._center[2] end end end
    if k=="GetEffectiveScale" then return function(s) return s._effective or 1 end end
    if k=="RegisterEvent" then return function(s,e) if unknownEvents[e] then error("Attempt to register unknown event "..e) end registered[e]=s end end
    if k=="UnregisterEvent" then return function(s,e) registered[e]=nil end end
    if k=="SetText" then return function(s,v) s._text=v end end
    if k=="Show" then return function(s) if denied(s, "Show") then return end local was = s._shown s._shown=true if not was and s._scripts.OnShow then s._scripts.OnShow(s) end end end
    if k=="Hide" then return function(s) if denied(s, "Hide") then return end local was = s._shown s._shown=false if was and s._scripts.OnHide then s._scripts.OnHide(s) end end end
    if k=="SetShown" then return function(s,v) if v then s:Show() else s:Hide() end end end
    if k=="CreateFontString" or k=="CreateTexture" then return function() return mock(k) end end
    if k=="IsShown" then return function(s) return s._shown end end
    if k=="SetAttribute" then return function(s,a,v) s["_attr_"..a]=v end end
    if k=="Click" then return function(s) s._scripts.OnClick(s) end end
    if k=="SetChecked" then return function(s,v) s._checked=not not v end end
    if k=="SetTexture" then return function(s,v) s._texture=v s._atlas=nil end end
    if k=="SetAtlas" then return function(s,v) s._atlas=v end end
    if k=="SetDesaturated" then return function(s,v) s._desaturated=not not v end end
    if k=="SetVertexColor" then return function(s,r,g,b) s._colour={ r, g, b } end end
    if k=="GetChecked" then return function(s) return s._checked end end
    if k=="SetSize" then return function(s,w,h) if denied(s, "SetSize") then return end s._width=w s._height=h end end
    if k=="SetWidth" then return function(s,v) s._width=v end end
    if k=="SetHeight" then return function(s,v) s._height=v end end
    if k=="GetHeight" then return function(s) return s._height end end
    if k=="GetStringHeight" then return function(s) return textHeight(s._text) end end
    if k=="TitleText" or k=="TitleContainer" or k=="StartMoving" or k=="StopMovingOrSizing" or k=="Text" then return nil end
    -- the game's methods are capitalised; anything else is a field the addon has not set
    if type(k) ~= "string" or not k:match("^%u") then return nil end
    return function() end
  end })
end
function CreateFrame(kind, name, parent, template)
  if template and failTemplates[template] then error("Couldn't find inherited node: "..template) end
  local f = mock(name or kind) f._template=template f._kind=kind f._named=name
  if parent then f:SetParent(parent) end
  if template == "BasicFrameTemplateWithInset" then f.CloseButton = mock("CloseButton") end
  if name then frames[name]=f end
  return f
end
function fire(e, ...) local f=registered[e] if f then f._scripts.OnEvent(f, e, ...) end end
UIParent = mock("UIParent"); UIParent._height = 768; UIParent._width = 1024
-- what hooksecurefunc does to a method of a table: the hook runs after it, with the same arguments
function hooksecurefunc(object, method, hook)
  if type(object) == "string" then object, method, hook = _G, object, method end
  local original = object[method]
  assert(type(original) == "function", "hooksecurefunc: no function "..tostring(method))
  rawset(object, method, function(...) local a, b, c, d, e = original(...) hook(...) return a, b, c, d, e end)
end
C_Timer = { After = function(delay, fn) timers[#timers+1] = { delay = delay, fn = fn } end }
-- runs the timers that are waiting now, the shortest wait first (those that wait equally long in
-- the order they were started); the ones they start wait for the next call. With `upTo`, only
-- the ones that wait at most that many seconds: the others keep waiting.
function runTimers(upTo)
  local due, rest = {}, {}
  for i, t in ipairs(timers) do t.started = i if not upTo or t.delay <= upTo then due[#due+1] = t else rest[#rest+1] = t end end
  table.sort(due, function(a, b) if a.delay ~= b.delay then return a.delay < b.delay end return a.started < b.started end)
  timers = rest
  for _, t in ipairs(due) do t.fn() end
end
securecallfunction = function(fn, ...) return fn(...) end
errors = {}                      -- what reached the game's error handler
geterrorhandler = function() return function(e) errors[#errors+1] = tostring(e) end end
SlashCmdList = {}
C_AddOns = { GetAddOnMetadata = function(addon) return addon == "OneForAll" and "6.5.0" or "0.1.0" end,
  IsAddOnLoaded = function(addon) local loaded = world.addons[addon] == true return loaded, loaded end }
ReloadUI = function() error("ReloadUI is protected") end
-- the game's tooltip: who it is shown for, and its lines
GameTooltip = { lines = {} }
function GameTooltip:SetOwner(owner) self.owner, self.lines = owner, {} end
function GameTooltip:AddLine(text) self.lines[#self.lines + 1] = text end
function GameTooltip:Show() end
function GameTooltip:Hide() self.owner, self.lines, self.fading = nil, {}, nil; self.hides = (self.hides or 0) + 1 end
-- The fade the game starts when the mouse leaves a unit or an object: the tooltip is still up.
-- `anchor` is its first anchor ({ point, relativeTo, relativePoint, x, y }), nil for none.
function GameTooltip:FadeOut() self.fading = true; self.fades = (self.fades or 0) + 1 end
function GameTooltip:GetPoint(i) assert(i == 1) if self.anchor then return unpack(self.anchor) end end
gameTooltipFadeOut = GameTooltip.FadeOut; realFadeOut = gameTooltipFadeOut   -- (a new session has the game's own function again: see login)
-- the health bar under a unit's tooltip (also GameTooltip.StatusBar); `sets` counts the calls
realStatusBar = { sets = 0, SetAlpha = function(self, value) assert(self == realStatusBar and (value == 0 or value == 1), "bar:SetAlpha(0 or 1)") self.alpha, self.sets = value, self.sets + 1 end }
GameTooltipStatusBar = realStatusBar
GameTooltipDefaultContainer = { name = "GameTooltipDefaultContainer" }
function GameTooltip:IsOwned(frame) return self.owner == frame end

-- the minimap --------------------------------------------------------------------------------------
-- minimapSetup(o), when a test sets it, runs at every login once the game has made the Minimap
-- and before LittleTurtle loads: it makes the other addons' minimap buttons, the game's own
-- minimap parts, and LibDBIcon. Without it the minimap has no children but LittleTurtle's own.
-- A named frame of minimap-button size on the rim, as an addon makes one by hand.
function minimapButton(name, parent, o)
  o = o or {}
  local b = CreateFrame(o.kind or "Button", name, parent or Minimap)
  b:SetSize(o.width or 31, o.height or 31)
  b:SetFrameStrata("MEDIUM"); b:SetFrameLevel(8)
  b:SetPoint("CENTER", Minimap, "CENTER", o.x or 52, o.y or -52)
  return b
end
-- LibDBIcon, as far as LittleTurtle uses it (GetButtonList, GetMinimapButton, the callback
-- "LibDBIcon_IconCreated"), behaving as the real one does by its public behaviour: a button is a
-- child of the Minimap with fixed strata and level, it has drag scripts that write its place on
-- the rim into its addon's settings (`db.minimapPos`), a "show on mouseover" button has a fade
-- and no alpha, and Refresh anchors it on the rim again, as it does at start-up and on a drag.
function iconLibrary()
  local lib = { objects = {}, order = {}, listeners = {} }
  function lib:Register(name, o)
    o = o or {}
    local b = minimapButton(o.frame or "LibDBIcon10_"..name, Minimap, o)   -- (o.frame: a LibDBIcon that names its buttons otherwise)
    b:SetFixedFrameStrata(true); b:SetFixedFrameLevel(true)
    b.db = { minimapPos = o.pos or 200 }
    b:SetScript("OnDragStart", function(self) self.db.minimapPos = self.db.minimapPos + 1; lib:Refresh(name) end)
    b:SetScript("OnDragStop", function() end)
    if o.mouseover then b.fadeOut = { stopped = 0, Stop = function(fade) fade.stopped = fade.stopped + 1 end }; b:SetAlpha(0) end
    if o.hide then b:Hide() end
    self.objects[name] = b; self.order[#self.order+1] = name
    for _, listener in ipairs(copy(self.listeners)) do listener.fn("LibDBIcon_IconCreated", b, name) end
    return b
  end
  function lib:GetButtonList() return copy(self.order) end
  function lib:GetMinimapButton(name) return self.objects[name] end
  function lib.RegisterCallback(target, event, fn)
    assert(type(target) == "table" and event == "LibDBIcon_IconCreated" and type(fn) == "function", "RegisterCallback(target, event, function)")
    lib.listeners[#lib.listeners+1] = { target = target, fn = fn }
  end
  function lib:Refresh(name) local b = self.objects[name] b:ClearAllPoints() b:SetPoint("CENTER", Minimap, "CENTER", b.db.minimapPos, -b.db.minimapPos) end
  LibStub = setmetatable({}, { __call = function(_, major, silent)
    if major == "LibDBIcon-1.0" then return lib end
    assert(silent, "Cannot find a library instance of "..tostring(major))
  end })
  return lib
end
cursor = { 0, 0 }; GetCursorPosition = function() return cursor[1], cursor[2] end

-- the options pages ------------------------------------------------------------------------------
-- `panel` is the main page and `subpanel` the sub-page ("LittleTurtle > Keybindings"): what each
-- layout holds, in the order it was added. A row is a header { kind="header", name, tooltip }, a
-- checkbox or dropdown { kind, name, variable, tooltip, setting }, or a button { kind="button",
-- name, text, click, tooltip }. `opened` counts how often the main page was opened, `openedSub`
-- the sub-page.
--
-- Parent and child rows, as the game has them (Blizzard_SettingControls.lua): a row is put under
-- another with SetParentInitializer(parent, predicate). It is indented while its parent is on the
-- same page (`indented`), and it is enabled while every predicate says yes. The game only asks
-- the predicates when the row is drawn and when the parent's setting says its value changed, so
-- `grey` is what the row shows: set when the row is put under its parent, and again each time
-- the parent's setting fires. A row that is out of date is what a missing NotifyUpdate looks like.
-- `noNesting = true` is a client whose rows have no SetParentInitializer.
panel = {}; subpanel = {}; opened = 0; openedSub = 0; noNesting = false
Settings = { VarType = { Boolean = "boolean", String = "string" } }
local MAIN, SUB = 7, 8
local function pageOf(category) return category.id == SUB and subpanel or panel end
local function row(e)
  e.predicates = {}
  function e:AddModifyPredicate(fn) assert(type(fn) == "function") self.predicates[#self.predicates+1] = fn end
  function e:EvaluateModifyPredicates() for _, fn in ipairs(self.predicates) do if not fn() then return false end end return true end
  function e:Look() self.grey = not self:EvaluateModifyPredicates() end
  if not noNesting then
    function e:SetParentInitializer(parent, predicate)
      assert(type(parent) == "table" and parent ~= self, "SetParentInitializer(parent, predicate): a parent that is not the row itself")
      self.parent = parent
      if predicate then self:AddModifyPredicate(predicate) end
      if parent.setting then parent.setting.listeners[#parent.setting.listeners+1] = self end
      self:Look()
    end
  end
  return e
end
local function layoutOf(page) return { AddInitializer = function(_, initializer) assert(type(initializer) == "table") initializer.page = page page[#page+1] = initializer end } end
local function addTo(category, e) e.page = pageOf(category) e.page[#e.page+1] = e return e end
function Settings.RegisterVerticalLayoutCategory(n)
  assert(n == "LittleTurtle")
  return { id=MAIN, GetID=function() return MAIN end }, layoutOf(panel)
end
function Settings.RegisterVerticalLayoutSubcategory(parent, n)
  assert(type(parent) == "table" and parent.id == MAIN and type(n) == "string", "RegisterVerticalLayoutSubcategory(parentCategory, name)")
  subName = n
  return { id=SUB, GetID=function() return SUB end }, layoutOf(subpanel)
end
-- A setting says its value changed to its own callback and to the rows under its row, as the
-- game's callback registry does. `shown` is what its checkbox displays.
function settingSays(s, value)
  -- (told to update from inside its own callback, the game's setting would say so again from
  -- within the first time: the page must not do that)
  assert(not s.saying, s.variable.." is told to update while it is saying that it changed")
  s.saying = true
  s.shown = value
  local ok, problem = true, nil
  if s.changed then ok, problem = pcall(s.changed, s, value) end
  for _, child in ipairs(s.listeners) do child:Look() end
  s.saying = false
  if not ok then error(problem, 0) end
end
-- Telling it to update also runs its callback with the value it has, as the game's does.
function Settings.RegisterAddOnSetting(category, variable, key, tbl, kind, name, default)
  assert(type(category) == "table" and category.id, "a setting is registered with its category")
  return { category=category, variable=variable, key=key, tbl=tbl, name=name, default=default, listeners={},
    SetValueChangedCallback=function(s, fn) s.changed=fn end,
    NotifyUpdate=function(s) settingSays(s, s.tbl[s.key]) end }
end
-- as in the game, a control is added to its category's layout when it is created, and the row
-- comes back
function Settings.CreateCheckbox(category, setting, tooltip)
  assert(setting.category == category, "the checkbox goes on its setting's page")
  return addTo(category, row({ kind="checkbox", name=setting.name, variable=setting.variable, tooltip=tooltip, setting=setting }))
end
-- a setting whose value lives with the addon. `shown` is what its control displays: like the
-- game's, it only follows the value when the setting is set or told to notify.
function Settings.RegisterProxySetting(category, variable, kind, name, default, get, set)
  assert(type(category) == "table" and category.id and type(variable) == "string" and kind == "string" and type(name) == "string" and type(default) == "string"
    and type(get) == "function" and type(set) == "function", "RegisterProxySetting(category, variable, type, name, default, get, set)")
  local s = { category=category, variable=variable, kind=kind, name=name, default=default, listeners={} }
  function s:GetValue() return get() end
  function s:SetValue(v) set(v) self.shown = get() end
  function s:NotifyUpdate() self.shown = get() end
  return s
end
function Settings.CreateControlTextContainer()
  local data = {}
  return { Add = function(_, value, label) data[#data+1] = { value=value, label=label } end, GetData = function() return data end }
end
function Settings.CreateDropdown(category, setting, options, tooltip)
  assert(type(options) == "function", "a dropdown takes a function that returns its choices")
  assert(setting.category == category, "the dropdown goes on its setting's page")
  setting.shown = setting:GetValue()
  return addTo(category, row({ kind="dropdown", name=setting.name, variable=setting.variable, tooltip=tooltip, setting=setting, options=options }))
end
function Settings.RegisterAddOnCategory(category) assert(category.id == MAIN, "only the main page is registered: a sub-page comes with it") end
function Settings.OpenToCategory(id)
  if id == MAIN then opened = opened + 1 elseif id == SUB then openedSub = openedSub + 1 else error("no such page: "..tostring(id)) end
end
function CreateSettingsListSectionHeaderInitializer(name, tooltip) return row({ kind="header", name=name, tooltip=tooltip }) end
function CreateSettingsButtonInitializer(name, text, click, tooltip, searchable)
  assert(searchable ~= nil, "the game asserts that addSearchTags is given")
  return row({ kind="button", name=name, text=text, click=click, tooltip=tooltip })
end
-- a row by its variable, on either page
function box(variable)
  for _, page in ipairs({ panel, subpanel }) do for _, e in ipairs(page) do if e.variable == variable then return e end end end
end
-- a button by its name, on the main page
function pageButton(name) for _, e in ipairs(panel) do if e.kind == "button" and e.name == name then return e end end end
-- true while the row is indented under its parent: the game indents when the parent is on the page being shown
function indented(e) return e.parent ~= nil and e.parent.page == e.page end
-- ticks or unticks a checkbox the way the page does: the value is written, then the setting says so
function tick(variable, value) local s = box(variable).setting s.tbl[s.key] = value settingSays(s, value) end
-- the game's own "show action bar n" settings, on a client that has them (proxyBars)
proxyBars = false; proxyCalls = 0
local function barBit(name) local n = tonumber(tostring(name):match("^PROXY_SHOW_ACTIONBAR_(%d)$")) return n and 2 ^ (n - 2) end
-- Shortest Path Forever registers the level of its town-services layer as a game Setting when it
-- starts (spfSetting = false: a Shortest Path that does not). Setting it writes its table and runs
-- its callback, which paints the map and the minimap with what the table holds then: `painted`
-- keeps a copy per repaint. Whether the callback runs for a value that is not new is not known in
-- the real game; here it does not.
-- Its "Nearby services" button on the world map is a game Setting too (spfButtonSetting = false:
-- a Shortest Path that has none); its callback shows or hides the button at once: `mapButton` is
-- whether it is shown, `mapButtonRefreshes` how often the callback ran.
spfSetting = true; painted = {}
local SPF_LEVEL, SPF_BUTTON = "ShortestPathForever_townServices", "ShortestPathForever_nearbyMapButton"
-- Its "Arrow label" is a game Setting as well ("distance", "time" or "both"; UI/Settings.lua,
-- 1.51.4), whose callback redraws the arrow: `arrowLabels` counts that. spfArrowSetting = false:
-- a Shortest Path that has not registered it.
local SPF_ARROW = "ShortestPathForever_arrowLabel"
spfArrowSetting, arrowLabels = true, 0
-- Its "Key to plan a journey" too ("shift", its default, or "alt"; UI/Settings.lua, 1.51.5), read
-- at each click, so its callback does nothing: `journeyKeys` counts the values it took.
-- spfKeySetting = false: a Shortest Path that has not registered it.
local SPF_KEY = "ShortestPathForever_journeyKey"
spfKeySetting, journeyKeys = true, 0
function Settings.GetSetting(name)
  if name == SPF_ARROW then return ShortestPathForeverDB and spfSetting and spfArrowSetting and { name = name } or nil end
  if name == SPF_KEY then return ShortestPathForeverDB and spfSetting and spfKeySetting and { name = name } or nil end
  if name == SPF_LEVEL then return ShortestPathForeverDB and spfSetting and { name = name } or nil end
  if name == SPF_BUTTON then return ShortestPathForeverDB and spfSetting and spfButtonSetting and { name = name } or nil end
  if proxyBars and barBit(name) then return { name = name } end
end
function Settings.GetValue(name) local bit = barBit(name) return tonumber(me.cvars.enableMultiActionBars) % (bit * 2) >= bit end
function Settings.SetValue(name, value)
  if name == SPF_ARROW then
    assert(ShortestPathForeverDB and spfSetting and spfArrowSetting, "there is no setting named "..name)
    assert(value == "distance" or value == "time" or value == "both", "the arrow label is one of three")
    if ShortestPathForeverDB.arrowLabel ~= value then ShortestPathForeverDB.arrowLabel = value; arrowLabels = arrowLabels + 1 end
    return
  end
  if name == SPF_KEY then
    assert(ShortestPathForeverDB and spfSetting and spfKeySetting, "there is no setting named "..name)
    assert(value == "shift" or value == "alt", "the journey key is Shift or Alt")
    if ShortestPathForeverDB.journeyKey ~= value then ShortestPathForeverDB.journeyKey = value; journeyKeys = journeyKeys + 1 end
    return
  end
  if name == SPF_BUTTON then
    assert(ShortestPathForeverDB and spfSetting and spfButtonSetting, "there is no setting named "..name)
    assert(type(value) == "boolean", "the button is a switch")
    if spfButtonError == "ignored" then return end   -- (a Setting that takes the call and writes nothing)
    if spfButtonError then error(spfButtonError) end
    if ShortestPathForeverDB.nearbyMapButton ~= value then
      ShortestPathForeverDB.nearbyMapButton = value
      mapButton = value; mapButtonRefreshes = mapButtonRefreshes + 1
    end
    return
  end
  if name == SPF_LEVEL then
    assert(ShortestPathForeverDB and spfSetting, "there is no setting named "..name)
    assert(type(value) == "string", "the level is a text")
    if ShortestPathForeverDB.townServices ~= value then
      ShortestPathForeverDB.townServices = value
      painted[#painted+1] = copy(ShortestPathForeverDB)
    end
    return
  end
  local bit, current = barBit(name), tonumber(me.cvars.enableMultiActionBars)
  proxyCalls = proxyCalls + 1
  if (current % (bit * 2) >= bit) ~= value then me.cvars.enableMultiActionBars = tostring(current + (value and bit or -bit)) end
end

-- the world: what the game keeps between sessions ---------------------------------------------
-- the game's default bindings that matter here, which LoadBindings(the default set) brings back
defaultBindings = { Q="STRAFELEFT", E="STRAFERIGHT", R="REPLY", F="INTERACTTARGET", Z="TOGGLESHEATH", X="SITORSTAND",
  C="TOGGLECHARACTER0", V="NAMEPLATES", A="TURNLEFT", D="TURNRIGHT", G="TARGETLASTHOSTILE", T="ATTACKTARGET",
  ["SHIFT-UP"]="PREVIOUSACTIONPAGE", ["SHIFT-DOWN"]="NEXTACTIONPAGE",
  ["SHIFT-MOUSEWHEELUP"]="PREVIOUSACTIONPAGE", ["SHIFT-MOUSEWHEELDOWN"]="NEXTACTIONPAGE",
  ["ALT-Z"]="TOGGLEUI", ["SHIFT-R"]="REPLY2", ["CTRL-R"]="TOGGLEFPS", ["SHIFT-T"]="PETATTACK",
  B="OPENALLBAGS", SPACE="JUMP", NUMLOCK="TOGGLEAUTORUN", BUTTON1="CAMERAORSELECTORMOVE", BUTTON2="TURNORACTION",
  -- moving, and the game's two sound toggles (as the retail game has them: Ctrl-S switches the
  -- sound effects and the ambience off and on, Ctrl-M the music; not read from Forever)
  W="MOVEFORWARD", S="MOVEBACKWARD", ["CTRL-S"]="TOGGLESOUND", ["CTRL-M"]="TOGGLEMUSIC",
  PAD1="JUMP" }   -- a gamepad button: a default key that is not among the keys LittleTurtle asks for by name
for i, k in ipairs({ "1","2","3","4","5","6","7","8","9","0","-","=" }) do defaultBindings[k] = "ACTIONBUTTON"..i end
for i = 1, 6 do defaultBindings["SHIFT-"..i] = "ACTIONPAGE"..i end
for i, k in ipairs({ "1","2","3","4","5","6","7","8","9","0" }) do defaultBindings["CTRL-"..k] = "BONUSACTIONBUTTON"..i end
defaultClicks = { SELFCAST = "ALT" }
-- The binding commands this client has, which GetBinding lists: the game's own (no totem bar),
-- and one that another addon added. Anything else a key is bound to (a spell, a macro, an item,
-- a click on a button) is in no list.
function allCommands()
  local list, seen = {}, {}
  local function add(command) if not seen[command] then seen[command] = true list[#list+1] = command end end
  for i = 1, 12 do add("ACTIONBUTTON"..i) add("MULTIACTIONBAR1BUTTON"..i) add("MULTIACTIONBAR2BUTTON"..i) end
  for i = 1, 10 do add("BONUSACTIONBUTTON"..i) add("SHAPESHIFTBUTTON"..i) end
  local rest = {}
  for _, command in pairs(defaultBindings) do rest[#rest+1] = command end
  table.sort(rest)
  for _, command in ipairs(rest) do add(command) end
  add("OTHERADDON_TOGGLE")
  add("TOGGLEPINGLISTENER")
  return list
end
-- A player who has made the keybindings their own, in the game's key bindings panel and in other
-- addons. Every kind of difference from the defaults is in here.
function customise(bindings, modifiedClicks)
  bindings.Q = "TOGGLEAUTORUN"                               -- a default key bound to another command
  bindings.B = nil                                           -- a default key the player unbound; LittleTurtle never binds it
  bindings.V = nil                                           -- and one that LittleTurtle's keys include
  bindings["CTRL-F5"] = "MACRO Heal"                         -- a macro
  bindings["ALT-B"] = "CLICK OtherAddonButton1:LeftButton"   -- another addon's button
  bindings["SHIFT-MOUSEWHEELUP"] = "SPELL Ghost Wolf"        -- a spell, on a key that has a default
  bindings["ALT-CTRL-SHIFT-F9"] = "ITEM Hearthstone"         -- an item, with every modifier
  bindings.H = "OTHERADDON_TOGGLE"                           -- a command another addon added
  bindings.BUTTON4 = "JUMP"                                  -- a second key for a command (Space is the default)
  bindings.PADLSHOULDER = "JUMP"                             -- and a third: a gamepad button, which only the game's list knows
  bindings.NUMLOCK = "MACRO Autorun"                         -- a default key bound to a macro; LittleTurtle never binds it
  bindings["ALT-T"] = "MACRO Focus"                          -- a macro on a key that is LittleTurtle's while the extra bar is on Alt
  bindings.PAD1 = "MACRO Pad"                                -- a macro on a default key that only the game's defaults name
  bindings.BUTTON5 = "SITORSTAND"                            -- a key of the player's for a command LittleTurtle moves to another key
  modifiedClicks.SELFCAST = "CTRL"
  return bindings
end
-- settings the game keeps for the whole account, and the ones it keeps per character. One already
-- has the value LittleTurtle sets; showSwingTimer and showQuestLevel do not exist on this client.
-- The twelve settings of the owner's list of 2026-12-02 and the interact icon on objects (the
-- two rows from SoftTargetInteract to scriptErrors, and SoftTargetEnemy for the character) start on LittleTurtle's values in this
-- world, so that the counts of the older tests hold. Their own tests, at the end of the Other
-- addons block, start from the game's real defaults.
accountDefaults = { nameplateShowEnemies="1", nameplateShowClassColor="0", nameplateShowFriendlyClassColor="0", statusText="0",
  statusTextDisplay="NONE", xpBarText="0", countdownForCooldowns="0", displayFreeBagSlots="0",
  enableFloatingCombatText="0", showTutorials="1", showNPETutorials="1",
  SoftTargetInteract="3", SoftTargetIconGameObject="1", cameraSmoothStyle="1", occludedSilhouettePlayer="1", profanityFilter="0",
  autoAcceptQuickJoinRequests="1", pingMode="1", Sound_EnableSoundWhenGameIsInBG="1", Sound_NumChannels="128",
  Sound_MusicVolume="1", Sound_AmbienceVolume="1", scriptErrors="0",
  chatBubbles="1" }   -- the last one is not among the settings LittleTurtle sets: a later version of it may (see the last block but one)
-- (the raid frames' settings are the character's on the real client; of the two for the power
-- bars, the second already has the value LittleTurtle sets)
charDefaults = { enableMultiActionBars="1", autoLootDefault="0", showTargetOfTarget="0", combinedBags="0",   -- bar 2 shown, bar 3 hidden
  raidFramesDisplayClassColor="0", raidFramesDisplayPowerBars="0", raidFramesDisplayOnlyHealerPowerBars="0",
  SoftTargetEnemy="3", lootUnderMouse="0" }   -- not set by LittleTurtle either
-- OneForAll's saved data: a stored profile and the live settings that match it
local function ofaDefault() return { qol = { autoAccept = false, sellJunk = false, lootFeed = false }, nearbyAlertsEnabled = false, windowAlpha = 1,
  browse = { onlyFit = true }, tabs = { "dungeons" }, tabOrder = { "dungeons" } } end
-- The addons Map marks works with, as they are when first installed (Shortest Path Forever 1.51.2,
-- Questie 12.16.0), and the game's minimap tracking on a new character.
spfDefaults = { nearbyTab = true, nearbyMapButton = true, townServices = "off", minimapPins = true, mapFlightMasters = true, onlyMyProfessions = false, townServiceKinds = {},
  townServiceInnkeeper = true, townServiceStable = true, townServiceRepair = false, townServiceBank = true, townServiceMailbox = true,
  townServiceAuction = true, townServiceTransmog = true, townServiceBattlemaster = true, townServiceClass = true, townServiceWeapon = true,
  townServiceProfessions = true, townServiceFood = false, townServiceAmmunition = false, townServiceBags = false, townServiceReagents = false,
  townServiceBooks = false, townServiceGear = false }
questieDefaults = { Repair = false, Innkeeper = true, ["Class Trainer"] = false, Banker = false, ["Spirit Healer"] = false, ["Flight Master"] = true,
  Battlemaster = false, ["Weapon Master"] = false, Mailbox = true, Auctioneer = false, ["Meeting Stones"] = true }
-- OpenMap 0.8.15: the settings of its one module, "worldmap", as it fills them in when it loads.
-- Only some of its many settings are here: the ones Map marks sets (its icons, and unexplored
-- areas, which is a text: "show", "dim" or "hide"), and a few it must leave alone.
-- The last two are not defaults: this is an OpenMap whose two first-run questions were answered
-- by the player (its own map, no sharing), so that the Other addons feature has nothing to
-- answer here. The block about that feature starts from a new install instead (fresh()).
openMapDefaults = { enabled = true, icons = true, boats = true, zeppelins = true, flight = true, routes = false, foundOnly = false,
  guild = true, friends = true, friendsShare = false, group = true, playerArrow = true, coords = true, zoneLevels = true,
  dungeonLevels = true, allQuests = true, unexplored = "show", townsfolk = { repair = false, innkeeper = false },
  presetAsked = true, shareAsked = true,
  -- (the owner's settings of 2026-12-02, as OpenMap has them by default. reopenView has no
  -- default in OpenMap: it writes "player" the first time the map asks, which this save has
  -- seen. The two markers say that its Migrate has switched those two settings off once: this
  -- is a save that is not new. openMapUntouched below is a new install, without the three.)
  playerArrowOnTop = false, updateNotice = true, pinsShareGroup = false, pinsGroupAdd = false, zoomHidePins = false, moveFade = 0,
  soften = false, explore = false, minimapButton = false, chart = false,
  reopenView = "player", zoomHidePinsOff = true, softenOff = true }
openMapUntouched = { reopenView = true, zoomHidePinsOff = true, softenOff = true }   -- what a new install does not have yet
-- what Map marks saves of the settings of 2026-12-02 on that save: each had another value. omb{...}
-- is a backup with these in it.
openMapOwners = { playerArrowOnTop = false, allQuests = true, updateNotice = true, pinsShareGroup = false, pinsGroupAdd = false, coords = true,
  zoomHidePins = false, moveFade = 0, soften = false, reopenView = "player", explore = false, minimapButton = false, chart = false }
function omb(t) for k, v in pairs(openMapOwners) do if t[k] == nil then t[k] = v end end return t end
-- OpenMap holds these two of the game's settings at "0" while its own coordinates show
openMapCoords = { "worldMapShowPlayerCoords", "worldMapShowCursorCoords" }
-- The tracking list in the game's order, with the names it shows (not the filters' names, and not
-- in the filters' order: a kind is only known by its filter). The first one is a tracking spell.
trackingTypes = { { name = "Erzsuche", spell = 2580 }, { name = "Bankier", filter = "Banker" }, { name = "Briefkasten", filter = "Mailbox" },
  { name = "Reparatur", filter = "Repair" }, { name = "Flugmeister", filter = "TaxiNode" }, { name = "Gastwirt", filter = "Innkeeper" },
  { name = "Stallmeister", filter = "Stablemaster" }, { name = "Kampfmeister", filter = "Battlemaster" }, { name = "Klassenlehrer", filter = "TrainerClass" },
  { name = "Berufslehrer", filter = "TrainerProfession" }, { name = "Auktionator", filter = "Auctioneer" }, { name = "Niedrigstufige Quests", filter = "TrivialQuests" } }
-- what is tracked, by filter name (the spell by its own name)
trackingDefaults = { Erzsuche = true, Banker = true, Mailbox = true, Repair = true, TaxiNode = false, Innkeeper = true, Stablemaster = true,
  Battlemaster = false, TrainerClass = true, TrainerProfession = false, Auctioneer = false, TrivialQuests = false }
function newWorld()
  world = {
    bindings = copy(defaultBindings), clicks = copy(defaultClicks),    -- the account's saved bindings
    cvars = copy(accountDefaults),
    layouts = {},                                                       -- Edit Mode's saved layouts
    ofa = { profiles = { Default = ofaDefault() }, qol = ofaDefault().qol, nearbyAlertsEnabled = false, window = { alpha = 1 }, dungeonBrowse = { onlyFit = true } },
    addons = {},                                                        -- which of ShortestPathForever, QuestieDB, Questie, OpenMap are installed
    spf = nil, questie = nil,                                           -- Shortest Path's table and Questie's profile, once they have run
    openmap = nil,                                                      -- OpenMap's saved variables (OpenMapDB), once it has run
    chars = {},
  }
  LittleTurtleDB = nil
  bindingCommands = allCommands()
  unknownEvents, failTemplates, proxyBars, editModeError, bindingError, saveError = {}, {}, false, nil, nil, nil
  clientBuild = "58238"
  -- the modern client: the default binding set is named by an enum, and there is no DEFAULT_BINDINGS
  Enum.BindingSet, DEFAULT_BINDINGS, defaultSet, refused, stuck, bareBindings = { Default = 0, Account = 1, Character = 2 }, nil, 0, {}, {}, false
  quietBindings = false
  GetBindingKey = keysOf
  C_Minimap, Enum.MinimapTrackingFilter, spfSetting, questieStarted, questieError = realMinimap, copy(trackingFilters), true, true, nil
  spfButtonSetting, spfButtonError = true, nil
  nameplateError, arrowError, levelError, iconError = nil, nil, nil, nil
  openMapBuilt, openMapError = true, nil
  minimapSetup, LeaPlusDB, OneForAllMinimapCollector = nil, nil, nil   -- no other addon has a minimap button, and none collects them
  newVersion = nil   -- newVersion(ns) changes LittleTurtle's data files at every login from then on: an update of the addon
  -- the other addons' first-time windows: nothing of an earlier world is left
  QuestieTrace, QuestieTraceCore, ForeverFishing, ForeverFishingDB, SpokenEnv, BAGANATOR_CONFIG = nil, nil, nil, nil, nil, nil
  BAGANATOR_CURRENT_PROFILE, Baganator, Baganator_WelcomeFrame, bagsRan, bagsImportError, bagsWelcomeBroken = nil, nil, nil, false, nil, nil
  ofaWelcomeId, ofaNewsId, openMapVersion, spfVersion, ffSchema, questieSlow = "6.0.0", "6.5.0", "v0.8.15", "1.51.2", 6, 5
  questieThemeError, questieResetError, promptsTweak = nil, nil, nil
  questieApiSetup = nil   -- questieApiSetup(): a Questie with Questie.API's call for the draw order (12.21.0), see questieApi
  trackerError = nil
end

-- A new session on a character. Options for a character's first login: class, set (2 = its own
-- bindings), bindings and clicks (those bindings), layout (the active layout's number), cvars, bags (its Baganator profile). For the session: combat,
-- layouts=false (Edit Mode has not announced its layouts), world=false (still on the loading
-- screen), wait=false (the timers have not run yet), noOneForAll, tracking=false (the game has not
-- loaded its minimap tracking yet).
function login(name, o)
  o = o or {}
  local c = world.chars[name]
  if not c then
    c = { class = o.class or "WARRIOR", set = o.set or 1, cvars = copy(charDefaults), activeLayout = o.layout or 1,
      ofa = { profile = "Default", tabs = { "dungeons" }, tabOrder = { "dungeons" } }, tracking = copy(trackingDefaults),
      bagsProfile = o.bags }   -- (o.bags: the Baganator profile the character is on already)
    if c.set == 2 then c.bindings, c.clicks = copy(o.bindings or world.bindings), copy(o.clicks or world.clicks) end
    for k, v in pairs(o.cvars or {}) do c.cvars[k] = v end
    world.chars[name] = c
  end
  -- (QuestieTrace and Forever Fishing keep their saved variables in globals that their own code
  -- replaces: what the last session of this world left in them is what was saved)
  if world.prompts and lastWorld == world then
    world.trace = type(QuestieTrace) == "table" and plain(QuestieTrace) or nil
    world.ff = type(ForeverFishingDB) == "table" and plain(ForeverFishingDB) or nil
    -- (and Baganator's two, where it ran: the account's settings and the last character's profile name)
    if bagsRan then world.bags, me.bagsProfile = type(BAGANATOR_CONFIG) == "table" and plain(BAGANATOR_CONFIG) or nil, BAGANATOR_CURRENT_PROFILE end
  end
  lastWorld = world
  me, playerName = c, name
  -- saved variables come back from their files; everything that was not saved is gone
  LittleTurtleDB = plain(LittleTurtleDB)
  world.ofa, c.ofa = plain(world.ofa), plain(c.ofa)
  OneForAllDB, OneForAllCharDB, OneForAll = world.ofa, c.ofa, realOneForAll
  if o.noOneForAll then OneForAllDB, OneForAllCharDB, OneForAll = nil, nil, nil end
  -- what OneForAll does, not LittleTurtle (its UI/Profiles.lua, 6.5.0): when it starts, the
  -- character's profile is copied into the live settings (here: its qol table, the window's
  -- alpha and one of its other account-wide settings)
  local profile = world.ofa.profiles[c.ofa.profile]
  if profile then
    world.ofa.qol = copy(profile.qol)
    if profile.windowAlpha ~= nil then world.ofa.window.alpha = profile.windowAlpha end
    if profile.nearbyAlertsEnabled ~= nil then world.ofa.nearbyAlertsEnabled = profile.nearbyAlertsEnabled end
  end
  -- the addons Map marks works with, where installed. Shortest Path fills in the defaults its
  -- table lacks; QuestieDB is found by its global; Questie's profile is one for every character
  -- (its defaults are in it already), and Questie has finished starting unless questieStarted says not.
  ShortestPathForeverDB, LibQuestieDB, Questie, QuestieLoader = nil, nil, nil, nil
  -- Questie's icon frames and the world map are the session's: none yet, and the map is closed
  -- with no arrow on it (the game places that when the map first opens)
  for _, name in ipairs(questIconNames or {}) do _G[name] = nil end
  questIconNames, questieMap, drawOrders, drawOrderError, arrowPins, arrowLooks = {}, nil, 0, nil, {}, 0
  WorldMapFrame = CreateFrame("Frame", "WorldMapFrame"); WorldMapFrame._shown = false
  WorldMapFrame.EnumeratePinsByTemplate = function(self, template)
    assert(self == WorldMapFrame and template == "GroupMembersPinTemplate", "WorldMapFrame:EnumeratePinsByTemplate(template)")
    arrowLooks = arrowLooks + 1
    if arrowError then error(arrowError) end
    local i = 0
    return function() i = i + 1 return arrowPins[i] end
  end
  if world.addons.ShortestPathForever then
    world.spf = plain(world.spf or {})
    for k, v in pairs(spfDefaults) do if world.spf[k] == nil then world.spf[k] = copy(v) end end
    if world.prompts and world.spf.whatsNew == nil then world.spf.whatsNew = true end   -- (1.51.x has this setting, on by default)
    ShortestPathForeverDB = world.spf
    mapButton = world.spf.nearbyMapButton ~= false   -- (as Shortest Path shows its button when it starts)
  end
  if world.addons.QuestieDB then LibQuestieDB = {} end
  if world.addons.Questie then
    world.questie = plain(world.questie or { townsfolkConfig = copy(questieDefaults), nameplateEnabled = true, nameplateTargetFrameEnabled = true, lowLevelStyle = 1, enableTurnins = true })
    Questie = { started = questieStarted, db = { profile = world.questie } }
    questieMap = { utils = { SetDrawOrder = questieDrawOrder } }   -- (a table of its own each session: a hook is for the session)
    questieBase, questieManualBase = nil, nil                       -- (no other addon has moved its levels yet this session)
    -- (as in Questie, a module that is asked for and does not exist comes back as an empty one)
    QuestieLoader = { ImportModule = function(self, name)
      assert(self == QuestieLoader, "QuestieLoader:ImportModule(name)")
      return ({ QuestieMenu = questieMenu, QuestieNameplate = questieNameplate, QuestieMap = questieMap, AvailableQuests = questieAvailable,
        MapIconVisibility = questieIcons,
        QuestieOptionsUtils = world.prompts and questieUtils or nil, QuestieQuest = world.prompts and questieQuest or nil,
        QuestieTracker = world.prompts and questieTracker or nil })[name] or { private = {} }
    end }
    if questieApiSetup then Questie.API = questieApiSetup() end
  end
  -- OpenMap, where installed: one table of settings for the account, in which it fills in what
  -- is missing when it loads, and one per character (OpenMapCharDB), which holds what it remembers
  -- and a character's own choice for unexplored areas (unexploredOwn with unexplored). Its
  -- namespace is the global OpenMap; its one module's `db` and `char` are those tables. With
  -- openMapBuilt = false it has not built its map yet in this session.
  OpenMapDB, OpenMapCharDB, OpenMap, openMapModule = nil, nil, nil, nil
  if world.addons.OpenMap then
    local newInstall = not (world.openmap and world.openmap.worldmap)   -- what OpenMap calls `fresh`
    world.openmap = plain(world.openmap or {})
    world.openmap.worldmap = world.openmap.worldmap or {}
    -- (its mod.Migrate, for a save that is not new: two settings are switched off once, each
    -- behind a marker. Then its defaults fill in what is missing; a new install has neither
    -- marker, and no reopenView until its map asks for one)
    local om = world.openmap.worldmap
    -- (a world without prompts starts from a save that is not new, unless world.openMapFresh says so)
    local untouched = newInstall and (world.prompts or world.openMapFresh)
    if not newInstall then
      if not om.zoomHidePinsOff then om.zoomHidePins, om.zoomHidePinsOff = false, true end
      if not om.softenOff then om.soften, om.softenOff = false, true end
    end
    if untouched then world.openMapNew = true end
    for k, v in pairs(world.prompts and openMapNew or openMapDefaults) do
      if om[k] == nil and not (world.openMapNew and openMapUntouched[k]) then om[k] = copy(v) end
    end
    openMapFresh = world.prompts and newInstall or nil
    c.openmap = plain(c.openmap or {})
    c.openmap.worldmap = c.openmap.worldmap or {}
    OpenMapDB, OpenMapCharDB = world.openmap, c.openmap
    openMapModule = { db = OpenMapDB.worldmap, char = OpenMapCharDB.worldmap, enabled = OpenMapDB.worldmap.enabled and true or nil, Refresh = openMapRefresh,
      RefreshLauncher = openMapLauncher }
    -- (at its PLAYER_LOGIN: its minimap button as the setting says, and the game's two map
    -- coordinates held off while its own show)
    openMapButton = OpenMapDB.worldmap.enabled and OpenMapDB.worldmap.minimapButton and true or false
    if OpenMapDB.worldmap.enabled then openMapHolds(openMapModule) end
    OpenMap = { GetModule = function(self, key) assert(self == OpenMap and key == "worldmap", 'OpenMap:GetModule("worldmap")') return openMapModule end,
      MapStitch = { IsBuilt = function() return openMapBuilt end } }
    if world.prompts then openMapModule.fresh, OpenMap.MapChangelog = openMapFresh, { { version = openMapVersion }, { version = "v0.8.3" } } end
  end
  -- the other addons that load before LittleTurtle, as they are once their own ADDON_LOADED has run
  shown, questieThemes, questieResets, questieShows, questieInCombat = {}, 0, 0, nil, false
  questieReloads, questieSwitches, questieMigrated, questieMigration, questieConfigs = 0, 0, 0, 57, 0
  if Questie then Questie.RefreshConfig = nil end
  trackerUpdates, trackerShows, trackerStarted, trackerInCombat, trackerEarly = 0, nil, false, false, false
  if world.prompts then promptsEarly(c, o) end
  trackingReady = o.tracking ~= false
  painted, trackingSets, questieRefreshes, questieDrawn, ofaRefreshes = {}, 0, 0, nil, 0
  mapButtonRefreshes = 0
  nameplateHides, nameplatesInCombat = 0, false
  levelResets, levelDraws, levelAttempts, levelDrawn, levelsInCombat, levelsEarly = 0, 0, 0, nil, false, false
  iconRefreshes, iconsTurnIns = 0, nil
  openMapRefreshes, openMapDrawn, openMapInCombat, openMapLaunchers, openMapLauncherError = 0, nil, false, 0, nil
  bound = copy(c.set == 2 and c.bindings or world.bindings)
  clicks = copy(c.set == 2 and c.clicks or world.clicks)
  overrides, registered, timers, frames, chat, errors = {}, {}, {}, {}, {}, {}
  for i = #panel, 1, -1 do panel[i] = nil end for i = #subpanel, 1, -1 do subpanel[i] = nil end
  saves, layoutSaves, editModeReads, opened, openedSub, proxyCalls = 0, 0, 0, 0, 0, 0
  ops, resets = {}, 0
  combat = o.combat or false
  UISpecialFrames = {}
  blocked, secure = {}, false
  UIParent._children = nil
  Minimap = CreateFrame("Frame", "Minimap")
  MinimapBackdrop, MinimapCluster, LibStub = nil, nil, nil
  -- the other addons' minimap buttons, the game's own minimap parts and LibDBIcon, when a test
  -- wants them (see "the minimap" below): they are there before LittleTurtle loads
  if minimapSetup then minimapSetup(o) end
  if GameTooltip then GameTooltip.FadeOut = gameTooltipFadeOut end   -- no hook of an earlier session is left
  realStatusBar.alpha, realStatusBar.sets = nil, 0                    -- and the tooltip's health bar is the game's again
  ns = {}
  for _, path in ipairs(tocFiles) do assert(loadfile(path))("LittleTurtle", ns) end
  -- a later version of LittleTurtle: its data files say something else from this login on
  if newVersion then newVersion(ns) end
  loggedIn = false
  fire("ADDON_LOADED", "LittleTurtle")
  -- The other addons at login (world.prompts, see "the other addons' first-time windows"): Spoken
  -- loads after LittleTurtle; the handlers of the others run before LittleTurtle's own, or after
  -- it with o.ltFirst (the game does not promise an order).
  if world.prompts then promptsLate(c) end
  if world.prompts and not o.ltFirst then promptsLogin(o) end
  loggedIn = true; fire("PLAYER_LOGIN")
  if world.prompts and o.ltFirst then promptsLogin(o) end
  if o.layouts ~= false then fire("EDIT_MODE_LAYOUTS_UPDATED") end
  if o.world ~= false then if world.prompts then promptsWorld() end fire("PLAYER_ENTERING_WORLD") end
  if o.wait ~= false then runTimers() end
end

-- the game's functions, over the world ------------------------------------------------------------
UnitName = function() return playerName end
-- (the game does not know the realm's name before PLAYER_LOGIN: a record made earlier would go
-- under a name of its own)
GetNormalizedRealmName = function() return loggedIn and "Realm" or nil end
UnitClass = function() return me.class, me.class end
InCombatLockdown = function() return combat end
-- bindings: `bound` is what is in force this session; only SaveBindings makes it last. `ops` is
-- what was done to them this session, in order ("load 0", "bind Q", "unbind Q", "save 1"), and
-- `resets` how often the defaults were loaded. Nothing of this may happen in combat.
-- The client's version and build: a patch changes the build (clientBuild).
GetBuildInfo = function() return "1.60.1", clientBuild, "Nov 20 2026", 16001 end
ops, resets, bindingInCombat = {}, 0, false
function did(op) ops[#ops+1] = op if combat then bindingInCombat = true end end
function keysOf(command) local keys = {} for k, c in pairs(bound) do if c == command then keys[#keys+1] = k end end table.sort(keys) return unpack(keys) end
GetNumBindings = function() return #bindingCommands end
-- the command, its category, then its keys (bareBindings: a client that gives the command only)
GetBinding = function(i)
  local command = bindingCommands[i]
  if not command then return nil end
  if bareBindings then return command end
  return command, "BINDING_HEADER_OTHER", keysOf(command)
end
-- refused[action]: an action this client's SetBinding does not take; stuck[key]: a key it will not
-- unbind; quietBindings: a client whose SetBinding returns nothing, whether it worked or not
SetBinding = function(k, c)
  if bindingError then error(bindingError) end
  if c and refused[c] then return nil end
  if not c and stuck[k] then return nil end
  did((c and "bind " or "unbind ")..k); bound[k] = c
  if quietBindings then return end
  return true
end
GetBindingAction = function(k) return bound[k] or "" end
GetBindingKey = keysOf
GetCurrentBindingSet = function() return me.set end
-- the defaults (`defaultSet` is the number this client knows them by), or a saved set again
LoadBindings = function(set)
  did("load "..tostring(set))
  if set == defaultSet then bound, clicks, resets = copy(defaultBindings), copy(defaultClicks), resets + 1
  elseif set == 1 then bound, clicks = copy(world.bindings), copy(world.clicks)
  elseif set == 2 and me.bindings then bound, clicks = copy(me.bindings), copy(me.clicks)
  else error("LoadBindings: there is no binding set "..tostring(set)) end
end
SaveBindings = function(set)
  if saveError then error(saveError) end
  did("save "..tostring(set)); saves = saves + 1
  if set == 2 then me.bindings, me.clicks = copy(bound), copy(clicks) else world.bindings, world.clicks = copy(bound), copy(clicks) end
end
SetModifiedClick = function(action, modifier) clicks[action] = modifier end
GetModifiedClick = function(action) return clicks[action] end
SetOverrideBinding = function(owner, priority, k, c) overrides[k] = c end
ClearOverrideBindings = function(owner) overrides = {} end
-- settings: unknown ones read as nil and can't be set
local function cvarStore(k) return charDefaults[k] ~= nil and me.cvars or world.cvars end
C_CVar = {
  GetCVar = function(k) return cvarStore(k)[k] end,
  SetCVar = function(k, v) local s = cvarStore(k) if s[k] == nil then return false end s[k] = tostring(v) return true end,
  GetCVarInfo = function(k) local s = cvarStore(k) if s[k] == nil then return nil end return s[k], "0", charDefaults[k] == nil, charDefaults[k] ~= nil, false, false, false end,
}
-- Edit Mode: two built-in presets, then the saved layouts; the active one is the character's
Enum = { EditModeLayoutType = { Account = 1, Character = 2 } }
C_EditMode = {
  -- what comes out depends on the text that went in: `length` and `sum` stand for the layout's
  -- content (`sum` tells two texts of the same length apart: one setting changed in place)
  ConvertStringToLayoutInfo = function(s)
    assert(type(s) == "string" and #s > 100)
    local sum = 0
    for i = 1, #s do sum = (sum * 31 + s:byte(i)) % 16777213 end
    return { bundled = true, length = #s, sum = sum }
  end,
  GetLayouts = function() editModeReads = editModeReads + 1 if editModeError then error(editModeError) end return { layouts = copy(world.layouts), activeLayout = me.activeLayout } end,
  SaveLayouts = function(d) layoutSaves = layoutSaves + 1 world.layouts = copy(d.layouts) end,
  SetActiveLayout = function(i) me.activeLayout = i end,
}
-- party quests
inGroup, inRaid = true, false
IsInGroup = function() return inGroup end; IsInRaid = function() return inRaid end
GetNumSubgroupMembers = function() return 2 end
onQuest = {}; pushed = {}; selected = 99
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
clock = 100; GetTime = function() return clock end

-- the game's minimap tracking: kept per character; nothing is listed until the game has loaded it
trackingFilters = { QuestPOIs = 1, Target = 2, TaxiNode = 4, Repair = 8, Innkeeper = 16, Stablemaster = 32, Battlemaster = 64,
  TrainerClass = 128, TrainerProfession = 256, Auctioneer = 512, Banker = 1024, TrivialQuests = 4096, Mailbox = 8192 }
Enum.MinimapTrackingFilter = copy(trackingFilters)
local function tracked(i) local t = trackingReady and trackingTypes[i] return t, t and (t.filter or t.name) end
realMinimap = {
  GetNumTrackingTypes = function() return trackingReady and #trackingTypes or 0 end,
  GetTrackingInfo = function(i) local t, key = tracked(i) if t then return { name = t.name, active = me.tracking[key], type = t.spell and "spell" or "other" } end end,
  GetTrackingFilter = function(i) local t = tracked(i) if t then return { filterID = t.filter and trackingFilters[t.filter], spellID = t.spell } end end,
  SetTracking = function(i, on)
    local t, key = tracked(i)
    assert(t and type(on) == "boolean", "SetTracking(index, boolean)")
    me.tracking[key] = on; trackingSets = trackingSets + 1
    if combat then trackingInCombat = true end
  end,
}
C_Minimap = realMinimap
-- Questie's own way of redrawing its townsfolk pins (QuestieMenu:OnLogin(true)); not a public function
questieMenu = { OnLogin = function(self, forceRemove)
  assert(self == questieMenu and forceRemove == true, "QuestieMenu:OnLogin(true)")
  if questieError then error(questieError) end
  questieRefreshes = questieRefreshes + 1; questieDrawn = copy(Questie.db.profile.townsfolkConfig)
end }
-- Questie's own way of working out again which quests it shows, which its options and its
-- "Trivial Quest" menu entry run after lowLevelStyle changes (AvailableQuests.
-- ResetLevelRequirementCache(), then AvailableQuests.CalculateAndDrawAll(), 12.17.0); not public
-- functions, and called with a dot. `levelDrawn` is the lowLevelStyle its map shows.
questieAvailable = {
  ResetLevelRequirementCache = function(...)
    assert(select("#", ...) == 0, "AvailableQuests.ResetLevelRequirementCache()")
    if levelError == "reset" then error("the level cache exploded") end
    levelResets = levelResets + 1
  end,
  CalculateAndDrawAll = function(...)
    assert(select("#", ...) == 0, "AvailableQuests.CalculateAndDrawAll()")
    levelAttempts = levelAttempts + 1
    assert(levelResets == levelDraws + 1, "the cache is reset first, once")
    if levelError == "draw" then error("the quests exploded") end
    levelDraws = levelDraws + 1; levelDrawn = Questie.db.profile.lowLevelStyle
    if combat then levelsInCombat = true end
    if Questie.started ~= true then levelsEarly = true end
  end,
}
-- Questie's own way of looking at every quest icon it has drawn again, after a setting that hides
-- some of them changed (MapIconVisibility.Refresh(), 12.18.0; its switches for the map and the
-- minimap icons run it); not a public function, called with a dot. `iconsTurnIns` is the
-- enableTurnins its icons show.
questieIcons = {
  Refresh = function(...)
    assert(select("#", ...) == 0, "MapIconVisibility.Refresh()")
    if iconError then error("the icons exploded") end
    iconRefreshes = iconRefreshes + 1; iconsTurnIns = Questie.db.profile.enableTurnins
  end,
}
-- Questie's own way of giving an icon its frame level, which it runs each time it draws one
-- (QuestieMap.utils.SetDrawOrder(frame), 12.17.0); not a public function. From 2016 up: townsfolk
-- pins lowest, then quest icons, turn-ins in front; fixed, so that a new parent does not change it.
-- Since 12.21.0 it takes the base to count from, SetDrawOrder(frame, base, manualBase): 2016 when
-- none is given, `manualBase` for townsfolk pins where there is one. A world map icon is drawn
-- with the base another addon set (questieSetBase below), a minimap icon never.
function questieDrawOrder(frame, base, manual)
  if drawOrderError or frame.explodes then error(drawOrderError or frame.explodes) end
  drawOrders = drawOrders + 1
  local from = (frame.isManualIcon and manual) or base or 2016
  local level = from + ((frame.data and frame.data.Type == "complete") and 40 or (frame.isManualIcon and 0 or 20))
  frame:SetFixedFrameLevel(false); frame:SetFrameLevel(level); frame:SetFixedFrameLevel(true)
end
-- Questie.API of Questie 12.21.0 and later (Public/WorldMapIcons.lua): its public call for the
-- draw order on the world map. One request for every addon, the latest wins; nil clears it.
-- Invalid levels raise an error, a request before Questie is ready changes nothing and gives
-- false. api.base is what is in force ({ level, manualLevel }, false for Questie's own 2016),
-- api.calls every request that got through. o.ready = false: not ready yet; o.explodes: every
-- request raises an error.
function questieApi(o)
  o = o or {}
  local api = { isReady = o.ready ~= false, calls = {}, base = false }
  function api.SetWorldMapIconBaseFrameLevel(level, manualLevel)
    if o.explodes then error(o.explodes) end
    if not api.isReady then return false end
    if level ~= nil and (type(level) ~= "number" or level % 1 ~= 0 or level < 0 or level > 8992) then error("level must be an integer from 0 to 8992") end
    if manualLevel ~= nil and (level == nil or type(manualLevel) ~= "number" or manualLevel % 1 ~= 0 or manualLevel < 0 or manualLevel > level) then error("manualLevel requires level and must be an integer from 0 to level") end
    api.calls[#api.calls + 1] = { level, manualLevel }
    local new = level ~= nil and { level, manualLevel or level } or false
    if (not new and not api.base) or (new and api.base and new[1] == api.base[1] and new[2] == api.base[2]) then return level ~= nil end
    api.base = new
    return true
  end
  -- (Questie's own clear goes through the table: a hook on the call sees it)
  function api.ClearWorldMapIconBaseFrameLevel() return Questie.API.SetWorldMapIconBaseFrameLevel(nil) end
  return api
end
-- Questie 12.21.0's Questie.API.SetWorldMapIconBaseFrameLevel(level, manualLevel), as OpenMap
-- 0.8.19.2 calls it: kept for every later draw of a world map icon, and each icon Questie has on
-- the world map drawn again with it at once. nil gives Questie's own levels back.
function questieSetBase(level, manual)
  questieBase, questieManualBase = level, level and (manual or level) or nil
  for _, name in ipairs(questIconNames) do
    local frame = _G[name]
    if type(frame) == "table" and frame.miniMapIcon == false then questieMap.utils.SetDrawOrder(frame, questieBase, questieManualBase) end
  end
end
-- questIcon(o): the next of Questie's icon frames (QuestieFrame1, 2, ...), drawn as Questie draws
-- it. o.kind is its data's Type ("complete", "available", "monster", ...), o.mini a minimap icon,
-- o.manual a townsfolk pin, o.pooled a frame that is back in Questie's pool.
function questIcon(o)
  o = o or {}
  local name = "QuestieFrame"..(#questIconNames + 1)
  local frame = CreateFrame("Button", name)
  questIconNames[#questIconNames + 1] = name; _G[name] = frame
  if o.pooled then frame.isManualIcon = false return frame end
  frame.data, frame.isManualIcon, frame.miniMapIcon = { Type = o.kind or "monster" }, o.manual or false, o.mini or false
  if o.draw ~= false then
    if frame.miniMapIcon then questieMap.utils.SetDrawOrder(frame) else questieMap.utils.SetDrawOrder(frame, questieBase, questieManualBase) end
  end
  return frame
end
-- the player's arrow on the world map, at this frame level (nil: the map has none)
function arrowAt(level)
  arrowPins = {}
  if level then local pin = CreateFrame("Frame"); pin:SetFrameLevel(level); arrowPins[1] = pin end
end
-- Questie's own way of taking down the quest icons it has on nameplates, which its checkbox for
-- them runs when it is unticked (QuestieNameplate:HideCurrentFrames(), 12.16.0); not a public
-- function. New icons are not drawn while Questie.db.profile.nameplateEnabled is off: it reads
-- that each time a nameplate appears.
questieNameplate = { HideCurrentFrames = function(self)
  assert(self == questieNameplate, "QuestieNameplate:HideCurrentFrames()")
  if nameplateError then error(nameplateError) end
  if combat then nameplatesInCombat = true end
  nameplateHides = nameplateHides + 1
end }
-- OpenMap's own way of showing its settings again, which its menu runs after a change
-- (OpenMap:GetModule("worldmap"):Refresh()); not a public function. `openMapDrawn` is what its
-- map shows: a copy of the settings as they were when it last drew, with unexplored areas as it
-- reads them (its mod.Unexplored(), 0.8.15): the character's own choice where it has one, else
-- the account's.
local function openMapDraws(module)
  local drawn, char = copy(module.db), module.char
  if char and char.unexploredOwn and char.unexplored then drawn.unexplored = char.unexplored end
  return drawn
end
-- The game's two map coordinates (its Map/Extras.lua, 0.8.15): while OpenMap's own coordinates
-- are on it holds them at "0" and keeps the player's values in its per-character table
-- (char.cvars); when its coordinates go off, and at logout, the kept values go back. A setting
-- this client does not have is not held.
function openMapHolds(module)
  -- (the real one makes its table of kept values at once; here only when there is one to keep,
  -- so that a client without the two settings leaves no trace)
  for _, name in ipairs(openMapCoords) do
    local kept = module.char.cvars
    if module.db.coords then
      local was = C_CVar.GetCVar(name)
      if was ~= nil then
        if not (kept and kept[name] ~= nil) and was ~= "0" then
          if not kept then kept = {}; module.char.cvars = kept end
          kept[name] = was
        end
        C_CVar.SetCVar(name, "0")
      end
    elseif kept and kept[name] ~= nil then
      local was = kept[name]; kept[name] = nil; C_CVar.SetCVar(name, was)
    end
  end
end
function openMapLetsGo(module)
  for name, was in pairs(module.char.cvars or {}) do module.char.cvars[name] = nil; C_CVar.SetCVar(name, was) end
end
function openMapRefresh(self)
  assert(self == openMapModule and openMapBuilt, "mod:Refresh(), on a map that is built")
  if openMapError then error(openMapError) end
  if combat then openMapInCombat = true end
  openMapRefreshes = openMapRefreshes + 1; openMapDrawn = openMapDraws(self)
  openMapHolds(self)
end
-- its minimap button follows the setting (mod.RefreshLauncher(), a plain function; not a public one)
function openMapLauncher(...)
  assert(select("#", ...) == 0, "mod.RefreshLauncher(), without arguments")
  if openMapLauncherError then error(openMapLauncherError) end
  openMapLaunchers = openMapLaunchers + 1
  openMapButton = openMapModule.db.minimapButton and true or false
end
-- what OpenMap does by itself a little after login: it builds its map and draws it with its settings
function openMapBuilds() openMapBuilt = true; openMapDrawn = openMapDraws(openMapModule) end
-- OneForAll's getter and setter for its quality-of-life settings (its QoL.lua, 6.5.0): a setting
-- that is not saved has its default, which for the map landmarks is on (lmDungeons is its one
-- switch for dungeon and raid entrances); the setter applies at once
realOneForAll = { QoL = {
  Get = function(key) local v = OneForAllDB.qol[key] if v == nil and (key == "lmFlight" or key == "lmTransport" or key == "lmDungeons") then v = true end return v end,
  Set = function(key, value) OneForAllDB.qol[key] = value; ofaRefreshes = ofaRefreshes + 1 end,
} }
-- what OneForAll does at logout and /reload (its P.Save): the live settings go into the character's
-- profile (the same three things that login loads from it)
function logout()
  local profile = world.ofa.profiles[me.ofa.profile] or {}
  profile.qol = copy(world.ofa.qol)
  profile.windowAlpha, profile.nearbyAlertsEnabled = world.ofa.window.alpha, world.ofa.nearbyAlertsEnabled
  world.ofa.profiles[me.ofa.profile] = profile
  -- (and OpenMap gives the game's two map coordinates back what it kept of them)
  if openMapModule then openMapLetsGo(openMapModule) end
  -- (and Forever Fishing, where it has run, puts back what its fishing bar applied)
  if world.prompts and ForeverFishing and ForeverFishing.db then ffCloseBar() end
end

-- the other addons' first-time windows -------------------------------------------------------------
-- With world.prompts set, the addons behave at login as the real ones do, each as read from its
-- source (OneForAll 6.5.0 and 6.7.0, Questie 12.16.0 with QuestieTrace 1.15.0, OpenMap 0.8.15,
-- Spoken 3.13.2, Shortest Path Forever 1.51.4, Forever Fishing 0.9.300): each decides at its own
-- moment whether to show its first-time window, from its own saved setting. `shown` counts what
-- the player was shown or told by them in this session. Without world.prompts none of this is
-- there (the worlds of the other blocks), and the Other addons feature finds nothing to answer.
shown = {}
local function show(what) shown[what] = (shown[what] or 0) + 1 end
-- OpenMap's settings on a new install: its real defaults, the two questions not asked yet
openMapNew = copy(openMapDefaults); openMapNew.presetAsked, openMapNew.shareAsked = nil, nil
openMapNew.newsSeen, openMapNew.updateNotice = false, true
-- Questie's own way of applying an icon theme, which the buttons of its chooser run
-- (QuestieOptionsUtils.ExecuteTheme(nil, theme), not a method; not a public function), and of
-- drawing every quest mark again (QuestieQuest:SmoothReset()). `questieShows` is what it draws with.
local function questieDraws()
  local profile = Questie.db.profile
  questieShows = { objectives = profile.enableObjectives, theme = profile.iconTheme, poi = C_CVar.GetCVar("questPOI") }
end
questieUtils = { ExecuteTheme = function(info, value)
  assert(info == nil and type(value) == "string", "QuestieOptionsUtils.ExecuteTheme(nil, theme)")
  if questieThemeError then error(questieThemeError) end
  if combat then questieInCombat = true end
  local profile, poi = Questie.db.profile, C_CVar.GetCVar("questPOI")
  profile.iconTheme = value
  if value == "blizzard" then
    if poi and poi ~= "1" then C_CVar.SetCVar("questPOI", "1") end
    profile.enableObjectives = false
  else
    if poi and poi ~= "0" then C_CVar.SetCVar("questPOI", "0") end
    profile.enableObjectives = true
  end
  questieThemes = questieThemes + 1; questieDraws()
end }
questieQuest = { SmoothReset = function(self)
  assert(self == questieQuest, "QuestieQuest:SmoothReset()")
  if questieResetError then error(questieResetError) end
  questieResets = questieResets + 1; questieDraws()
end }
-- Questie's tracker (12.16.0 and 12.17.0). Its own defaults for the seven values LittleTurtle
-- sets, as its settings object hands them out. It is first drawn during Questie's start-up, with
-- the values its profile has then (`trackerShows`). QuestieTracker:Update() is what its own
-- sliders and its "Show Play Buttons" checkbox call; not a public function. It does nothing
-- before the tracker has started or in combat, and the next draw reads the profile anyway.
trackerDefaults = { trackerFontSizeQuest = 10, trackerFontSizeObjective = 10, trackerFontSizeHeader = 12, trackerQuestPadding = 4, trackerShowPlayButtons = true,
  trackerWidthRatio = 0.20, trackerHeightRatio = 0.50, trackerFontSizeZone = 12, trackerFontQuest = "Friz Quadrata TT", trackerFontOutline = "", trackerBackdropEnabled = false, trackerEnabled = true, TrackerWidth = 0, TrackerHeight = 0 }
local function trackerDraws()
  local profile = Questie.db.profile
  trackerShows = { quest = profile.trackerFontSizeQuest, objective = profile.trackerFontSizeObjective, header = profile.trackerFontSizeHeader,
    padding = profile.trackerQuestPadding, play = profile.trackerShowPlayButtons, width = profile.trackerWidthRatio, height = profile.trackerHeightRatio }
end
questieTracker = { Update = function(self, onlyIfChanged)
  assert(self == questieTracker and onlyIfChanged == nil, "QuestieTracker:Update()")
  trackerUpdates = trackerUpdates + 1
  if trackerError then error(trackerError) end
  if not trackerStarted then trackerEarly = true return end
  if combat then trackerInCombat = true return end
  trackerDraws()
end }
-- a click on one of the chooser's three buttons
function questieChoose(theme) Questie.db.global.tutorialObjectiveTypeChosen = true; questieUtils.ExecuteTheme(nil, theme) end
-- /ofa news and /ofa setup: OneForAll looks the function up when the command is typed
function ofa(command)
  if command == "news" then if OneForAll.ShowNews then OneForAll.ShowNews() end
  elseif command == "setup" then if OneForAll.ShowWelcome then OneForAll.ShowWelcome() end end
end
-- OpenMap: the world map is opened (its two questions are asked there), and its answers
function openTheMap()
  local db = OpenMapDB.worldmap
  if openMapHooked and db.presetAsked == false then show("openMapPreset") return end
  if not (db.shareAsked or db.friendsShare or db.presetAsked == false) then show("openMapShare") end
end
function openMapChoose(classic) local db = OpenMapDB.worldmap db.presetAsked = true if classic then db.unexplored, db.icons, db.flight = "hide", false, false end end
function openMapAnswer(share) local db = OpenMapDB.worldmap db.shareAsked = true if share then db.friendsShare = true end end
-- its sender looks at the setting every 2 seconds: whether it sends the character's place right now
function openMapSends() return OpenMapDB.worldmap.friendsShare and true or false end
-- Forever Fishing's fishing bar: while it is open and "sound focus" is on, music, ambience and
-- dialogue are at the saved level, or at nothing when none is saved, and the effects at 0.9 at
-- least; what each was before is in its soundRestore. Closing it puts back what it applied.
local ffChannels = { "Sound_MusicVolume", "Sound_AmbienceVolume", "Sound_DialogVolume" }
local function near(a, b) return math.abs(tonumber(a) - tonumber(b)) < 0.000001 end
local function ffApply(name, target)
  local db, current = ForeverFishing.db, C_CVar.GetCVar(name)
  if near(current, target) then return end
  db.soundRestore = db.soundRestore or {}
  db.soundRestore[name] = { old = current, applied = tostring(target) }
  C_CVar.SetCVar(name, target)
end
function ffOpenBar()
  local db = ForeverFishing.db
  if not db.soundFocus then return end
  ForeverFishing.soundFocusSession = true
  for _, name in ipairs(ffChannels) do
    local level = type(db.soundFocusVolumes) == "table" and tonumber(db.soundFocusVolumes[name])
    ffApply(name, level and math.max(0, math.min(1, level)) or 0)
  end
  ffApply("Sound_SFXVolume", math.max(tonumber(C_CVar.GetCVar("Sound_SFXVolume")), 0.9))
end
function ffCloseBar()
  local db = ForeverFishing.db
  ForeverFishing.soundFocusSession = nil
  for name, entry in pairs(db.soundRestore or {}) do
    -- (`hidden`: a test's stand-in for a record whose `old` LittleTurtle can't read)
    if near(C_CVar.GetCVar(name), entry.applied) then C_CVar.SetCVar(name, entry.old or entry.hidden) end
  end
  db.soundRestore = nil
end
-- Baganator (871), written from docs/notes/baganator-auctionator.md, not from its code.
-- BAGANATOR_CONFIG.Profiles[name] is a profile, for the account; BAGANATOR_CURRENT_PROFILE is the
-- name of the character's. It reads both once, at its own load, which comes before LittleTurtle's:
-- a name it does not have becomes "DEFAULT". `bagsLive` is the profile it works with from then on:
-- a name written into BAGANATOR_CURRENT_PROFILE later changes nothing until the next load.
-- A profile it starts to use gets every setting it lacks (top-level only) and its migrations.
bagsDefaults = { seen_welcome = 0, bag_view_type = "single", bank_view_type = "single", sort_method = "type", current_skin = "blizzard", reduce_spacing = false,
  category_horizontal_spacing_2 = 0.3, auto_sort_on_open = false, icon_grey_junk = false, icon_mark_unusable = false, bag_view_width = 12, junk_plugin = "poor_quality",
  migrated_sort_method = false, category_migration = 0, category_default_import = 0, category_display_order = {}, category_sections = {}, auto_open = {},
  icon_top_left_corner_array = { "junk", "item_level" }, icon_corners_auto_insert_applied = {}, bag_view_position = { "BOTTOMRIGHT", -30, 85 },
  buttons = { bank = "default", guild = "hide", allCharacters = "default", bagSlots = "default", lockItems = "hide", swap = "hide", toggleGrouping = "hide", transfer = "default", sort = "default", customise = "default" } }
bagsDefaultOrder = { "default_auto_recents", "----", "default_hearthstone", "_1", "default_weapon", "__end", "default_other" }
local function bagsSettle(profile)
  for key, value in pairs(bagsDefaults) do if profile[key] == nil then profile[key] = copy(value) end end
  -- a profile in an older category format: its sections end up named by their numbers
  if profile.category_migration < 5 then
    for _, entry in ipairs(profile.category_display_order) do
      local number = entry:match("^_(%d+)$")
      if number then profile.category_sections[number] = { name = number } end
    end
    profile.category_migration = 5
  end
  -- a list that has not had its newest default, and that it takes for untouched: replaced, "Recent" first
  if profile.category_default_import < 3 then
    if #profile.category_display_order == 0 then profile.category_display_order, profile.category_sections = copy(bagsDefaultOrder), { ["1"] = { name = "EQUIPMENT" } } end
    profile.category_default_import = 3
  end
  -- its sort method moved to a newer setting, once per profile
  if not profile.migrated_sort_method then profile.migrated_sort_method = true; bagsSortMoves = bagsSortMoves + 1 end
  -- a junk source that is not registered gives way to one that is
  if not bagsJunk[profile.junk_plugin] and next(bagsJunk) then profile.junk_plugin = next(bagsJunk) end
end
-- Baganator.API.ImportString(text, name), its public function: the JSON form of its profile
-- export. It makes the profile, or replaces one of that name, switches to it at once, and says
-- thanks in chat. It raises an error when the text is not an export of its own. A test can make
-- it fail: bagsImportError "early" (before anything is done), "late" (the profile is made and
-- switched to, then a listener breaks), "nothing" (it returns without doing anything).
local function bagsImport(text, name)
  assert(type(text) == "string" and type(name) == "string", "Baganator.API.ImportString(text, name)")
  bagsImports = bagsImports + 1
  if combat then bagsInCombat = true end
  if not bagsBuilt then bagsTooEarly = true end   -- (a change of theme rebuilds windows that are only built at its PLAYER_LOGIN)
  if bagsImportError == "early" then error("Invalid Baganator import") end
  if bagsImportError == "nothing" then return end
  local data = text:sub(1, 1) == "{" and jsonDecode(text) or nil
  if type(data) ~= "table" or data.addon ~= "Baganator" then error("Invalid Baganator import") end
  if data.version <= 2 or data.kind ~= "profile" then bagsNotAProfile = true return end   -- (taken for a category list: no profile is made)
  data.addon, data.version, data.kind = nil, nil, nil
  bagsImported = copy(data)
  BAGANATOR_CONFIG.Profiles[name] = data
  BAGANATOR_CURRENT_PROFILE, bagsLive = name, data
  if bagsImportError == "late" then error("a listener broke") end
  bagsSettle(data)
  print("Baganator: thanks")
end
-- its load
local function bagsLoad()
  if type(BAGANATOR_CONFIG) ~= "table" then BAGANATOR_CONFIG = { Profiles = { DEFAULT = {} }, CharacterSpecific = {}, Version = 1 } end
  if BAGANATOR_CURRENT_PROFILE == nil or BAGANATOR_CONFIG.Profiles[BAGANATOR_CURRENT_PROFILE] == nil then BAGANATOR_CURRENT_PROFILE = "DEFAULT" end
  bagsLive = BAGANATOR_CONFIG.Profiles[BAGANATOR_CURRENT_PROFILE]
  bagsSettle(bagsLive)
  bagsWelcomeDue = bagsLive.seen_welcome < 1
  Baganator = { API = { ImportString = bagsImport } }
end
-- its welcome window: opening it marks it as seen and leaves the bag view of the profile in use
-- on one grid; each "Choose" button writes both view types of the profile in use and closes it
local function bagsWelcome()
  bagsLive.seen_welcome, bagsLive.bag_view_type = 1, "single"
  show("bagsWelcome")
  Baganator_WelcomeFrame = { shown = true, IsShown = function(self)
    assert(self == Baganator_WelcomeFrame, "frame:IsShown()")
    if bagsWelcomeBroken then error("the frame broke") end
    return self.shown
  end }
end
function bagsChoose(view) bagsLive.bag_view_type, bagsLive.bank_view_type = view, view; Baganator_WelcomeFrame.shown = false end
function bagsCloseWelcome() Baganator_WelcomeFrame.shown = false end

-- The addons that load before LittleTurtle, once their files and their own ADDON_LOADED have run.
function promptsEarly(c, o)
  -- OneForAll: its whole namespace is the global OneForAll (a table per session here, so that a
  -- function replaced in one session is not found in the next). Its setup window is due while the
  -- saved id is not the current one; its news are told apart by an id of their own.
  if OneForAll then
    OneForAll = { QoL = realOneForAll.QoL }
    function OneForAll.WelcomeDue() return type(OneForAllDB) == "table" and OneForAllDB.welcomeSeen ~= ofaWelcomeId end
    function OneForAll.ShowWelcome() show("ofaWelcome") OneForAllDB.welcomeSeen = ofaWelcomeId end
    function OneForAll.ShowNews() show("ofaNews") OneForAllDB.newsSeen = ofaNewsId end
  end
  -- Questie: a real settings object (profile, global), the profile's own defaults, and a start-up
  -- that has not begun
  if world.addons.Questie then
    if world.questie.iconTheme == nil then world.questie.iconTheme = "questie" end
    if world.questie.enableObjectives == nil then world.questie.enableObjectives = true end
    for name, value in pairs(trackerDefaults) do if world.questie[name] == nil then world.questie[name] = value end end
    world.questieGlobal = plain(world.questieGlobal or { tutorialObjectiveTypeChosen = false })
    Questie.db.global, Questie.started = world.questieGlobal, nil
    -- With world.questieProfiles, Questie's settings object is the real thing as far as
    -- LittleTurtle uses it (AceDB-3.0, as Questie 12.17.0 carries it): profiles by name in its
    -- saved table (db.sv.profiles), db:GetCurrentProfile() and db:SetProfile(name).
    --   The profile in use holds Questie's defaults (world.questieProfileDefaults); a profile that
    --   is left, and every profile in the saved file, holds only what differs from them.
    --   SetProfile to the profile in use does nothing. Any other switch runs Questie's own
    --   handlers, which redraw everything; before Questie has started they find no tracker and
    --   reload the UI (`questieReloads`: must stay 0), and the game refuses that in combat too.
    --   At Questie's own load its migrations run on the profile in use, from that profile's
    --   migrationVersion up to `questieMigration`: among them the steps that write the play
    --   buttons, the focus buttons, super tracking and the tracker's width back
    --   (`questieMigrated` counts the profiles they ran on).
    if world.questieProfiles then
      local db, profiles, defaults = Questie.db, world.questieProfiles, world.questieProfileDefaults
      db.sv = { profiles = profiles }
      local current = c.questieProfile or "Default"
      local function fill(profile)
        for key, value in pairs(defaults) do
          if type(value) == "table" then
            if type(profile[key]) ~= "table" then profile[key] = {} end
            for k, v in pairs(value) do if profile[key][k] == nil then profile[key][k] = v end end
          elseif profile[key] == nil then profile[key] = value end
        end
      end
      local function strip(profile)
        for key, value in pairs(defaults) do
          if type(value) == "table" then
            if type(profile[key]) == "table" then
              for k, v in pairs(value) do if profile[key][k] == v then profile[key][k] = nil end end
              if next(profile[key]) == nil then profile[key] = nil end
            end
          elseif profile[key] == value then profile[key] = nil end
        end
      end
      local function use(name)
        local profile = profiles[name] or {}
        profiles[name] = profile
        fill(profile)
        current, c.questieProfile, db.profile = name, name, profile
      end
      function db:GetCurrentProfile() assert(self == db, "db:GetCurrentProfile()") return current end
      function db:SetProfile(name)
        assert(self == db and type(name) == "string" and name ~= "", "db:SetProfile(name)")
        if name == current then return end
        if Questie.started ~= true or combat then questieReloads, questieReloadsEver = questieReloads + 1, (questieReloadsEver or 0) + 1; error("ReloadUI is protected") end
        if world.questieSwitchFails then error("Questie could not switch") end
        strip(db.profile)
        use(name)
        questieSwitches = questieSwitches + 1
        questieDraws(); trackerDraws(); levelDrawn = db.profile.lowLevelStyle   -- (its own handlers)
      end
      -- (the handler AceDB calls after a switch; Questie:RefreshConfig() draws everything again)
      function Questie:RefreshConfig() assert(self == Questie, "Questie:RefreshConfig()") questieConfigs = questieConfigs + 1; questieDraws() end
      for _, profile in pairs(profiles) do strip(profile) end   -- (as the saved file has them)
      use(current)
      local profile = db.profile
      if (profile.migrationVersion or 0) < questieMigration then
        profile.trackerShowPlayButtons, profile.trackerShowQuestFocusButtons, profile.trackerFollowSuperTracking, profile.trackerWidthRatio = true, true, false, 0.20
        profile.migrationVersion = questieMigration
        questieMigrated = questieMigrated + 1
      end
    end
  end
  -- QuestieTrace: its code's table, and its saved variables, which are nil on a new install
  if world.addons.QuestieTrace then QuestieTraceCore, QuestieTrace = {}, world.trace end
  -- Forever Fishing: its namespace; its settings are only built at its PLAYER_LOGIN
  if world.addons.ForeverFishing then ForeverFishing, ForeverFishingDB = {}, world.ff end
  -- Baganator: its saved variables are loaded and its own ADDON_LOADED has run
  BAGANATOR_CONFIG, BAGANATOR_CURRENT_PROFILE, Baganator, Baganator_WelcomeFrame, bagsLive = nil, nil, nil, nil, nil
  bagsImports, bagsInCombat, bagsTooEarly, bagsBuilt, bagsNotAProfile, bagsImported, bagsSortMoves, bagsJunk = 0, false, false, false, false, nil, 0, {}
  bagsRan = world.addons.Baganator and true or false
  if bagsRan then BAGANATOR_CONFIG, BAGANATOR_CURRENT_PROFILE = world.bags and plain(world.bags) or nil, c.bagsProfile; bagsLoad() end
  ofaOwnNews = OneForAll and OneForAll.ShowNews   -- OneForAll's own function, to tell it from a stand-in
  if promptsTweak then promptsTweak("early", c) end   -- a test's own changes to what the addons are like
end
-- Spoken loads after LittleTurtle (nothing makes it load earlier): its settings object is made
-- at its own ADDON_LOADED. The welcome flag is the account's, the profile the character's.
function promptsLate(c)
  if not world.addons.Spoken then if promptsTweak then promptsTweak("late", c) end return end
  world.spoken = plain(world.spoken or { global = {} })
  c.spoken = plain(c.spoken or { Contribute = { HideButtons = false, HideFeedback = false } })
  SpokenEnv = setmetatable({ Addon = { db = { global = world.spoken.global, profile = c.spoken } } }, { __index = _G })
  if promptsTweak then promptsTweak("late", c) end
end
-- Their PLAYER_LOGIN handlers.
function promptsLogin(o)
  -- OneForAll: the setup window 4 seconds later while it is due; otherwise the news 6 seconds
  -- later when their id is not the one seen. The timer is handed the function as it is then.
  -- (a test may have taken a function away or broken it: that OneForAll then shows nothing)
  if OneForAll then
    local okDue, due = pcall(function() return OneForAll.WelcomeDue() end)
    if okDue and due then C_Timer.After(4, OneForAll.ShowWelcome)
    elseif OneForAll.ShowNews and OneForAllDB.newsSeen ~= ofaNewsId then C_Timer.After(6, OneForAll.ShowNews) end
  end
  -- Baganator: its bag windows are built now, and the one in use fills in when the bags open by
  -- themselves, where the profile in use does not say. Its welcome window opens a frame later
  -- when it was due at its load. OneForAll registers its junk source and its upgrade arrow now:
  -- the arrow goes into the profile in use once (a profile made later is not offered it), and a
  -- junk source that is not registered gives way to it.
  if Baganator then
    bagsBuilt = true
    for what, opens in pairs({ merchant = true, bank = true, mail = false }) do if bagsLive.auto_open[what] == nil then bagsLive.auto_open[what] = opens end end
    if bagsWelcomeDue then C_Timer.After(0, bagsWelcome) end
    if OneForAll then
      bagsJunk.oneforall_junk = true
      if not bagsJunk[bagsLive.junk_plugin] then bagsLive.junk_plugin = "oneforall_junk" end
      if not bagsLive.icon_corners_auto_insert_applied.oneforall_upgrade then
        bagsLive.icon_corners_auto_insert_applied.oneforall_upgrade = true
        table.insert(bagsLive.icon_top_left_corner_array, 1, "oneforall_upgrade")
      end
    end
  end
  -- OpenMap: a new install is asked to choose its map when the map first opens; an install that
  -- had settings is never asked. After an update it says so, unless the notes were seen.
  if OpenMapDB then pcall(function()   -- (a test may have broken its settings: that OpenMap does nothing)
    local db = OpenMapDB.worldmap
    if db.presetAsked == nil then db.presetAsked = not openMapFresh end
    openMapHooked = not db.presetAsked
    if db.newsSeen == false then db.newsSeen = openMapVersion
    elseif db.newsSeen ~= openMapVersion then C_Timer.After(6, function() if db.newsSeen ~= openMapVersion then show("openMapNews") end end) end
  end) end
  -- Questie: its start-up begins, and ends some seconds later with the chooser, while that was
  -- not answered and the game has its own quest objectives
  if Questie then
    Questie.started = false
    C_Timer.After(questieSlow, function()
      pcall(function()   -- (a test may have broken its settings: that Questie shows nothing)
        questieDraws()
        trackerDraws(); trackerStarted = true   -- (its tracker is drawn for the first time)
        if C_CVar.GetCVar("questPOI") ~= nil and not Questie.db.global.tutorialObjectiveTypeChosen then show("questieChooser") end
      end)
      Questie.started = true
    end)
  end
  -- QuestieTrace: its saved variables are made or brought to its format, the consent kept; then
  -- it asks, starts collecting, or says that it is disabled
  if QuestieTraceCore then
    local saved, kept = QuestieTrace, nil
    if type(saved) == "table" and type(saved.settings) == "table" then kept = saved.settings.dataCollectionConsent end
    if type(saved) ~= "table" or saved.schemaVersion ~= 22 then QuestieTrace = { schemaVersion = 22, settings = {} } end
    if type(QuestieTrace.settings) ~= "table" then QuestieTrace.settings = {} end
    if QuestieTrace.settings.debug == nil then QuestieTrace.settings.debug = false end
    if kept ~= nil then QuestieTrace.settings.dataCollectionConsent = kept end
    local consent = QuestieTrace.settings.dataCollectionConsent
    if consent == nil then show("traceConsent") elseif consent then show("traceCollects") else show("traceLine") end
  end
  -- Shortest Path: says what is new once after an update, never on a first install
  if ShortestPathForeverDB then
    local db = ShortestPathForeverDB
    local seen = db.seenVersion
    db.seenVersion = spfVersion
    if seen and seen ~= spfVersion and db.whatsNew then show("spfNews") end
  end
  -- Forever Fishing: its settings are built now. Saved settings from before its current format
  -- (or with no note of a format at all) lose what it resets, the sound levels among it. What an
  -- earlier session left applied is put back. With o.fishing a fishing pole is equipped, and its
  -- bar opens at once.
  if ForeverFishing then
    if type(ForeverFishingDB) ~= "table" then ForeverFishingDB = {} end
    local db = ForeverFishingDB
    ForeverFishing.db = db
    local had = next(db) ~= nil
    ffCloseBar()
    if not (type(db.uiSchemaVersion) == "number" and db.uiSchemaVersion >= ffSchema) then
      if had then db.soundFocus, db.soundFocusVolumes = nil, nil end
      db.uiSchemaVersion = ffSchema
    end
    if db.soundFocus == nil then db.soundFocus = true end
    if o.fishing then ffOpenBar() end
  end
end
-- Their PLAYER_ENTERING_WORLD handlers: Spoken decides about its welcome now and opens it 2
-- seconds later; its invitation is decided when it is due, 10 seconds later.
function promptsWorld()
  if not (SpokenEnv and SpokenEnv.Addon) then return end   -- (a test may have taken its settings away: that Spoken shows nothing)
  local db = SpokenEnv.Addon.db
  if not db.global.Welcomed then C_Timer.After(2, function() show("spokenWelcome") db.global.Welcomed = true end) end
  C_Timer.After(10, function() if db.profile.Contribute and not db.profile.Contribute.HideFeedback then show("spokenInvite") end end)
end

-- shorthands for the tests ---------------------------------------------------------------------
function lt(text) SlashCmdList.LITTLETURTLE(text) end
-- Turns LittleTurtle's saved data into what a version before the ledgers (v1, v2) left behind:
-- no note of what LittleTurtle set (`ours`, `theirs`), and nothing a record was made against.
-- Those versions had no part for Questie's nameplate icons either: where a setup made with their
-- data (asV2) left that part empty, it goes. And they had no Other addons feature at all: its
-- record and its backup go, so that a login after this is that feature's first.
function legacy()
  local db = LittleTurtleDB
  db.account.ours, db.account.theirs, db.account.addons = nil, nil, nil
  db.account.seen, db.account.missed = nil, nil
  -- (and they knew no first-run rule: the account and its characters count as set up before it)
  if type(db.firstRun) == "table" then for key in pairs(db.firstRun) do db.firstRun[key] = false end end
  for _, char in pairs(db.chars) do if char.features then char.features.addons = nil end end
  local marks = db.account.mapmarks
  local noPlates = type(marks) == "table" and type(marks.nameplates) == "table" and next(marks.nameplates) == nil
  if noPlates then marks.nameplates = nil end
  for _, char in pairs(db.chars) do
    for key, state in pairs(char.features or {}) do
      state.ours, state.theirs, state.sig, state.rev, state.around, state.made = nil, nil, nil, nil, nil, nil
      state.seen, state.missed = nil, nil
      if key == "mapmarks" and noPlates and state.parts then state.parts.nameplates = nil end
    end
  end
end
-- Marks the saved data as an account that a version before the first-run rule set up (v1, v2 or
-- a v3 beta), with every character it knows and the one that is logged in: those versions left
-- no mark, and an account with a record of theirs gets `false` at its first load with this one.
-- For a test whose world stands for such an account without holding a record of theirs.
function older(...)
  if type(LittleTurtleDB) ~= "table" then LittleTurtleDB = {} end
  local db = LittleTurtleDB
  db.firstRun = type(db.firstRun) == "table" and db.firstRun or {}
  db.firstRun.account = false
  for key in pairs(db.chars or {}) do db.firstRun[key] = false end
  if playerName then db.firstRun[playerName.."-Realm"] = false end
  for _, name in ipairs({ ... }) do db.firstRun[name.."-Realm"] = false end   -- (characters it is about to set up)
end
-- Sets LittleTurtle's data files back to those of the release v2, which the addon keeps frozen
-- (ns.baseline). As newVersion it makes a login "v2" as far as the data goes; with legacy() after
-- it, the saved data is what v2 left behind, whatever this version has added to its setup since.
-- (Lists the addon's files hold on to are refilled in place. A list of Map marks that v2 did not
-- have yet is there and empty.)
function asV2(ns)
  local b = ns.baseline
  ns.layoutString = b.layoutString
  ns.gameSettings, ns.gameSettingsActionBars = copy(b.gameSettings), copy(b.gameSettingsActionBars)
  ns.oneForAllProfileName, ns.oneForAllProfile = b.oneForAllProfileName, copy(b.oneForAllProfile)
  local lists = ns.mapMarks
  ns.mapMarks, ns.modifiedClicks = copy(b.mapMarks), copy(b.modifiedClicks)
  for name in pairs(lists) do if ns.mapMarks[name] == nil then ns.mapMarks[name] = {} end end
  local function refill(list, from) for i = #list, 1, -1 do list[i] = nil end for i, v in ipairs(from) do list[i] = copy(v) end end
  local k = ns.keybindData
  refill(k.fixed, b.keybindData.fixed); refill(k.extraTail, b.keybindData.extraTail); refill(k.unbindCommands, b.keybindData.unbindCommands)
  assert(#k.sections == #b.keybindData.sections, "the scheme has other sections than v2's: asV2 has to learn about them")
  for i, section in ipairs(b.keybindData.sections) do refill(k.sections[i].keys, section.keys) end
  refill(k.moveKeys, b.keybindData.moveKeys or {})   -- (v2 cleared no movement key)
end
-- this character's record of a setup feature, and where the feature stands
function st(key) local c = LittleTurtleDB.chars[playerName.."-Realm"] return c and c.features and c.features[key] end
function status(key) return ns:FeatureStatus(ns.features[key]) end
-- the word for where a feature stands, with the remark that goes with "Applied" in brackets
-- ("Applied (Questie is not loaded)"): what its page in the help window spells out as a list
function noted(key)
  local kind, words = status(key)
  local state = st(key)
  if kind == "applied" and state and state.note then return words.." ("..state.note..")" end
  return words
end
function intro() return frames.LittleTurtleIntroFrame end
-- the text of a page of the help window, by its heading: the window is opened for it (/lt help)
-- and left on that page. Also returns the window.
function helpPage(title)
  lt("help"); local w = intro()
  while w.heading._text ~= title do assert(w.next._shown, "the help window has no page called "..title) w.next:Click() end
  return w.body._text, w
end
-- true when a text begins with these words (plain text, no patterns)
function begins(text, words) return text:sub(1, #words) == words end
-- a page's text has to be exactly these lines
function reads(text, lines, what)
  local got = {}
  for line in (text.."\n"):gmatch("(.-)\n") do got[#got + 1] = line end
  for i = 1, math.max(#got, #lines) do
    assert(got[i] == lines[i], (what or "the page")..": line "..i.." is "..tostring(got[i])..", expected "..tostring(lines[i]))
  end
  return true
end
-- the open help window, page by page: fn(heading, text, window)
function eachPage(fn)
  local w = intro()
  while w.back._shown do w.back:Click() end
  while true do
    fn(w.heading._text, w.body._text, w)
    if not w.next._shown then break end
    w.next:Click()
  end
end
-- every page of the open help window fits it, and the window fits the screen
function pagesFit(what)
  local w = intro()
  assert(w._height <= 768 - 120, what..": the window is taller than the screen allows, "..tostring(w._height))
  eachPage(function(heading, _, w)
    assert(w.body:GetStringHeight() + 176 <= w._height, ("%s: %s does not fit its window: %d lines, room for %d"):format(what, heading, w.body:GetStringHeight() / 15, (w._height - 176) / 15))
  end)
end
featureKeys = { "layout", "keybinds", "settings", "oneforall" }
-- LittleTurtle's keys on top of the game's defaults: what an apply ends at for a player who had
-- nothing but the defaults. p1, p2, p3 and px are what is held with action bars 1 to 3 and with
-- the extra bar ("", "CTRL-", "SHIFT-" or "ALT-"). With `base`, the keys go on top of those
-- bindings instead. applied(mine, ...) is what an apply ends at for any player: their own
-- bindings, the keys the game binds by default back on their defaults, LittleTurtle's keys on top.
function scheme(p1, p2, p3, px, base)
  local e = copy(base or defaultBindings)
  -- unbound by command: action bar paging, the default pet bar keys, the six displaced defaults
  local displaced = { TOGGLEUI = true, SITORSTAND = true, TOGGLECHARACTER0 = true, NAMEPLATES = true, TARGETLASTHOSTILE = true, REPLY = true, TOGGLEPINGLISTENER = true }
  for k, c in pairs(copy(e)) do
    if c:find("^ACTIONPAGE%d$") or c == "PREVIOUSACTIONPAGE" or c == "NEXTACTIONPAGE" or c:find("^BONUSACTIONBUTTON%d+$") or displaced[c] then e[k] = nil end
  end
  e.G, e.A, e.D, e.BUTTON5 = "INTERACTTARGET", "STRAFELEFT", "STRAFERIGHT", "TOGGLEPINGLISTENER"
  for _, k in ipairs({ "5", "6", "7", "8", "9", "0", "-", "=" }) do e[k] = nil end
  for i, k in ipairs({ "Z", "X", "C", "V", "Q", "E", "R", "F", "1", "2", "3", "4" }) do
    e[p1..k], e[p2..k], e[p3..k] = "ACTIONBUTTON"..i, "MULTIACTIONBAR1BUTTON"..i, "MULTIACTIONBAR2BUTTON"..i
  end
  -- the extra bar's own keys hold nothing real (an override takes them); the rest of its layer
  -- carries the displaced defaults, except bare G, which interacts
  for _, k in ipairs({ "1", "2", "3", "4", "Q", "E", "R", "F" }) do e[px..k] = nil end
  for k, c in pairs({ Z = "TOGGLEUI", X = "SITORSTAND", C = "TOGGLECHARACTER0", V = "NAMEPLATES", G = "TARGETLASTHOSTILE", T = "REPLY" }) do
    if not (px == "" and k == "G") then e[px..k] = c end
  end
  -- what the game binds by default on a movement key with a modifier a bar uses: unbound
  -- (not in what a version up to v3 left: schemeV3)
  for _, p in ipairs(movesKept and {} or { p1, p2, p3, px }) do
    for _, k in ipairs({ "W", "A", "S", "D", "SPACE" }) do
      if p ~= "" and defaultBindings[p..k] ~= nil then e[p..k] = nil end
    end
  end
  return e
end
-- the same as a version up to the release v3 left it: the game's defaults on the movement keys
-- with a modifier (Ctrl-S, the sound toggle) still bound
function schemeV3(...) movesKept = true; local e = scheme(...); movesKept = nil; return e end
-- LittleTurtle's scheme as the release v3 had it: no movement key is cleared. As newVersion it
-- makes a login "v3" as far as the keybindings go.
function keysOfV3(ns) local list = ns.keybindData.moveKeys for i = #list, 1, -1 do list[i] = nil end end
-- a player's keybindings with every key the game binds by default back on its default action
function withDefaults(bindings) local e = copy(bindings) for k, c in pairs(defaultBindings) do e[k] = c end return e end
function applied(mine, p1, p2, p3, px) return scheme(p1 or "", p2 or "CTRL-", p3 or "SHIFT-", px or "ALT-", withDefaults(mine)) end
-- the keys on which two sets of keybindings differ, as a set: what `touched` has to hold
function differing(a, b)
  local keys = {}
  for k, c in pairs(a) do if b[k] ~= c then keys[k] = true end end
  for k in pairs(b) do if a[k] == nil then keys[k] = true end end
  return keys
end
-- the default keys LittleTurtle keeps for this build of the game, once it has looked them up
function defaultKeys() local k = LittleTurtleDB.modules and LittleTurtleDB.modules.Keybinds return k and k.defaultKeys end
-- true while a fresh world on a new character (active layout `layoutIndex`) is exactly as the game left it
function untouched(layoutIndex)
  return equal(bound, defaultBindings) and equal(world.bindings, defaultBindings) and clicks.SELFCAST == "ALT" and world.clicks.SELFCAST == "ALT"
    and equal(world.cvars, accountDefaults) and equal(me.cvars, charDefaults) and #world.layouts == 0 and me.activeLayout == layoutIndex
    and me.ofa.profile == "Default" and world.ofa.profiles.LittleTurtle == nil and world.ofa.qol.autoAccept == false
    and count(overrides) == 0 and saves == 0 and layoutSaves == 0
end
-- every setup feature applied, as the game shows it
function allApplied()
  for _, key in ipairs(featureKeys) do assert(st(key) and st(key).status == "applied", key.." is "..tostring(st(key) and st(key).status)) assert(status(key) == "applied") end
  return bound.Z == "ACTIONBUTTON1" and world.bindings.Z == "ACTIONBUTTON1" and world.cvars.statusTextDisplay == "BOTH" and me.cvars.enableMultiActionBars == "3"
    and world.layouts[me.activeLayout - 2].layoutName == "LittleTurtle" and me.ofa.profile == "LittleTurtle"
end
''')
lua.globals().tocFiles = lua.table_from([f"{root}/{f}" for f in files])
# the game's JSON reader, as Baganator uses it for an import: strict JSON, or nil
import json
def _lua_value(v):
    if isinstance(v, dict): return lua.table_from({k: _lua_value(x) for k, x in v.items()})
    if isinstance(v, list): return lua.table_from([_lua_value(x) for x in v])
    return v
def _json_decode(text):
    def bad(_): raise ValueError("not JSON")
    try: return _lua_value(json.loads(text, parse_constant=bad))
    except ValueError: return None
lua.globals().jsonDecode = _json_decode
# the Baganator profile's data file as text: nothing personal may be in it
lua.globals().bagsDataFile = open(f"{root}/Modules/OtherAddonsBaganatorData.lua", encoding="utf-8").read()
# what players read outside the game: the help window sends them there for how things work
lua.globals().readme = open(f"{root}/README.md", encoding="utf-8").read()
lua.globals().curseforge = open(f"{root}/docs/curseforge-description.md", encoding="utf-8").read()
# the manifest: which addons the game loads before LittleTurtle
lua.globals().toc = open(f"{root}/LittleTurtle.toc", encoding="utf-8").read()

# ---------------------------------------------------------------------------------------------
# Options: the main page (the help button, switches under headers, child rows), the sub-page with
# the modifier dropdowns, what follows a switch flipped from outside, and every fallback
lua.execute(r'''
do
  newWorld(); login("Aly")
  local function list(...)   -- strings and lists of strings, as one list
    local out = {}
    for i = 1, select("#", ...) do
      local v = select(i, ...)
      if type(v) == "table" then for _, s in ipairs(v) do out[#out+1] = s end else out[#out+1] = v end
    end
    return out
  end
  -- a page's rows in order: "# Header", "variable=label" for a checkbox, "variable:label" for a
  -- dropdown, "[text] name" for a button; "> " before a row that is indented under its parent
  local function rowsOf(page)
    local out = {}
    for i, e in ipairs(page) do
      out[i] = (indented(e) and "> " or "")..(e.kind == "header" and ("# "..e.name) or e.kind == "button" and ("["..e.text.."] "..e.name)
        or (e.variable..(e.kind == "dropdown" and ":" or "=")..e.name))
    end
    return out
  end
  local function sameOn(page, expected, what)
    local got = rowsOf(page)
    for i = 1, math.max(#got, #expected) do
      assert(got[i] == expected[i], what..": row "..i.." is "..tostring(got[i])..", expected "..tostring(expected[i]))
    end
  end
  local function same(expected, what) sameOn(panel, expected, what) end
  local function sameSub(expected, what) sameOn(subpanel, expected, what.." (the sub-page)") end
  local function rebuild() panel, subpanel, subName = {}, {}, nil ns.settingsCategory, ns.settingsSubcategory = nil, nil ns:InitSettings() end
  -- every checkbox and dropdown is on a page, once
  local VARIABLES = { "LittleTurtle_Layout_enabled", "LittleTurtle_Keybinds_enabled", "LittleTurtle_GameSettings_enabled", "LittleTurtle_OneForAllSetup_enabled",
    "LittleTurtle_MapMarks_enabled", "LittleTurtle_OtherAddons_enabled", "LittleTurtle_MinimapButtons_enabled", "LittleTurtle_MinimapButtons_button",
    "LittleTurtle_PartyQuests_enabled", "LittleTurtle_PartyQuests_active", "LittleTurtle_PartyQuests_area", "LittleTurtle_PartyQuests_minimap", "LittleTurtle_Tooltip_enabled", "LittleTurtle_Tooltip_hideHealthBar" }
  local DROPDOWNS = { "LittleTurtle_Keybinds_bar1", "LittleTurtle_Keybinds_bar2", "LittleTurtle_Keybinds_bar3", "LittleTurtle_Keybinds_extra" }
  local function allThere(what, withDropdowns)
    local count, total = {}, 0
    for _, page in ipairs({ panel, subpanel }) do
      for _, e in ipairs(page) do if e.variable then count[e.variable] = (count[e.variable] or 0) + 1; total = total + 1 end end
    end
    for _, v in ipairs(VARIABLES) do assert(count[v] == 1, what..": "..v.." is there "..tostring(count[v]).." times") end
    local wanted = 1
    if withDropdowns == false then wanted = nil end
    for _, v in ipairs(DROPDOWNS) do assert(count[v] == wanted, what..": "..v.." is there "..tostring(count[v]).." times") end
    assert(total == #VARIABLES + (withDropdowns == false and 0 or #DROPDOWNS), what..": "..total.." settings in all")
  end

  local help = "[Show] What LittleTurtle set up"
  local layout, keybinds = "LittleTurtle_Layout_enabled=Interface layout", "LittleTurtle_Keybinds_enabled=Keybindings"
  local game, oneforall = "LittleTurtle_GameSettings_enabled=Game settings", "LittleTurtle_OneForAllSetup_enabled=Quest and vendor helpers"
  local marks, addons = "LittleTurtle_MapMarks_enabled=Map marks", "LittleTurtle_OtherAddons_enabled=Other addons' setup"
  local change = "[Change] Modifier keys"
  local turtleBox, keep = "LittleTurtle_MinimapButtons_button=Turtle button", "LittleTurtle_MinimapButtons_enabled=Keep other buttons behind it"
  local share, shareButton, mark = "LittleTurtle_PartyQuests_enabled=Share quests with my party", "LittleTurtle_PartyQuests_active=Share button on new quests", "LittleTurtle_PartyQuests_minimap=Question mark button"
  local dropdowns = { "LittleTurtle_Keybinds_bar1:Action bar 1", "LittleTurtle_Keybinds_bar2:Action bar 2",
    "LittleTurtle_Keybinds_bar3:Action bar 3", "LittleTurtle_Keybinds_extra:Pet/Stance/Totem bar" }
  local function under(list_) local out = {} for i, s in ipairs(list_) do out[i] = "> "..s end return out end
  local afterKeys = { game, oneforall, marks, addons }
  local buttons = { "# Minimap buttons", turtleBox, "> "..keep }
  local areaRow = "LittleTurtle_PartyQuests_area=Only quests for this area"
  local tipRow = "LittleTurtle_Tooltip_enabled=Hide the mouse tooltip at once"
  local tipHealth = "LittleTurtle_Tooltip_hideHealthBar=Hide the tooltip's health bar"
  local party = { "# Party quest sharing", share, "> "..shareButton, "> "..areaRow, mark, "# Tooltip", tipRow, tipHealth }
  -- the tree the owner approved (2026-12-01): a main page of switches and two buttons, and the
  -- modifier dropdowns on a page of their own
  local main = list(help, "# Set up for you", layout, keybinds, "> "..change, afterKeys, buttons, party)
  local sub = list("# Key held for each bar", dropdowns)
  -- without the sub-page: the dropdowns under the Keybindings switch
  local onOnePage = list(help, "# Set up for you", layout, keybinds, under(dropdowns), afterKeys, buttons, party)

  -- as built at load
  same(main, "the main page built at load"); sameSub(sub, "built at load"); allThere("at load")
  assert(subName == "Keybindings" and ns.settingsCategory:GetID() == 7 and ns.settingsSubcategory:GetID() == 8, "the sub-page is LittleTurtle > Keybindings")
  -- nothing but switches and buttons on the main page; nothing but the dropdowns on the other
  for _, e in ipairs(panel) do assert(e.kind ~= "dropdown", e.name.." is a dropdown on the main page") end
  for _, e in ipairs(subpanel) do assert(e.kind == "dropdown" or e.kind == "header") end
  -- the Debug row is gone from the page, and its header with it; /lt debug still switches it
  assert(not box("LittleTurtle_debug"))
  for _, e in ipairs(panel) do assert(e.name ~= "Advanced" and not e.name:find("Debug", 1, true)) end
  assert(not ns.db.debug); lt("debug"); assert(ns.db.debug == true and said("debug messages on.")); lt("debug"); assert(ns.db.debug == false)

  -- every text on the two pages, as the owner approved it: label and tooltip, row by row
  local function texts(page)
    local out = {}
    for i, e in ipairs(page) do out[i] = { e.kind == "button" and (e.name.." ["..e.text.."]") or e.name, e.tooltip } end
    return out
  end
  identical(texts(panel), {
    { "What LittleTurtle set up [Show]", "Opens the help window: what was set up on this character, one page per part. Also /lt help." },
    { "Set up for you", "Each part is set up once per character. Switch one off to get back what you had." },
    { "Interface layout", "Arranges the action bars and frames on your screen. Off: back to the layout you had before." },
    { "Keybindings", "The same keys on every action bar: 1 2 3 4, Q E R F, Z X C V. Off: the keys LittleTurtle changed go back to what you had before." },
    { "Modifier keys [Change]", "Pick the key you hold for each action bar: none, Ctrl, Shift or Alt." },
    { "Game settings", "Shows action bars 2 and 3 and turns on handy options such as auto-loot. Off: the values you had before come back." },
    { "Quest and vendor helpers", "Sets up the OneForAll addon: it accepts and turns in quests, sells junk and repairs. Off: back to the profile you had before." },
    { "Map marks", "One addon draws each kind of mark, so nothing shows twice. OpenMap then sends the pins you drop to your group and adds theirs. Off: every addon is as you had it before." },
    -- (the one switch that makes an addon send something to other players says so where it is flipped)
    { "Other addons' setup", "Answers the other addons' first-time questions for you. OpenMap then shares where you are with guild and friends. Off: they are as you had them before." },
    { "Minimap buttons" },
    { "Turtle button", "Shows the turtle button on the minimap. Right-click it to open this page." },
    { "Keep other buttons behind it", "Tidies the other addons' minimap buttons away behind the turtle. Left-click the turtle to see them. Off: every button goes back to where it was." },
    { "Party quest sharing" },
    { "Share quests with my party", "Offers the quests you accept to your party with one click. Right-clicking its question mark button switches it on or off too." },
    { "Share button on new quests", "In a party, show a Share button for each quest you accept. Off: only the question mark button and /lt share offer quests." },
    { "Only quests for this area", "The question mark button and /lt share offer only the quests for the area you are in. Off: all your quests." },
    { "Question mark button", "Shows the yellow question mark button on the minimap. It stays, dimmed, while sharing is off." },
    { "Tooltip" },
    { "Hide the mouse tooltip at once", "When the tooltip is at your mouse, it goes away as soon as you point elsewhere. Off: it fades slowly, as the game does." },
    { "Hide the tooltip's health bar", "The health bar under a unit's tooltip is not shown. Off: the game shows it." },
  }, "the main page's texts")
  local swaps = "The key you hold with this bar's keys. Picking one that another bar uses swaps the two."
  identical(texts(subpanel), {
    { "Key held for each bar", "Every bar uses the same keys. Hold this bar's key to use it." },
    { "Action bar 1", swaps }, { "Action bar 2", swaps }, { "Action bar 3", swaps }, { "Pet/Stance/Totem bar", swaps },
  }, "the sub-page's texts")
  -- short and plain: no tooltip is long, none has a long dash
  for _, page in ipairs({ panel, subpanel }) do
    for _, e in ipairs(page) do
      assert(not e.tooltip or (#e.tooltip <= 170 and not e.tooltip:find("\226\128\148")), e.name.."'s tooltip is short")
      assert(#e.name <= 30 and not e.name:find("\226\128\148"), e.name.." is a short label")
    end
  end
  -- the README's Options section lists every row of the main page by its label, in order, and
  -- names each dropdown; no label of the page there was before is left in it
  local optionsText = readme:match("\n## Options\n(.-)\n## ")
  local at = 1
  for _, e in ipairs(panel) do
    local cell = e.kind == "header" and ("| **"..e.name.."** |") or e.kind == "button" and ("| "..e.name.." ["..e.text.."] |") or ("| "..e.name.." |")
    local found = optionsText:find(cell, at, true)
    assert(found, "the README's Options section does not list, in the page's order: "..cell)
    at = found + 1
  end
  for _, e in ipairs(subpanel) do if e.kind == "dropdown" then assert(optionsText:find((e.name:gsub(" bar$", "")), 1, true), "the README does not name the dropdown "..e.name) end end
  for _, gone in ipairs({ '"Enable"', "Minimap button\"", "| Minimap button |", "Share button when you accept a quest", "Turtle button on the minimap", "Keybinding modifiers", "| Advanced |", "| Setup |", "under Setup" }) do
    assert(not readme:find(gone, 1, true), "the README still has a label of the old page: "..gone)
  end
  assert(readme:find('"Keep other buttons behind it" in the options', 1, true) and readme:find('"Question mark button" in the options', 1, true)
    and readme:find('"Share button on new quests" in the options', 1, true) and readme:find('"Share quests with my party" in the options', 1, true) and readme:find('"Turtle button" in\n  the options', 1, true))
  -- the dropdown labels are the help window's names, not the sections' own: those are inside the
  -- keybindings' signature, and are as they were
  local KD = ns.keybindData
  identical({ KD.sections[1].label, KD.sections[2].label, KD.sections[3].label, KD.sections[4].label },
    { "Action bar 1", "Action bar 2 (bottom left)", "Action bar 3 (bottom right)", "Pet, stance or totem bar" }, "the sections' labels are untouched")
  for i, section in ipairs(KD.sections) do
    assert(box("LittleTurtle_Keybinds_"..section.key).name == KD.help.sections[section.key]..(section.extra and " bar" or ""), "a dropdown reads as the help data names its bar")
  end

  -- where each setting is kept: the same tables and keys as ever (no saved setting moved)
  local boxes = {}
  for _, v in ipairs(VARIABLES) do boxes[v] = box(v) end
  for _, v in ipairs(DROPDOWNS) do boxes[v] = box(v) end
  for _, module in ipairs(ns.moduleOrder) do
    local e = boxes["LittleTurtle_"..module.name.."_enabled"]
    assert(e.kind == "checkbox" and e.page == panel and e.setting.tbl == ns.db.enabled and e.setting.key == module.name and e.tooltip == module.desc and e.setting.default == true)
    for _, option in ipairs(module.options) do
      e = boxes["LittleTurtle_"..module.name.."_"..option.key]
      assert(e.tooltip == option.tooltip)
      if option.choices then
        assert(e.kind == "dropdown" and e.page == subpanel and e.setting.kind == "string" and e.setting.default == option.default)
        assert(module.db[option.key] == nil, "a dropdown the module keeps itself puts nothing in its settings")
      else
        assert(e.kind == "checkbox" and e.page == panel and e.setting.tbl == module.db and e.setting.key == option.key)
      end
    end
  end

  -- the setup switches say in two short sentences what they do and what switching them off
  -- brings back; how it all works is in the README, not in a tooltip
  assert(#ns.featureOrder == 6 and ns.featureOrder[5].key == "mapmarks" and ns.featureOrder[6].key == "addons", "Map marks is the fifth setup feature, after OneForAll's, and Other addons the sixth")
  for _, feature in ipairs(ns.featureOrder) do
    local module = feature.module
    assert(module.desc:find(" Off: ", 1, true) and (module.desc:find("before%.$") or module.desc:find("before come back%.$")), module.name.."'s tooltip says what switching it off brings back: "..module.desc)
  end
  -- the renamed two keep saying what they are about: the first names the addon it sets up, the
  -- second that OpenMap then shares where the player is
  assert(ns.modules.OneForAllSetup.desc:find("the OneForAll addon", 1, true) and ns.modules.OtherAddons.desc:find("OpenMap then shares where you are with guild and friends.", 1, true))
  local collector = ns.modules.MinimapButtons
  assert(collector.defaultEnabled and collector.options[1].default == true and collector.db.button == true and ns.db.enabled.MinimapButtons == true, "on by default, with its button")
  -- the keybinding modifiers: one dropdown per section, the four modifiers to choose from
  for i, section in ipairs({ "bar1", "bar2", "bar3", "extra" }) do
    local e = boxes["LittleTurtle_Keybinds_"..section]
    local choices = e.options()
    assert(#choices == 4, section.." has "..#choices.." choices")
    for j, expected in ipairs({ { "NONE", "None" }, { "CTRL", "Ctrl" }, { "SHIFT", "Shift" }, { "ALT", "Alt" } }) do
      assert(choices[j].value == expected[1] and choices[j].label == expected[2], section.." choice "..j)
    end
    assert(e.setting:GetValue() == ({ "NONE", "CTRL", "SHIFT", "ALT" })[i] and e.setting.shown == e.setting:GetValue(), section.." shows its modifier")
  end
  -- the help button, first on the page, opens the help window
  assert(panel[1].kind == "button" and panel[1].tooltip:find("/lt help", 1, true))
  intro().close:Click(); assert(not intro()._shown)
  panel[1].click(); assert(intro()._shown, "the button opens the help window")
  intro().close:Click()

  -- which page opens: /lt, /lt options and the help window's Options button the main page; the
  -- Change button under Keybindings the sub-page (the turtle's right-click: BUTTONS)
  assert(opened == 0 and openedSub == 0)
  lt(""); lt("options"); assert(opened == 2 and openedSub == 0, "/lt and /lt options open the main page")
  lt("help"); intro().options:Click(); assert(opened == 3 and openedSub == 0, "the help window's Options button too")
  assert(pageButton("Modifier keys") == panel[5])
  pageButton("Modifier keys").click(); assert(openedSub == 1 and opened == 3, "Change opens the page with the dropdowns")
  -- should the sub-page be gone, the button still opens the options
  local keptSub = ns.settingsSubcategory; ns.settingsSubcategory = nil
  ns:OpenModifierPage(); assert(opened == 4 and openedSub == 1); ns.settingsSubcategory = keptSub
  -- and without the game's function for it, nothing is opened and a line says so
  local realOpen = Settings.OpenToCategory; Settings.OpenToCategory = nil
  chat = {}; lt(""); pageButton("Modifier keys").click(); assert(opened == 4 and openedSub == 1 and #chat == 2 and said("Options panel is not available."))
  Settings.OpenToCategory = realOpen; opened, openedSub = 0, 0

  -- Parents and children. Each child is under the row it depends on, and nothing else is.
  local P, K, C = ns.modules.PartyQuests, ns.modules.Keybinds, ns.modules.MinimapButtons
  local keysBox, turtleRow, shareRow = box("LittleTurtle_Keybinds_enabled"), box("LittleTurtle_MinimapButtons_button"), box("LittleTurtle_PartyQuests_enabled")
  local changeRow, keepRow, shareButtonRow = pageButton("Modifier keys"), box("LittleTurtle_MinimapButtons_enabled"), box("LittleTurtle_PartyQuests_active")
  local function parents(what, expected)
    local children = 0
    for _, page in ipairs({ panel, subpanel }) do
      for _, e in ipairs(page) do
        if e.parent then
          children = children + 1
          assert(#e.predicates == 1, what..": "..e.name.." has one thing that greys it")
        else
          assert(#e.predicates == 0 and not e.grey, what..": "..e.name.." stands by itself")
        end
      end
    end
    assert(children == expected, what..": "..children.." rows under another, expected "..expected)
  end
  parents("at load", 8)
  assert(changeRow.parent == keysBox and keepRow.parent == turtleRow and shareButtonRow.parent == shareRow)
  -- the dropdowns hang on the Keybindings switch from their own page: not indented there (the
  -- game indents a row only while its parent is on the page shown), grey with it all the same
  for _, v in ipairs(DROPDOWNS) do assert(box(v).parent == keysBox and not indented(box(v))) end
  assert(indented(changeRow) and indented(keepRow) and indented(shareButtonRow))
  -- what is grey: nothing while everything is on
  local function grey(what, expected)
    local got = {}
    for _, page in ipairs({ panel, subpanel }) do
      for _, e in ipairs(page) do
        -- what the row shows is what its predicate says now: a row that was not told is out of date
        assert((e.grey or false) == not e:EvaluateModifyPredicates(), what..": "..e.name.." was not told that its parent changed")
        if e.grey then got[#got+1] = e.variable or e.name end
      end
    end
    assert(table.concat(got, " ") == table.concat(expected, " "), what..": grey are ["..table.concat(got, " ").."], expected ["..table.concat(expected, " ").."]")
  end
  local keyRows = list("Modifier keys", DROPDOWNS)
  grey("everything on", {})
  -- the checkboxes on the page: the rows under one go grey with it and come back
  tick("LittleTurtle_Keybinds_enabled", false); assert(not K.enabled); grey("Keybindings unticked", keyRows)
  tick("LittleTurtle_Keybinds_enabled", true); assert(K.enabled); grey("Keybindings ticked", {})
  tick("LittleTurtle_MinimapButtons_button", false); grey("the turtle hidden", { "LittleTurtle_MinimapButtons_enabled" })
  assert(C.enabled and ns.db.enabled.MinimapButtons == true, "its switch keeps its value while it is grey")
  tick("LittleTurtle_MinimapButtons_button", true); grey("the turtle shown", {})
  tick("LittleTurtle_MinimapButtons_enabled", false); grey("the collector off: nothing hangs on it", {}); tick("LittleTurtle_MinimapButtons_enabled", true)
  tick("LittleTurtle_PartyQuests_enabled", false); assert(not P.enabled and ns.db.enabled.PartyQuests == false, "the switch switches the module off")
  grey("sharing off: the question mark's row stays, as the button does", { "LittleTurtle_PartyQuests_active", "LittleTurtle_PartyQuests_area" })
  tick("LittleTurtle_PartyQuests_enabled", true); assert(P.enabled and ns.db.enabled.PartyQuests == true, "and on again"); grey("sharing on", {})
  tick("LittleTurtle_PartyQuests_minimap", false); grey("the question mark hidden: nothing hangs on it", {}); tick("LittleTurtle_PartyQuests_minimap", true)
  local changed
  local realChanged = P.OnOptionChanged
  P.OnOptionChanged = function(_, key, value) changed = key.."="..tostring(value) end
  tick("LittleTurtle_PartyQuests_minimap", false); assert(changed == "minimap=false", "an option tells its module"); tick("LittleTurtle_PartyQuests_minimap", true)
  P.OnOptionChanged = realChanged

  -- A switch flipped from outside the page: an open page follows, the checkbox and the rows under
  -- it. Each way is one flip: the module is told once, by whoever flipped it, and the page's
  -- being told does not flip or apply anything a second time.
  local flips, syncs = 0, 0
  local realSet, realSync = ns.SetModuleEnabled, ns.SyncFeature
  ns.SetModuleEnabled = function(...) flips = flips + 1 return realSet(...) end
  ns.SyncFeature = function(...) syncs = syncs + 1 return realSync(...) end
  local function outside(what, how, variable, value, greyed, flipsWanted, syncsWanted)
    flips, syncs = 0, 0
    how()
    local e = box(variable)
    assert(e.setting.tbl[e.setting.key] == value and e.setting.shown == value, what..": the checkbox shows "..tostring(e.setting.shown))
    grey(what, greyed)
    assert(flips == flipsWanted and syncs == syncsWanted, what..": "..flips.." flips and "..syncs.." applies, expected "..flipsWanted.." and "..syncsWanted)
  end
  outside("/lt disable keybinds", function() lt("disable keybinds") end, "LittleTurtle_Keybinds_enabled", false, keyRows, 1, 1)
  outside("/lt enable keybinds", function() lt("enable keybinds") end, "LittleTurtle_Keybinds_enabled", true, {}, 1, 1)
  outside("/lt toggle Keybinds", function() lt("toggle Keybinds") end, "LittleTurtle_Keybinds_enabled", false, keyRows, 1, 1)
  outside("/lt keybinds switches it on", function() lt("keybinds") end, "LittleTurtle_Keybinds_enabled", true, {}, 0, 1)
  outside("/lt restore keybinds", function() lt("restore keybinds") end, "LittleTurtle_Keybinds_enabled", false, keyRows, 1, 1)
  outside("/lt keybinds again", function() lt("keybinds bar1=none") end, "LittleTurtle_Keybinds_enabled", true, {}, 0, 1)
  outside("the question mark's right-click", function() P:Toggle() end, "LittleTurtle_PartyQuests_enabled", false, { "LittleTurtle_PartyQuests_active", "LittleTurtle_PartyQuests_area" }, 1, 0)
  outside("and again", function() P:Toggle() end, "LittleTurtle_PartyQuests_enabled", true, {}, 1, 0)
  outside("/lt disable PartyQuests", function() lt("disable partyquests") end, "LittleTurtle_PartyQuests_enabled", false, { "LittleTurtle_PartyQuests_active", "LittleTurtle_PartyQuests_area" }, 1, 0)
  outside("/lt enable PartyQuests", function() lt("enable partyquests") end, "LittleTurtle_PartyQuests_enabled", true, {}, 1, 0)
  -- a tick on the page is one flip too
  outside("a tick on the page", function() tick("LittleTurtle_Keybinds_enabled", false) end, "LittleTurtle_Keybinds_enabled", false, keyRows, 1, 1)
  outside("and back", function() tick("LittleTurtle_Keybinds_enabled", true) end, "LittleTurtle_Keybinds_enabled", true, {}, 1, 1)
  -- a module that raises an error when it is switched leaves the page able to follow the next flip
  local realEnable = P.OnEnable
  P.OnEnable = function() error("boom") end
  lt("disable partyquests")
  assert(not pcall(tick, "LittleTurtle_PartyQuests_enabled", true), "the error is not swallowed")
  P.OnEnable = realEnable; P.enabled = false
  outside("after an error", function() lt("enable partyquests") end, "LittleTurtle_PartyQuests_enabled", true, {}, 1, 0)
  outside("and off", function() lt("disable partyquests") end, "LittleTurtle_PartyQuests_enabled", false, { "LittleTurtle_PartyQuests_active", "LittleTurtle_PartyQuests_area" }, 1, 0)
  lt("enable partyquests")
  -- a client whose settings cannot be told: nothing is raised, and a page opened later is right
  for _, v in ipairs(VARIABLES) do box(v).setting.NotifyUpdate = nil end
  lt("disable keybinds"); assert(not K.enabled and not keysBox.setting.tbl.Keybinds); lt("enable keybinds"); assert(K.enabled)
  ns.SetModuleEnabled, ns.SyncFeature = realSet, realSync
  rebuild(); same(main, "built again"); sameSub(sub, "built again"); grey("built again", {})
  -- a page that is built while a switch is off starts with its rows grey
  lt("disable keybinds"); rebuild(); grey("built while Keybindings is off", keyRows); lt("enable keybinds"); grey("and on", {})

  -- Fallbacks. A client without the sub-page function: the dropdowns sit under the Keybindings
  -- switch on the main page, grey with it, and there is no Change button.
  local function fallback(what, expected, expectedSub, children, greyed)
    rebuild(); same(expected, what); sameSub(expectedSub or {}, what)
    assert(ns.settingsCategory, what..": the main page is still registered")
    assert((ns.settingsSubcategory ~= nil) == (expectedSub ~= nil), what..": the sub-page")
    parents(what, children)
    tick("LittleTurtle_Keybinds_enabled", false); grey(what..", Keybindings off", greyed); tick("LittleTurtle_Keybinds_enabled", true); grey(what, {})
    lt(""); assert(opened == 1 and openedSub == 0, what..": /lt opens the main page"); opened = 0
  end
  local realSub = Settings.RegisterVerticalLayoutSubcategory
  Settings.RegisterVerticalLayoutSubcategory = nil
  fallback("without the sub-page function", onOnePage, nil, 7, DROPDOWNS); allThere("without the sub-page function")
  for _, v in ipairs(DROPDOWNS) do assert(box(v).parent == box("LittleTurtle_Keybinds_enabled") and box(v).page == panel) end
  assert(not pageButton("Modifier keys"))
  ns:OpenModifierPage(); assert(opened == 1 and openedSub == 0, "with no sub-page, the main page"); opened = 0
  box("LittleTurtle_Keybinds_bar2").setting:SetValue("ALT"); assert(K:Modifiers().bar2 == "ALT" and box("LittleTurtle_Keybinds_extra").setting.shown == "CTRL", "the dropdowns work there")
  box("LittleTurtle_Keybinds_bar2").setting:SetValue("CTRL")
  -- one that has the function and gets nothing back from it
  Settings.RegisterVerticalLayoutSubcategory = function() end
  fallback("with a sub-page function that returns nothing", onOnePage, nil, 7, DROPDOWNS)
  Settings.RegisterVerticalLayoutSubcategory = realSub

  -- A client without parent and child rows: every row is there, flat, and a label that leaned
  -- on the row above it stands by itself.
  local keepFlat = "LittleTurtle_MinimapButtons_enabled=Keep other buttons behind the turtle"
  local flatTail = { game, oneforall, marks, addons, "# Minimap buttons", turtleBox, keepFlat, "# Party quest sharing", share, shareButton, areaRow, mark, "# Tooltip", tipRow, tipHealth }
  noNesting = true
  fallback("without parent and child rows", list(help, "# Set up for you", layout, keybinds, change, flatTail), sub, 0, {}); allThere("without parent and child rows")
  local flatDropdowns = { "LittleTurtle_Keybinds_bar1:Keybindings: Action bar 1", "LittleTurtle_Keybinds_bar2:Keybindings: Action bar 2",
    "LittleTurtle_Keybinds_bar3:Keybindings: Action bar 3", "LittleTurtle_Keybinds_extra:Keybindings: Pet/Stance/Totem bar" }
  Settings.RegisterVerticalLayoutSubcategory = nil
  fallback("with neither", list(help, "# Set up for you", layout, keybinds, flatDropdowns, flatTail), nil, 0, {}); allThere("with neither")
  Settings.RegisterVerticalLayoutSubcategory = realSub
  noNesting = false
  -- a client whose CreateCheckbox and CreateDropdown hand back no row: the same flat pages
  local realCheckbox, realDropdown = Settings.CreateCheckbox, Settings.CreateDropdown
  Settings.CreateCheckbox = function(...) realCheckbox(...) end
  Settings.CreateDropdown = function(...) realDropdown(...) end
  fallback("with controls that return no row", list(help, "# Set up for you", layout, keybinds, change, flatTail), sub, 0, {})
  Settings.CreateCheckbox, Settings.CreateDropdown = realCheckbox, realDropdown

  -- a client without the game's dropdown, or a piece of it: no modifiers anywhere (no sub-page,
  -- no Change button), everything else is there, and /lt keybinds still sets them
  local noModifiers = list(help, "# Set up for you", layout, keybinds, afterKeys, buttons, party)
  for _, name in ipairs({ "CreateDropdown", "RegisterProxySetting", "CreateControlTextContainer" }) do
    local real = Settings[name]; Settings[name] = nil
    fallback("without Settings."..name, noModifiers, nil, 3, {}); allThere("without Settings."..name, false)
    lt("keybinds bar2=alt"); assert(K:Modifiers().bar2 == "ALT" and K:Modifiers().extra == "CTRL" and bound["ALT-Q"] == "MULTIACTIONBAR1BUTTON5", "/lt keybinds works without the dropdowns")
    lt("keybinds bar2=ctrl"); assert(K:Modifiers().bar2 == "CTRL" and K:Modifiers().extra == "ALT")
    Settings[name] = real
  end
  local realString = Settings.VarType.String; Settings.VarType.String = nil
  fallback("without the text setting type", noModifiers, nil, 3, {}); Settings.VarType.String = realString
  -- a client without the button initializer: no help button and no Change button, so the
  -- dropdowns sit on the main page; /lt help still opens the window
  local noButton = list("# Set up for you", layout, keybinds, under(dropdowns), afterKeys, buttons, party)
  local realButton = CreateSettingsButtonInitializer
  CreateSettingsButtonInitializer = nil
  fallback("without the button initializer", noButton, nil, 7, DROPDOWNS); allThere("without the button initializer")
  lt("help"); assert(intro()._shown); intro().close:Click()
  Settings.CreateDropdown = nil
  fallback("without the button and the dropdown", list("# Set up for you", layout, keybinds, afterKeys, buttons, party), nil, 3, {})
  CreateSettingsButtonInitializer, Settings.CreateDropdown = realButton, realDropdown
  rebuild(); same(main, "with both again"); sameSub(sub, "with both again")

  -- a client without the game's header: the same rows in the same order, on both pages
  local realHeader = CreateSettingsListSectionHeaderInitializer
  CreateSettingsListSectionHeaderInitializer = nil
  local noHeaders = list(help, layout, keybinds, "> "..change, afterKeys, turtleBox, "> "..keep, share, "> "..shareButton, "> "..areaRow, mark, tipRow, tipHealth)
  fallback("without the header function", noHeaders, dropdowns, 8, keyRows); allThere("without the header function")
  CreateSettingsListSectionHeaderInitializer = realHeader
  -- when the category comes back without a layout there is nothing to add headers or a button
  -- to: the dropdowns sit on the main page
  local realRegister = Settings.RegisterVerticalLayoutCategory
  Settings.RegisterVerticalLayoutCategory = function(n) return (realRegister(n)) end
  fallback("without a layout", list(layout, keybinds, under(dropdowns), afterKeys, turtleBox, "> "..keep, share, "> "..shareButton, "> "..areaRow, mark, tipRow, tipHealth), nil, 7, DROPDOWNS); allThere("without a layout")
  Settings.RegisterVerticalLayoutCategory = realRegister
  -- and with nothing but the checkboxes: one flat list of the thirteen, nothing raised
  noNesting, CreateSettingsButtonInitializer, CreateSettingsListSectionHeaderInitializer, Settings.RegisterVerticalLayoutSubcategory, Settings.CreateDropdown = true, nil, nil, nil, nil
  fallback("with nothing but checkboxes", list(layout, keybinds, afterKeys, turtleBox, keepFlat, share, shareButton, areaRow, mark, tipRow, tipHealth), nil, 0, {}); allThere("with nothing but checkboxes", false)
  noNesting, CreateSettingsButtonInitializer, CreateSettingsListSectionHeaderInitializer, Settings.RegisterVerticalLayoutSubcategory, Settings.CreateDropdown = false, realButton, realHeader, realSub, realDropdown
  -- without the Settings functions the page is skipped, and nothing is raised
  local realAddOn = Settings.RegisterAddOnSetting
  Settings.RegisterAddOnSetting = nil
  rebuild(); assert(#panel == 0 and #subpanel == 0 and not ns.settingsCategory)
  chat = {}; lt(""); assert(said("Options panel is not available.") and opened == 0)
  lt("disable keybinds"); lt("enable keybinds"); assert(K.enabled, "the switches still work by command")
  Settings.RegisterAddOnSetting = realAddOn

  -- modules the page does not list come last: each under a header that is its title, its switch
  -- reading "Enable" and its options under it. The order is the .toc's.
  local own = ns:NewModule("Scratch", { title = "Scratch feature" })
  local loud = ns:NewModule("Joiner", { title = "Joiner", label = "not used here", options = { { key = "loud", name = "Be loud", tooltip = "Louder." }, { key = "pick", name = "Pick", default = "A", choices = { { "A", "a" } } } } })
  loud.db = { pick = "A" }
  assert(own.label == nil and own.title == "Scratch feature" and own.section == nil and own.order == nil)
  rebuild()
  same(list(main, "# Scratch feature", "LittleTurtle_Scratch_enabled=Enable", "# Joiner", "LittleTurtle_Joiner_enabled=Enable", "> LittleTurtle_Joiner_loud=Be loud", "> LittleTurtle_Joiner_pick:Pick"), "with two more modules")
  sameSub(sub, "with two more modules")
  assert(box("LittleTurtle_Joiner_loud").parent == box("LittleTurtle_Joiner_enabled") and box("LittleTurtle_Joiner_loud").tooltip == "Louder.")
  ns.db.enabled.Joiner = true; tick("LittleTurtle_Joiner_enabled", false); grey("a module of its own, off", { "LittleTurtle_Joiner_loud", "LittleTurtle_Joiner_pick" })
  -- flat, an option names its module; without headers the switch reads as the module's title
  noNesting, CreateSettingsListSectionHeaderInitializer = true, nil
  rebuild()
  same(list(help, layout, keybinds, change, game, oneforall, marks, addons, turtleBox, keepFlat, share, shareButton, areaRow, mark, tipRow, tipHealth,
    "LittleTurtle_Scratch_enabled=Scratch feature", "LittleTurtle_Joiner_enabled=Joiner", "LittleTurtle_Joiner_loud=Joiner: Be loud", "LittleTurtle_Joiner_pick:Joiner: Pick"), "two more modules, flat")
  noNesting, CreateSettingsListSectionHeaderInitializer = false, realHeader
  ns.modules.Scratch, ns.modules.Joiner = nil, nil
  ns.moduleOrder[#ns.moduleOrder] = nil; ns.moduleOrder[#ns.moduleOrder] = nil
  ns.db.enabled.Joiner, ns.db.enabled.Scratch = nil, nil
  assert(#ns.moduleOrder == 9)

  rebuild(); same(main, "the same page every time it is built"); sameSub(sub, "every time"); allThere("every time"); parents("every time", 8); grey("every time", {})

  -- The tooltip at the mouse (Modules/Tooltip.lua): the game's fade is cut short by a hook after
  -- GameTooltip:FadeOut, only while the tooltip is not in the game's corner and the switch is on.
  local T = ns.modules.Tooltip
  local tip = GameTooltip
  local atMouse = { "TOPLEFT", UIParent, "BOTTOMLEFT", 418, 280 }       -- where OneForAll puts it
  local inCorner = { "BOTTOMRIGHT", GameTooltipDefaultContainer, "BOTTOMRIGHT", 0, 0 }
  -- the mouse leaves a unit: the game starts the fade. Returns whether the tooltip was hidden.
  local function leave(anchor)
    tip.owner, tip.lines, tip.fading, tip.anchor = UIParent, { "Kobold" }, nil, anchor
    local hides, fades = tip.hides or 0, tip.fades or 0
    tip:FadeOut()
    assert(tip.fades == fades + 1, "the game's own fade ran first, once")
    local hidden = (tip.hides or 0) - hides
    assert(hidden <= 1, "hidden "..hidden.." times: hooked more than once")
    assert((hidden == 1) == (tip.owner == nil and not tip.fading))
    return hidden == 1
  end
  assert(T and T.enabled and ns.db.enabled.Tooltip == true and T.title == "Tooltip" and #T.options == 1 and T.db.hideHealthBar == true, "on by default: the switch, and its one option")
  -- The health bar under a unit's tooltip: hidden through its alpha (the game shows the bar
  -- again for every unit), by a box of its own that does not depend on the switch
  local bar = GameTooltipStatusBar
  assert(bar.alpha == 0 and bar.sets == 1, "the health bar is hidden once the saved settings are there, once")
  assert(box("LittleTurtle_Tooltip_hideHealthBar").tooltip == "The health bar under a unit's tooltip is not shown. Off: the game shows it.", "its tooltip")
  tick("LittleTurtle_Tooltip_hideHealthBar", false); assert(bar.alpha == 1 and T.db.hideHealthBar == false, "unticked: the game's bar again, at once")
  tick("LittleTurtle_Tooltip_hideHealthBar", true); assert(bar.alpha == 0, "ticked: hidden again")
  local hookedFade = tip.FadeOut
  assert(hookedFade ~= gameTooltipFadeOut, "hooked at login")
  assert(leave(atMouse), "at the mouse: hidden at once")
  assert(leave(nil), "the game's own anchor at the pointer has no first anchor: hidden too")
  assert(not leave(inCorner) and tip.fading and tip.owner == UIParent and tip.lines[1] == "Kobold", "in the game's corner the fade is left alone")
  SharedTooltipDefaultContainer = { name = "SharedTooltipDefaultContainer" }
  assert(not leave({ "BOTTOMRIGHT", SharedTooltipDefaultContainer }), "the corner of a client that only has the shared container")
  SharedTooltipDefaultContainer = nil
  -- the switch: off is the game's behaviour at once, on is back at once; the hook is put in once
  tick("LittleTurtle_Tooltip_enabled", false)
  assert(not T.enabled and ns.db.enabled.Tooltip == false and not leave(atMouse) and tip.fading and GameTooltipStatusBar.alpha == 0, "off: the game fades it; the health bar is a switch of its own")
  assert(tip.FadeOut == hookedFade, "switching off takes no hook out")
  tick("LittleTurtle_Tooltip_enabled", true)
  assert(T.enabled and tip.FadeOut == hookedFade and leave(atMouse), "on again: no second hook, and hidden once")
  lt("disable tooltip"); assert(not leave(atMouse)); lt("toggle tooltip"); lt("toggle tooltip"); lt("enable tooltip")
  assert(tip.FadeOut == hookedFade and leave(atMouse) and not leave(inCorner), "by command, any number of times: still one hook")
  -- its line on the help page is there while it is on
  local tipLine = "\n- Tooltip at your mouse, hidden at once when you point elsewhere\n"
  assert(helpPage("Quest and vendor helpers"):find(tipLine, 1, true)); lt("disable tooltip")
  assert(not helpPage("Quest and vendor helpers"):find("Tooltip at your mouse", 1, true)); lt("enable tooltip"); intro().close:Click()
  -- another tooltip is not touched: not when it fades by its own function, and not when the
  -- hooked function is called for it
  local other = { owner = UIParent, hides = 0, Hide = function(self) self.hides = self.hides + 1 end, GetPoint = function() return unpack(atMouse) end, FadeOut = gameTooltipFadeOut }
  other:FadeOut(); tip.FadeOut(other); assert(other.hides == 0 and other.fading and other.fades == 2, "only GameTooltip is hidden")
  -- nothing of the tooltip is read but its first anchor: no text, no unit, no owner
  local asked = {}
  setmetatable(tip, { __index = function(_, key) asked[#asked + 1] = key error("the hook read GameTooltip."..tostring(key)) end })
  local realAdd, realOwned = tip.AddLine, tip.IsOwned
  tip.AddLine, tip.IsOwned = nil, nil
  for _, anchor in ipairs({ atMouse, inCorner }) do
    tip.owner, tip.lines, tip.fading, tip.anchor, tip.hides = UIParent, { "Kobold" }, false, anchor, 0
    tip:FadeOut()
    assert(#asked == 0 and tip.hides == (anchor == atMouse and 1 or 0), "it asked for "..table.concat(asked, ", "))
  end
  setmetatable(tip, nil); tip.AddLine, tip.IsOwned = realAdd, realOwned
  -- an error in the hook does not reach the game, and leaves the game's fade
  local realPoint, realHide = tip.GetPoint, tip.Hide
  tip.GetPoint = function() error("anchor restricted") end
  assert(pcall(leave, atMouse) and tip.fading and #errors == 0, "an error from GetPoint goes nowhere")
  tip.GetPoint = function() return "TOPLEFT" end
  assert(leave(atMouse), "an anchor with no frame named is not the corner")
  tip.GetPoint = nil
  assert(not leave(atMouse) and tip.fading, "a tooltip that cannot say where it is keeps the game's fade")
  tip.GetPoint = realPoint
  tip.Hide = function() error("hide exploded") end
  local okHide = pcall(tip.FadeOut, tip); assert(okHide and #errors == 0, "an error from Hide goes nowhere")
  tip.Hide = nil; okHide = pcall(tip.FadeOut, tip); assert(okHide, "a tooltip without Hide")
  tip.Hide = realHide
  -- the corner container is gone from this client: a tooltip anchored to the screen is at the mouse
  local realCorner = GameTooltipDefaultContainer; GameTooltipDefaultContainer = nil
  assert(leave(atMouse) and leave(nil)); GameTooltipDefaultContainer = realCorner
  -- GameTooltip itself gone after the hook went in
  GameTooltip = nil; assert(pcall(hookedFade, tip)); GameTooltip = tip
  assert(#errors == 0 and #chat >= 0)
  -- A client that lacks a piece: nothing is hooked, nothing is raised, the switch still flips,
  -- and the next switch-on looks again.
  local realHook = hooksecurefunc
  hooksecurefunc = nil; login("Aly"); T = ns.modules.Tooltip
  assert(T.enabled and tip.FadeOut == gameTooltipFadeOut and not leave(atMouse) and #errors == 0, "without hooksecurefunc")
  hooksecurefunc = realHook; lt("disable tooltip"); lt("enable tooltip")
  assert(tip.FadeOut ~= gameTooltipFadeOut and leave(atMouse), "found at the next switch-on")
  hooksecurefunc = function() error("hooks are forbidden") end; login("Aly")
  assert(tip.FadeOut == gameTooltipFadeOut and #errors == 0, "with a hooksecurefunc that raises"); hooksecurefunc = realHook
  GameTooltip = nil; login("Aly"); GameTooltip = tip
  assert(ns.modules.Tooltip.enabled and tip.FadeOut == gameTooltipFadeOut and #errors == 0, "without GameTooltip")
  gameTooltipFadeOut = nil; login("Aly")
  assert(tip.FadeOut == nil and #errors == 0, "without GameTooltip:FadeOut")
  gameTooltipFadeOut = realFadeOut
  -- switched off before login: the hook goes in when it is first switched on, and not before
  login("Aly"); lt("disable tooltip"); login("Aly"); T = ns.modules.Tooltip
  assert(not T.enabled and tip.FadeOut == gameTooltipFadeOut and not leave(atMouse), "off over a relog: nothing hooked")
  lt("enable tooltip"); assert(tip.FadeOut ~= gameTooltipFadeOut and leave(atMouse) and not leave(inCorner))
  -- The health bar over a relog: with the tooltip switch off it is still hidden; unticked, it
  -- is never touched; a client without the bar, or with one that can't be set: nothing, no error
  lt("disable tooltip"); login("Aly")
  assert(not ns.modules.Tooltip.enabled and bar.alpha == 0 and bar.sets == 1, "the tooltip switch off: the health bar is still hidden")
  tick("LittleTurtle_Tooltip_hideHealthBar", false); login("Aly"); assert(bar.alpha == nil and bar.sets == 0, "unticked over a relog: the bar is not touched")
  tick("LittleTurtle_Tooltip_hideHealthBar", true); assert(bar.alpha == 0)
  GameTooltipStatusBar = nil; GameTooltip.StatusBar = bar; login("Aly"); assert(bar.alpha == 0 and #errors == 0, "a client that only has GameTooltip.StatusBar")
  GameTooltip.StatusBar = nil; login("Aly"); tick("LittleTurtle_Tooltip_hideHealthBar", false); assert(bar.sets == 0 and #errors == 0, "a client without the bar")
  tick("LittleTurtle_Tooltip_hideHealthBar", true)
  GameTooltipStatusBar = { SetAlpha = function() error("no") end }; login("Aly"); assert(#errors == 0, "a bar that can't be set")
  GameTooltipStatusBar = {}; login("Aly"); assert(#errors == 0, "a bar without SetAlpha")
  GameTooltipStatusBar = bar; login("Aly"); lt("enable tooltip"); assert(bar.alpha == 0)
  assert(readme:find("| Hide the tooltip's health bar |", 1, true) and curseforge:find("health bar", 1, true), "both docs say that the tooltip's health bar is hidden")
  -- both docs say it, and the README says where the fade stays
  assert(readme:find("hides it at once when you point\n  elsewhere", 1, true) and readme:find('"Hide the mouse tooltip at once" switch in the options', 1, true)
    and readme:find("In the game's corner the game's slow fade stays.", 1, true), "the README on the tooltip")
  assert(curseforge:find("- **Tooltip:** at your mouse it goes away as soon as you point elsewhere", 1, true), "the CurseForge description on the tooltip")
  assert(curseforge:match("\n## ([^\n]+)\n[^#]*$") == "About this addon", "About this addon stays last")
  say("OPTIONS OK")
end
''')

# ---------------------------------------------------------------------------------------------
# Keybindings on a player who has the game's defaults: the scheme, a modifier per section from the
# dropdowns or /lt keybinds, a key bound by hand since, the extra bar's keys that follow the class
lua.execute(r'''
do
  -- an action bar's key for each button: the bundled layout fills its 4x3 bars from the bottom row
  -- up, so buttons 1-4 are the keyboard's bottom row and 9-12 its number row
  local keys = { "Z","X","C","V","Q","E","R","F","1","2","3","4" }
  -- the extra bar is a single row: its buttons take these keys left to right
  local extraKeys = { "1","2","3","4","Q","E","R","F" }
  local sections = { "bar1", "bar2", "bar3", "extra" }
  -- an action bar: all twelve keys, with this prefix
  local function bar(prefix, pattern) for i, key in ipairs(keys) do local k = prefix..key assert(bound[k] == pattern:format(i), k.." is "..tostring(bound[k])) end end
  -- the extra section: its bar on the first eight keys (overrides, nothing real underneath), then
  -- the displaced defaults on the rest of the layer, each on exactly one key
  local function extra(prefix, pattern, buttons)
    buttons = buttons or 8
    for i = 1, 8 do
      local k = prefix..extraKeys[i]
      assert(bound[k] == nil, k.." keeps no real binding under the override, is "..tostring(bound[k]))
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
  local function others()   -- what the feature sets whatever the modifiers are
    assert(bound.G == "INTERACTTARGET" and bound.A == "STRAFELEFT" and bound.D == "STRAFERIGHT")
    for _, k in ipairs({ "5", "6", "7", "8", "9", "0", "-", "=" }) do assert(bound[k] == nil, k.." is freed") end
    for _, command in ipairs({ "ACTIONPAGE1", "ACTIONPAGE5", "ACTIONPAGE6", "PREVIOUSACTIONPAGE", "NEXTACTIONPAGE", "BONUSACTIONBUTTON1", "BONUSACTIONBUTTON10" }) do
      assert(GetBindingKey(command) == nil, command.." has no key left")
    end
    assert(GetBindingKey("TOGGLESHEATH") == nil, "sheathe stays unbound")
    assert(clicks.SELFCAST == "NONE")
    identical(world.bindings, bound, "what is bound is also saved")
  end
  -- the backup: the snapshot is every keybinding there was before LittleTurtle, all of them and
  -- nothing else, with the self-cast modifier beside it; and the keys written down as changed
  -- are the keys that differ from it now, apart from `since`, bound by hand after the setup
  local function backupIsOriginal(store, original, since)
    identical(store.snapshot, original, "the snapshot is the keybindings from before LittleTurtle")
    assert(store.keys == nil and store.clicks.SELFCAST == "ALT", "the self-cast modifier is backed up")
    local changed = differing(original, bound)
    for _, key in ipairs(since or {}) do changed[key] = nil end
    identical(store.touched, changed, "the keys written down as changed")
  end
  -- one apply: keys are bound and unbound, and that is saved. The first one in a world looks the
  -- game's defaults up before that (`lookup`): the default set is loaded and the player's own
  -- straight after it. No other bindings are ever loaded.
  local function oneApply(what, lookup)
    local first = 1
    if lookup then
      assert(ops[1] == "load 0" and ops[2] == "load 1", what..": the defaults looked up, got "..tostring(ops[1])..", "..tostring(ops[2]))
      first = 3
    end
    assert(resets == (lookup and 1 or 0) and ops[#ops] == "save 1", what..": saved last; got "..tostring(ops[#ops]).." after "..resets.." lookups")
    for i = first, #ops - 1 do assert(ops[i]:find("^bind ") or ops[i]:find("^unbind "), what..": "..ops[i].." in the middle") end
    ops, resets = {}, 0
  end

  newWorld(); login("Aly", { wait = false })
  local K = ns.modules.Keybinds
  assert(count(overrides) == 0 and equal(bound, defaultBindings) and saves == 0, "nothing is bound before the first pass")
  runTimers()

  -- the first login: the default modifiers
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
  assert(saves == 1, "saved once"); oneApply("the first apply", true)
  identical(bound, scheme("", "CTRL-", "SHIFT-", "ALT-"), "the game's defaults with LittleTurtle's keys on top")
  local store = LittleTurtleDB.account.keybinds
  backupIsOriginal(store, defaultBindings)
  assert(store.snapshot.Q == "STRAFELEFT" and store.snapshot["5"] == "ACTIONBUTTON5" and store.snapshot["SHIFT-UP"] == "PREVIOUSACTIONPAGE" and store.snapshot.T == "ATTACKTARGET"
    and store.snapshot["ALT-T"] == nil and store.modifiers == "NONE CTRL SHIFT ALT", "keys LittleTurtle binds, keys it leaves alone, and nothing for a key that had nothing")

  -- the dropdowns on the options panel
  local dd = {}
  for _, s in ipairs(sections) do dd[s] = box("LittleTurtle_Keybinds_"..s).setting end
  local function shows(expected)   -- each dropdown has, and displays, this modifier; each modifier is used once
    local used = {}
    for i, s in ipairs(sections) do
      assert(dd[s]:GetValue() == expected[i] and dd[s].shown == expected[i], s.." shows "..tostring(dd[s].shown)..", has "..tostring(dd[s]:GetValue())..", expected "..expected[i])
      assert(not used[expected[i]]); used[expected[i]] = true
    end
  end
  shows({ "NONE", "CTRL", "SHIFT", "ALT" })
  -- picking a modifier that another section holds swaps the two, and binds the keys again
  dd.bar2:SetValue("ALT")
  shows({ "NONE", "ALT", "SHIFT", "CTRL" })
  bar("", "ACTIONBUTTON%d"); bar("ALT-", "MULTIACTIONBAR1BUTTON%d"); bar("SHIFT-", "MULTIACTIONBAR2BUTTON%d")
  extra("CTRL-", "SHAPESHIFTBUTTON%d")   -- the six displaced defaults moved to Ctrl with it
  others()
  assert(bound["ALT-G"] == nil and bound["ALT-T"] == nil, "nothing is left behind on the old layer")
  assert(K.db.modifiers.bar2 == "ALT" and K.db.modifiers.extra == "CTRL" and saves == 2)
  oneApply("a modifier change")   -- the same path as the first apply, without looking the defaults up again
  identical(bound, scheme("", "ALT-", "SHIFT-", "CTRL-"), "the defaults with the keys on their new modifiers")
  backupIsOriginal(LittleTurtleDB.account.keybinds, defaultBindings)   -- still the keys from before LittleTurtle
  assert(LittleTurtleDB.account.keybinds.modifiers == "NONE ALT SHIFT CTRL")
  dd.bar2:SetValue("ALT"); assert(saves == 2, "choosing the modifier it has changes nothing")
  -- a client whose settings have no NotifyUpdate: the other dropdown is set to the value it has
  for _, s in ipairs(sections) do dd[s].NotifyUpdate = nil end
  dd.extra:SetValue("NONE")
  shows({ "CTRL", "ALT", "SHIFT", "NONE" })
  bar("CTRL-", "ACTIONBUTTON%d"); bar("ALT-", "MULTIACTIONBAR1BUTTON%d"); bar("SHIFT-", "MULTIACTIONBAR2BUTTON%d")
  extra("", "SHAPESHIFTBUTTON%d"); others()   -- with no modifier the bare keys are overridden and G stays Interact
  assert(bound["CTRL-G"] == nil and bound["CTRL-T"] == nil, "the Ctrl layer's leftovers are unbound")
  assert(bound.T == "REPLY" and saves == 3, "bound once per change"); oneApply("another change")
  identical(bound, scheme("CTRL-", "ALT-", "SHIFT-", ""))
  backupIsOriginal(LittleTurtleDB.account.keybinds, defaultBindings)
  -- each change first gives the keys of the last one what they had before LittleTurtle, so a key
  -- the scheme no longer uses has that again: T, once the extra bar's layer is off the bare keys
  dd.extra:SetValue("CTRL")
  shows({ "NONE", "ALT", "SHIFT", "CTRL" })
  assert(bound.T == "ATTACKTARGET", "T is "..tostring(bound.T)); oneApply("and back")
  bar("", "ACTIONBUTTON%d"); extra("CTRL-", "SHAPESHIFTBUTTON%d"); others()
  backupIsOriginal(LittleTurtleDB.account.keybinds, defaultBindings)
  dd.extra:SetValue("NONE"); shows({ "CTRL", "ALT", "SHIFT", "NONE" })

  -- after all that, switching the feature off returns every key to what the game had
  lt("restore keybinds")
  identical(bound, defaultBindings, "the keys from before LittleTurtle"); identical(world.bindings, defaultBindings, "and they are saved")
  assert(clicks.SELFCAST == "ALT" and world.clicks.SELFCAST == "ALT", "the self-cast modifier is back")
  assert(count(overrides) == 0 and LittleTurtleDB.account.keybinds == nil and st("keybinds") == nil and not K.enabled)
  dd.bar3:SetValue("CTRL"); shows({ "SHIFT", "ALT", "CTRL", "NONE" })
  identical(bound, defaultBindings, "with the feature off a dropdown only saves the choice")
  dd.bar3:SetValue("SHIFT")

  -- /lt keybinds with arguments: sets the modifiers, switches the feature on and binds
  lt("keybinds bar1=none extra=alt")
  shows({ "NONE", "CTRL", "SHIFT", "ALT" })
  assert(K.enabled and ns.db.enabled.Keybinds == true and st("keybinds").status == "applied")
  bar("", "ACTIONBUTTON%d"); bar("CTRL-", "MULTIACTIONBAR1BUTTON%d"); bar("SHIFT-", "MULTIACTIONBAR2BUTTON%d"); extra("ALT-", "SHAPESHIFTBUTTON%d"); others()
  backupIsOriginal(LittleTurtleDB.account.keybinds, defaultBindings)
  lt("keybinds BAR1=Shift Bar3=None extra=ctrl bar2=alt"); shows({ "SHIFT", "ALT", "NONE", "CTRL" })
  bar("SHIFT-", "ACTIONBUTTON%d"); bar("ALT-", "MULTIACTIONBAR1BUTTON%d"); bar("", "MULTIACTIONBAR2BUTTON%d"); extra("CTRL-", "SHAPESHIFTBUTTON%d"); others()
  identical(bound, scheme("SHIFT-", "ALT-", "", "CTRL-"))
  lt("keybinds bar1=none bar2=ctrl bar3=shift extra=alt"); shows({ "NONE", "CTRL", "SHIFT", "ALT" })
  -- what can't be read changes nothing
  local calm, calmSaves = copy(bound), saves
  chat = {}
  for _, bad in ipairs({ "bar1=meta", "bar9=ctrl", "bar1=ctrl bar2=ctrl", "nonsense", "bar1" }) do
    lt("keybinds "..bad)
    assert(equal(bound, calm) and saves == calmSaves and chat[#chat]:find("usage: /lt keybinds", 1, true), "'"..bad.."' is refused")
    shows({ "NONE", "CTRL", "SHIFT", "ALT" })
  end
  -- plain /lt keybinds binds the same keys again. A key bound by hand since is overwritten where
  -- it is one of LittleTurtle's keys (Z) or one the game binds by default (Space). On any other
  -- key (H) it stays, and is not LittleTurtle's to put back later
  bound.Z = "JUMP"; bound.SPACE = "MACRO Hop"; bound.H = "JUMP"; ops, resets = {}, 0
  lt("keybinds"); assert(bound.Z == "ACTIONBUTTON1" and bound.SPACE == "JUMP" and bound.H == "JUMP" and saves == calmSaves + 1); oneApply("/lt keybinds")
  local withH = scheme("", "CTRL-", "SHIFT-", "ALT-"); withH.H = "JUMP"
  identical(bound, withH, "LittleTurtle's keys on the defaults, and the key bound by hand")
  backupIsOriginal(LittleTurtleDB.account.keybinds, defaultBindings, { "H" })
  K.db.modifiers = { bar1 = "ALT", bar2 = "ALT", bar3 = "SHIFT", extra = "NONE" }
  assert(K:Modifiers().bar1 == "NONE" and K:Modifiers().extra == "ALT", "a broken saved choice falls back to the defaults")
  K.db.modifiers = nil

  -- combat: the choice is saved, the keys wait for combat to end, and chat says so
  combat = true; calm = copy(bound); chat = {}
  dd.bar3:SetValue("ALT")
  assert(equal(bound, calm) and K.db.modifiers.bar3 == "ALT" and said("combat") and status("keybinds") == "waiting", "no binding in combat")
  assert(not bindingInCombat, "the bindings were not touched in combat")
  combat = false; fire("PLAYER_REGEN_ENABLED")
  bar("ALT-", "MULTIACTIONBAR2BUTTON%d"); extra("SHIFT-", "SHAPESHIFTBUTTON%d"); others()
  assert(status("keybinds") == "applied")
  dd.bar3:SetValue("SHIFT")

  -- the extra bar follows the class. These characters share the account's bindings, which are
  -- LittleTurtle's already: nothing is bound again and there is no second backup.
  local accountBackup = plain(LittleTurtleDB.account.keybinds)
  login("Hun", { class = "HUNTER", wait = false })
  assert(count(overrides) == 0, "a new character: nothing before its first pass")
  runTimers()
  assert(overrides["ALT-1"] == "BONUSACTIONBUTTON1" and overrides["ALT-F"] == "BONUSACTIONBUTTON8" and overrides["ALT-Z"] == nil and count(overrides) == 8, "hunter: pet bar")
  assert(saves == 0 and #ops == 0 and st("keybinds").status == "applied" and st("keybinds").backup.snapshot == nil, "nothing is loaded or bound again from a second character")
  identical(LittleTurtleDB.account.keybinds, accountBackup, "no second backup of LittleTurtle's own keys")
  login("Lock", { class = "WARLOCK" }); assert(overrides["ALT-Q"] == "BONUSACTIONBUTTON5", "warlock: pet bar")
  login("Sham", { class = "SHAMAN" }); assert(overrides["ALT-1"] == "SHAPESHIFTBUTTON1" and count(overrides) == 8, "shaman without a totem bar: stance bar")
  bindingCommands[#bindingCommands+1] = "MULTICASTACTIONBUTTON1"
  login("Sham"); assert(overrides["ALT-1"] == "MULTICASTACTIONBUTTON1" and overrides["ALT-F"] == "MULTICASTACTIONBUTTON8" and count(overrides) == 8, "shaman with a totem bar")
  bindingCommands[#bindingCommands] = nil
  -- at later logins the overrides are set straight away, and that is all that happens
  login("Hun", { wait = false }); assert(overrides["ALT-1"] == "BONUSACTIONBUTTON1" and count(overrides) == 8, "there at login, before any timer")
  runTimers(); assert(saves == 0 and equal(bound, world.bindings), "the login overrides write no real bindings")
  identical(LittleTurtleDB.account.keybinds, accountBackup)
  -- in combat the overrides wait for it to end, both ways
  login("Hun", { combat = true, wait = false }); assert(count(overrides) == 0, "not set in combat")
  combat = false; fire("PLAYER_REGEN_ENABLED"); assert(overrides["ALT-1"] == "BONUSACTIONBUTTON1", "set when combat ends")
  combat = true; lt("disable keybinds"); assert(count(overrides) == 8 and bound.Z == "ACTIONBUTTON1", "nothing cleared or put back in combat")
  assert(not bindingInCombat)
  combat = false; fire("PLAYER_REGEN_ENABLED"); assert(count(overrides) == 0, "cleared when combat ends")
  local back = copy(defaultBindings); back.H = "JUMP"
  identical(bound, back, "and the keys are back, with the key bound by hand since as it was"); identical(world.bindings, back)
  say("KEYS OK")
end
''')

# ---------------------------------------------------------------------------------------------
# Keybindings on a player who has their own: everything is saved first (the snapshot), the keys the
# game binds by default go back to their defaults, LittleTurtle's go on top and every other key is
# left alone; switching it off puts back the keys LittleTurtle changed, and only those
lua.execute(r'''
do
  local function store() return LittleTurtleDB.account.keybinds end
  local onlyKeybinds = { Layout = false, GameSettings = false, OneForAllSetup = false }
  local thisBuild = "1.60.1.58238"
  -- a new world whose account bindings are a player's own; returns them
  local function playerWorld()
    newWorld(); LittleTurtleDB = { enabled = copy(onlyKeybinds) }
    return copy(customise(world.bindings, world.clicks))
  end
  -- the three ways of switching the feature off
  local offs = { checkbox = function() tick("LittleTurtle_Keybinds_enabled", false) end, restore = function() lt("restore keybinds") end, disable = function() lt("disable keybinds") end }
  -- Bindings are only ever loaded to look the game's defaults up: the default set, and straight
  -- after it the set in use. `lookups` is how often that should have happened since `ops` was
  -- emptied; everything else is keys bound and unbound, and the save comes last.
  local function clean(what, lookups)
    local first = 1
    for _ = 1, lookups do
      assert(ops[first] == "load 0" and ops[first + 1] == "load "..me.set, what..": the defaults are loaded and the set in use straight after them, got "..tostring(ops[first])..", "..tostring(ops[first + 1]))
      first = first + 2
    end
    for i = first, #ops - 1 do assert(ops[i]:find("^bind ") or ops[i]:find("^unbind "), what..": "..ops[i].." among the keys") end
    assert(ops[#ops] == "save "..me.set and resets == lookups, what..": saved last, "..resets.." lookups of the defaults")
  end
  local realLoad, realSet, realBuild = LoadBindings, SetBinding, GetBuildInfo

  local mine = playerWorld()
  assert(not equal(mine, defaultBindings) and mine.B == nil and mine.V == nil and mine.SPACE == "JUMP" and world.clicks.SELFCAST == "CTRL")

  -- Looking the game's defaults up, with nothing else going on (the feature is off): the default
  -- set is loaded, the player's own straight after it, nothing is saved in between, and
  -- afterwards everything is as it was. No trace.
  LittleTurtleDB.enabled.Keybinds = false
  login("Aly")
  assert(#ops == 0 and defaultKeys() == nil and st("keybinds") == nil)
  local found = ns.modules.Keybinds:DefaultKeys(1)
  assert(table.concat(ops, ", ") == "load 0, load 1" and saves == 0, "the defaults, then the player's own, and no save: "..table.concat(ops, ", "))
  identical(found, defaultBindings, "the game's default keybindings, all of them")
  identical(bound, mine, "the keybindings in force are the player's, as before"); identical(world.bindings, mine, "and so are the saved ones")
  assert(clicks.SELFCAST == "CTRL" and world.clicks.SELFCAST == "CTRL", "the self-cast modifier as well")
  assert(LittleTurtleDB.account.keybinds == nil and count(overrides) == 0, "and nothing is saved as 'before'")
  -- they are kept for this build of the game, and not looked up again: not in this session, not in a later one
  identical(defaultKeys(), { build = thisBuild, keys = defaultBindings }, "kept under the client's build")
  ops = {}; identical(ns.modules.Keybinds:DefaultKeys(1), defaultBindings); assert(#ops == 0, "not looked up twice")
  login("Aly"); identical(ns.modules.Keybinds:DefaultKeys(1), defaultBindings); assert(#ops == 0, "nor in a later session")
  -- a patch (another build) has them looked up again
  clientBuild = "58301"
  identical(ns.modules.Keybinds:DefaultKeys(1), defaultBindings)
  assert(table.concat(ops, ", ") == "load 0, load 1" and defaultKeys().build == "1.60.1.58301", "another build: looked up again and kept under the new one")
  -- a client that does not say its build: looked up every time, since nothing says they are still right
  GetBuildInfo = nil; ops = {}
  ns.modules.Keybinds:DefaultKeys(1); ns.modules.Keybinds:DefaultKeys(1)
  assert(table.concat(ops, ", ") == "load 0, load 1, load 0, load 1")
  GetBuildInfo = realBuild
  -- a self-cast modifier that was set and not saved survives the lookup too
  clientBuild = "58302"; clicks.SELFCAST = "SHIFT"
  ns.modules.Keybinds:DefaultKeys(1); assert(clicks.SELFCAST == "SHIFT" and world.clicks.SELFCAST == "CTRL")
  identical(bound, mine); identical(world.bindings, mine); assert(saves == 0 and not bindingInCombat)

  -- A lookup that fails leaves everything as it was and is reported as an error; nothing is bound.
  -- The default set can't be loaded:
  mine = playerWorld(); defaultSet = 99
  login("Aly")
  assert(st("keybinds").status == "failed" and st("keybinds").reason:find("the game's default keybindings could not be looked up (LoadBindings: there is no binding set 0)", 1, true), tostring(st("keybinds").reason))
  assert(#errors == 1 and errors[1]:find("could not be looked up", 1, true) and said("couldn't apply: the game's default keybindings could not be looked up"), "trapped, and reported to the game's error handler")
  assert(table.concat(ops, ", ") == "load 0, load 1" and saves == 0, "the player's own set is loaded again at once: "..table.concat(ops, ", "))
  identical(bound, mine, "the player's keybindings are in force"); identical(world.bindings, mine, "nothing was saved")
  assert(clicks.SELFCAST == "CTRL" and count(overrides) == 0 and store() == nil and defaultKeys() == nil, "no snapshot, no defaults kept, no overrides")
  defaultSet = 0
  login("Aly"); assert(#ops == 0 and st("keybinds").status == "failed", "not tried again by itself")
  lt("keybinds"); assert(st("keybinds").status == "applied"); identical(bound, applied(mine)); identical(store().snapshot, mine)
  -- The keybindings do not come back as they were (a key that was bound and never saved is not in the saved set):
  mine = playerWorld()
  login("Aly", { wait = false }); bound.F7 = "MACRO Unsaved"; runTimers()
  assert(st("keybinds").status == "failed" and st("keybinds").reason:find("after the game's default keybindings were looked up, 1 key was not as before (F7)", 1, true), tostring(st("keybinds").reason))
  assert(#errors == 1 and table.concat(ops, ", ") == "load 0, load 1" and saves == 0, "no key is bound on top of that: "..table.concat(ops, ", "))
  identical(bound, mine, "the saved keybindings are in force"); identical(world.bindings, mine, "and untouched")
  assert(store() == nil and defaultKeys() == nil and count(overrides) == 0, "a lookup that did not end cleanly is not kept")
  lt("keybinds"); assert(st("keybinds").status == "applied", "asked again, with the saved keybindings in force, it goes through"); identical(bound, applied(mine))
  -- The player's own set can't be loaded again: nothing is bound and nothing saved, so a reload brings the keys back
  mine = playerWorld()
  LoadBindings = function(set) if set == 1 then did("load 1") error("no such set") end return realLoad(set) end
  login("Aly"); LoadBindings = realLoad
  assert(st("keybinds").status == "failed" and st("keybinds").reason:find("could not be loaded again", 1, true) and st("keybinds").reason:find("/reload", 1, true) and #errors == 1)
  assert(table.concat(ops, ", ") == "load 0, load 1" and saves == 0 and store() == nil and defaultKeys() == nil); identical(world.bindings, mine)
  -- The defaults come back with no key in them: not believed
  mine = playerWorld()
  LoadBindings = function(set) realLoad(set) if set == 0 then bound = {} end end
  login("Aly"); LoadBindings = realLoad
  assert(st("keybinds").status == "failed" and st("keybinds").reason:find("came back empty", 1, true) and saves == 0 and store() == nil and defaultKeys() == nil)
  identical(bound, mine); identical(world.bindings, mine)

  -- The first apply. Seen at the first key that is bound or unbound: the defaults have been looked
  -- up and the player's keybindings are in force again exactly as they were, nothing is saved,
  -- and the snapshot is stored and complete.
  mine = playerWorld()
  local seen
  SetBinding = function(...)
    if not seen then
      seen = { snapshot = copy(store() and store().snapshot), clicks = copy(store() and store().clicks), touched = copy(store() and store().touched),
        bound = copy(bound), live = copy(clicks), saved = copy(world.bindings), ops = table.concat(ops, ", "), saves = saves }
    end
    return realSet(...)
  end
  login("Aly")
  SetBinding = realSet
  assert(seen and seen.ops == "load 0, load 1" and seen.saves == 0, "before the first key: the defaults looked up and the player's own loaded again, nothing saved; got "..tostring(seen and seen.ops))
  identical(seen.bound, mine, "the lookup left the keybindings in force as they were"); identical(seen.saved, mine, "and the saved ones")
  identical(seen.snapshot, mine, "the snapshot holds every keybinding the player has, before any key changes"); identical(seen.touched, {}, "and nothing is written down as changed yet")
  assert(seen.clicks.SELFCAST == "CTRL" and seen.live.SELFCAST == "CTRL", "the self-cast modifier is saved before it is set")
  local snapshot = store().snapshot
  identical(snapshot, mine, "and that is what is kept"); assert(store().keys == nil and store().clicks.SELFCAST == "CTRL")
  assert(snapshot.Q == "TOGGLEAUTORUN" and snapshot.NUMLOCK == "MACRO Autorun", "default keys the player bound to something else")
  assert(snapshot.B == nil and snapshot.V == nil, "a default key the player unbound is not in it: not in it means not bound")
  assert(snapshot["CTRL-F5"] == "MACRO Heal" and snapshot["ALT-B"] == "CLICK OtherAddonButton1:LeftButton" and snapshot["SHIFT-MOUSEWHEELUP"] == "SPELL Ghost Wolf"
    and snapshot["ALT-CTRL-SHIFT-F9"] == "ITEM Hearthstone" and snapshot["ALT-T"] == "MACRO Focus", "keys bound to a macro, another addon's button, a spell and an item, which no list of commands has")
  assert(snapshot.SPACE == "JUMP" and snapshot.BUTTON4 == "JUMP" and snapshot.PADLSHOULDER == "JUMP", "every key of a command, also a key that is not among the ones asked for by name")
  assert(snapshot.PAD1 == "MACRO Pad", "a macro on a key that only the game's defaults name: it is about to be overwritten, so it has to be in the snapshot")
  assert(snapshot.H == "OTHERADDON_TOGGLE" and snapshot.T == "ATTACKTARGET" and snapshot.BUTTON1 == "CAMERAORSELECTORMOVE", "another addon's command, and keys LittleTurtle never binds")
  for key in pairs(snapshot) do assert(type(key) == "string" and not key:find("BINDING_HEADER", 1, true), "a category is not a key: "..key) end

  -- The result: the player's keybindings, with every key the game binds by default back on its
  -- default and LittleTurtle's keys on top. The default set was loaded once, to be read, and
  -- never left loaded.
  clean("the first apply", 1); assert(saves == 1)
  local ours = applied(mine)
  identical(bound, ours, "the player's keys, the default keys on their defaults, LittleTurtle's keys on top"); identical(world.bindings, bound, "saved")
  -- every key the game binds by default and LittleTurtle's keys do not use has its default action
  local plainScheme, untaken = scheme("", "CTRL-", "SHIFT-", "ALT-"), 0
  for key, action in pairs(defaultBindings) do
    if plainScheme[key] == action then
      assert(bound[key] == action, "the default key "..key.." is "..tostring(bound[key])..", not its default "..action); untaken = untaken + 1
    end
  end
  assert(untaken == 12 and bound.NUMLOCK == "TOGGLEAUTORUN" and bound.B == "OPENALLBAGS" and bound.PAD1 == "JUMP" and bound.SPACE == "JUMP" and bound.T == "ATTACKTARGET",
    "also the ones the player had bound to a macro and the one they had unbound")
  -- but for the game's sound toggle on Ctrl-S, beside the keys of action bar 2: unbound, so that
  -- Ctrl held while moving backward does not switch the sound off. S still moves, and Ctrl-M,
  -- which is on no movement key, still toggles the music.
  assert(bound["CTRL-S"] == nil and snapshot["CTRL-S"] == "TOGGLESOUND" and bound.S == "MOVEBACKWARD" and bound.W == "MOVEFORWARD" and bound["CTRL-M"] == "TOGGLEMUSIC",
    "the game's sound toggle is off Ctrl-S; the snapshot has it")
  -- a key the game does not bind and LittleTurtle does not use still has what the player gave it:
  -- a macro, an item, a second and third key for a command, and what another addon put there
  assert(bound["CTRL-F5"] == "MACRO Heal" and bound["ALT-CTRL-SHIFT-F9"] == "ITEM Hearthstone" and bound.BUTTON4 == "JUMP" and bound.PADLSHOULDER == "JUMP", "the player's own keys elsewhere are left alone")
  assert(bound.H == "OTHERADDON_TOGGLE" and bound["ALT-B"] == "CLICK OtherAddonButton1:LeftButton", "another addon's command and button keep their keys")
  -- LittleTurtle's keys win over what was on them, and the commands it moves lose their other
  -- keys, also one the player gave them (sit, which goes to Alt-X)
  assert(bound.Q == "ACTIONBUTTON5" and bound.V == "ACTIONBUTTON4" and bound["ALT-T"] == "REPLY" and bound["SHIFT-MOUSEWHEELUP"] == nil and bound["SHIFT-UP"] == nil)
  assert(bound.BUTTON5 == "TOGGLEPINGLISTENER" and bound["ALT-X"] == "SITORSTAND" and select("#", GetBindingKey("SITORSTAND")) == 1)
  -- what is written down as changed: every key that now differs from the snapshot, and no other
  identical(store().touched, differing(mine, bound), "the changed keys")
  local touched = store().touched
  assert(touched.NUMLOCK and touched.B and touched.PAD1 and touched.Q and touched.V and touched["ALT-T"] and touched["SHIFT-MOUSEWHEELUP"] and touched["CTRL-Q"] and touched.BUTTON5,
    "defaults put back, LittleTurtle's keys, also where the player had something, and a key taken from a command it moves")
  assert(not touched["CTRL-F5"] and not touched.H and not touched["ALT-B"] and not touched.SPACE and not touched.T and not touched.BUTTON4, "not a key that was left alone")
  local changedCount = count(touched)
  assert(clicks.SELFCAST == "NONE" and world.clicks.SELFCAST == "NONE" and overrides["ALT-1"] == "SHAPESHIFTBUTTON1" and st("keybinds").status == "applied")
  assert(said(("the %d keybindings you had are saved"):format(count(mine))) and said("The keys the game binds by default are back on their defaults")
    and said("Keys bound elsewhere were left alone") and not said("reset"), "chat says what happened to the player's keys")
  identical(defaultKeys(), { build = thisBuild, keys = defaultBindings }, "the defaults are kept for the next apply")

  -- Every later apply takes the same path, without looking the defaults up again, and none of them
  -- overwrites the snapshot.
  -- /lt keybinds, after the player has bound more by hand: a key that is neither the game's nor
  -- LittleTurtle's (F10) stays; one of LittleTurtle's (Z) and one the game binds (Space) are overwritten
  SetBinding("F10", "MACRO Other"); SetBinding("Z", "JUMP"); SetBinding("SPACE", "MACRO Hop"); SaveBindings(1)
  ops, resets, chat = {}, 0, {}
  lt("keybinds")
  identical(store().snapshot, mine, "a second apply does not overwrite the snapshot"); assert(store().clicks.SELFCAST == "CTRL", "nor the self-cast modifier")
  clean("/lt keybinds", 0); assert(not said("you had are saved"))
  ours.F10 = "MACRO Other"
  identical(bound, ours, "LittleTurtle's key and the default key are overwritten; the other key bound by hand stays"); identical(world.bindings, bound)
  identical(store().touched, differing(mine, applied(mine)), "the key that was left alone is not LittleTurtle's, and Space is back on what the snapshot has")
  -- a patch between two applies: the defaults are looked up again, and the result is the same
  clientBuild = "58301"; ops, resets = {}, 0
  lt("keybinds"); clean("after a patch", 1); identical(bound, ours); identical(store().snapshot, mine); assert(defaultKeys().build == "1.60.1.58301")
  ops, resets = {}, 0
  lt("keybinds"); clean("and once for that build", 0)
  -- a modifier changed in the options: bar 2 moves to Alt and the extra bar to Ctrl. Nothing of
  -- the old layers is left behind, and the keys LittleTurtle no longer uses have what the
  -- snapshot has for them
  ops, resets = {}, 0
  box("LittleTurtle_Keybinds_bar2").setting:SetValue("ALT")
  clean("a modifier change", 0)
  identical(store().snapshot, mine, "a modifier change does not overwrite the snapshot")
  local moved = applied(mine, "", "ALT-", "SHIFT-", "CTRL-"); moved.F10 = "MACRO Other"
  identical(bound, moved, "the player's keys, the defaults, and LittleTurtle's keys with the new modifiers"); identical(world.bindings, bound)
  for key, action in pairs(bound) do
    assert(not (key:find("^CTRL%-") and action:find("^MULTIACTIONBAR1BUTTON")), key.." still drives action bar 2")
    assert(not (key:find("^ALT%-") and (action == "REPLY" or action == "TARGETLASTHOSTILE" or action == "TOGGLEUI")), key.." still holds one of the extra layer's keys")
  end
  assert(bound["CTRL-Q"] == nil and bound["ALT-G"] == nil and bound["ALT-T"] == "MACRO Focus", "the Alt key that held the player's macro has it again")
  identical(store().touched, differing(mine, applied(mine, "", "ALT-", "SHIFT-", "CTRL-")), "a key that is back on what the snapshot has is no longer LittleTurtle's")
  assert(store().touched["ALT-T"] == nil and store().touched["CTRL-T"] and store().touched["ALT-Q"])
  -- ... so what the player binds it to now is theirs, and stays
  SetBinding("ALT-T", "MACRO Mine"); SaveBindings(1); moved["ALT-T"] = "MACRO Mine"
  ops, resets = {}, 0
  lt("keybinds bar1=shift bar3=none")
  clean("/lt keybinds with modifiers", 0); identical(store().snapshot, mine)
  local swapped = applied(mine, "SHIFT-", "ALT-", "", "CTRL-"); swapped.F10, swapped["ALT-T"] = "MACRO Other", "MACRO Mine"
  identical(bound, swapped); identical(world.bindings, bound)
  -- nothing at a later login
  login("Aly"); assert(#ops == 0 and saves == 0 and #chat == 0, "applied once: nothing at a later login"); identical(store().snapshot, mine)

  -- Switching it off here: Alt-T, which is the player's again and was bound by them since, and
  -- F10, bound since on a key LittleTurtle never had, both stay as they are. Every key
  -- LittleTurtle has changed goes back to what the snapshot has for it.
  ops, resets, chat = {}, 0, {}
  lt("restore keybinds")
  clean("switching off", 0)
  local left = copy(mine); left.F10, left["ALT-T"] = "MACRO Other", "MACRO Mine"
  identical(bound, left, "the changed keys from the snapshot, every other key as it is"); identical(world.bindings, left, "and saved")
  assert(store() == nil and st("keybinds") == nil and count(overrides) == 0 and clicks.SELFCAST == "CTRL")
  -- back to the player's own keys for what follows
  SetBinding("F10"); SetBinding("ALT-T", "MACRO Focus"); SaveBindings(1)
  lt("keybinds bar1=none bar2=ctrl bar3=shift extra=alt"); identical(bound, applied(mine)); identical(store().snapshot, mine)

  -- Combat: neither an apply nor a restore touches the bindings; both run when combat ends
  combat = true; chat = {}; ops, resets = {}, 0
  local calm = copy(bound)
  lt("keybinds bar2=alt")
  assert(#ops == 0 and equal(bound, calm) and status("keybinds") == "waiting" and said("applied when combat ends"), "no key is bound in combat")
  combat = false; fire("PLAYER_REGEN_ENABLED")
  clean("when combat ends", 0); identical(bound, applied(mine, "", "ALT-", "SHIFT-", "CTRL-")); identical(store().snapshot, mine)
  lt("keybinds bar2=ctrl")
  combat = true; chat = {}; ops, resets = {}, 0
  offs.checkbox()
  assert(#ops == 0 and equal(bound, applied(mine)) and equal(store().snapshot, mine) and count(overrides) == 8 and said("put back when combat ends"), "nothing is put back in combat")
  assert(not bindingInCombat, "the bindings were never touched in combat")
  combat = false; fire("PLAYER_REGEN_ENABLED")
  clean("put back after combat", 0); identical(bound, mine); identical(world.bindings, mine); assert(store() == nil)

  -- A first login in combat: the defaults are not even looked up until it ends
  mine = playerWorld()
  login("Aly", { combat = true })
  assert(#ops == 0 and saves == 0 and store() == nil and defaultKeys() == nil and status("keybinds") == "waiting", "nothing is loaded, bound or saved in combat")
  identical(bound, mine); runTimers(); assert(#ops == 0 and not bindingInCombat)
  combat = false; fire("PLAYER_REGEN_ENABLED")
  clean("a first apply after combat", 1); identical(bound, applied(mine)); identical(store().snapshot, mine)
  ops, resets, chat = {}, 0, {}
  lt("restore keybinds")

  -- Switching it off puts back the keys LittleTurtle changed, from the snapshot, in force and
  -- saved, without loading any set. `since` is what was bound by hand after the setup on keys
  -- that are not LittleTurtle's: those stay.
  local function isBack(how, since)
    local expected = copy(mine)
    for key, action in pairs(since or {}) do expected[key] = action end
    clean(how, 0)
    identical(bound, expected, how..": every changed key as it was, every other key as it is"); identical(world.bindings, expected, how..": and saved")
    assert(clicks.SELFCAST == "CTRL" and world.clicks.SELFCAST == "CTRL", how..": the self-cast modifier")
    assert(count(overrides) == 0 and store() == nil and st("keybinds") == nil and status("keybinds") == "off", how..": the overrides and the snapshot are gone")
    assert(said("keys LittleTurtle had changed are back on what they did before"), how..": chat says so")
  end
  isBack("switched off")
  assert(said(("the %d keys LittleTurtle had changed are back"):format(changedCount)), "with the number of keys")
  assert(bound.NUMLOCK == "MACRO Autorun" and bound.Q == "TOGGLEAUTORUN" and bound.PAD1 == "MACRO Pad", "default keys the player had bound to something else have that again")
  assert(bound.BUTTON5 == "SITORSTAND" and bound["ALT-X"] == nil, "the player's own key for a command LittleTurtle had moved")
  assert(bound.B == nil and bound.V == nil, "default keys the player had unbound are unbound again")
  assert(bound["ALT-T"] == "MACRO Focus" and bound["SHIFT-MOUSEWHEELUP"] == "SPELL Ghost Wolf", "keys of LittleTurtle's that held the player's macro and spell")
  for _, how in ipairs({ "checkbox", "restore", "disable" }) do
    -- on again: a fresh snapshot of what is there at that moment
    mine[how == "checkbox" and "F11" or how == "restore" and "F12" or "SPACE"] = how ~= "disable" and "MACRO "..how or nil
    for key in pairs(copy(bound)) do if mine[key] == nil then SetBinding(key) end end
    for key, action in pairs(mine) do SetBinding(key, action) end
    SaveBindings(1)
    lt("enable keybinds")
    identical(store().snapshot, mine, how..": a fresh snapshot when it is switched on again"); identical(bound, applied(mine))
    identical(store().touched, differing(mine, bound), how..": and a fresh list of what changed")
    -- a key bound after the setup, where LittleTurtle has no key: left untouched by switching off
    SetBinding("F6", "MACRO "..how); SaveBindings(1)
    ops, resets, chat = {}, 0, {}
    offs[how](); isBack(how, { F6 = "MACRO "..how })
    SetBinding("F6"); SaveBindings(1)
  end
  assert(mine.F11 == "MACRO checkbox" and mine.F12 == "MACRO restore" and mine.SPACE == nil and bound.SPACE == nil, "a default key unbound before it was switched on is unbound again")

  -- a key that LittleTurtle changed and the player has bound again since goes back to the
  -- snapshot like the rest: it is one of the keys written down
  lt("enable keybinds"); SetBinding("NUMLOCK", "MACRO Later"); SetBinding("Z", "MACRO Later"); SaveBindings(1)
  ops, resets, chat = {}, 0, {}
  lt("restore keybinds"); isBack("with changed keys bound again since")

  -- keys that won't go back to what they had (this client's SetBinding refusing a macro, and not
  -- unbinding a key): the restore says which, keeps the snapshot and those keys, and saves the rest
  lt("enable keybinds"); refused["MACRO Focus"] = true; stuck["CTRL-X"] = true; chat, ops, resets = {}, {}, 0
  lt("restore keybinds")
  assert(said("couldn't put back what was there before: 2 keys would not take what they had before (ALT-T, CTRL-X). The other keys LittleTurtle had changed are back and saved"), tostring(chat[#chat]))
  assert(st("keybinds").restoreError and select(1, status("keybinds")) == "failed" and #errors == 0)
  identical(store().snapshot, mine, "a restore that is not complete keeps the snapshot")
  identical(store().touched, { ["ALT-T"] = true, ["CTRL-X"] = true }, "and, of the changed keys, the ones that are not back: one that had a macro, one that had nothing")
  local nearly = copy(mine); nearly["ALT-T"], nearly["CTRL-X"] = "REPLY", "MULTIACTIONBAR1BUTTON2"
  identical(bound, nearly, "everything else is back"); identical(world.bindings, nearly, "and saved")
  login("Aly"); assert(#ops == 0 and st("keybinds").restoreError, "not tried again by itself")
  -- a key that did come back is the player's again: bound to something else meanwhile, it stays
  SetBinding("NUMLOCK", "MACRO Meanwhile"); SaveBindings(1)
  -- the next try is about the two keys that were left, and one of them is still stuck
  refused = {}; chat, ops, resets = {}, {}, 0
  lt("restore keybinds")
  assert(table.concat(ops, ", ") == "bind ALT-T, save 1" and said("1 key would not take what it had before (CTRL-X)"), "only the keys that were left: "..table.concat(ops, ", "))
  identical(store().touched, { ["CTRL-X"] = true }); identical(store().snapshot, mine)
  stuck = {}; chat, ops, resets = {}, {}, 0
  lt("restore keybinds")
  assert(table.concat(ops, ", ") == "unbind CTRL-X, save 1" and said("the 1 key LittleTurtle had changed is back on what it did before"), table.concat(ops, ", "))
  SetBinding("NUMLOCK", "MACRO Autorun"); SaveBindings(1)
  identical(bound, mine); assert(store() == nil and st("keybinds") == nil)
  -- an apply during which the game does not take a key: applied, with a remark; that key is not
  -- written down as changed, since it is as it was
  refused["MULTIACTIONBAR2BUTTON1"] = true; stuck["SHIFT-UP"] = true; chat = {}
  lt("enable keybinds")
  assert(st("keybinds").status == "applied" and st("keybinds").note == "2 keys could not be bound" and said("2 could not be bound"), tostring(st("keybinds").note))
  local short = applied(mine); short["SHIFT-Z"], short["SHIFT-UP"] = nil, "PREVIOUSACTIONPAGE"
  identical(bound, short); identical(store().touched, differing(mine, short)); assert(store().touched["SHIFT-Z"] == nil and store().touched["SHIFT-UP"] == nil)
  refused, stuck = {}, {}; chat, ops, resets = {}, {}, 0
  lt("restore keybinds"); isBack("after an apply that missed two keys")

  -- an apply that stops on an error at the first key: what is saved is in force again, the
  -- snapshot is kept for the next try, and a second character does not take it for a finished setup
  mine = playerWorld()
  login("Aly", { wait = false }); bindingError = "binding exploded"; runTimers(); bindingError = nil
  assert(st("keybinds").status == "failed" and st("keybinds").reason == "binding exploded" and #errors == 1)
  assert(table.concat(ops, ", ") == "load 0, load 1, load 1", "the lookup, the error, then the saved bindings again: "..table.concat(ops, ", "))
  identical(bound, mine, "the player's keybindings are in force again"); identical(world.bindings, mine, "nothing was saved")
  assert(clicks.SELFCAST == "CTRL" and count(overrides) == 0 and saves == 0)
  identical(store().snapshot, mine); identical(store().touched, {}, "no key is written down as changed"); assert(store().modifiers == nil, "not marked as bound")
  login("Bo", { class = "HUNTER" })
  assert(st("keybinds").status == "applied", "the second character does bind"); clean("the second character", 0)
  identical(store().snapshot, mine, "with the snapshot from the first try, not a new one"); identical(bound, applied(mine))
  chat, ops, resets = {}, {}, 0
  lt("restore keybinds"); isBack("from the second character")
  -- an apply that stops at the very end, when the keys are saved (a modifier change): the saved
  -- keybindings are in force again, and what is written down is still what is true of them
  mine = playerWorld(); login("Aly")
  local was = plain(store())
  saveError = "save exploded"; ops, resets = {}, 0
  lt("keybinds bar2=alt"); saveError = nil
  assert(st("keybinds").status == "failed" and st("keybinds").reason == "save exploded" and ops[#ops] == "load 1" and saves == 1)
  identical(bound, applied(mine), "the keys as they were saved"); identical(world.bindings, applied(mine))
  identical(store(), was, "the snapshot, the changed keys and the modifiers they were bound with, as before")
  chat, ops, resets = {}, {}, 0
  lt("restore keybinds"); isBack("after a failed modifier change")

  -- the default set: the modern enum, the older constant, or neither (both are 0)
  for _, client in ipairs({ { enum = 7, set = 7 }, { constant = 7, set = 7 }, { enum = 7, constant = 3, set = 7 }, { set = 0 } }) do
    mine = playerWorld()
    Enum.BindingSet, DEFAULT_BINDINGS, defaultSet = client.enum and { Default = client.enum } or nil, client.constant, client.set
    login("Aly")
    assert(ops[1] == "load "..client.set and ops[2] == "load 1" and resets == 1 and st("keybinds").status == "applied", "the defaults are loaded by the name this client has for them, got "..tostring(ops[1]))
    identical(bound, applied(mine)); identical(store().snapshot, mine); identical(defaultKeys().keys, defaultBindings)
    ops, resets, chat = {}, 0, {}
    lt("restore keybinds"); isBack("on such a client")
  end
  -- a client that can't load bindings, and so can't look the defaults up: nothing is changed and
  -- nothing is saved as "before"
  mine = playerWorld()
  LoadBindings = nil
  login("Aly")
  assert(st("keybinds").status == "failed" and st("keybinds").reason:find("this client has no LoadBindings", 1, true) and #errors == 0, tostring(st("keybinds").reason))
  assert(#ops == 0 and store() == nil and count(overrides) == 0); identical(bound, mine)
  login("Aly"); assert(#ops == 0 and st("keybinds").status == "failed", "not tried again while the function is still missing")
  -- once the client has the function, the next login tries again by itself
  LoadBindings = realLoad
  login("Aly"); assert(st("keybinds").status == "applied" and #errors == 0, "tried again once the function is there")
  identical(bound, applied(mine)); identical(store().snapshot, mine)
  -- putting the keys back loads nothing, so it works without that function
  LoadBindings = nil; chat, ops, resets = {}, {}, 0
  lt("restore keybinds"); isBack("without LoadBindings")
  LoadBindings = realLoad
  -- without the function that binds a key it can't: the snapshot waits
  lt("enable keybinds"); SetBinding = nil; chat, ops = {}, {}
  lt("restore keybinds")
  assert(said("couldn't put back what was there before: this client has no SetBinding") and #ops == 0 and st("keybinds").restoreError)
  identical(store().snapshot, mine); identical(bound, applied(mine))
  SetBinding = realSet; chat, ops, resets = {}, {}, 0
  lt("restore keybinds"); isBack("with the function back")
  -- a client whose SetBinding returns nothing: what was changed, and what was not taken, is read
  -- from the keys themselves
  mine = playerWorld(); quietBindings = true
  login("Aly")
  assert(st("keybinds").status == "applied" and st("keybinds").note == nil, "nothing counts as not bound: "..tostring(st("keybinds").note))
  identical(bound, applied(mine)); identical(store().touched, differing(mine, bound), "the changed keys are written down all the same")
  ops, resets, chat = {}, 0, {}
  lt("restore keybinds"); isBack("on a client whose SetBinding returns nothing")
  -- the two ways of finding a command's keys: either one is enough for the whole snapshot, and
  -- for the whole of the game's defaults
  mine = playerWorld(); GetBindingKey = nil
  login("Aly"); identical(store().snapshot, mine, "from what GetBinding returns after the command"); identical(defaultKeys().keys, defaultBindings)
  assert(bound["SHIFT-UP"] == "PREVIOUSACTIONPAGE" and bound.Z == "ACTIONBUTTON1", "without GetBindingKey nothing can be unbound by command; the rest is bound")
  GetBindingKey = keysOf; ops, resets, chat = {}, 0, {}
  lt("restore keybinds"); isBack("without GetBindingKey at the apply")
  mine = playerWorld(); bareBindings = true
  login("Aly"); identical(store().snapshot, mine, "from GetBindingKey, on a client whose GetBinding gives the command only"); identical(bound, applied(mine))
  identical(defaultKeys().keys, defaultBindings)
  ops, resets, chat = {}, 0, {}
  lt("restore keybinds"); isBack("with a bare GetBinding")

  -- The account's bindings and a character's own are two things: each has its own snapshot and
  -- list of changed keys, kept with the account or with the character, and is put back into its
  -- own set. The game's defaults are the same for both and are looked up once.
  mine = playerWorld()
  login("Aly")
  local cy = copy(defaultBindings); cy.E = "CYE"; cy.B = nil; cy["ALT-F1"] = "MACRO Cy"; cy.PADRSHOULDER = "JUMP"
  login("Cy", { set = 2, bindings = cy, clicks = { SELFCAST = "SHIFT" } })
  assert(st("keybinds").set == 2, "its own set"); clean("a character's own bindings", 0)
  identical(st("keybinds").backup.snapshot, cy, "the character's own keys, with the character"); assert(st("keybinds").backup.clicks.SELFCAST == "SHIFT")
  identical(st("keybinds").backup.touched, differing(cy, applied(cy)), "and what was changed in them")
  identical(store().snapshot, mine, "the account's snapshot is not touched"); assert(store().clicks.SELFCAST == "CTRL")
  identical(store().touched, differing(mine, applied(mine)), "nor its list of changed keys")
  identical(bound, applied(cy)); identical(me.bindings, applied(cy)); identical(world.bindings, applied(mine))
  assert(bound["ALT-F1"] == "MACRO Cy" and bound.PADRSHOULDER == "JUMP" and bound.B == "OPENALLBAGS" and bound["CTRL-F5"] == nil, "its own keys elsewhere stay, and they are its own")
  ops, resets = {}, 0
  lt("restore keybinds")
  clean("putting them back", 0)
  identical(bound, cy, "the character's own keys are back"); identical(me.bindings, cy, "in its own set"); assert(clicks.SELFCAST == "SHIFT" and me.clicks.SELFCAST == "SHIFT")
  identical(world.bindings, applied(mine), "the account's bindings wait for a character that uses them"); identical(store().snapshot, mine)
  login("Aly"); identical(bound, mine, "which puts them back at its next login"); identical(world.bindings, mine)
  assert(store() == nil and st("keybinds") == nil and world.clicks.SELFCAST == "CTRL")
  login("Cy"); identical(bound, cy); assert(#ops == 0)
  -- when such a character is the one that looks the defaults up, its own set is the one loaded again
  mine = playerWorld()
  login("Cy", { set = 2, bindings = cy, clicks = { SELFCAST = "SHIFT" } })
  clean("looked up from a character's own bindings", 1); assert(ops[2] == "load 2")
  identical(bound, applied(cy)); identical(me.bindings, applied(cy)); identical(world.bindings, mine, "the account's bindings are not this character's to change")

  -- An account set up by the version before 2026-11-30. That one bound its keys over the
  -- player's own and kept, for each key it bound or unbound, the command the key had: `keys`,
  -- not a snapshot. `late` is a key the player bound by hand after that setup.
  local function oldWorld(late)
    local before = playerWorld()
    local layered = scheme("", "CTRL-", "SHIFT-", "ALT-", before)
    local keys = {}
    for key in pairs(layered) do if layered[key] ~= before[key] then keys[key] = before[key] or "" end end
    for key in pairs(before) do if layered[key] ~= before[key] then keys[key] = before[key] end end
    for _, key in ipairs({ "ALT-1", "ALT-2", "ALT-Q" }) do assert(keys[key] == nil); keys[key] = "" end   -- unbound, and had nothing
    if late then layered[late], before[late] = "MACRO Late", "MACRO Late" end
    return before, layered, { keys = keys, clicks = { SELFCAST = "CTRL" }, modifiers = "NONE CTRL SHIFT ALT" }
  end
  local function oldAccount(late)
    local before, layered, backup = oldWorld(late)
    world.bindings, world.clicks = copy(layered), { SELFCAST = "NONE" }
    LittleTurtleDB = { version = 2, enabled = copy(onlyKeybinds), account = { keybinds = backup },
      chars = { ["Aly-Realm"] = { introShown = true, features = { keybinds = { status = "applied", set = 1, backup = {} } } } } }
    return before, layered, copy(backup)
  end
  -- nothing happens by itself: applied once stays applied once, and the backup stays what it is
  local before, layered, backup = oldAccount("F12")
  assert(backup.keys.Q == "TOGGLEAUTORUN" and backup.keys.V == "" and backup.keys["ALT-T"] == "MACRO Focus" and backup.keys["CTRL-F5"] == nil and backup.keys.F12 == nil
    and backup.keys.NUMLOCK == nil and backup.keys.B == nil, "only the keys LittleTurtle touched: that version put no default key back")
  login("Aly")
  assert(#ops == 0 and saves == 0 and #chat == 0 and not intro() and status("keybinds") == "applied" and overrides["ALT-1"] == "SHAPESHIFTBUTTON1", "no apply at the login after the update")
  identical(store(), backup, "the old backup is not turned into anything else"); identical(bound, layered); assert(defaultKeys() == nil, "and nothing is looked up")
  login("Aly"); assert(#ops == 0); identical(store(), backup)
  -- a second character on the same bindings: still nothing
  login("Bo"); assert(#ops == 0 and st("keybinds").status == "applied" and said("already set up from another character")); identical(store(), backup)
  -- switching it off puts such a backup back the way it was made: key by key, with nothing
  -- loaded, so a key it does not hold (bound by hand since) stays
  for _, how in ipairs({ "checkbox", "restore", "disable" }) do
    before, layered, backup = oldAccount("F12")
    login("Aly"); ops, resets = {}, 0
    offs[how]()
    clean(how..", an old backup", 0)
    identical(bound, before, how..": the keys from before, and the one bound since"); identical(world.bindings, before)
    assert(bound.F12 == "MACRO Late" and bound.V == nil and bound["CTRL-F5"] == "MACRO Heal" and clicks.SELFCAST == "CTRL" and world.clicks.SELFCAST == "CTRL")
    assert(store() == nil and st("keybinds") == nil and count(overrides) == 0)
  end
  -- an apply for another reason takes the new path. The defaults are looked up first, while the
  -- saved keybindings are still in force; then the old backup is put back, and a real snapshot
  -- is taken of what is there: every key
  for _, reason in ipairs({ "command", "dropdown" }) do
    before, layered, backup = oldAccount("F12")
    login("Aly"); ops, resets = {}, 0
    if reason == "command" then lt("keybinds") else box("LittleTurtle_Keybinds_bar2").setting:SetValue("ALT") end
    clean(reason..", over an old backup", 1); assert(saves == 1)
    identical(store().snapshot, before, reason..": the snapshot is every key from before LittleTurtle, and the one bound since")
    assert(store().keys == nil and store().clicks.SELFCAST == "CTRL", reason..": the old list is gone, its job done")
    local expected = reason == "command" and applied(before) or applied(before, "", "ALT-", "SHIFT-", "CTRL-")
    identical(bound, expected, reason..": the keys from before, the default keys on their defaults, LittleTurtle's keys"); identical(world.bindings, bound)
    identical(store().touched, differing(before, expected), reason..": and what differs from the snapshot is written down")
    assert(bound.F12 == "MACRO Late" and bound["CTRL-F5"] == "MACRO Heal" and bound.NUMLOCK == "TOGGLEAUTORUN" and bound.B == "OPENALLBAGS")
    ops, resets, chat = {}, 0, {}
    lt("restore keybinds")
    clean(reason..", put back", 0); identical(bound, before, reason..": and switching off puts all of it back"); identical(world.bindings, before)
    assert(clicks.SELFCAST == "CTRL" and store() == nil)
  end
  -- such an apply stopping on an error. At the lookup of the defaults: nothing has been touched
  before, layered, backup = oldAccount("F12")
  login("Aly"); defaultSet = 99; ops = {}
  lt("keybinds"); defaultSet = 0
  assert(st("keybinds").status == "failed" and st("keybinds").reason:find("there is no binding set 0", 1, true), tostring(st("keybinds").reason))
  assert(table.concat(ops, ", ") == "load 0, load 1" and saves == 0); identical(store(), backup, "the old backup is as it was"); identical(bound, layered); identical(world.bindings, layered)
  -- while the old keys are being put back: nothing has been saved as "before" yet, the old
  -- backup is whole, and what is saved is in force again
  bindingError = "binding exploded"; ops = {}
  lt("keybinds"); bindingError = nil
  assert(st("keybinds").status == "failed" and table.concat(ops, ", ") == "load 0, load 1, load 1", "the lookup, the error, the saved bindings again: "..table.concat(ops, ", "))
  identical(store(), backup, "the old backup is as it was"); identical(bound, layered); identical(world.bindings, layered)
  ops, resets = {}, 0
  lt("restore keybinds"); clean("an old backup after two failed applies", 0); identical(bound, before, "and still puts everything back"); identical(world.bindings, before)
  -- or at the save, after the snapshot was taken. The snapshot is the keys from before, and the
  -- keys of the old backup are written down as changed: in the saved keybindings, which are in
  -- force again, they still hold LittleTurtle's keys
  before, layered, backup = oldAccount("F12")
  login("Aly"); saveError = "save exploded"; ops = {}
  lt("keybinds"); saveError = nil
  assert(st("keybinds").status == "failed" and st("keybinds").reason == "save exploded" and ops[#ops] == "load 1" and saves == 0)
  identical(store().snapshot, before, "taken from the bindings in force, with the old keys put back"); assert(store().keys == nil and store().clicks.SELFCAST == "CTRL" and store().modifiers == "NONE CTRL SHIFT ALT")
  local oldKeys = {}
  for key in pairs(backup.keys) do oldKeys[key] = true end
  identical(store().touched, oldKeys, "the keys of the old backup")
  identical(bound, layered, "what is saved is in force again"); identical(world.bindings, layered)
  ops, resets, chat = {}, 0, {}
  lt("restore keybinds")
  clean("after that", 0); identical(bound, before); identical(world.bindings, before); assert(store() == nil and clicks.SELFCAST == "CTRL")
  -- the same for a character with its own bindings, whose old backup is with the character
  before, layered, backup = oldWorld()
  newWorld(); LittleTurtleDB = { version = 2, enabled = copy(onlyKeybinds),
    chars = { ["Cy-Realm"] = { introShown = true, features = { keybinds = { status = "applied", set = 2, backup = backup } } } } }
  login("Cy", { set = 2, bindings = layered, clicks = { SELFCAST = "NONE" } })
  assert(#ops == 0 and st("keybinds").backup.keys.Q == "TOGGLEAUTORUN" and st("keybinds").backup.snapshot == nil)
  lt("restore keybinds")
  clean("a character's old backup", 0); identical(bound, before); identical(me.bindings, before); identical(world.bindings, defaultBindings)
  assert(clicks.SELFCAST == "CTRL" and st("keybinds") == nil and store() == nil)

  -- An account set up on 2026-11-30 by the version that reset every key to the game's defaults
  -- before binding its own: a snapshot of every key, and no list of changed keys. What it left in
  -- force is the defaults with the scheme and none of the player's keys. `late` is a key bound by
  -- hand since; `prefixes` the modifiers its keys were bound with.
  local function resetWorld(late, prefixes)
    local before = playerWorld()
    local left = schemeV3(unpack(prefixes or { "", "CTRL-", "SHIFT-", "ALT-" }))
    if late then left[late] = "MACRO Late" end
    return before, left, { snapshot = copy(before), clicks = { SELFCAST = "CTRL" }, modifiers = prefixes and "NONE ALT SHIFT CTRL" or "NONE CTRL SHIFT ALT" }
  end
  local function resetAccount(late, prefixes)
    local before, left, backup = resetWorld(late, prefixes)
    world.bindings, world.clicks = copy(left), { SELFCAST = "NONE" }
    LittleTurtleDB = { version = 2, enabled = copy(onlyKeybinds), account = { keybinds = backup },
      modules = prefixes and { Keybinds = { modifiers = { bar1 = "NONE", bar2 = "ALT", bar3 = "SHIFT", extra = "CTRL" } } } or nil,
      chars = { ["Aly-Realm"] = { introShown = true, features = { keybinds = { status = "applied", set = 1, backup = {} } } } } }
    return before, left, copy(backup)
  end
  local function with(bindings, key, action) local e = copy(bindings) e[key] = action return e end
  -- nothing happens by itself: no apply at the login after the update, from this character or another
  local left
  before, left, backup = resetAccount("F12")
  login("Aly")
  assert(#ops == 0 and saves == 0 and #chat == 0 and not intro() and status("keybinds") == "applied" and overrides["ALT-1"] == "SHAPESHIFTBUTTON1", "no apply at the login after the update")
  identical(store(), backup, "the snapshot is as it was, and no list is made up for it yet"); identical(bound, left); assert(defaultKeys() == nil)
  login("Bo"); assert(#ops == 0 and said("already set up from another character")); identical(store(), backup)
  -- switching it off: the keys that version changed are worked out (every key on which the
  -- snapshot and the defaults with the scheme differ) and put back from the snapshot. For that
  -- the defaults are looked up, before any key changes; no set is left loaded. The keys it had
  -- cleared come back, and the key bound since stays.
  for _, how in ipairs({ "checkbox", "restore", "disable" }) do
    before, left, backup = resetAccount("F12")
    login("Aly"); ops, resets, chat = {}, 0, {}
    offs[how]()
    clean(how..", a snapshot of the reset version", 1)
    identical(bound, with(before, "F12", "MACRO Late"), how..": every key that version changed is back, and the key bound since stays"); identical(world.bindings, bound, how..": saved")
    assert(bound["CTRL-F5"] == "MACRO Heal" and bound.H == "OTHERADDON_TOGGLE" and bound.B == nil and bound.V == nil and bound.NUMLOCK == "MACRO Autorun" and bound.Q == "TOGGLEAUTORUN", how)
    assert(clicks.SELFCAST == "CTRL" and world.clicks.SELFCAST == "CTRL" and store() == nil and st("keybinds") == nil and count(overrides) == 0 and #errors == 0)
  end
  -- in combat it waits, the lookup of the defaults included
  before, left, backup = resetAccount("F12")
  login("Aly"); combat = true; ops, chat = {}, {}
  lt("restore keybinds")
  assert(#ops == 0 and said("put back when combat ends") and not bindingInCombat); identical(store(), backup); identical(bound, left)
  combat = false; fire("PLAYER_REGEN_ENABLED")
  clean("after combat", 1); identical(bound, with(before, "F12", "MACRO Late")); assert(store() == nil)
  -- its keys were bound with the modifiers saved beside the snapshot, whatever they were
  before, left, backup = resetAccount("F12", { "", "ALT-", "SHIFT-", "CTRL-" })
  login("Aly"); assert(#ops == 0 and bound["ALT-Q"] == "MULTIACTIONBAR1BUTTON5"); ops, resets = {}, 0
  lt("restore keybinds")
  clean("other modifiers", 1); identical(bound, with(before, "F12", "MACRO Late")); identical(world.bindings, bound); assert(store() == nil)
  -- with the defaults known already, nothing is loaded at all
  before, left, backup = resetAccount("F12")
  LittleTurtleDB.modules = { Keybinds = { defaultKeys = { build = thisBuild, keys = copy(defaultBindings) } } }
  login("Aly"); ops, resets = {}, 0
  lt("restore keybinds")
  clean("with the defaults kept", 0); identical(bound, with(before, "F12", "MACRO Late")); assert(store() == nil)
  -- when the defaults can't be looked up it can't be done, and says so; the snapshot waits
  before, left, backup = resetAccount("F12")
  login("Aly"); defaultSet = 99; ops, chat = {}, {}
  lt("restore keybinds"); defaultSet = 0
  assert(said("couldn't put back what was there before: the game's default keybindings could not be looked up") and st("keybinds").restoreError and #errors == 1)
  assert(table.concat(ops, ", ") == "load 0, load 1" and saves == 0); identical(store(), backup, "the snapshot is kept as it was"); identical(bound, left); identical(world.bindings, left)
  ops, resets = {}, 0
  lt("restore keybinds"); clean("the second try", 1); identical(bound, with(before, "F12", "MACRO Late")); assert(store() == nil and st("keybinds") == nil)
  -- an apply over such a snapshot (the command, or a modifier change) takes the new path: what
  -- that version changed goes back to the snapshot first, so the keys it had cleared are there
  -- again where LittleTurtle has no key, and the snapshot stays the one from before LittleTurtle
  for _, reason in ipairs({ "command", "dropdown" }) do
    before, left, backup = resetAccount("F12")
    login("Aly"); ops, resets = {}, 0
    if reason == "command" then lt("keybinds") else box("LittleTurtle_Keybinds_bar2").setting:SetValue("ALT") end
    clean(reason..", over a snapshot of the reset version", 1); assert(saves == 1)
    identical(store().snapshot, before, reason..": the snapshot is not replaced"); assert(store().clicks.SELFCAST == "CTRL")
    local base = with(before, "F12", "MACRO Late")
    local expected = reason == "command" and applied(base) or applied(base, "", "ALT-", "SHIFT-", "CTRL-")
    identical(bound, expected, reason..": the player's keys are back under LittleTurtle's"); identical(world.bindings, bound)
    assert(bound["CTRL-F5"] == "MACRO Heal" and bound.H == "OTHERADDON_TOGGLE" and bound.BUTTON4 == "JUMP" and bound.F12 == "MACRO Late" and bound.B == "OPENALLBAGS")
    local changed = differing(before, expected); changed.F12 = nil
    identical(store().touched, changed, reason..": what differs from the snapshot because of LittleTurtle; not the key bound since")
    ops, resets, chat = {}, 0, {}
    lt("restore keybinds")
    clean(reason..", put back", 0); identical(bound, base, reason..": and switching off gives the snapshot's keys back, the key bound since staying"); identical(world.bindings, base)
    assert(clicks.SELFCAST == "CTRL" and store() == nil)
  end
  -- a first apply of that version that never got as far as saving its keys (no modifiers beside
  -- the snapshot): it changed nothing, so there is nothing to put back, and a default key the
  -- player has bound to something else since is theirs
  before, left, backup = resetAccount()
  world.bindings, world.clicks = with(before, "NUMLOCK", "MACRO Since"), { SELFCAST = "CTRL" }
  LittleTurtleDB.account.keybinds.modifiers = nil
  LittleTurtleDB.chars["Aly-Realm"].features.keybinds = { status = "failed", reason = "binding exploded", set = 1, backup = {} }
  -- (switched off before this login, which then puts it back: left on, a step that failed under an
  -- earlier version is tried again once, which the last block checks)
  LittleTurtleDB.enabled.Keybinds = false
  login("Aly")
  assert(table.concat(ops, ", ") == "load 0, load 1, save 1", "no key is changed: "..table.concat(ops, ", "))
  identical(bound, with(before, "NUMLOCK", "MACRO Since")); identical(world.bindings, bound); assert(store() == nil and said("LittleTurtle had changed none of your keys"))
  -- the same for a character with its own bindings, whose snapshot is with the character
  before, left, backup = resetWorld("F12")
  newWorld(); LittleTurtleDB = { version = 2, enabled = copy(onlyKeybinds),
    chars = { ["Cy-Realm"] = { introShown = true, features = { keybinds = { status = "applied", set = 2, backup = backup } } } } }
  login("Cy", { set = 2, bindings = left, clicks = { SELFCAST = "NONE" } })
  assert(#ops == 0 and st("keybinds").backup.touched == nil); ops, resets = {}, 0
  lt("restore keybinds")
  clean("a character's snapshot of the reset version", 1); assert(ops[2] == "load 2")
  identical(bound, with(before, "F12", "MACRO Late")); identical(me.bindings, bound); identical(world.bindings, defaultBindings)
  assert(clicks.SELFCAST == "CTRL" and st("keybinds") == nil and store() == nil)
  assert(not bindingInCombat, "no binding was loaded, changed or saved in combat")
  say("SNAPSHOT OK")
end
''')

# ---------------------------------------------------------------------------------------------
# On by default: the first login applies everything, once, and saves what was there first
lua.execute(r'''
do
  -- before the world has loaded, and before the short wait after it, nothing happens
  newWorld(); login("Aly", { layout = 2, world = false })
  runTimers(); assert(untouched(2) and #timers == 0, "nothing while the loading screen is up")
  fire("PLAYER_ENTERING_WORLD")
  assert(untouched(2) and #timers == 1 and timers[1].delay == 3, "then a short wait")
  for _, key in ipairs(featureKeys) do assert(st(key) == nil and status(key) == "notyet") end
  assert(not intro(), "no window yet")
  local order = {}
  for _, f in ipairs(ns.featureOrder) do local real = f.apply f.apply = function(...) order[#order+1] = f.key return real(...) end end
  runTimers()

  -- all four, in the fixed order, each with its backup; then Other addons, which finds none of
  -- the addons' questions in this world (Map marks is not applied: it needs Shortest Path)
  assert(table.concat(order, " ") == "layout keybinds settings oneforall addons", "applied in order: "..table.concat(order, " "))
  identical(st("addons").backup, {}, "nothing answered, nothing saved"); assert(st("addons").status == "applied" and LittleTurtleDB.account.addons == nil)
  assert(allApplied() and #errors == 0)
  -- layout: installed as an account layout and active; before, the game's second preset was
  assert(#world.layouts == 1 and world.layouts[1].layoutName == "LittleTurtle" and world.layouts[1].layoutType == 1 and world.layouts[1].bundled and me.activeLayout == 3 and layoutSaves == 1)
  identical(st("layout").backup, { index = 2 }, "the layout that was active")
  -- keybindings: the defaults looked up once, the keys bound and saved; every keybinding there was and the self-cast modifier
  local snapshot = LittleTurtleDB.account.keybinds.snapshot
  assert(saves == 1 and resets == 1 and ops[1] == "load 0" and ops[2] == "load 1" and clicks.SELFCAST == "NONE" and world.clicks.SELFCAST == "NONE" and st("keybinds").set == 1)
  identical(LittleTurtleDB.account.keybinds.touched, differing(defaultBindings, bound), "and which keys were changed")
  assert(snapshot.Z == "TOGGLESHEATH" and snapshot.Q == "STRAFELEFT" and snapshot["5"] == "ACTIONBUTTON5" and snapshot["SHIFT-1"] == "ACTIONPAGE1" and LittleTurtleDB.account.keybinds.clicks.SELFCAST == "ALT")
  identical(snapshot, defaultBindings, "the whole of what was bound before"); assert(LittleTurtleDB.account.keybinds.keys == nil)
  identical(bound, scheme("", "CTRL-", "SHIFT-", "ALT-"), "the defaults with LittleTurtle's keys"); identical(world.bindings, bound, "saved")
  -- game settings: every setting this client has is set; the old value of each one that changed,
  -- with the account or with the character as the game keeps it; the bar that was hidden
  for _, entry in ipairs(ns.gameSettings) do
    local value = C_CVar.GetCVar(entry[1])
    assert(value == nil or value == entry[2], entry[1].." is "..tostring(value))
  end
  identical(LittleTurtleDB.account.cvars, { nameplateShowClassColor="0", nameplateShowFriendlyClassColor="0", statusText="0", statusTextDisplay="NONE", xpBarText="0",
    countdownForCooldowns="0", displayFreeBagSlots="0", enableFloatingCombatText="0" },
    "the account's settings that changed (not the one that already had the value)")
  assert(world.cvars.showTutorials == "1" and world.cvars.showNPETutorials == "1" and LittleTurtleDB.account.ours.settings.showTutorials == nil and LittleTurtleDB.account.ours.settings.showNPETutorials == nil,
    "the tutorials are not LittleTurtle's: left as the game has them, and not written down")
  identical(st("settings").backup, { cvars = { autoLootDefault="0", showTargetOfTarget="0", combinedBags="0", raidFramesDisplayClassColor="0", raidFramesDisplayPowerBars="0" }, bars = { [3] = false } },
    "this character's settings and the hidden bar; the raid frames' are the character's, and the one that already had the value is not saved")
  assert(me.cvars.raidFramesDisplayPowerBars == "1" and me.cvars.raidFramesDisplayOnlyHealerPowerBars == "0", "power bars on the party and raid frames, for every role")
  assert(me.cvars.enableMultiActionBars == "3" and proxyCalls == 0, "bars 2 and 3 shown, through the setting's bits")
  assert(st("settings").note:find("swing timer") and noted("settings"):find("not on this client: swing timer, quest levels in the quest log", 1, true))
  -- OneForAll: on the bundled profile; the profile it was on, and the live settings
  assert(world.ofa.profiles.LittleTurtle.qol.autoAccept == true and world.ofa.qol.autoAccept == true and world.ofa.qol.bagSlots == false and world.ofa.window.alpha == 0.95)
  assert(st("oneforall").backup.profile == "Default")
  identical(st("oneforall").backup.live.qol, { autoAccept = false, sellJunk = false, lootFeed = false })
  identical(st("oneforall").backup.live.tabs, { "dungeons" })
  -- and the help window opens, once
  assert(intro() and intro()._shown and LittleTurtleDB.chars["Aly-Realm"].introShown == true and said("/lt help"))

  -- asking for each again (after changing things by hand) applies it and leaves every backup alone
  local backups = plain({ chars = LittleTurtleDB.chars, account = LittleTurtleDB.account })
  SetBinding("Z", "JUMP"); SetBinding("5", "JUMP"); SaveBindings(1); world.cvars.statusTextDisplay = "PERCENT"; me.cvars.autoLootDefault = "0"; me.cvars.enableMultiActionBars = "1"
  me.activeLayout = 1; world.layouts[1].bundled = nil; world.ofa.qol.autoAccept = false; world.ofa.profiles.LittleTurtle.qol.autoAccept = false
  for _, key in ipairs(featureKeys) do lt(key) end
  identical(plain({ chars = LittleTurtleDB.chars, account = LittleTurtleDB.account }), backups, "a second apply does not touch the backups")
  assert(bound.Z == "ACTIONBUTTON1" and bound["5"] == nil and world.cvars.statusTextDisplay == "BOTH" and me.cvars.autoLootDefault == "1" and me.cvars.enableMultiActionBars == "3"
    and me.activeLayout == 3 and world.layouts[1].bundled and world.ofa.qol.autoAccept == true and world.ofa.profiles.LittleTurtle.qol.autoAccept == true, "and it did apply again")

  -- a later login applies nothing: what the player changed by hand stays
  SetBinding("Z", "JUMP"); SaveBindings(1); world.cvars.statusTextDisplay = "PERCENT"; me.cvars.autoLootDefault = "0"; me.cvars.enableMultiActionBars = "1"
  me.activeLayout = 1; world.ofa.profiles.LittleTurtle.qol.autoAccept = false
  local kept = plain(LittleTurtleDB)
  login("Aly")
  assert(bound.Z == "JUMP" and world.cvars.statusTextDisplay == "PERCENT" and me.cvars.autoLootDefault == "0" and me.cvars.enableMultiActionBars == "1"
    and me.activeLayout == 1 and world.ofa.qol.autoAccept == false, "nothing is applied again at a later login")
  assert(saves == 0 and layoutSaves == 0 and editModeReads == 0 and #timers == 0 and #chat == 0 and #errors == 0, "nothing at all: "..tostring(chat[1]))
  assert(not intro(), "the help window does not open a second time")
  identical(LittleTurtleDB, kept, "the record is as it was")
  assert(overrides["ALT-1"] == "SHAPESHIFTBUTTON1", "the one thing that does run at each login: the extra bar's overrides")

  -- in combat nothing is applied; it runs when combat ends
  newWorld(); login("Aly", { layout = 2, combat = true })
  assert(untouched(2) and said("combat") and not intro(), "nothing is applied in combat")
  for _, key in ipairs(featureKeys) do assert(st(key) == nil and status(key) == "waiting", key.." waits for combat to end") end
  runTimers(); assert(untouched(2))
  combat = false; fire("PLAYER_REGEN_ENABLED")
  assert(allApplied() and intro() and intro()._shown, "applied when combat ends")
  identical(st("layout").backup, { index = 2 })

  -- one feature raising an error: it is reported and recorded, the others still apply
  newWorld(); editModeError = "edit mode exploded"
  login("Aly", { layout = 2 })
  assert(#errors == 1 and errors[1]:find("edit mode exploded", 1, true), "the error still reaches the game's error handler")
  assert(st("layout").status == "failed" and st("layout").reason == "edit mode exploded", "recorded without the file and line: "..tostring(st("layout").reason))
  assert(said("couldn't apply: edit mode exploded") and #world.layouts == 0 and me.activeLayout == 2)
  local kind, words, more = status("layout")
  assert(kind == "failed" and words == "Failed" and #more == 2 and more[1] == "Couldn't apply: edit mode exploded." and more[2] == "- /lt layout tries again.", "a word for the first page, and the reason for its own")
  for _, key in ipairs({ "keybinds", "settings", "oneforall" }) do assert(st(key).status == "applied", key.." still applied") end
  assert(bound.Z == "ACTIONBUTTON1" and world.cvars.statusTextDisplay == "BOTH" and me.ofa.profile == "LittleTurtle")
  assert(intro()._shown and intro().body._text:find("\n- Interface layout: |cffff4040Failed|r\n", 1, true), "the help window says so")
  -- ... and is not tried again at the next login, although it would work now
  editModeError = nil
  login("Aly")
  assert(st("layout").status == "failed" and editModeReads == 0 and #world.layouts == 0 and me.activeLayout == 2 and #errors == 0 and not intro(), "not tried again by itself")
  assert(begins(helpPage("Interface layout"), "|cffff4040Couldn't apply: edit mode exploded.|r\n- /lt layout tries again.\n\nSwitches to the "), "still shown, with the reason on its page: "..helpPage("Interface layout"))
  lt("layout"); assert(st("layout").status == "applied" and me.activeLayout == 3 and st("layout").reason == nil, "/lt layout tries again")
  identical(st("layout").backup, { index = 2 })

  -- a feature that can't be applied and says why (no error): the same, and nothing for the error handler
  newWorld(); login("Aly", { noOneForAll = true })
  assert(st("oneforall").status == "failed" and st("oneforall").reason:find("OneForAll's settings were not found", 1, true) and #errors == 0)
  for _, key in ipairs({ "layout", "keybinds", "settings" }) do assert(st(key).status == "applied") end
  login("Aly", { noOneForAll = true }); assert(st("oneforall").status == "failed" and #chat == 0 and not intro(), "not tried again while nothing has changed")
  -- switching it off and on is a fresh try
  OneForAllDB, OneForAllCharDB, OneForAll = world.ofa, me.ofa, realOneForAll
  lt("disable oneforall"); assert(st("oneforall") == nil); lt("enable oneforall")
  assert(st("oneforall").status == "applied" and me.ofa.profile == "LittleTurtle", "switching it off and on is a fresh try")
  -- and so is the login that finds OneForAll there: what the step could not do without has come
  newWorld(); login("Aly", { noOneForAll = true }); assert(st("oneforall").status == "failed")
  login("Aly")
  assert(st("oneforall").status == "applied" and me.ofa.profile == "LittleTurtle" and st("oneforall").backup.profile == "Default" and #errors == 0, "tried again by itself once OneForAll is there")
  assert(said("OneForAll switched to the 'LittleTurtle' profile") and not intro(), "it says so like any first apply; the help window has been shown already")
  login("Aly"); assert(#chat == 0 and me.ofa.profile == "LittleTurtle")

  -- Edit Mode's layouts arrive during login: the pass waits for them, a second at a time
  newWorld(); login("Aly", { layout = 2, layouts = false })
  assert(untouched(2) and editModeReads == 0 and #timers == 1 and timers[1].delay == 1, "waits for Edit Mode")
  runTimers(); assert(untouched(2) and #timers == 1)
  fire("EDIT_MODE_LAYOUTS_UPDATED"); runTimers(); assert(allApplied() and #timers == 0)
  -- if they never come, the rest goes ahead and the layout list is left alone
  newWorld(); world.layouts = { { layoutName = "Mine", layoutType = 1 } }
  login("Aly", { layouts = false })
  for _ = 1, 10 do assert(st("keybinds") == nil); runTimers() end
  assert(st("layout").status == "failed" and st("layout").reason:find("had not loaded", 1, true) and editModeReads == 0 and layoutSaves == 0 and #world.layouts == 1 and #errors == 0)
  for _, key in ipairs({ "keybinds", "settings", "oneforall" }) do assert(st(key).status == "applied") end
  assert(intro()._shown and intro().body._text:find("\n- Interface layout: |cffff4040Failed|r\n", 1, true))
  assert(begins(helpPage("Interface layout"), "|cffff4040Couldn't apply: Edit Mode had not loaded its layouts yet. The next login tries again; /lt layout applies it now.|r\n\nSwitches to the "),
    "a reason that says what to type is not followed by a second hint")
  login("Aly", { layouts = false }); assert(st("layout").status == "failed" and #timers == 0 and layoutSaves == 0, "not tried again at the next login")
  lt("layout"); assert(st("layout").status == "applied" and #world.layouts == 2, "/lt layout does not wait")
  lt("disable layout"); lt("enable layout"); assert(st("layout").status == "applied" and me.activeLayout == 4, "nor does the switch")
  -- a client without that event has nothing to wait for
  newWorld(); unknownEvents.EDIT_MODE_LAYOUTS_UPDATED = true
  login("Aly", { layout = 2, layouts = false }); assert(allApplied())
  -- and when the announcement was missed, the game's own Edit Mode manager having the layouts is enough
  newWorld(); EditModeManagerFrame = { layoutInfo = {} }
  login("Aly", { layout = 2, layouts = false }); assert(allApplied() and #timers == 0)
  EditModeManagerFrame = nil

  -- a second character: its own record, its own backups; what the account shares is not done twice
  newWorld(); world.layouts = { { layoutName = "Mine", layoutType = 1 } }
  login("Aly", { layout = 2 }); assert(allApplied())
  world.layouts[2].tweaked = true                                -- the player adjusted the layout in Edit Mode,
  world.ofa.profiles.LittleTurtle.qol.sellJunk = false           -- changed the profile in OneForAll,
  world.cvars.statusTextDisplay = "PERCENT"                      -- and an account-wide setting by hand
  local aly, account = plain(LittleTurtleDB.chars["Aly-Realm"]), plain(LittleTurtleDB.account)
  login("Bo", { class = "HUNTER", layout = 1, cvars = { enableMultiActionBars = "0", showTargetOfTarget = "1" }, wait = false })
  assert(not intro() and (st("layout") == nil))
  runTimers()
  local bo = LittleTurtleDB.chars["Bo-Realm"]
  assert(bo and bo ~= LittleTurtleDB.chars["Aly-Realm"] and bo.introShown and intro()._shown, "its own record, and the help window for this character")
  identical(LittleTurtleDB.chars["Aly-Realm"], aly, "the first character's record is untouched")
  for _, key in ipairs(featureKeys) do assert(st(key).status == "applied", key) end
  -- layout: Bo's own previous layout; the installed layout is activated, not replaced
  identical(st("layout").backup, { index = 1 }); assert(me.activeLayout == 4 and layoutSaves == 0 and world.layouts[2].tweaked and #world.layouts == 2)
  -- keybindings: the account's are LittleTurtle's already
  assert(saves == 0 and #ops == 0 and st("keybinds").backup.snapshot == nil and overrides["ALT-1"] == "BONUSACTIONBUTTON1")
  identical(LittleTurtleDB.account.keybinds, account.keybinds, "no second backup of the account's keys")
  -- settings: Bo's own values for what the game keeps per character; the account's are neither
  -- backed up nor set again, so the one changed by hand stays
  identical(st("settings").backup, { cvars = { autoLootDefault="0", combinedBags="0", raidFramesDisplayClassColor="0", raidFramesDisplayPowerBars="0" }, bars = { [2] = false, [3] = false } })
  identical(LittleTurtleDB.account.cvars, account.cvars, "no second backup of the account's settings")
  assert(world.cvars.statusTextDisplay == "PERCENT" and me.cvars.enableMultiActionBars == "3" and me.cvars.autoLootDefault == "1")
  -- OneForAll: Bo's own profile; the stored LittleTurtle profile is used as the player left it
  assert(st("oneforall").backup.profile == "Default" and me.ofa.profile == "LittleTurtle" and world.ofa.profiles.LittleTurtle.qol.sellJunk == false and world.ofa.qol.sellJunk == false)
  -- and nothing again at Bo's next login
  login("Bo"); assert(saves == 0 and layoutSaves == 0 and #chat == 0 and not intro())

  -- a character with its own bindings: its own backup, in its own set
  local cyKeys = copy(defaultBindings); cyKeys.Q = "CYQ"; cyKeys.H = "JUMP"; cyKeys.B = nil
  login("Cy", { set = 2, bindings = cyKeys, clicks = { SELFCAST = "ALT" } })
  assert(st("keybinds").set == 2 and st("keybinds").backup.snapshot.Q == "CYQ" and st("keybinds").backup.clicks.SELFCAST == "ALT" and bound.Q == "ACTIONBUTTON5" and saves == 1)
  identical(st("keybinds").backup.snapshot, cyKeys, "all of its own keys are saved, with the character")
  assert(bound.H == "JUMP" and bound.B == "OPENALLBAGS", "the default key it had unbound is on its default again; the key it had bound elsewhere is left alone")
  identical(bound, applied(cyKeys)); identical(me.bindings, bound, "saved into the character's own set")
  assert(ops[#ops] == "save 2" and resets == 0, "the game's defaults were looked up from the first character and are not looked up again")
  for _, op in ipairs(ops) do assert(not op:find("^load "), "no bindings are loaded: "..op) end
  identical(LittleTurtleDB.account.keybinds, account.keybinds, "the account's backup is not this character's")
  identical(world.bindings, scheme("", "CTRL-", "SHIFT-", "ALT-"), "and the account's bindings are not this character's to change")
  -- the modifiers are one choice for the account: changed elsewhere, this character's own keys follow at its next login
  login("Aly"); lt("keybinds bar2=alt"); assert(bound["ALT-Q"] == "MULTIACTIONBAR1BUTTON5")
  login("Cy"); assert(bound["ALT-Q"] == "MULTIACTIONBAR1BUTTON5" and bound["CTRL-Q"] == nil and overrides["CTRL-1"] == "SHAPESHIFTBUTTON1" and saves == 1, "bound again with the new modifiers")
  identical(bound, applied(cyKeys, "", "ALT-", "SHIFT-", "CTRL-")); identical(me.bindings, bound)
  identical(st("keybinds").backup.snapshot, cyKeys, "keeping its backup")
  login("Cy"); assert(saves == 0 and #ops == 0, "once")
  lt("restore keybinds"); identical(bound, cyKeys, "its own keys are back"); identical(me.bindings, cyKeys)
  assert(bound.H == "JUMP" and bound.B == nil and resets == 0 and ops[#ops] == "save 2", "the key it had bound and the default key it had unbound, into its own set")
  assert(LittleTurtleDB.account.keybinds ~= nil and world.bindings.Z == "ACTIONBUTTON1", "the account's bindings wait for a character that uses them")
  login("Aly"); identical(bound, defaultBindings, "which puts them back at its next login, the feature being off"); assert(LittleTurtleDB.account.keybinds == nil)

  -- upgrading from the setup-window version: obsolete keys go, the choices stay, the new flow runs once
  newWorld()
  LittleTurtleDB = { version = 1, debug = false, setupShown = true,
    enabled = { Layout = true, Keybinds = true, GameSettings = false, OneForAllSetup = true, PartyQuests = true },
    modules = { Keybinds = { applied = true, modifiers = { bar1 = "NONE", bar2 = "ALT", bar3 = "SHIFT", extra = "CTRL" } }, PartyQuests = { active = true, minimap = true } } }
  login("Aly", { layout = 2 })
  assert(LittleTurtleDB.version == 2 and LittleTurtleDB.setupShown == nil and LittleTurtleDB.modules.Keybinds.applied == nil)
  assert(st("layout").status == "applied" and st("keybinds").status == "applied" and st("oneforall").status == "applied" and intro()._shown, "runs once on the upgraded character")
  assert(st("settings") == nil and status("settings") == "off" and equal(world.cvars, accountDefaults), "a module that was switched off stays off")
  assert(bound["ALT-Q"] == "MULTIACTIONBAR1BUTTON5" and overrides["CTRL-1"] == "SHAPESHIFTBUTTON1", "with the modifiers chosen in the old setup window")
  login("Aly"); assert(saves == 0 and not intro() and LittleTurtleDB.version == 2)
  assert(not bindingInCombat, "no binding was loaded, changed or saved in combat")
  say("AUTO OK")
end
''')

# ---------------------------------------------------------------------------------------------
# Always reversible: each feature is a switch; off puts back exactly what was there before
lua.execute(r'''
do
  -- a character with things of its own: a character layout active, two saved layouts
  newWorld()
  world.layouts = { { layoutName = "Mine", layoutType = 1 }, { layoutName = "Alt", layoutType = 2 } }
  login("Aly", { layout = 4, wait = false })   -- "Alt": two presets, then the second saved layout
  world.ofa.qol.lootFeed = true                -- changed in OneForAll this session; it saves its profile at logout
  local before = { bound = copy(bound), saved = copy(world.bindings), clicks = copy(clicks), cvars = copy(world.cvars), mine = copy(me.cvars),
    char = copy(me.ofa), ofa = copy(world.ofa) }
  local function ofaIsBack()
    identical(me.ofa, before.char, "OneForAll's character settings")
    for _, k in ipairs({ "qol", "nearbyAlertsEnabled", "dungeonBrowse", "window" }) do identical(world.ofa[k], before.ofa[k], "OneForAll's live "..k) end
    identical(world.ofa.profiles.Default.qol, before.ofa.qol, "the profile it left holds the settings that were in use")
    assert(world.ofa.profiles.LittleTurtle ~= nil, "the LittleTurtle profile stays in OneForAll's list")
  end
  runTimers(); assert(allApplied())
  assert(world.ofa.profiles.Default.qol.lootFeed == true and world.ofa.profiles.Default.windowAlpha == 1 and world.ofa.profiles.Default.tabs[1] == "dungeons",
    "the settings in use were saved into the profile being left, as a switch in OneForAll does")
  assert(me.activeLayout == 4 and world.layouts[2].layoutName == "LittleTurtle" and world.layouts[3].layoutName == "Alt", "our layout went in before the character layouts")
  identical(st("layout").backup, { index = 4, name = "Alt", layoutType = 2 })

  -- layout, from its checkbox on the options panel: back on "Alt", wherever it sits now
  tick("LittleTurtle_Layout_enabled", false)
  assert(me.activeLayout == 5 and world.layouts[me.activeLayout - 2].layoutName == "Alt", "the layout that was active before, active layout is "..me.activeLayout)
  assert(#world.layouts == 3 and world.layouts[2].layoutName == "LittleTurtle" and layoutSaves == 1, "our layout stays installed")
  assert(st("layout") == nil and status("layout") == "off" and not ns.modules.Layout.enabled and ns.db.enabled.Layout == false)
  -- keybindings, with /lt disable: every key's old command, the self-cast modifier, saved
  lt("disable keybinds")
  identical(bound, before.bound, "every key's old command"); identical(world.bindings, before.saved, "saved"); identical(clicks, before.clicks); identical(world.clicks, before.clicks)
  assert(count(overrides) == 0 and st("keybinds") == nil and LittleTurtleDB.account.keybinds == nil, "the overrides and the backup are gone")
  -- game settings, with /lt toggle: every setting's old value, bar 3 hidden again and bar 2 still shown
  lt("toggle gamesettings")
  identical(world.cvars, before.cvars, "the account's settings"); identical(me.cvars, before.mine, "the character's settings and the bars")
  assert(st("settings") == nil and LittleTurtleDB.account.cvars == nil)
  -- OneForAll, with /lt restore: the profile it was on
  lt("restore oneforall")
  assert(me.ofa.profile == "Default"); ofaIsBack(); assert(st("oneforall") == nil)
  -- (Other addons answered nothing in this world, and has nothing to put back)
  lt("restore addons"); assert(st("addons") == nil and status("addons") == "off")
  -- nothing of a backup is left
  identical(LittleTurtleDB.account, {}); identical(LittleTurtleDB.chars["Aly-Realm"].features, {})
  for _, key in ipairs(featureKeys) do assert(status(key) == "off") end

  -- switching on again takes a fresh backup of what is there now, then applies
  SetBinding("Q", "MYQ"); SetBinding("H", "JUMP"); SaveBindings(1); world.cvars.statusTextDisplay = "PERCENT"; me.activeLayout = 1
  me.ofa.profile = "Mine"; world.ofa.profiles.Mine = { qol = { lootFeed = true }, windowAlpha = 0.5 }; world.ofa.qol = { lootFeed = true }; world.ofa.window.alpha = 0.5
  tick("LittleTurtle_Layout_enabled", true); lt("enable keybinds"); lt("toggle settings"); lt("enable oneforall")
  assert(allApplied())
  assert(LittleTurtleDB.account.keybinds.snapshot.Q == "MYQ" and LittleTurtleDB.account.keybinds.snapshot.H == "JUMP" and LittleTurtleDB.account.cvars.statusTextDisplay == "PERCENT"
    and st("oneforall").backup.profile == "Mine", "a fresh backup")
  assert(bound.Q == "ACTIONBUTTON5" and bound.H == "JUMP", "the key bound by hand on one of LittleTurtle's keys is overwritten, the one bound elsewhere is left alone")
  identical(st("layout").backup, { index = 1 })
  assert(layoutSaves == 1 and me.activeLayout == 4, "the installed layout is only activated")
  lt("restore all")
  assert(bound.Q == "MYQ" and bound.H == "JUMP" and world.bindings.Q == "MYQ" and world.cvars.statusTextDisplay == "PERCENT" and me.activeLayout == 1 and me.ofa.profile == "Mine" and world.ofa.qol.lootFeed == true
    and world.ofa.qol.autoAccept == nil and world.ofa.window.alpha == 0.5, "/lt restore all puts back what was there this time")
  identical(LittleTurtleDB.account, {}); identical(LittleTurtleDB.chars["Aly-Realm"].features, {})
  chat = {}; lt("restore all"); assert(said("already switched off") and #chat == 6)
  chat = {}; lt("restore nonsense"); lt("restore"); assert(#chat == 2 and chat[1]:find("usage: /lt restore <layout|keybinds|settings|oneforall|mapmarks|addons|all>", 1, true) and chat[2] == chat[1])

  -- combat: a switch flipped in combat does nothing until combat ends, and chat says so
  for _, key in ipairs(featureKeys) do
    combat = true; chat = {}
    local calm = plain({ bound, world.cvars, me.cvars, me.activeLayout, me.ofa, world.ofa })
    lt("enable "..key)
    identical(plain({ bound, world.cvars, me.cvars, me.activeLayout, me.ofa, world.ofa }), calm, key.." is not applied in combat")
    assert(st(key) == nil and status(key) == "waiting" and said("combat") and said("applied when combat ends"), key.." waits and says so")
    combat = false; fire("PLAYER_REGEN_ENABLED")
    assert(st(key).status == "applied" and status(key) == "applied", key.." is applied when combat ends")
    combat = true; chat = {}
    calm = plain({ bound, world.cvars, me.cvars, me.activeLayout, me.ofa, world.ofa })
    lt("disable "..key)
    identical(plain({ bound, world.cvars, me.cvars, me.activeLayout, me.ofa, world.ofa }), calm, key.." is not put back in combat")
    assert(st(key) ~= nil and status(key) == "waiting" and said("put back when combat ends"))
    combat = false; fire("PLAYER_REGEN_ENABLED")
    assert(st(key) == nil and status(key) == "off", key.." is put back when combat ends")
  end
  assert(bound.Q == "MYQ" and world.cvars.statusTextDisplay == "PERCENT" and me.activeLayout == 1 and me.ofa.profile == "Mine")
  -- flipped back before combat ends: nothing is left waiting
  lt("enable keybinds"); combat = true; lt("disable keybinds"); lt("enable keybinds")
  assert(status("keybinds") == "applied"); combat = false; fire("PLAYER_REGEN_ENABLED")
  assert(bound.Z == "ACTIONBUTTON1" and st("keybinds").status == "applied" and LittleTurtleDB.account.keybinds.snapshot.Q == "MYQ")
  lt("disable keybinds"); assert(bound.Q == "MYQ")

  -- a client with the game's own "show action bar" settings: shown and hidden through those
  newWorld(); proxyBars = true; login("Aly")
  assert(proxyCalls == 1 and me.cvars.enableMultiActionBars == "3", "only the hidden bar is shown")
  identical(st("settings").backup.bars, { [3] = false })
  lt("restore settings"); assert(proxyCalls == 2 and me.cvars.enableMultiActionBars == "1")

  -- the switches are for the account: another character puts its own things back at its next login
  newWorld(); world.layouts = { { layoutName = "Mine", layoutType = 1 } }
  login("Aly", { layout = 2 })
  login("Bo", { class = "HUNTER", layout = 3, cvars = { enableMultiActionBars = "0", autoLootDefault = "1" } })
  assert(allApplied() and me.activeLayout == 4)
  login("Aly"); lt("restore all")
  assert(me.activeLayout == 2 and equal(bound, defaultBindings) and equal(world.cvars, accountDefaults) and equal(me.cvars, charDefaults) and me.ofa.profile == "Default")
  login("Bo")
  assert(me.activeLayout == 3 and me.cvars.enableMultiActionBars == "0" and me.cvars.autoLootDefault == "1" and me.cvars.combinedBags == "0" and me.ofa.profile == "Default" and count(overrides) == 0)
  identical(LittleTurtleDB.chars["Bo-Realm"].features, {}); identical(LittleTurtleDB.account, {})
  assert(equal(bound, defaultBindings) and equal(world.cvars, accountDefaults) and not intro() and #errors == 0, "what the account shares was already back")
  login("Bo"); assert(#chat == 0, "and nothing more after that")

  -- putting back fails: reported, the backup kept, not tried again by itself
  newWorld(); world.bindings.H = "JUMP"; login("Aly")
  local mine, ours = copy(defaultBindings), copy(bound); mine.H = "JUMP"
  bindingError = "binding exploded"; chat = {}; ops = {}
  lt("restore keybinds")
  bindingError = nil
  assert(#errors == 1 and errors[1]:find("binding exploded", 1, true) and said("couldn't put back what was there before: binding exploded"))
  assert(st("keybinds").restoreError == "binding exploded", "recorded")
  identical(LittleTurtleDB.account.keybinds.snapshot, mine, "the backup is kept")
  -- it stopped at the first key: the saved keybindings are loaded again, so that what is in
  -- force is what is saved, not half of something
  assert(table.concat(ops, ", ") == "load 1", "the error, then the saved ones again: "..table.concat(ops, ", "))
  identical(bound, ours, "LittleTurtle's keys, as saved, are in force again"); identical(world.bindings, ours, "nothing was saved")
  local kind, words, more = status("keybinds")
  assert(kind == "failed" and words == "Off, not put back" and more[1] == "Off, but what you had couldn't be put back: binding exploded." and more[2] == "- /lt restore keybinds tries again.")
  assert(helpPage("LittleTurtle"):find("\n- Keybindings: |cffff4040Off, not put back|r\n", 1, true)
    and begins(helpPage("Keybindings"), "|cffff4040Off, but what you had couldn't be put back: binding exploded.|r\n- /lt restore keybinds tries again.\n\nEvery action bar"), helpPage("Keybindings"))
  intro().close:Click()
  login("Aly"); assert(#errors == 0 and st("keybinds").restoreError and bound.Z == "ACTIONBUTTON1" and saves == 0 and #ops == 0, "not tried again by itself")
  lt("restore keybinds"); identical(bound, mine, "/lt restore tries again"); assert(st("keybinds") == nil and LittleTurtleDB.account.keybinds == nil)

  -- a character that changed between the account's bindings and its own after the setup: only the
  -- backup of the bindings in use now is put back, and into those
  newWorld(); login("Aly")
  local cyKeys = copy(defaultBindings); cyKeys.Q = "CYQ"
  login("Cy", { set = 2, bindings = cyKeys, clicks = { SELFCAST = "ALT" } }); assert(st("keybinds").set == 2 and me.bindings.Z == "ACTIONBUTTON1")
  me.set = 1; login("Cy"); assert(bound.Z == "ACTIONBUTTON1" and saves == 0, "now on the account's bindings, which are LittleTurtle's too")
  lt("restore keybinds")
  identical(bound, defaultBindings, "the account's keys are back"); identical(world.bindings, defaultBindings)
  assert(me.bindings.Z == "ACTIONBUTTON1" and me.bindings.Q == "ACTIONBUTTON5" and LittleTurtleDB.account.keybinds == nil and st("keybinds") == nil, "its own set, not in use, is not touched")
  newWorld(); login("Aly"); me.set = 2; me.bindings, me.clicks = copy(world.bindings), copy(world.clicks)
  login("Aly"); chat = {}; lt("restore keybinds")
  assert(bound.Z == "ACTIONBUTTON1" and saves == 0 and #ops == 0 and said("left as they are") and LittleTurtleDB.account.keybinds.snapshot.Z == "TOGGLESHEATH", "the account's backup is not spent on another set")

  -- what the player has moved on from by hand is left alone
  newWorld(); login("Aly", { layout = 2 })
  me.activeLayout = 1; me.ofa.profile = "Mine"; world.ofa.qol = { lootFeed = true }
  chat = {}; lt("restore layout"); lt("restore oneforall")
  assert(me.activeLayout == 1 and me.ofa.profile == "Mine" and world.ofa.qol.lootFeed == true and world.ofa.qol.autoAccept == nil and said("left as it is"))
  assert(st("layout") == nil and st("oneforall") == nil)
  -- going back saves the settings in use into the LittleTurtle profile, as a switch in OneForAll does
  newWorld(); login("Aly"); world.ofa.qol.sellJunk = false; lt("restore oneforall")
  assert(world.ofa.profiles.LittleTurtle.qol.sellJunk == false and world.ofa.profiles.LittleTurtle.qol.autoAccept == true and me.ofa.profile == "Default" and world.ofa.qol.autoAccept == false)
  -- the profile it was on was deleted in OneForAll since: the settings saved at the time are used
  newWorld(); login("Aly"); world.ofa.profiles.Default = nil; lt("restore oneforall")
  assert(me.ofa.profile == "Default" and world.ofa.qol.autoAccept == false and world.ofa.qol.lootFeed == false and world.ofa.window.alpha == 1 and me.ofa.tabs[1] == "dungeons" and st("oneforall") == nil)
  -- and a layout that was deleted since can't be gone back to
  newWorld(); world.layouts = { { layoutName = "Alt", layoutType = 2 } }; login("Aly", { layout = 3 })
  assert(me.activeLayout == 3 and world.layouts[1].layoutName == "LittleTurtle" and st("layout").backup.name == "Alt")
  table.remove(world.layouts, 2); chat = {}; lt("restore layout")
  assert(me.activeLayout == 1 and said("no longer exists") and st("layout") == nil)
  assert(not bindingInCombat, "no binding was loaded, changed or saved in combat")
  say("RESTORE OK")
end
''')

# ---------------------------------------------------------------------------------------------
# The help window: opens once per character after the first setup, and says how things stand
lua.execute(r'''
do
  newWorld(); login("Aly", { layout = 2 })
  local w = intro()
  assert(w and w._shown and w._template == "BasicFrameTemplateWithInset" and UISpecialFrames[#UISpecialFrames] == "LittleTurtleIntroFrame", "opens by itself, in the game's standard frame")
  assert(frames.LittleTurtleSetupFrame == nil, "the setup window is gone")
  assert(w.heading._text == "LittleTurtle" and w.progress._text == "Page 1 of 9" and not w.back._shown and w.next._shown)
  -- The pages are short and plain, with real "-" lists (the owner, 2026-12-01). The first one
  -- lists every part with a word for where it stands, and says once how to get back what was there.
  local applied = "|cff40ff40Applied|r"
  reads(w.body._text, {
    "LittleTurtle set up this character. Switch any part off in Options > AddOns > LittleTurtle to get back what you had.",
    "- Interface layout: "..applied,
    "- Keybindings: "..applied,
    "- Game settings: "..applied,
    "- Quest and vendor helpers: "..applied,
    "- Map marks: |cffffd100Needs Shortest Path and QuestieDB|r",   -- what it can't do without, when that is missing
    "- Other addons' setup: "..applied,
    "- Minimap buttons: |cff40ff40On|r",
    "- Party quest sharing: |cff40ff40On|r",
  }, "the first page")
  -- a reload is wanted: the secure button that runs /reload (addons can't reload the interface themselves)
  local r = frames.LittleTurtleIntroReload
  assert(r and r._shown and r._parent == w and r._template:find("SecureActionButtonTemplate", 1, true) and r._attr_type == "macro" and r._attr_macrotext == "/reload")
  assert(w.status._text == "Reload the interface so everything takes effect.")
  -- sized to its longest page, and every page fits
  assert(w.body._width == 436 and w._height > 360 and w._height <= 768 - 120, "height "..tostring(w._height))
  pagesFit("after the first setup"); while w.back._shown do w.back:Click() end

  -- a page per feature: what it does. Nothing above it while it is simply applied.
  w.next:Click()
  assert(w.heading._text == "Interface layout" and w.progress._text == "Page 2 of 9" and w.back._shown)
  reads(w.body._text, {
    'Switched to the "LittleTurtle" layout in Edit Mode.',
    "- Your own layouts are still there.",
    "- Frames may sit a little differently on your screen size. Move them in Edit Mode.",
    "- Reset it with /lt layout.",
  }, "Interface layout")
  w.next:Click()
  assert(w.heading._text == "Keybindings")
  -- the keys as they read on screen, the modifier of each bar, the keys that are not on a bar
  local function keysPage(modifiers, others)
    local lines = { "Every action bar uses the same keys, laid out like your keyboard:", "    1 2 3 4", "    Q E R F", "    Z X C V", "Modifiers:" }
    for _, line in ipairs(modifiers) do lines[#lines + 1] = line end
    lines[#lines + 1] = "Other keys:"; lines[#lines + 1] = "- G: interact"; lines[#lines + 1] = "- Mouse button 5: ping"; lines[#lines + 1] = "- A / D: strafe"
    for _, line in ipairs(others) do lines[#lines + 1] = line end
    lines[#lines + 1] = "Change the modifiers in the options. Off: your old keys come back."
    return lines
  end
  reads(w.body._text, keysPage({ "- Action bar 1: none", "- Action bar 2: Ctrl", "- Action bar 3: Shift", "- Pet/Stance/Totem: Alt + 1 2 3 4 Q E R F" },
    { "- Alt-Z: hide interface", "- Alt-X: sit", "- Alt-C: character", "- Alt-V: nameplates", "- Alt-G: last target", "- Alt-T: reply" }), "Keybindings")
  assert(not w.body._text:find("reset", 1, true) and not w.body._text:find("stance bar", 1, true), "how the keys are saved and put back is in the README, and the extra bar goes by one name")
  -- it follows the modifiers as they change
  lt("keybinds bar2=alt")
  reads(w.body._text, keysPage({ "- Action bar 1: none", "- Action bar 2: Alt", "- Action bar 3: Shift", "- Pet/Stance/Totem: Ctrl + 1 2 3 4 Q E R F" },
    { "- Ctrl-Z: hide interface", "- Ctrl-X: sit", "- Ctrl-C: character", "- Ctrl-V: nameplates", "- Ctrl-G: last target", "- Ctrl-T: reply" }), "with the extra bar on Ctrl")
  box("LittleTurtle_Keybinds_extra").setting:SetValue("NONE")
  reads(w.body._text, keysPage({ "- Action bar 1: Ctrl", "- Action bar 2: Alt", "- Action bar 3: Shift", "- Pet/Stance/Totem: 1 2 3 4 Q E R F" },
    { "- Z: hide interface", "- X: sit", "- C: character", "- V: nameplates", "- T: reply" }), "with no modifier on the extra bar: bare G interacts, so last target has no key")
  -- the longest modifier name on the extra bar
  lt("keybinds bar1=none bar2=ctrl bar3=alt extra=shift")
  reads(w.body._text, keysPage({ "- Action bar 1: none", "- Action bar 2: Ctrl", "- Action bar 3: Alt", "- Pet/Stance/Totem: Shift + 1 2 3 4 Q E R F" },
    { "- Shift-Z: hide interface", "- Shift-X: sit", "- Shift-C: character", "- Shift-V: nameplates", "- Shift-G: last target", "- Shift-T: reply" }), "with the extra bar on Shift")
  assert(w.body:GetStringHeight() + 176 <= w._height, "the keybindings page fits its window, "..tostring(w.body:GetStringHeight()))
  lt("keybinds bar1=none bar2=ctrl bar3=shift extra=alt")
  w.next:Click()
  assert(w.heading._text == "Game settings")
  reads(w.body._text, {
    "Shows action bars 2 and 3 and turns on:",
    "- Auto-loot", "- Class-coloured nameplates", "- Health and mana numbers", "- Experience bar text", "- Target of target", "- Cooldown numbers", "- Combined bags",
    "- Party power bars", "- Floating combat text", "- Interact key, action targeting and Relaxed Ping",
    "",
    "Not on this client:",          -- real information: two of the settings do not exist here
    "- swing timer",
    "- quest levels in the quest log",
  }, "Game settings")
  w.next:Click()
  assert(w.heading._text == "Quest and vendor helpers")
  reads(w.body._text, {
    'Switched OneForAll to the "LittleTurtle" profile:',
    "- Auto accept and turn in quests", "- Sell junk and repair", "- Loot feed", "- Quest progress on nameplates",
    "- Tooltip at your mouse, hidden at once when you point elsewhere",
    "Your old profile is still in OneForAll.",
  }, "Quest and vendor helpers")
  -- Map marks, in a world without Shortest Path Forever: its page says what it needs, then what it would do
  w.next:Click()
  assert(w.heading._text == "Map marks" and w.progress._text == "Page 6 of 9")
  reads(w.body._text, {
    "|cffffd100Needs Shortest Path and QuestieDB.|r",
    "- Nothing is changed until then.",
    "",
    "One addon draws each kind of mark, so nothing shows twice:",
    "- Town services: Shortest Path",
    "- Flight masters: Shortest Path (map), the game (minimap)",
    "- Quests on the map and minimap: Questie",
    "- Low-level quests are shown too",
    "- Quest progress on nameplates: OneForAll",
    "- Everything else: OneForAll",
  }, "Map marks")
  -- Other addons, in a world that has none of the addons whose questions it answers (and a
  -- OneForAll without the two functions it works through): what was set, and what was not found.
  -- The page with every addon there is in the block for that feature.
  w.next:Click()
  assert(w.heading._text == "Other addons' setup" and w.progress._text == "Page 7 of 9")
  reads(w.body._text, {
    "Set for you in the other addons, so they don't ask:",
    "- Nothing was waiting for an answer.",
    "",
    "Not set:",
    "- OneForAll's setup window: not in this version of it.",
    "- OneForAll's news popup: not in this version of it.",
  }, "Other addons' setup")
  w.next:Click()
  assert(w.heading._text == "Minimap buttons" and w.progress._text == "Page 8 of 9")
  reads(w.body._text, {
    "- The turtle button on the minimap holds the other addons' minimap buttons.",
    "- Left-click it to show or hide them.",
    "- Right-click it to open the options.",
    "- Drag it to move it around the minimap.",
  }, "Minimap buttons")
  w.next:Click()
  assert(w.heading._text == "Party quest sharing" and w.progress._text == "Page 9 of 9" and not w.next._shown)
  reads(w.body._text, {
    "- In a party, accepting a quest shows a Share button. One click offers it to your group.",
    "- Left-click the yellow question mark button to offer the quests for the area you are in.",
    "- Right-click it to switch sharing on or off.",
    "- It is with the other addon buttons, behind the turtle button.",
  }, "Party quest sharing")
  w.back:Click(); assert(w.heading._text == "Minimap buttons" and w.next._shown)
  -- how to undo is said once, on the first page; no page is a paragraph, and none uses a dash as an aside
  eachPage(function(heading, text)
    assert(heading == "LittleTurtle" or not (text:find("switch", 1, true) and text:find("what you had", 1, true)), heading.." explains the undo again")
    assert(text:find("\n- ", 1, true) or begins(text, "- "), heading.." has no list")
    assert(not text:find("\226\128\148", 1, true) and not text:find(" - ", 1, true), heading.." uses a dash as an aside")
    for line in (text.."\n"):gmatch("(.-)\n") do assert(#line <= 120, heading.." has a long line: "..line) end
  end)
  -- the extra bar goes by one name whatever the class (the owner: "stance bar should be Pet/Stance/Totem")
  for _, class in ipairs({ "HUNTER", "SHAMAN", "WARLOCK", "DRUID" }) do
    newWorld(); login("Cy", { class = class })
    local text = helpPage("Keybindings")
    assert(text:find("\n- Pet/Stance/Totem: Alt + 1 2 3 4 Q E R F\n", 1, true) and not text:find("pet bar", 1, true) and not text:find("stance bar", 1, true) and not text:find("totem bar", 1, true), class..": "..text)
  end
  newWorld(); login("Aly", { layout = 2 }); w = intro()

  -- its buttons: Options opens the panel, Close and the title bar's X close it
  assert(opened == 0); w.options:Click(); assert(opened == 1 and not w._shown, "Options opens the panel")
  -- /lt help and the button on the options panel open it again, on its first page
  lt("help"); assert(w._shown and w.heading._text == "LittleTurtle")
  w.close:Click(); assert(not w._shown)
  assert(panel[1].kind == "button"); panel[1].click(); assert(w._shown); w.CloseButton:Click(); assert(not w._shown)
  -- only /lt: the game's own /help is left alone, and /lt setup is no more
  assert(SLASH_LITTLETURTLE1 == "/lt" and SLASH_LITTLETURTLE2 == "/littleturtle" and SLASH_LITTLETURTLE3 == nil and SlashCmdList.HELP == nil and count(SlashCmdList) == 1)
  chat = {}; lt("setup"); assert(not w._shown and said("/lt help - ") and said("/lt restore - ") and said("/lt keybinds - ") and not said("/lt setup"), "an unknown word lists the commands")
  local listed = #chat; chat = {}; lt("commands"); assert(#chat == listed)

  -- how things stand: switched off, waiting for combat, couldn't be applied
  lt("help"); lt("disable layout")
  assert(w.body._text:find("\n- Interface layout: |cff999999Off|r\n", 1, true), "an open window follows what happens")
  w.next:Click()
  reads(w.body._text, { "|cff999999Off. Switch it on in the options.|r", "", 'Switches to the "LittleTurtle" layout in Edit Mode.', "- Your own layouts are still there.",
    "- Frames may sit a little differently on your screen size. Move them in Edit Mode.", "- Reset it with /lt layout." }, "its page while it is off: what it would do")
  w.back:Click()
  combat = true; lt("enable layout")
  assert(w.body._text:find("\n- Interface layout: |cffffd100Waiting for combat|r\n", 1, true))
  w.next:Click(); assert(begins(w.body._text, "|cffffd100Waiting for combat to end.|r\n\nSwitches to the "), w.body._text); w.back:Click()
  -- with the secure button on it, the window can be neither opened nor closed in combat
  chat = {}; w.close:Click(); assert(w._shown and w.status._text:find("closes when it ends", 1, true))
  assert(ns:ShowIntro() == false and said("can't be opened in combat"))
  combat = false; fire("PLAYER_REGEN_ENABLED")
  assert(not w._shown and st("layout").status == "applied", "closed, and applied, when combat ends")
  editModeError = "edit mode exploded"; lt("layout"); editModeError = nil
  lt("help"); assert(w.body._text:find("\n- Interface layout: |cffff4040Failed|r\n", 1, true), "a failed step: a word on the first page")
  w.next:Click(); assert(w.heading._text == "Interface layout" and begins(w.body._text, "|cffff4040Couldn't apply: edit mode exploded.|r\n- /lt layout tries again.\n\nSwitches to the "), "and the reason on its own")
  -- a long reason is cut short on the page (it was in chat in full), and the page still says how to try again
  st("layout").reason = ("the layout could not be read because of this and that "):rep(8)
  lt("help"); w.next:Click()
  local first = w.body._text:match("^(.-)\n")
  assert(#first <= 16 + 160 + 12 and first:find("[^.]%.%.%.|r$") and w.body._text:find("\n- /lt layout tries again.\n\n", 1, true), first)
  assert(ns.Cut("one two three", 100) == "one two three" and ns.Cut("one two three four", 12) == "one two..." and ns.Cut("onetwothreefour", 8) == "onetw...")
  -- party quest sharing: on or off, and how to switch it on again
  tick("LittleTurtle_PartyQuests_enabled", false); lt("help"); assert(w.body._text:find("\n- Party quest sharing: |cff999999Off|r", 1, true))
  reads(helpPage("Party quest sharing"), { "|cff999999Off.|r Right-click the question mark button to switch it on.", "",
    "- In a party, accepting a quest shows a Share button. One click offers it to your group.",
    "- Left-click the yellow question mark button to offer the quests for the area you are in.", "- Right-click it to switch sharing on or off.",
    "- It is with the other addon buttons, behind the turtle button." }, "sharing off")
  -- where the button is follows the collector: on the minimap while that is off
  tick("LittleTurtle_MinimapButtons_enabled", false)
  reads(helpPage("Party quest sharing"), { "|cff999999Off.|r Right-click the question mark button to switch it on.", "",
    "- In a party, accepting a quest shows a Share button. One click offers it to your group.",
    "- Left-click the yellow question mark button to offer the quests for the area you are in.", "- Right-click it to switch sharing on or off.",
    "- It is on the minimap." }, "sharing off, the collector off")
  tick("LittleTurtle_MinimapButtons_enabled", true)
  tick("LittleTurtle_PartyQuests_minimap", false); tick("LittleTurtle_PartyQuests_active", false)
  reads(helpPage("Party quest sharing"), { "|cff999999Off.|r Switch it on in the options.", "", "- The Share button for accepted quests is switched off in the options.",
    "- /lt share offers the quests for the area you are in.", "- The question mark button is hidden. Show it in the options." }, "sharing off, the button hidden, no Share button on accept")
  tick("LittleTurtle_PartyQuests_enabled", true); tick("LittleTurtle_PartyQuests_minimap", true); tick("LittleTurtle_PartyQuests_active", true)
  assert(begins(helpPage("Party quest sharing"), "- In a party, accepting a quest shows a Share button."))

  -- the next login: not by itself again; from /lt help it opens without a Reload button, nothing having changed
  login("Aly"); assert(not intro(), "once per character")
  lt("help"); w = intro()
  assert(w._shown and frames.LittleTurtleIntroReload == nil and w.status._text == "" and w.reload == nil, "no reload offered when none is needed")
  assert(w.body._text:find("Keybindings: |cff40ff40Applied|r", 1, true) and w.body._text:find("Interface layout: |cffff4040Failed|r", 1, true))
  -- without a secure button on it, it opens and closes in combat too
  w.close:Click(); combat = true; lt("help"); assert(w._shown); w.close:Click(); assert(not w._shown); combat = false
  -- a step that wants a reload brings the button
  lt("help"); lt("layout")
  assert(frames.LittleTurtleIntroReload and frames.LittleTurtleIntroReload._shown and w.status._text:find("Reload the interface", 1, true))

  -- only the keybindings on: they want no reload, so none is offered after the first setup either
  newWorld(); LittleTurtleDB = { enabled = { Layout = false, GameSettings = false, OneForAllSetup = false } }
  login("Aly", { layout = 2 }); w = intro()
  assert(w and w._shown and frames.LittleTurtleIntroReload == nil and w.status._text == "")
  assert(w.body._text:find("Keybindings: |cff40ff40Applied|r", 1, true) and w.body._text:find("Game settings: |cff999999Off|r", 1, true))
  assert(bound.Z == "ACTIONBUTTON1" and #world.layouts == 0 and equal(world.cvars, accountDefaults) and me.ofa.profile == "Default")
  -- on a client where the secure button can't be made, the window says to type /reload
  failTemplates["UIPanelButtonTemplate, SecureActionButtonTemplate"] = true
  lt("enable settings")
  assert(frames.LittleTurtleIntroReload == nil and w.status._text == "Type /reload so everything takes effect.")
  -- everything switched off before a character's first login: nothing is applied, nothing opens
  newWorld(); LittleTurtleDB = { enabled = { Layout = false, Keybinds = false, GameSettings = false, OneForAllSetup = false, OtherAddons = false } }
  login("Aly", { layout = 2 }); assert(untouched(2) and not intro() and #chat == 0)
  -- opened by hand there, the first page does not claim a setup that was not made
  assert(begins(helpPage("LittleTurtle"), "LittleTurtle has set up nothing on this character. Switch its parts on or off in Options > AddOns > LittleTurtle.\n- Interface layout: |cff999999Off|r\n"), helpPage("LittleTurtle"))
  assert(begins(helpPage("Quest and vendor helpers"), '|cff999999Off. Switch it on in the options.|r\n\nSwitches OneForAll to the "LittleTurtle" profile:\n'))
  -- a step switched on later, from another character, is applied here at the next login: the
  -- window does not open by itself a second time for that
  newWorld(); LittleTurtleDB = { enabled = { Layout = false } }
  login("Aly", { layout = 2 }); assert(intro()._shown and st("layout") == nil and me.activeLayout == 2)
  login("Bo"); lt("enable layout")
  login("Aly"); assert(st("layout").status == "applied" and me.activeLayout == 3 and said("switched to the 'LittleTurtle' layout") and not intro(), "applied, without the window")
  -- each character gets it once
  newWorld(); login("Aly"); assert(intro()._shown); login("Bo"); assert(intro()._shown); login("Aly"); assert(not intro()); login("Bo"); assert(not intro())

  -- The help window is short because how things work is in the README. What left the window has
  -- to be there: every game setting by the words the data file has for it, and the rest by a
  -- sentence each.
  newWorld(); login("Aly")
  for _, entry in ipairs(ns.gameSettings) do assert(readme:find("\n- "..entry[3].."\n", 1, true), "the README does not list the game setting: "..entry[3]) end
  for _, words in ipairs({
    "it saves every keybinding you have", "Every key the game itself binds by default is put back to its default action",                 -- how the keys are saved and reset
    "Every key LittleTurtle changed goes back to what it had in step 1", "the next apply overwrites it",
    "unbinds `5` to `=`, the keys that flip action bar pages, and the default pet bar keys", "turns self-cast on a modifier key off",
    "those keys drive the pet bar on hunters and warlocks", "`/lt keybinds bar1=none bar2=ctrl bar3=shift extra=alt`",
    "Only what had another value is changed",                                                                                              -- the game settings
    "automatic quest accept and turn-in", "It takes effect after a reload", "`/lt oneforall` puts the profile back to the bundled version",  -- the profile
    '"Town service icons" to All towns', "its flight master, innkeeper and mailbox pins off", "its boat, zeppelin and tram landmarks off",  -- each addon's settings behind Map marks
    "its icons for flight masters, boats, zeppelins and guild members off", "flight masters on",
    "its quest icons on nameplates off, while OneForAll draws its own quest marks there",                                                  -- the nameplates
    "Nothing at all is changed unless Shortest Path Forever and QuestieDB are both loaded",
    "A second character does not set the account's addons again",
    "the game only lets an addon share a quest from a mouse click",                                                                        -- why sharing takes a click
    "Right-click switches sharing on or off", "The button stays, dimmed",                                                                   -- its button
    "The LittleTurtle layout stays in Edit Mode's list", "`/lt layout` puts the layout back to the bundled version",                         -- the layout
    "power bars (mana, rage, energy) on party and raid frames",
  }) do assert(readme:find(words, 1, true), "the README no longer says: "..words) end
  assert(curseforge:find("power bars on party frames", 1, true) and curseforge:find("quest progress on nameplates from OneForAll", 1, true)
    and curseforge:find("Right-click it to switch sharing on or off", 1, true), "the CurseForge description names what players will notice")
  -- no dash as an aside in what players read
  for name, text in pairs({ ["the README"] = readme, ["the CurseForge description"] = curseforge }) do
    assert(not text:find("\226\128\148", 1, true) and not text:find("\226\128\147", 1, true), name.." uses a long dash")
  end
  -- the short lists of the help window stand for real things: a setting that is set, a value of
  -- the profile that is on, a command of the scheme
  local set = {}
  for _, entry in ipairs(ns.gameSettings) do set[entry[1]] = true end
  for _, line in ipairs(ns.gameSettingsHelp) do for i = 2, #line do assert(set[line[i]], line[1].." names a setting that is not set: "..line[i]) end end
  -- the tutorials are not set, and nothing a player reads says they are (the owner, 2026-12-01)
  assert(not set.showTutorials and not set.showNPETutorials and ns.gameSettingsHelp.off == nil, "LittleTurtle no longer manages the tutorials")
  for name, text in pairs({ ["the README"] = readme, ["the CurseForge description"] = curseforge }) do
    assert(not text:lower():find("tutorials off", 1, true) and not text:lower():find("tutorials are off", 1, true), name.." still says that the tutorials are switched off")
  end
  assert(readme:find("Tutorials are left as the game has them", 1, true), "the README says that the tutorials are left alone")
  for _, line in ipairs(ns.oneForAllHelp) do for i = 2, #line do assert(ns.oneForAllProfile.qol[line[i]] == true, line[1].." names a value that is not on in the profile: "..line[i]) end end
  local help = ns.keybindData.help
  for _, entry in ipairs(ns.keybindData.fixed) do assert(not entry[2] or help.commands[entry[2]], "no word for "..tostring(entry[2])) end
  for _, entry in ipairs(ns.keybindData.extraTail) do assert(help.commands[entry[2]], "no word for "..entry[2]) end
  for _, section in ipairs(ns.keybindData.sections) do assert(help.sections[section.key], "no name for "..section.key) end
  assert(help.sections.extra == "Pet/Stance/Totem")
  -- Group loot rolls (Modules\Layout.lua): off the action bars, in a column above the player
  -- frame, by a hook after the game's own GroupLootContainer_Update. Only while the Interface
  -- layout feature is on and the LittleTurtle layout is the one in use. The game keeps the
  -- frames by slot number, with gaps, and stacks them from the bottom centre.
  do
    local function roll() return { ClearAllPoints = function(self) self.anchor = nil end, SetPoint = function(self, ...) self.anchor = { ... } end } end
    local first, third, gameCalls
    local function lootWorld()
      newWorld(); first, third, gameCalls = roll(), roll(), 0
      GroupLootContainer = { rollFrames = { [1] = first, [3] = third } }
      GroupLootContainer_Update = function(container)
        gameCalls = gameCalls + 1
        for index, frame in pairs(container.rollFrames) do
          if frame.SetPoint then frame:ClearAllPoints(); frame:SetPoint("CENTER", container, "BOTTOM", 0, 100 * ((tonumber(index) or 1) - 0.5)) end
        end
      end
    end
    local gameUpdate
    local function atGame(frame) return frame.anchor ~= nil and frame.anchor[1] == "CENTER" and frame.anchor[2] == GroupLootContainer end
    local function moved(frame, slot)
      local a = frame.anchor
      return a ~= nil and a[1] == "BOTTOM" and a[2] == UIParent and a[3] == "TOP" and a[4] == -398 and a[5] == -716 + 100 * (slot - 1)
    end
    identical(ns.layoutLootRolls, { x = -398, y = -716, spacing = 100 }, "the column: over the player frame (TOP -398, -726 in the layout), ten units above it, a hundred apart")
    lootWorld(); gameUpdate = GroupLootContainer_Update; login("Aly")
    assert(GroupLootContainer_Update ~= gameUpdate and atGame(first), "the hook is in at login; until the layout is there the rolls are the game's")
    runTimers()   -- (a frame after the layout was installed)
    assert(moved(first, 1) and moved(third, 3), "after the layout is installed the rolls that are up are moved, each by its slot")
    -- the game places them again (a new roll): moved again, also in combat, where rolls mostly come up
    GroupLootContainer_Update(GroupLootContainer); assert(moved(first, 1) and moved(third, 3), "each time the game places them")
    combat = true; GroupLootContainer_Update(GroupLootContainer); assert(moved(first, 1) and moved(third, 3), "in combat too: they are plain frames")
    -- but LittleTurtle does not call the game's function itself in combat
    local calls = gameCalls; ns.modules.Layout:RefreshLootRolls(); assert(gameCalls == calls, "LittleTurtle's own call waits for combat to end")
    combat = false; fire("PLAYER_REGEN_ENABLED"); assert(gameCalls == calls + 1 and moved(first, 1), "and follows then")
    -- another layout in use: the bars are where the game expects them, and the rolls are the game's
    me.activeLayout = 1; fire("EDIT_MODE_LAYOUTS_UPDATED"); assert(atGame(first) and atGame(third), "another layout: the game's own place")
    me.activeLayout = 3; fire("EDIT_MODE_LAYOUTS_UPDATED"); assert(moved(first, 1) and moved(third, 3), "back on the LittleTurtle layout: moved again")
    -- a LittleTurtle layout the player has changed in Edit Mode is still the LittleTurtle layout
    world.layouts[1].tweaked = true; fire("EDIT_MODE_LAYOUTS_UPDATED"); assert(moved(first, 1), "a layout the player has tweaked: still moved")
    -- a frame that is not what it was, and a slot that is no number: skipped, no error
    GroupLootContainer.rollFrames[2], GroupLootContainer.rollFrames.odd = { ClearAllPoints = function() end }, roll()
    GroupLootContainer_Update(GroupLootContainer); assert(moved(first, 1) and atGame(GroupLootContainer.rollFrames.odd) and #errors == 0, "odd entries are left alone")
    GroupLootContainer.rollFrames[2], GroupLootContainer.rollFrames.odd = nil, nil
    -- switched off: the hook stays and does nothing; the game places them again
    lt("restore layout"); assert(atGame(first) and atGame(third) and not ns.modules.Layout.enabled, "off: the game's own place, at once")
    GroupLootContainer_Update(GroupLootContainer); assert(atGame(first), "and it stays the game's")
    lt("layout"); runTimers(); assert(moved(first, 1) and moved(third, 3), "on again: moved again")
    -- off at login: nothing is hooked
    lootWorld(); gameUpdate = GroupLootContainer_Update; LittleTurtleDB = { enabled = { Layout = false } }; login("Aly")
    assert(GroupLootContainer_Update == gameUpdate and first.anchor == nil, "the feature off: no hook")
    -- a client without the pieces: nothing, and no error
    lootWorld(); GroupLootContainer_Update = nil; login("Aly"); assert(first.anchor == nil and #errors == 0, "no such function on this client")
    lootWorld(); GroupLootContainer.rollFrames = nil; login("Aly"); GroupLootContainer_Update(GroupLootContainer == nil and {} or { rollFrames = {} }); assert(#errors == 0, "no list of frames")
    lootWorld(); local realHook = hooksecurefunc; hooksecurefunc = function() error("hooks are forbidden") end; gameUpdate = GroupLootContainer_Update
    login("Aly"); assert(GroupLootContainer_Update == gameUpdate and first.anchor == nil and #errors == 0, "a hook that is refused")
    hooksecurefunc = realHook
    -- Edit Mode gives nothing back when the rolls come up: left where the game puts them
    lootWorld(); login("Aly"); runTimers(); assert(moved(first, 1)); local realLayouts = C_EditMode.GetLayouts
    C_EditMode.GetLayouts = function() error("not now") end; GroupLootContainer_Update(GroupLootContainer); assert(atGame(first) and #errors == 0, "Edit Mode can't be read: the game's place, no error")
    C_EditMode.GetLayouts = realLayouts
    GroupLootContainer, GroupLootContainer_Update = nil, nil
  end
  say("INTRO OK")
end
''')

# ---------------------------------------------------------------------------------------------
# Map marks: one source per kind of mark. Town marks from Shortest Path Forever; the same marks
# off in the game's minimap tracking, Questie and OneForAll; everything put back by the switch
lua.execute(r'''
do
  local everything = { ShortestPathForever = true, QuestieDB = true, Questie = true }
  -- a new world with these addons installed (all three unless told otherwise)
  local function marksWorld(addons) newWorld(); world.addons = copy(addons or everything) end
  local function store() return LittleTurtleDB.account.mapmarks end
  local function pins() return world.questie.townsfolkConfig end
  local function landmark(key) return realOneForAll.QoL.Get(key) end
  local data = function() return ns.mapMarks end
  -- true while nothing that Map marks manages has been changed, and nothing is recorded
  local function untouchedMarks()
    return (world.spf == nil or equal(world.spf, spfDefaults)) and (world.questie == nil or (equal(pins(), questieDefaults) and world.questie.nameplateEnabled == true))
      and equal(me.tracking, trackingDefaults) and world.ofa.qol.lmFlight == nil and world.ofa.qol.lmTransport == nil
      and world.ofa.qol.lmDungeons == nil and #painted == 0 and trackingSets == 0 and questieRefreshes == 0 and ofaRefreshes == 0 and nameplateHides == 0
      and st("mapmarks") == nil and store() == nil
  end
  -- every target in the data file is in force
  local function marksSet(what)
    what = what or {}
    assert(world.spf.townServices == data().shortestPath.level, "the level is "..tostring(world.spf.townServices))
    for _, kind in ipairs(data().shortestPath.kinds) do assert(world.spf[kind[1]] == kind[2], kind[1].." is "..tostring(world.spf[kind[1]])) end
    if what.tracking ~= false then for _, kind in ipairs(data().tracking) do assert(me.tracking[kind[1]] == kind[2], "tracking "..kind[1].." is "..tostring(me.tracking[kind[1]])) end end
    if what.questie ~= false then for _, pin in ipairs(data().questie) do assert(pins()[pin[1]] == pin[2], "Questie's "..pin[1].." is "..tostring(pins()[pin[1]])) end end
    for _, mark in ipairs(data().oneForAll) do assert(world.ofa.qol[mark[1]] == mark[2], "OneForAll's "..mark[1].." is "..tostring(world.ofa.qol[mark[1]])) end
    -- its dungeon and raid entrances are OpenMap's to switch off: without OpenMap they stay on
    if not world.addons.OpenMap then assert(landmark("lmDungeons") == true, "OneForAll's entrances are off without OpenMap") end
    return true
  end
  local allParts = { shortestpath = { "applied" }, tracking = { "applied" }, questie = { "applied" }, nameplates = { "applied" }, oneforall = { "applied" } }
  local trackingBackup = { TaxiNode = false, Innkeeper = true, Repair = true, Banker = true, Mailbox = true, TrainerClass = true, TrivialQuests = false }
  local spfBackup = { level = "off", switches = { townServiceRepair = false, townServiceBattlemaster = true, townServiceTransmog = true, townServiceStable = true }, settings = { nearbyMapButton = true } }
  local questieBackup = { ["Flight Master"] = true, Innkeeper = true, Mailbox = true, settings = { lowLevelStyle = 1, enableTurnins = true } }

  -- the data file says what the owner decided
  marksWorld(); login("Aly", { wait = false })
  local want = {}
  for _, kind in ipairs(data().shortestPath.kinds) do want[kind[1]] = kind[2] end
  identical(want, { townServiceInnkeeper = true, townServiceRepair = true, townServiceBank = true, townServiceMailbox = true, townServiceAuction = true,
    townServiceClass = true, townServiceProfessions = true, townServiceWeapon = true, townServiceStable = false, townServiceTransmog = false,
    townServiceBattlemaster = false, townServiceFood = false, townServiceAmmunition = false, townServiceBags = false, townServiceReagents = false,
    townServiceBooks = false, townServiceGear = false }, "Shortest Path's kinds")
  assert(data().shortestPath.level == "all")
  want = {}; for _, kind in ipairs(data().tracking) do want[kind[1]] = kind[2] end
  identical(want, { TaxiNode = true, TrivialQuests = true, Innkeeper = false, Repair = false, Banker = false, Mailbox = false, Auctioneer = false, TrainerClass = false, TrainerProfession = false },
    "the game's tracking: flight masters and low-level quests on (the owner, 2026-12-01), what Shortest Path draws off, the rest not listed")
  identical(data().questieSettings, { { "lowLevelStyle", 2, "low-level quests" }, { "enableTurnins", false, "turn-in icons" } },
    "Questie shows low-level quests (the owner, 2026-12-01), and no turn-in icons: the game draws its own (the owner, 2026-12-03)")
  want = {}; for _, pin in ipairs(data().questie) do want[pin[1]] = pin[2] end
  identical(want, { ["Flight Master"] = false, Innkeeper = false, Mailbox = false }, "Questie's pins")
  want = {}; for _, mark in ipairs(data().oneForAll) do want[mark[1]] = mark[2] end
  identical(want, { lmFlight = false, lmTransport = false }, "OneForAll's landmarks")
  -- Questie's quest icons on nameplates, which only go off while OneForAll draws its own (the owner, 2026-12-01)
  identical(data().questieWithOneForAll, { { "nameplateEnabled", false, "quest icons on nameplates", oneForAll = "questMarks" } }, "Questie's nameplate icons, with OneForAll's quest marks")
  -- and the one that only goes off while OpenMap draws the same thing (the owner, 2026-11-30)
  identical(data().oneForAllWithOpenMap, { { "lmDungeons", false, "dungeon and raid entrances", openMap = "icons" } }, "OneForAll's entrances, with OpenMap")

  -- everything there: nothing before the first pass, then all four parts, each with its backup.
  -- The player had made choices on Shortest Path's map filter, which override its switches: two
  -- say the opposite of the bundled kinds and one of an unlisted profession; one agrees; one is
  -- for something LittleTurtle knows nothing about.
  assert(untouchedMarks() and status("mapmarks") == "notyet")
  world.spf.townServiceKinds = { battlemaster = true, food = true, ["profession:755"] = false, innkeeper = true, mystery = false }
  local spfBefore = copy(world.spf)
  runTimers()
  assert(st("mapmarks").status == "applied" and status("mapmarks") == "applied" and st("mapmarks").note == nil and #errors == 0)
  assert(allApplied() and marksSet(), "with the other four features")
  identical(st("mapmarks").parts, allParts, "what each part did")
  -- Shortest Path: every kind as bundled, then the level through its game Setting, so that its one
  -- repaint already has the kinds; the choices that said the opposite are cleared, the others stay
  assert(world.spf.townServices == "all" and world.spf.townServiceRepair == true and world.spf.townServiceBattlemaster == false
    and world.spf.townServiceTransmog == false and world.spf.townServiceStable == false and world.spf.townServiceInnkeeper == true
    and world.spf.townServiceProfessions == true and world.spf.townServiceFood == false)
  identical(world.spf.townServiceKinds, { innkeeper = true, mystery = false }, "the filter choices left")
  assert(world.spf.minimapPins == true and world.spf.mapFlightMasters == true and world.spf.onlyMyProfessions == false, "nothing else of Shortest Path's")
  assert(#painted == 1 and painted[1].townServices == "all" and painted[1].townServiceRepair == true and painted[1].townServiceStable == false
    and painted[1].townServiceKinds.battlemaster == nil, "painted once, with the kinds already written")
  identical(store().shortestpath, { level = "off", switches = spfBackup.switches, kinds = { battlemaster = true, food = true, ["profession:755"] = false }, settings = spfBackup.settings }, "Shortest Path's backup")
  -- the game's tracking, by filter: off for what Shortest Path draws, on for flight masters, the
  -- others and the tracking spell untouched; only what changed was set and saved
  identical(me.tracking, { Erzsuche = true, Banker = false, Mailbox = false, Repair = false, TaxiNode = true, Innkeeper = false, Stablemaster = true,
    Battlemaster = false, TrainerClass = false, TrainerProfession = false, Auctioneer = false, TrivialQuests = true }, "the tracking")
  assert(trackingSets == 7, "only the seven kinds that had another value, got "..trackingSets)
  identical(st("mapmarks").backup, { tracking = trackingBackup }, "the character's backup")
  -- Questie: its three pins, nothing else; told through its own redraw
  local expectedPins = copy(questieDefaults); expectedPins["Flight Master"], expectedPins.Innkeeper, expectedPins.Mailbox = false, false, false
  identical(pins(), expectedPins, "Questie's townsfolk settings")
  assert(questieRefreshes == 1 and questieDrawn.Innkeeper == false and questieDrawn["Flight Master"] == false, "Questie redrew, after the change")
  identical(store().questie, questieBackup, "Questie's backup")
  -- Questie's quest icons on nameplates: off, because the bundled OneForAll profile draws its own
  -- quest marks there; the ones that were up are taken down through Questie's own function. Its
  -- icon on the target frame is another setting, and is left alone.
  assert(world.ofa.qol.questMarks == true and world.questie.nameplateEnabled == false and nameplateHides == 1 and world.questie.nameplateTargetFrameEnabled == true, "Questie's nameplate icons are off")
  identical(store().nameplates, { nameplateEnabled = true }, "their backup")
  assert(LittleTurtleDB.account.ours.mapmarks["qn.nameplateEnabled"] == false, "and they are in the ledger")
  -- OneForAll: its two landmarks off, through its setter, on top of the bundled profile. Its
  -- dungeon and raid entrances are not touched: there is no OpenMap to draw them instead
  assert(me.ofa.profile == "LittleTurtle" and world.ofa.qol.lmFlight == false and world.ofa.qol.lmTransport == false and world.ofa.qol.autoAccept == true and ofaRefreshes == 2)
  assert(world.ofa.qol.lmDungeons == nil and landmark("lmDungeons") == true, "OneForAll's entrances are left alone without OpenMap")
  identical(store().oneforall, { LittleTurtle = { lmFlight = true, lmTransport = true } }, "OneForAll's backup, under the profile in use")
  assert(said("town marks now come from Shortest Path") and not said("Except"))
  identical(LittleTurtleDB.account.mapmarks, plain(LittleTurtleDB.account.mapmarks), "the backup is plain data")

  -- asked for again after changing things by hand: set again, and no backup is touched
  local backups = plain({ account = store(), char = st("mapmarks").backup })
  world.spf.townServices = "important"; world.spf.townServiceRepair = false; world.spf.townServiceKinds.battlemaster = true
  pins()["Flight Master"] = true; me.tracking.TaxiNode = false; me.tracking.Repair = true; world.ofa.qol.lmFlight = true
  world.questie.nameplateEnabled = true
  painted, trackingSets, nameplateHides = {}, 0, 0
  lt("mapmarks")
  assert(marksSet() and world.spf.townServiceKinds.battlemaster == nil and #painted == 1 and trackingSets == 2 and st("mapmarks").status == "applied")
  assert(world.questie.nameplateEnabled == false and nameplateHides == 1, "Questie's nameplate icons are off again")
  assert(world.ofa.qol.lmDungeons == nil, "nor does a second apply touch OneForAll's entrances")
  identical(plain({ account = store(), char = st("mapmarks").backup }), backups, "a second apply does not touch the backups")

  -- a later login sets nothing again: what the player changed by hand stays
  world.spf.townServices = "capitals"; pins().Mailbox = true; me.tracking.Banker = true; world.ofa.qol.lmTransport = true; world.questie.nameplateEnabled = true
  logout(); local kept = plain(LittleTurtleDB)
  login("Aly")
  assert(world.spf.townServices == "capitals" and pins().Mailbox == true and me.tracking.Banker == true and world.ofa.qol.lmTransport == true and world.questie.nameplateEnabled == true, "nothing is set again at a later login")
  assert(#painted == 0 and trackingSets == 0 and questieRefreshes == 0 and ofaRefreshes == 0 and nameplateHides == 0 and #chat == 0 and #errors == 0 and not intro())
  identical(LittleTurtleDB, kept, "the record is as it was")
  world.spf.townServices = "all"; pins().Mailbox = false; me.tracking.Banker = false; world.ofa.qol.lmTransport = false; world.questie.nameplateEnabled = false

  -- switching it off, from its checkbox: every value back, every backup gone
  tick("LittleTurtle_MapMarks_enabled", false)
  identical(world.spf, spfBefore, "Shortest Path as it was, the filter choices included")
  identical(pins(), questieDefaults, "Questie's pins as they were"); assert(questieRefreshes == 1 and questieDrawn.Mailbox == true, "and Questie redrew")
  assert(world.questie.nameplateEnabled == true and nameplateHides == 0, "Questie's nameplate icons are on again; it draws them as nameplates appear, so there is nothing to tell it")
  identical(me.tracking, trackingDefaults, "the tracking as it was")
  assert(landmark("lmFlight") == true and landmark("lmTransport") == true and world.ofa.qol.autoAccept == true, "OneForAll's landmarks are on again")
  assert(#painted == 1 and painted[1].townServices == "off", "Shortest Path repainted")
  assert(st("mapmarks") == nil and store() == nil and status("mapmarks") == "off" and not ns.modules.MapMarks.enabled and ns.db.enabled.MapMarks == false)
  assert(said("drawn as they were before") and #errors == 0 and world.ofa.qol.lmDungeons == nil)
  -- on again: a fresh backup of what is there now
  world.spf.townServices = "capitals"; me.tracking.Repair = false
  tick("LittleTurtle_MapMarks_enabled", true)
  assert(marksSet() and store().shortestpath.level == "capitals" and st("mapmarks").backup.tracking.Repair == nil and st("mapmarks").backup.tracking.Banker == true)
  -- /lt restore, and /lt restore all with the others
  lt("restore mapmarks"); assert(world.spf.townServices == "capitals" and me.tracking.Repair == false and me.tracking.Banker == true and store() == nil and st("mapmarks") == nil)
  lt("mapmarks"); assert(ns.modules.MapMarks.enabled and ns.db.enabled.MapMarks == true and marksSet(), "/lt mapmarks switches it on and applies it")
  lt("restore all")
  assert(world.spf.townServices == "capitals" and pins().Innkeeper == true and me.tracking.Banker == true and me.ofa.profile == "Default" and landmark("lmFlight") == true)
  identical(LittleTurtleDB.account, {}); identical(LittleTurtleDB.chars["Aly-Realm"].features, {})
  assert(world.ofa.profiles.LittleTurtle.qol.lmFlight == true and world.ofa.profiles.LittleTurtle.qol.lmTransport == true, "the stored LittleTurtle profile got its landmarks back too")

  -- Shortest Path Forever missing: nothing is changed anywhere, and the status says why. Not a
  -- failure: it is applied at the first login that has it.
  for _, case in ipairs({
    { addons = { QuestieDB = true, Questie = true }, add = "ShortestPathForever", words = "Needs Shortest Path" },
    { addons = { ShortestPathForever = true, Questie = true }, add = "QuestieDB", words = "Needs QuestieDB" },
  }) do
    marksWorld(case.addons); login("Aly")
    assert(untouchedMarks(), "nothing is changed without "..case.add)
    local kind, words = status("mapmarks"); assert(kind == "needs" and words == case.words, "the status is "..tostring(words))
    assert(allApplied() and #errors == 0 and not said("Map marks"), "the other features apply, and nothing is said in chat")
    assert(intro()._shown and intro().body._text:find("Map marks: |cffffd100"..case.words.."|r", 1, true), "the help window says what it needs")
    -- asked for by hand: still nothing, and chat says why
    chat = {}; lt("mapmarks")
    assert(untouchedMarks() and said((case.words:gsub("^N", "n"))..". Nothing was changed") and status("mapmarks") == "needs")
    chat = {}; lt("disable mapmarks"); lt("enable mapmarks"); assert(untouchedMarks() and said("Nothing was changed"))
    -- in combat it is not left waiting for combat to end either
    combat = true; lt("mapmarks"); assert(status("mapmarks") == "needs"); combat = false
    -- a later login without it: the same
    logout(); login("Aly"); assert(untouchedMarks() and status("mapmarks") == "needs" and #chat == 0 and not intro())
    -- and once it is installed, the next login applies it: without the help window, which this character has seen
    world.addons[case.add] = true
    logout(); login("Aly")
    assert(st("mapmarks").status == "applied" and marksSet() and #errors == 0 and said("town marks now come from Shortest Path") and not intro(), "applied at the first login that has "..case.add)
    identical(st("mapmarks").parts, allParts); identical(store().questie, questieBackup); identical(st("mapmarks").backup, { tracking = trackingBackup })
  end
  marksWorld({ Questie = true }); login("Aly")
  assert(untouchedMarks() and noted("mapmarks") == "Needs Shortest Path and QuestieDB")

  -- Questie missing: the other parts still apply, and its part is noted as left alone
  marksWorld({ ShortestPathForever = true, QuestieDB = true }); login("Aly")
  assert(st("mapmarks").status == "applied" and marksSet({ questie = false }) and #errors == 0 and world.questie == nil)
  identical(st("mapmarks").parts, { shortestpath = { "applied" }, tracking = { "applied" }, questie = { "absent" }, oneforall = { "applied" } }, "no part for its nameplate icons either: that it is not loaded is said once")
  assert(store().questie == nil and store().nameplates == nil and noted("mapmarks") == "Applied (Questie is not loaded)" and said("Except: Questie is not loaded"))
  lt("restore mapmarks"); assert(equal(world.spf, spfDefaults) and equal(me.tracking, trackingDefaults) and store() == nil and #errors == 0)
  -- Questie installed later: its part follows by itself at the next login, with its backup, and
  -- the rest is left as it is. One quiet line in chat; the help window stays shut.
  lt("mapmarks"); world.addons.Questie = true
  logout(); login("Aly")
  assert(marksSet() and st("mapmarks").parts.questie[1] == "applied" and equal(store().questie, questieBackup), "Questie's part is set by itself once Questie is there")
  assert(world.questie.nameplateEnabled == false and nameplateHides == 1 and st("mapmarks").parts.nameplates[1] == "applied" and equal(store().nameplates, { nameplateEnabled = true }), "and so are its nameplate icons")
  assert(questieRefreshes == 1 and #painted == 0 and trackingSets == 0 and ofaRefreshes == 0 and #errors == 0 and not intro(), "only Questie's part")
  assert(#chat == 1 and chat[1]:find("brought up to date: Map marks. /lt help shows the details.", 1, true), tostring(chat[1]))
  assert(noted("mapmarks") == "Applied" and st("mapmarks").note == nil)
  logout(); login("Aly"); assert(#chat == 0 and questieRefreshes == 0, "once")

  -- the game has not loaded its tracking yet: the other parts are applied, and the tracking is
  -- finished when the game announces it
  marksWorld(); login("Aly", { tracking = false })
  assert(st("mapmarks").status == "applied" and marksSet({ tracking = false }) and equal(me.tracking, trackingDefaults) and trackingSets == 0)
  assert(st("mapmarks").parts.tracking[1] == "waiting" and st("mapmarks").backup.tracking == nil and registered.MINIMAP_UPDATE_TRACKING ~= nil)
  assert(noted("mapmarks") == "Applied (the game's minimap tracking follows once the game has loaded it)")
  fire("MINIMAP_UPDATE_TRACKING"); assert(trackingSets == 0 and st("mapmarks").parts.tracking[1] == "waiting", "announced, but still nothing listed")
  -- it waits out combat like everything else
  trackingReady = true; combat = true; trackingInCombat = false
  fire("MINIMAP_UPDATE_TRACKING"); assert(trackingSets == 0 and equal(me.tracking, trackingDefaults), "not set in combat")
  combat = false; chat = {}; fire("PLAYER_REGEN_ENABLED")
  assert(marksSet() and trackingSets == 7 and not trackingInCombat and said("minimap tracking is set now"))
  identical(st("mapmarks").backup, { tracking = trackingBackup }); identical(st("mapmarks").parts, allParts)
  assert(st("mapmarks").note == nil and noted("mapmarks") == "Applied" and registered.MINIMAP_UPDATE_TRACKING == nil, "done, and no longer listening")
  me.tracking.Repair = true; fire("MINIMAP_UPDATE_TRACKING"); assert(me.tracking.Repair == true and trackingSets == 7, "a later announcement sets nothing")
  -- a session that ends before the announcement: the next one keeps waiting for it
  marksWorld(); login("Aly", { tracking = false }); logout()
  login("Aly", { tracking = false })
  assert(#chat == 0 and trackingSets == 0 and #painted == 0 and registered.MINIMAP_UPDATE_TRACKING ~= nil, "nothing is applied again; only the tracking is still waited for")
  trackingReady = true; fire("MINIMAP_UPDATE_TRACKING")
  assert(marksSet() and trackingSets == 7 and equal(st("mapmarks").backup.tracking, trackingBackup) and #painted == 0)
  -- switched off while waiting: nothing to put back for the tracking, and no longer listening
  marksWorld(); login("Aly", { tracking = false })
  lt("restore mapmarks"); assert(registered.MINIMAP_UPDATE_TRACKING == nil and st("mapmarks") == nil and store() == nil and equal(world.spf, spfDefaults))
  trackingReady = true; fire("MINIMAP_UPDATE_TRACKING"); assert(trackingSets == 0 and equal(me.tracking, trackingDefaults))

  -- a second character: its own tracking and its own backup of it; what the account shares is
  -- neither backed up nor set a second time, so what the player made of it since stays
  marksWorld(); login("Aly")
  world.spf.townServices = "important"; pins().Mailbox = true     -- changed by hand after the setup
  logout(); local account = plain(store()); local aly = plain(LittleTurtleDB.chars["Aly-Realm"])
  login("Bo", { class = "HUNTER", wait = false })
  me.tracking.Repair = false; me.tracking.TaxiNode = true; me.tracking.Stablemaster = false   -- this character's own tracking
  runTimers()
  assert(st("mapmarks").status == "applied" and LittleTurtleDB.chars["Bo-Realm"].features.mapmarks ~= LittleTurtleDB.chars["Aly-Realm"].features.mapmarks)
  identical(st("mapmarks").backup, { tracking = { Innkeeper = true, Banker = true, Mailbox = true, TrainerClass = true, TrivialQuests = false } }, "Bo's own tracking backup")
  identical(me.tracking, { Erzsuche = true, Banker = false, Mailbox = false, Repair = false, TaxiNode = true, Innkeeper = false, Stablemaster = false,
    Battlemaster = false, TrainerClass = false, TrainerProfession = false, Auctioneer = false, TrivialQuests = true })
  identical(store(), account, "no second backup of what the account shares")
  identical(LittleTurtleDB.chars["Aly-Realm"], aly, "the first character's record is untouched")
  identical(st("mapmarks").parts, { shortestpath = { "kept" }, tracking = { "applied" }, questie = { "kept" }, nameplates = { "kept" }, oneforall = { "kept" } })
  assert(world.spf.townServices == "important" and pins().Mailbox == true and #painted == 0 and questieRefreshes == 0 and ofaRefreshes == 0 and nameplateHides == 0, "and it is not set again")
  assert(world.ofa.qol.lmFlight == false and world.ofa.qol.lmTransport == false, "the shared OneForAll profile has the landmarks off already")
  logout(); login("Bo"); assert(trackingSets == 0 and #chat == 0, "nothing again at Bo's next login")
  -- switched off from Bo: the account's parts are back at once, and Bo's tracking; Aly's tracking at Aly's next login
  lt("restore mapmarks")
  assert(world.spf.townServices == "off" and equal(world.spf, spfDefaults) and equal(pins(), questieDefaults) and landmark("lmFlight") == true and landmark("lmTransport") == true)
  assert(me.tracking.Repair == false and me.tracking.TaxiNode == true and me.tracking.Stablemaster == false and me.tracking.Innkeeper == true and me.tracking.Banker == true
    and me.tracking.Mailbox == true and me.tracking.TrainerClass == true, "Bo's tracking is Bo's again")
  assert(store() == nil and st("mapmarks") == nil and LittleTurtleDB.chars["Aly-Realm"].features.mapmarks ~= nil)
  logout(); login("Aly")
  identical(me.tracking, trackingDefaults, "Aly's tracking is put back at Aly's next login")
  assert(st("mapmarks") == nil and store() == nil and equal(world.spf, spfDefaults) and #painted == 0 and questieRefreshes == 0 and #errors == 0, "and nothing else is touched then")
  logout(); login("Aly"); assert(#chat == 0)

  -- LittleTurtle's own OneForAll feature replaces OneForAll's live settings with a profile, which
  -- would switch the two landmarks back on. While Map marks is on they are set again, and what a
  -- profile had before is saved under that profile's name. Here the player had already switched
  -- OneForAll's flight masters off before LittleTurtle.
  marksWorld(); world.ofa.profiles.Default.qol.lmFlight = false
  login("Aly")
  assert(me.ofa.profile == "LittleTurtle" and marksSet())
  identical(store().oneforall, { LittleTurtle = { lmFlight = true, lmTransport = true } }, "the bundled profile's own values")
  assert(world.ofa.profiles.Default.qol.lmFlight == false and world.ofa.profiles.Default.qol.lmTransport == nil, "the profile from before LittleTurtle is as it was")
  ofaRefreshes = 0; lt("oneforall")
  assert(world.ofa.qol.lmFlight == false and world.ofa.qol.lmTransport == false and world.ofa.qol.autoAccept == true and ofaRefreshes == 2, "/lt oneforall leaves the two landmarks off")
  assert(world.ofa.qol.lmDungeons == nil, "and OneForAll's entrances alone: without OpenMap they are the profile's")
  identical(store().oneforall, { LittleTurtle = { lmFlight = true, lmTransport = true } }, "and their backup alone")
  assert(st("mapmarks").parts.oneforall[1] == "applied" and st("oneforall").status == "applied" and #errors == 0)
  -- Quest and vendor helpers switched off: back on the earlier profile, where the landmarks go off as
  -- well; only the one that was on there is saved
  lt("restore oneforall")
  assert(me.ofa.profile == "Default" and world.ofa.qol.lmFlight == false and world.ofa.qol.lmTransport == false and world.ofa.qol.autoAccept == false)
  identical(store().oneforall, { LittleTurtle = { lmFlight = true, lmTransport = true }, Default = { lmTransport = true } })
  -- Map marks off: both profiles get back what they had. The earlier profile: flight masters off, as the player had them
  lt("restore mapmarks")
  assert(world.ofa.qol.lmFlight == false and landmark("lmTransport") == true and store() == nil and world.ofa.qol.lmDungeons == nil)
  assert(world.ofa.profiles.LittleTurtle.qol.lmFlight == true and world.ofa.profiles.LittleTurtle.qol.lmTransport == true, "the stored LittleTurtle profile too")
  -- with Map marks off, /lt oneforall is not followed by anything
  ofaRefreshes = 0; lt("oneforall"); assert(world.ofa.qol.lmFlight == nil and world.ofa.qol.lmTransport == nil and ofaRefreshes == 0 and store() == nil)
  -- Map marks first, OneForAll's profile later: the same, in the other order
  marksWorld(); LittleTurtleDB = { enabled = { OneForAllSetup = false } }
  login("Aly"); assert(me.ofa.profile == "Default" and marksSet()); identical(store().oneforall, { Default = { lmFlight = true, lmTransport = true } })
  lt("enable oneforall"); assert(me.ofa.profile == "LittleTurtle" and marksSet())
  identical(store().oneforall, { Default = { lmFlight = true, lmTransport = true }, LittleTurtle = { lmFlight = true, lmTransport = true } })
  lt("restore mapmarks"); assert(landmark("lmFlight") == true and landmark("lmTransport") == true and world.ofa.profiles.Default.qol.lmFlight == true and world.ofa.profiles.Default.qol.lmTransport == true)
  lt("restore oneforall"); assert(me.ofa.profile == "Default" and landmark("lmFlight") == true and landmark("lmTransport") == true, "back on the first profile with its landmarks on")

  -- Questie's quest icons on nameplates ------------------------------------------------------------
  -- OneForAll and Questie both mark quest mobs on their nameplates. Questie's go off while
  -- OneForAll draws its own (the owner, 2026-12-01); the first test above has the plain case.
  -- OneForAll's quest marks off (here: its own defaults, LittleTurtle's profile not in use):
  -- Questie's are left alone, so that nameplates are not left without quest marks.
  local noProfile = { enabled = { OneForAllSetup = false } }
  local function qn() return LittleTurtleDB.account.ours.mapmarks["qn.nameplateEnabled"] end
  marksWorld(); LittleTurtleDB = copy(noProfile); login("Aly")
  assert(world.ofa.qol.questMarks == nil and world.questie.nameplateEnabled == true and nameplateHides == 0 and marksSet(), "Questie's nameplate icons are not touched")
  identical(store().nameplates, {}, "the part is set, with nothing to put back"); assert(qn() == nil and st("mapmarks").parts.nameplates[1] == "applied" and st("mapmarks").note == nil)
  -- the player switches OneForAll's quest marks on in OneForAll: at the next login Questie's go
  -- off by themselves, with one line in chat
  world.ofa.qol.questMarks = true; logout(); login("Aly")
  assert(world.questie.nameplateEnabled == false and nameplateHides == 1 and qn() == false, "Questie's follow OneForAll's")
  identical(store().nameplates, { nameplateEnabled = true })
  assert(#chat == 1 and chat[1]:find("brought up to date: Map marks. /lt help shows the details.", 1, true) and not intro() and #painted == 0 and questieRefreshes == 0, tostring(chat[1]))
  logout(); login("Aly"); assert(#chat == 0 and nameplateHides == 0, "once")
  -- and off again: Questie gets its icons back
  world.ofa.qol.questMarks = false; logout(); login("Aly")
  assert(world.questie.nameplateEnabled == true and nameplateHides == 0 and qn() == nil, "nameplates are not left without quest marks")
  identical(store().nameplates, {}, "and the backup has done its job")
  assert(#chat == 1 and chat[1]:find("brought up to date: Map marks.", 1, true), tostring(chat[1]))
  logout(); login("Aly"); assert(#chat == 0)
  -- a player who had switched Questie's nameplate icons off before LittleTurtle: nothing to save,
  -- nothing to put back, and they stay off when OneForAll's go
  marksWorld(); login("Aly", { wait = false }); world.questie.nameplateEnabled = false; runTimers()
  identical(store().nameplates, {}); assert(qn() == false and nameplateHides == 0)
  world.ofa.qol.questMarks = false; logout(); login("Aly"); assert(world.questie.nameplateEnabled == false and qn() == nil, "they were off before LittleTurtle")
  lt("restore mapmarks"); assert(world.questie.nameplateEnabled == false and store() == nil)
  -- switched back on in Questie by hand after the setup: left alone at a later look, taken as
  -- the player's choice, and set again only when asked
  marksWorld(); login("Aly"); world.questie.nameplateEnabled = true
  world.addons.OpenMap = true; logout(); login("Aly")   -- (OpenMap arrives, so the feature is looked at again)
  assert(world.questie.nameplateEnabled == true and nameplateHides == 0 and LittleTurtleDB.account.theirs.mapmarks["qn.nameplateEnabled"] == true and qn() == nil, "the player's choice stays")
  assert(helpPage("Map marks"):find("\n- Quest progress on nameplates: OneForAll and Questie\n", 1, true) and helpPage("Map marks"):find("\n\nLeft as you have it:\n- Your changes in Questie.", 1, true),
    "and the help page says who draws them now, and that it was left: "..helpPage("Map marks"))
  lt("mapmarks"); assert(world.questie.nameplateEnabled == false and nameplateHides == 1 and LittleTurtleDB.account.theirs == nil and qn() == false, "/lt mapmarks sets it again")
  identical(store().nameplates, { nameplateEnabled = true }, "the backup is still the value from before LittleTurtle")
  -- LittleTurtle's OneForAll feature switches profiles, and with them who draws the quest marks:
  -- Questie's icons follow at once. Back on the earlier profile, whose quest marks are off, they
  -- are on again; with LittleTurtle's profile they go off again.
  marksWorld(); login("Aly"); nameplateHides = 0
  lt("restore oneforall")
  assert(me.ofa.profile == "Default" and world.ofa.qol.questMarks == nil and world.questie.nameplateEnabled == true and qn() == nil, "back on a profile without quest marks: Questie draws them")
  identical(store().nameplates, {}); assert(st("mapmarks").parts.nameplates[1] == "applied" and #errors == 0)
  lt("enable oneforall")
  assert(me.ofa.profile == "LittleTurtle" and world.questie.nameplateEnabled == false and nameplateHides == 1 and qn() == false and equal(store().nameplates, { nameplateEnabled = true }), "and with the bundled profile they are OneForAll's again")
  -- (a choice made in Questie in between is not overruled by a profile switch)
  world.questie.nameplateEnabled = true; lt("oneforall"); assert(world.questie.nameplateEnabled == true, "judged, not forced")
  lt("mapmarks"); assert(world.questie.nameplateEnabled == false)
  -- with Map marks off, a profile switch touches nothing of Questie's
  lt("restore mapmarks"); assert(world.questie.nameplateEnabled == true); lt("restore oneforall"); lt("enable oneforall"); assert(world.questie.nameplateEnabled == true and store() == nil)
  -- a second character whose OneForAll draws no quest marks (it is on another profile): Questie's
  -- setting is one for the account, so its icons come back for everyone. The first character then
  -- has both until it is looked at again; /lt mapmarks settles it there. Not handled further.
  marksWorld(); login("Aly"); login("Bo"); logout()
  world.ofa.profiles.Plain = { qol = {} }; me.ofa.profile = "Plain"   -- picked in OneForAll's own settings
  login("Bo")
  assert(me.ofa.profile == "Plain" and world.ofa.qol.questMarks == nil and world.questie.nameplateEnabled == true and qn() == nil and st("mapmarks").status == "applied", "given back where OneForAll draws none")
  assert(#chat == 1 and chat[1]:find("brought up to date: Map marks.", 1, true), tostring(chat[1]))
  logout(); login("Aly"); assert(world.ofa.qol.questMarks == true and world.questie.nameplateEnabled == true and #chat == 0, "the first character is not looked at again for that")
  lt("mapmarks"); assert(world.questie.nameplateEnabled == false)
  -- Questie's own function for taking its icons down is not a public one. Without it, or when it
  -- raises an error, the setting is written all the same, nothing is reported as LittleTurtle's
  -- error, and no reload is asked for: Questie reads the setting each time a nameplate appears.
  local function plates(prepare)
    marksWorld(); LittleTurtleDB = { enabled = { Layout = false, Keybinds = false, GameSettings = false, OneForAllSetup = false } }
    world.ofa.profiles.Default.qol.questMarks = true   -- the player's own OneForAll draws quest marks
    login("Aly", { wait = false }); prepare(); runTimers()
    assert(st("mapmarks").status == "applied" and st("mapmarks").parts.nameplates[1] == "applied" and world.questie.nameplateEnabled == false and #errors == 0 and marksSet(), "set all the same")
    return ns.reloadNeeded
  end
  assert(plates(function() end) == false and nameplateHides == 1, "told through Questie's own function")
  assert(plates(function() local real = QuestieLoader.ImportModule; QuestieLoader.ImportModule = function(self, name) if name == "QuestieNameplate" then return { private = {} } end return real(self, name) end end) == false and nameplateHides == 0, "a Questie without the function")
  assert(plates(function() local real = QuestieLoader.ImportModule; QuestieLoader.ImportModule = function(self, name) if name == "QuestieNameplate" then error("no such module") end return real(self, name) end end) == false and nameplateHides == 0, "a loader that raises an error")
  assert(plates(function() nameplateError = "nameplates exploded" end) == false and nameplateHides == 0, "the function raises an error: trapped")
  assert(plates(function() Questie.started = nil end) == true and nameplateHides == 1, "(a Questie that is still starting asks for a reload for its pins, not for this)")
  -- a Questie whose setting can't be written: that part fails by itself, and the rest is applied
  marksWorld(); login("Aly", { wait = false })
  local realQuestie = Questie.db.profile
  Questie.db.profile = setmetatable({}, { __index = realQuestie, __newindex = function(_, key, value) if key ~= "nameplateEnabled" then realQuestie[key] = value return end error("questie's "..key.." is read only") end })
  runTimers(); Questie.db.profile = realQuestie
  assert(#errors == 1 and st("mapmarks").status == "applied" and marksSet() and world.questie.nameplateEnabled == true and qn() == nil, "the other parts are applied, and the icons are not claimed")
  identical(st("mapmarks").parts.nameplates, { "failed", "questie's nameplateEnabled is read only" })
  assert(noted("mapmarks") == "Applied (Questie's nameplate icons couldn't be set: questie's nameplateEnabled is read only)")
  lt("mapmarks"); assert(world.questie.nameplateEnabled == false and st("mapmarks").note == nil and equal(store().nameplates, { nameplateEnabled = true }), "/lt mapmarks tries again")
  -- a Questie that has no such setting (it reads as off): nothing is written
  marksWorld(); world.questie = { townsfolkConfig = copy(questieDefaults) }; login("Aly")
  assert(world.questie.nameplateEnabled == nil and nameplateHides == 0 and equal(store().nameplates, {}) and st("mapmarks").status == "applied" and #errors == 0)
  -- OneForAll without its getter: its saved settings say whether it draws quest marks
  marksWorld(); login("Aly", { wait = false }); OneForAll = {}; runTimers()
  assert(world.questie.nameplateEnabled == false and st("mapmarks").status == "applied", "read from OneForAll's saved settings")
  -- OneForAll not there at all: Questie's icons are left alone
  marksWorld(); login("Aly", { noOneForAll = true })
  assert(st("mapmarks").status == "applied" and world.questie.nameplateEnabled == true and nameplateHides == 0 and #errors == 0)

  -- a client without (some of) the game's tracking functions: that part is skipped, without an error
  for _, broken in ipairs({
    function() C_Minimap = nil end,
    function() C_Minimap = { GetNumTrackingTypes = realMinimap.GetNumTrackingTypes, GetTrackingInfo = realMinimap.GetTrackingInfo, GetTrackingFilter = realMinimap.GetTrackingFilter } end,
    function() C_Minimap = { SetTracking = realMinimap.SetTracking } end,
    function() Enum.MinimapTrackingFilter = nil end,
  }) do
    marksWorld(); broken(); login("Aly")
    assert(st("mapmarks").status == "applied" and marksSet({ tracking = false }) and #errors == 0 and equal(me.tracking, trackingDefaults) and trackingSets == 0)
    assert(st("mapmarks").parts.tracking[1] == "absent" and st("mapmarks").backup.tracking == nil and registered.MINIMAP_UPDATE_TRACKING == nil)
    assert(noted("mapmarks") == "Applied (this client has no minimap tracking that can be set)")
    lt("restore mapmarks"); assert(st("mapmarks") == nil and store() == nil and equal(world.spf, spfDefaults) and #errors == 0)
  end
  -- a client that lacks one kind: the others are set, and the remark names it
  marksWorld(); Enum.MinimapTrackingFilter.Mailbox = nil; login("Aly")
  assert(me.tracking.Mailbox == true and me.tracking.Banker == false and me.tracking.TaxiNode == true and trackingSets == 6 and #errors == 0)
  assert(noted("mapmarks") == "Applied (the game's minimap tracking, not on this client: mailboxes)" and st("mapmarks").backup.tracking.Mailbox == nil)
  -- a function that raises an error is trapped where it is called
  marksWorld(); C_Minimap = { GetNumTrackingTypes = realMinimap.GetNumTrackingTypes, GetTrackingInfo = realMinimap.GetTrackingInfo,
    GetTrackingFilter = realMinimap.GetTrackingFilter, SetTracking = function() error("tracking is locked") end }
  login("Aly"); assert(st("mapmarks").status == "applied" and #errors == 0 and equal(me.tracking, trackingDefaults) and st("mapmarks").backup.tracking ~= nil and next(st("mapmarks").backup.tracking) == nil)

  -- an error in one part is reported and recorded, and the other parts still apply
  -- (here Questie's settings can be read but not written)
  marksWorld(); login("Aly", { wait = false })
  local realProfile = Questie.db.profile
  Questie.db.profile = { townsfolkConfig = setmetatable({}, { __index = realProfile.townsfolkConfig, __newindex = function() error("questie is read only") end }) }
  runTimers()
  assert(#errors == 1 and errors[1]:find("questie is read only", 1, true) and st("mapmarks").status == "applied" and marksSet({ questie = false }) and equal(pins(), questieDefaults))
  identical(st("mapmarks").parts.questie, { "failed", "questie is read only" })
  assert(noted("mapmarks") == "Applied (Questie couldn't be set: questie is read only)" and said("Except: Questie couldn't be set") and allApplied())
  Questie.db.profile = realProfile; lt("mapmarks")
  assert(marksSet() and st("mapmarks").note == nil and equal(store().questie, questieBackup), "/lt mapmarks tries again")
  -- but when Shortest Path's own part fails, the others are left alone, because there would be no
  -- replacement, and what it had already changed in Shortest Path is put back
  marksWorld(); login("Aly", { wait = false })
  local exploded = false
  ShortestPathForeverDB = setmetatable({}, { __index = world.spf, __newindex = function(_, k, v)
    if k == "townServiceBattlemaster" and not exploded then exploded = true error("shortest path exploded") end
    world.spf[k] = v
  end })
  runTimers()
  assert(exploded and #errors == 1 and st("mapmarks").status == "failed", "the error is reported and recorded")
  assert(st("mapmarks").reason == "Shortest Path's town marks couldn't be switched on (shortest path exploded), so the other marks were left as they are")
  assert(equal(world.spf, spfDefaults) and equal(pins(), questieDefaults) and equal(me.tracking, trackingDefaults) and world.ofa.qol.lmFlight == nil
    and store() == nil and #painted == 0 and trackingSets == 0, "nothing is left changed")
  for _, key in ipairs(featureKeys) do assert(st(key).status == "applied", key.." still applied") end
  logout(); login("Aly"); assert(st("mapmarks").status == "failed" and world.spf.townServices == "off" and #errors == 0, "not tried again by itself")
  lt("mapmarks"); assert(st("mapmarks").status == "applied" and marksSet())
  -- the same failure when it is applied again: the layer that is on stays on, and the backup stays
  local full = plain(store()); world.spf.townServiceBattlemaster = true; exploded = false
  ShortestPathForeverDB = setmetatable({}, getmetatable(ShortestPathForeverDB) or { __index = world.spf, __newindex = function(_, k, v)
    if k == "townServiceBattlemaster" and not exploded then exploded = true error("shortest path exploded") end
    world.spf[k] = v
  end })
  lt("mapmarks")
  assert(exploded and st("mapmarks").status == "failed" and world.spf.townServices == "all" and world.spf.townServiceRepair == true, "the town marks are still on")
  identical(store(), full, "and nothing of the backup is lost")
  lt("mapmarks"); assert(st("mapmarks").status == "applied" and marksSet())
  lt("restore mapmarks"); assert(equal(world.spf, spfDefaults) and equal(me.tracking, trackingDefaults) and equal(pins(), questieDefaults) and store() == nil)

  -- combat: nothing is set or put back until it ends
  marksWorld(); login("Aly", { combat = true })
  assert(untouchedMarks() and status("mapmarks") == "waiting")
  combat = false; fire("PLAYER_REGEN_ENABLED"); assert(marksSet() and st("mapmarks").status == "applied" and world.questie.nameplateEnabled == false and not nameplatesInCombat)
  combat = true; chat = {}; trackingSets, painted = 0, {}
  lt("disable mapmarks"); assert(marksSet() and trackingSets == 0 and #painted == 0 and st("mapmarks") ~= nil and status("mapmarks") == "waiting" and said("put back when combat ends"))
  combat = false; fire("PLAYER_REGEN_ENABLED"); assert(st("mapmarks") == nil and equal(world.spf, spfDefaults) and equal(me.tracking, trackingDefaults) and equal(pins(), questieDefaults))

  -- putting back when an addon is gone: reported, that part's backup kept, the rest put back
  marksWorld(); login("Aly"); world.addons.Questie = nil
  logout(); login("Aly"); chat = {}
  lt("restore mapmarks")
  assert(st("mapmarks").restoreError == "these could not be set back: Questie's nameplate icons (it is not loaded), Questie (it is not loaded)" and said("couldn't put back what was there before"))
  assert(equal(world.spf, spfDefaults) and equal(me.tracking, trackingDefaults) and landmark("lmFlight") == true and pins().Innkeeper == false and world.questie.nameplateEnabled == false, "the other three are back")
  identical(store(), { questie = questieBackup, nameplates = { nameplateEnabled = true } }, "only Questie's two backups are kept")
  world.addons.Questie = true; logout(); login("Aly"); assert(pins().Innkeeper == false and world.questie.nameplateEnabled == false and st("mapmarks").restoreError, "not tried again by itself")
  lt("restore mapmarks"); assert(equal(pins(), questieDefaults) and world.questie.nameplateEnabled == true and store() == nil and st("mapmarks") == nil, "/lt restore tries again")

  -- when an addon can't be told, the change shows after a reload, and the help window offers one.
  -- Only Map marks is on here; nothing else asks for a reload.
  local function only(prepare)
    marksWorld(); LittleTurtleDB = { enabled = { Layout = false, Keybinds = false, GameSettings = false, OneForAllSetup = false } }
    if prepare then prepare() end
    login("Aly")
    assert(st("mapmarks").status == "applied" and marksSet() and #errors == 0, "applied all the same")
    return ns.reloadNeeded
  end
  assert(only() == false and intro()._shown and frames.LittleTurtleIntroReload == nil and intro().status._text == "", "everything was told: no reload")
  assert(only(function() spfSetting = false end) == true and #painted == 0 and frames.LittleTurtleIntroReload._shown, "Shortest Path's level is not a game Setting: written into its table")
  assert(only(function() questieStarted = nil end) == true and questieRefreshes == 0, "Questie has not finished starting: it is not called")
  assert(only(function() questieError = "questie exploded" end) == true and questieRefreshes == 0, "Questie's redraw fails: trapped, and not LittleTurtle's error")
  assert(only() == false); QuestieLoader = nil; lt("restore mapmarks"); assert(ns.reloadNeeded == true and equal(pins(), questieDefaults), "no way to reach Questie's redraw")
  -- a level that is already "all" with kinds that are not: the kinds are written, but the level's callback may not run
  assert(only(function() world.spf = { townServices = "all" } end) == true and #painted == 0 and store().shortestpath.level == nil)
  -- a OneForAll without its setter: its saved settings are written instead
  assert(only() == false); lt("restore mapmarks"); ns.reloadNeeded, ofaRefreshes = false, 0; OneForAll = {}
  lt("mapmarks"); assert(marksSet() and ofaRefreshes == 0 and ns.reloadNeeded == true and equal(store().oneforall, { Default = { lmFlight = true, lmTransport = true } }))

  -- the help window: who draws what, in one list. What each addon is set to for it is in the
  -- README, not here. Under the list only what carries information: what could not be set, and
  -- what was left as the player has it.
  -- the page without OpenMap, with these lines after its list; plainOrder: Questie's icons are not raised (and it
  -- is not there, or its turn-in icons are not set); turnIns: they are on still. This client has no quest
  -- markers of its own (questPOI), so nothing draws the turn-ins once Questie's are off.
  local function marksPage(extra, plainOrder, turnIns)
    local lines = { "One addon draws each kind of mark, so nothing shows twice:", "- Town services: Shortest Path", "- Nearby services: the tab on the map's right side",
      "- Flight masters: Shortest Path (map), the game (minimap)", "- Quests on the map and minimap: Questie", "- Quests draw on top of other marks", "- Low-level quests are shown too", "- Quest progress on nameplates: OneForAll", "- Everything else: OneForAll" }
    if plainOrder then table.remove(lines, 6) end
    if not (plainOrder or turnIns) then lines[5] = "- Quests: Questie (givers, objectives). Turn-ins are off" end
    for _, line in ipairs(extra or {}) do lines[#lines + 1] = line end
    return lines
  end
  marksWorld(); login("Aly")
  local w = intro(); assert(w.body._text:find("\n- Map marks: |cff40ff40Applied|r\n", 1, true), "on the first page")
  for _ = 1, 5 do w.next:Click() end
  assert(w.heading._text == "Map marks" and w.progress._text == "Page 6 of 9")
  reads(w.body._text, marksPage(), "Map marks, applied")
  lt("restore mapmarks"); assert(begins(w.body._text, "|cff999999Off. Switch it on in the options.|r\n\nOne addon draws each kind of mark"), "the open page follows the switch")
  -- who draws the quest marks on nameplates is said as it is: OneForAll, Questie, or both
  lt("mapmarks"); world.questie.nameplateEnabled = true
  assert(helpPage("Map marks"):find("\n- Quest progress on nameplates: OneForAll and Questie\n", 1, true), "the player switched Questie's back on")
  world.ofa.qol.questMarks = false; assert(helpPage("Map marks"):find("\n- Quest progress on nameplates: Questie\n", 1, true), "and OneForAll's off")
  world.questie.nameplateEnabled = false; assert(not helpPage("Map marks"):find("nameplates", 1, true), "nobody: no line for them")
  -- a part that was skipped, and one that is waiting, say so under the list
  marksWorld({ ShortestPathForever = true, QuestieDB = true }); login("Aly", { tracking = false })
  w = intro(); for _ = 1, 5 do w.next:Click() end
  reads(w.body._text, marksPage({ "", "Not set:", "- Minimap tracking: waiting for the game to load it.", "- Questie: not loaded." }, true), "Questie missing, the tracking not loaded yet")
  trackingReady = true; fire("MINIMAP_UPDATE_TRACKING")
  reads(w.body._text, marksPage({ "", "Not set:", "- Questie: not loaded." }, true), "the page follows when the tracking is done")
  -- a kind of tracking this client lacks, a client without any, and a part that failed (its reason cut short)
  marksWorld(); Enum.MinimapTrackingFilter.Mailbox = nil; login("Aly")
  reads(helpPage("Map marks"), marksPage({ "", "Not set:", "- Minimap tracking: not on this client: mailboxes." }), "a kind this client does not have")
  marksWorld(); C_Minimap = nil; login("Aly")
  reads(helpPage("Map marks"), marksPage({ "", "Not set:", "- Minimap tracking: this client has none that can be set." }), "a client without the tracking functions")
  marksWorld(); login("Aly", { wait = false })
  local realPins = Questie.db.profile.townsfolkConfig
  Questie.db.profile.townsfolkConfig = setmetatable({}, { __index = realPins, __newindex = function() error("questie is read only, and that is the long and the short of it") end })
  runTimers(); Questie.db.profile.townsfolkConfig = realPins
  reads(helpPage("Map marks"), marksPage({ "", "Not set:", "- Questie: failed (questie is read only, and that...).", "- /lt mapmarks tries again." }, false, true), "a part that failed")
  -- Shortest Path switched off in the addon list after the setup: the page says why the town marks are gone
  marksWorld(); login("Aly"); logout(); world.addons.ShortestPathForever = nil; login("Aly")
  local missing = marksPage(); table.remove(missing, 3)   -- (and its button is not on the map either: nothing to say about the tab)
  table.insert(missing, 1, "|cffffd100The town marks are missing: this needs Shortest Path.|r"); table.insert(missing, 2, "- Enable it again, or switch Map marks off."); table.insert(missing, 3, "")
  assert(status("mapmarks") == "applied"); reads(helpPage("Map marks"), missing, "Shortest Path gone after the setup")
  assert(helpPage("LittleTurtle"):find("\n- Map marks: |cff40ff40Applied|r\n", 1, true))

  -- OpenMap ---------------------------------------------------------------------------------------
  -- It is there for the seamless map. Its own icons for what the other addons draw go off, which
  -- for flight masters, boats and zeppelins is also what keeps Shortest Path's pins on the map.
  -- Two things are the other way round (the owner, 2026-11-30): its dungeon and raid entrances
  -- are enforced on, and OneForAll's go off for them; and unexplored areas are hidden, as the
  -- bundled OneForAll profile has them.
  -- Everything above ran without OpenMap: the feature is as it was then, with no part for it,
  -- and OneForAll's entrances never touched.
  local withOpenMap = { ShortestPathForever = true, QuestieDB = true, Questie = true, OpenMap = true }
  local onlyMarks = { enabled = { Layout = false, Keybinds = false, GameSettings = false, OneForAllSetup = false } }
  local function icons() return world.openmap.worldmap end
  -- every target of OpenMap's part is in force, and OneForAll's entrances are off for OpenMap's
  -- (`mapOff`: OpenMap's map is switched off in its own options, so OneForAll's are not touched)
  local function iconsSet(mapOff)
    for _, icon in ipairs(data().openMap) do assert(icons()[icon[1]] == icon[2], "OpenMap's "..icon[1].." is "..tostring(icons()[icon[1]])) end
    for _, mark in ipairs(data().oneForAllWithOpenMap) do
      local expected = mark[2]; if mapOff then expected = nil end
      assert(world.ofa.qol[mark[1]] == expected, "OneForAll's "..mark[1].." is "..tostring(world.ofa.qol[mark[1]]))
    end
    return true
  end
  local fiveParts = copy(allParts); fiveParts.openmap = { "applied" }
  -- its entrances are on already when it is first installed, so they are not in the backup
  local openMapBackup = omb{ flight = true, boats = true, zeppelins = true, guild = true, unexplored = "show" }
  local landmarksBackup = { lmFlight = true, lmTransport = true, lmDungeons = true }
  want = {}; for _, icon in ipairs(data().openMap) do want[icon[1]] = icon[2] end
  identical(want, { flight = false, boats = false, zeppelins = false, guild = false, icons = true, unexplored = "hide",
    -- the owner's own settings, for everyone (2026-12-02)
    playerArrowOnTop = true, allQuests = false, updateNotice = false, pinsShareGroup = true, pinsGroupAdd = true, coords = false, zoomHidePins = true,
    moveFade = 0.8, soften = true, reopenView = "zoom", explore = true, minimapButton = true, chart = true }, "OpenMap's settings")
  local function owners(t) for k in pairs(openMapOwners) do t[k] = want[k] end return t end   -- t with those thirteen as they are set

  -- the first login: its targets are set, each saved first; OpenMap is told through its own
  -- refresh, so no reload is wanted. The player had already switched its zeppelins off.
  marksWorld(withOpenMap); LittleTurtleDB = copy(onlyMarks)
  login("Aly", { wait = false })
  assert(untouchedMarks() and equal(icons(), openMapDefaults) and openMapRefreshes == 0, "nothing before the first pass")
  icons().zeppelins = false
  local openMapBefore = copy(icons())
  runTimers()
  assert(st("mapmarks").status == "applied" and noted("mapmarks") == "Applied" and st("mapmarks").note == nil and #errors == 0)
  assert(marksSet() and iconsSet(), "every target, OpenMap's among them")
  identical(st("mapmarks").parts, fiveParts, "what each part did")
  -- its entrances end on, unexplored areas hidden; the backup holds only what had another value,
  -- and the text "show" as it was, not a boolean
  assert(icons().icons == true and icons().unexplored == "hide")
  identical(store().openmap, omb{ flight = true, boats = true, guild = true, unexplored = "show" }, "OpenMap's backup: only what had another value")
  local expectedIcons = copy(openMapDefaults); expectedIcons.flight, expectedIcons.boats, expectedIcons.zeppelins, expectedIcons.guild = false, false, false, false
  expectedIcons.unexplored = "hide"; owners(expectedIcons)
  identical(icons(), expectedIcons, "nothing else of OpenMap's: its level ranges, routes, friends, the group, the coordinates, zone levels, its townsfolk")
  assert(openMapRefreshes == 1 and equal(openMapDrawn, expectedIcons), "OpenMap drew again, once, after every value was written")
  identical(OpenMapCharDB, { worldmap = {} }, "nothing is written into OpenMap's per-character settings")
  -- OneForAll's dungeon and raid entrances go off, because OpenMap draws them now: through its
  -- setter, saved under the profile in use like its other two landmarks
  assert(world.ofa.qol.lmDungeons == false and world.ofa.qol.lmFlight == false and world.ofa.qol.lmTransport == false and ofaRefreshes == 3)
  identical(store().oneforall, { Default = landmarksBackup }, "OneForAll's backup, the entrances among it")
  assert(ns.reloadNeeded == false and frames.LittleTurtleIntroReload == nil, "it was told: no reload")
  assert(said("town marks now come from Shortest Path") and not said("Except"))
  identical(store(), plain(store()), "the backup is plain data")
  identical(store().shortestpath, spfBackup); identical(store().questie, questieBackup); identical(st("mapmarks").backup, { tracking = trackingBackup })

  -- asked for again after the player changed things by hand: set again, and the backup is as it was
  backups = plain({ account = store(), char = st("mapmarks").backup })
  icons().flight = true; icons().guild = true; icons().unexplored = "dim"; world.ofa.qol.lmDungeons = true; openMapRefreshes = 0
  lt("mapmarks")
  assert(iconsSet() and openMapRefreshes == 1 and openMapDrawn.flight == false and openMapDrawn.unexplored == "hide" and st("mapmarks").status == "applied")
  identical(plain({ account = store(), char = st("mapmarks").backup }), backups, "a second apply does not touch the backups")
  -- nothing to change: nothing to tell
  openMapRefreshes, ofaRefreshes = 0, 0; lt("mapmarks"); assert(openMapRefreshes == 0 and ofaRefreshes == 0 and equal(plain(store()), backups.account))

  -- a later login sets nothing again: what the player changed by hand stays. (OpenMap's own
  -- entrances switched off by hand is more than a value: who draws them changes with it. That
  -- is further down, and in the last block.)
  icons().boats = true; icons().unexplored = "show"; world.ofa.qol.lmDungeons = true
  logout(); kept = plain(LittleTurtleDB)
  login("Aly")
  assert(icons().boats == true and icons().icons == true and icons().unexplored == "show" and icons().flight == false and world.ofa.qol.lmDungeons == true
    and openMapRefreshes == 0 and ofaRefreshes == 0 and #chat == 0 and #errors == 0, "nothing is set again at a later login")
  identical(LittleTurtleDB, kept, "the record is as it was")
  icons().boats = false; icons().unexplored = "hide"; world.ofa.qol.lmDungeons = false

  -- switched off: OpenMap's values are back exactly, OpenMap is told, and the backup is gone
  tick("LittleTurtle_MapMarks_enabled", false)
  identical(icons(), openMapBefore, "OpenMap as it was: its zeppelins still off, as the player had them")
  assert(icons().icons == true and icons().unexplored == "show", "its entrances as they were, and unexplored areas shown again: the text came back as a text")
  assert(openMapRefreshes == 1 and openMapDrawn.flight == true and openMapDrawn.zeppelins == false and openMapDrawn.guild == true and openMapDrawn.unexplored == "show", "and OpenMap drew again")
  assert(landmark("lmDungeons") == true and landmark("lmFlight") == true and landmark("lmTransport") == true, "OneForAll's entrances are on again, with its other landmarks")
  assert(st("mapmarks") == nil and store() == nil and equal(world.spf, spfDefaults) and equal(pins(), questieDefaults) and #errors == 0 and ns.reloadNeeded == false)
  -- on again: a fresh backup of what is there now. The player has OpenMap's entrances off and
  -- unexplored areas darkened by now: both are saved as they are, and come back as they were
  icons().icons = false; icons().unexplored = "dim"
  tick("LittleTurtle_MapMarks_enabled", true)
  assert(iconsSet()); identical(store().openmap, omb{ flight = true, boats = true, guild = true, icons = false, unexplored = "dim" }, "a fresh backup")
  -- the backup goes through the saved variables file and back
  logout(); login("Aly"); identical(store().openmap, omb{ flight = true, boats = true, guild = true, icons = false, unexplored = "dim" }, "a text survives the file")
  lt("restore mapmarks")
  assert(icons().icons == false and icons().unexplored == "dim" and icons().zeppelins == false and icons().flight == true and icons().boats == true and icons().guild == true and store() == nil)
  assert(landmark("lmDungeons") == true, "and OneForAll draws the entrances again")

  -- put back when the player has set everything back by hand already: nothing to write, nothing to tell
  marksWorld(withOpenMap); LittleTurtleDB = copy(onlyMarks); login("Aly")
  for key, old in pairs(openMapBackup) do icons()[key] = old end
  openMapRefreshes = 0; lt("restore mapmarks"); assert(openMapRefreshes == 0 and equal(icons(), openMapDefaults) and store() == nil and ns.reloadNeeded == false)
  -- a switch of OpenMap's counts as on or off whatever is stored for it, as it always did here: one
  -- that reads as on already is left alone, and one that is switched off is saved as on
  marksWorld(withOpenMap); login("Aly", { wait = false }); icons().icons = 1; icons().boats = 1; runTimers()
  assert(icons().icons == 1 and icons().boats == false and world.ofa.qol.lmDungeons == false, "left as stored, and it counts as OpenMap drawing the entrances")
  identical(store().openmap, openMapBackup)
  lt("restore mapmarks"); assert(icons().icons == 1 and icons().boats == true and icons().unexplored == "show" and landmark("lmDungeons") == true)

  -- with every feature on, as on a real first login: the entrances' backup is under the bundled profile
  marksWorld(withOpenMap); login("Aly")
  assert(allApplied() and marksSet() and iconsSet() and #errors == 0); identical(st("mapmarks").parts, fiveParts); identical(store().openmap, openMapBackup)
  identical(store().oneforall, { LittleTurtle = landmarksBackup })
  lt("restore all"); assert(equal(icons(), openMapDefaults) and landmark("lmDungeons") == true); identical(LittleTurtleDB.account, {})
  assert(world.ofa.profiles.LittleTurtle.qol.lmDungeons == true and world.ofa.profiles.LittleTurtle.qol.lmFlight == true, "the stored LittleTurtle profile got its entrances back too")

  -- a second character: OpenMap's settings are the account's, so they are neither backed up
  -- nor set a second time, and what the player made of them since stays
  marksWorld(withOpenMap); login("Aly")
  icons().flight = true; icons().unexplored = "dim"               -- changed by hand after the setup
  logout(); account = plain(store()); aly = plain(LittleTurtleDB.chars["Aly-Realm"])
  login("Bo", { class = "HUNTER" })
  assert(st("mapmarks").status == "applied" and icons().flight == true and icons().unexplored == "dim" and icons().boats == false and icons().icons == true
    and openMapRefreshes == 0, "not set again from the second character")
  assert(world.ofa.qol.lmDungeons == false and ofaRefreshes == 0, "the shared OneForAll profile has the entrances off already")
  identical(store(), account, "no second backup of what the account shares")
  identical(LittleTurtleDB.chars["Aly-Realm"], aly, "the first character's record is untouched")
  identical(st("mapmarks").parts, { shortestpath = { "kept" }, tracking = { "applied" }, questie = { "kept" }, nameplates = { "kept" }, oneforall = { "kept" }, openmap = { "kept" } })
  -- switched off from the second character: back at once, for the account
  lt("restore mapmarks"); assert(equal(icons(), openMapDefaults) and openMapRefreshes == 1 and store() == nil and landmark("lmDungeons") == true)
  logout(); login("Aly"); assert(equal(icons(), openMapDefaults) and openMapRefreshes == 0 and st("mapmarks") == nil and #errors == 0, "nothing of OpenMap's is touched when the first character puts its own things back")
  -- a second character on another OneForAll profile: that profile's entrances go off as its other
  -- two landmarks do, because OpenMap draws them
  marksWorld(withOpenMap); LittleTurtleDB = copy(onlyMarks); login("Aly"); logout()
  login("Bo", { wait = false }); OneForAllCharDB.profile = "Other"; OneForAllDB.qol = { autoAccept = true }; runTimers()
  assert(world.ofa.qol.lmDungeons == false and world.ofa.qol.lmFlight == false and ofaRefreshes == 3 and openMapRefreshes == 0)
  identical(store().oneforall, { Default = landmarksBackup, Other = landmarksBackup })
  identical(st("mapmarks").parts, { shortestpath = { "kept" }, tracking = { "applied" }, questie = { "kept" }, nameplates = { "kept" }, oneforall = { "applied" }, openmap = { "kept" } })
  -- but not where the player has switched OpenMap's entrances off since: there OneForAll keeps drawing them
  marksWorld(withOpenMap); LittleTurtleDB = copy(onlyMarks); login("Aly"); icons().icons = false; logout()
  login("Bo", { wait = false }); OneForAllCharDB.profile = "Other"; OneForAllDB.qol = { autoAccept = true }; runTimers()
  assert(world.ofa.qol.lmDungeons == nil and world.ofa.qol.lmFlight == false and ofaRefreshes == 2 and icons().icons == false)
  identical(store().oneforall, { Default = landmarksBackup, Other = { lmFlight = true, lmTransport = true } })

  -- OpenMap absent: no part for it, nothing said, nothing recorded, no error; the rest is as it always was
  marksWorld(); login("Aly")
  assert(OpenMapDB == nil and st("mapmarks").status == "applied" and marksSet() and #errors == 0 and st("mapmarks").note == nil and noted("mapmarks") == "Applied")
  identical(st("mapmarks").parts, allParts, "the four parts, as before OpenMap")
  assert(store().openmap == nil and not said("OpenMap") and not said("Except") and world.openmap == nil)
  assert(world.ofa.qol.lmDungeons == nil and ofaRefreshes == 2, "and OneForAll keeps drawing the entrances")
  identical(store().oneforall, { LittleTurtle = { lmFlight = true, lmTransport = true } })
  reads(helpPage("Map marks"), marksPage(), "the help page without OpenMap: not a word about it, and the entrances are among everything else")
  -- its saved table is not there although it counts as loaded: the same
  marksWorld(withOpenMap); login("Aly", { wait = false }); OpenMapDB = nil; runTimers()
  assert(st("mapmarks").status == "applied" and st("mapmarks").parts.openmap == nil and store().openmap == nil and #errors == 0 and world.ofa.qol.lmDungeons == nil)
  marksWorld(withOpenMap); login("Aly", { wait = false }); OpenMapDB.worldmap = nil; runTimers()
  assert(st("mapmarks").status == "applied" and st("mapmarks").parts.openmap == nil and store().openmap == nil and #errors == 0 and world.ofa.qol.lmDungeons == nil)
  -- a table of that name without the addon being loaded is not OpenMap's
  marksWorld(withOpenMap); login("Aly", { wait = false }); world.addons.OpenMap = nil; runTimers()
  assert(st("mapmarks").status == "applied" and st("mapmarks").parts.openmap == nil and store().openmap == nil and equal(icons(), openMapDefaults) and openMapRefreshes == 0 and #errors == 0)
  assert(world.ofa.qol.lmDungeons == nil and ofaRefreshes == 2, "and OneForAll's entrances are not touched for it")
  -- installed after the setup: its part follows by itself at the next login, and OneForAll's
  -- entrances go off with it. Until the pass after login has run, the help page says it is to come.
  marksWorld(); login("Aly"); world.addons.OpenMap = true
  logout(); login("Aly", { wait = false })
  assert(equal(icons(), openMapDefaults) and openMapRefreshes == 0 and st("mapmarks").parts.openmap == nil and store().openmap == nil and #chat == 0 and world.ofa.qol.lmDungeons == nil)
  local _, w = helpPage("Map marks")
  local toCome = marksPage({ "", "Not set:", "- OpenMap: follows at your next login, or with /lt mapmarks." })
  table.insert(toCome, 9, "- Dungeon entrances: OneForAll"); table.insert(toCome, 10, "- The map itself: OpenMap")
  reads(w.body._text, toCome, "OpenMap is there and its part is to come: OneForAll still draws the entrances")
  local withMap = marksPage(); table.insert(withMap, #withMap, "- Dungeon entrances and the map itself: OpenMap")
  for _, line in ipairs({ "", "OpenMap sends your pins and their notes to your group, and adds theirs.",
    "- Switch it off: OpenMap's menu > More > Sharing." }) do
    withMap[#withMap + 1] = line
  end
  -- /lt oneforall meanwhile: OpenMap's part is not set, so the entrances stay the profile's
  lt("oneforall"); assert(world.ofa.qol.lmDungeons == nil and world.ofa.qol.lmFlight == false)
  chat, ofaRefreshes = {}, 0
  runTimers()
  assert(iconsSet() and marksSet() and #errors == 0, "OpenMap's part is set by itself"); identical(st("mapmarks").parts, fiveParts); identical(store().openmap, openMapBackup)
  identical(store().oneforall, { LittleTurtle = landmarksBackup })
  assert(openMapRefreshes == 1 and ofaRefreshes == 1 and #painted == 0 and questieRefreshes == 0 and trackingSets == 0, "its six settings and OneForAll's entrances, and nothing else")
  assert(#chat == 1 and chat[1]:find("brought up to date: Map marks. /lt help shows the details.", 1, true), tostring(chat[1]))
  reads(w.body._text, withMap, "and the open page follows: the entrances and the map are OpenMap's")
  logout(); login("Aly"); assert(#chat == 0 and openMapRefreshes == 0 and ofaRefreshes == 0, "once")
  -- /lt mapmarks does the same at once, without waiting for a login
  marksWorld(); login("Aly"); world.addons.OpenMap = true
  logout(); login("Aly", { wait = false }); lt("mapmarks")
  assert(iconsSet() and marksSet()); identical(st("mapmarks").parts, fiveParts); identical(store().openmap, openMapBackup)
  identical(store().oneforall, { LittleTurtle = landmarksBackup })
  -- or the next character's first login does, for the account: OpenMap's part is new then, and
  -- OneForAll's entrances go off with it, also in a profile that is otherwise left as it is
  marksWorld(); login("Aly"); world.addons.OpenMap = true
  world.ofa.qol.lmFlight = true                                   -- OneForAll's flight masters switched back on by hand
  logout(); login("Bo")
  assert(iconsSet() and openMapRefreshes == 1 and equal(store().openmap, openMapBackup) and equal(st("mapmarks").parts.openmap, { "applied" }) and st("mapmarks").parts.questie[1] == "kept")
  assert(st("mapmarks").parts.oneforall[1] == "kept" and ofaRefreshes == 1 and equal(store().oneforall, { LittleTurtle = landmarksBackup }), "only the entrances, saved first")
  assert(world.ofa.qol.lmFlight == true and world.ofa.qol.lmTransport == false, "the profile's other landmarks are left as the player has them by now")
  logout(); login("Aly"); local withChange = copy(withMap)
  for _, line in ipairs({ "", "Left as you have it:", "- Your changes in OneForAll." }) do withChange[#withChange + 1] = line end
  reads(helpPage("Map marks"), withChange, "set from the other character: nothing is said about that; OneForAll's flight masters, which the player switched back on, are named as left")
  -- (its own record has the part by now, as one that was set from another character: its login
  -- looked the feature over, found nothing to do and said nothing)
  identical(st("mapmarks").parts.openmap, { "kept" }); assert(not said("brought up to date"))
  -- that first character then asks for the OneForAll profile again: the entrances stay off,
  -- because OpenMap's part is set for the account
  lt("oneforall"); assert(world.ofa.qol.lmDungeons == false and iconsSet())

  -- telling OpenMap. Only Map marks is on in these, so nothing else asks for a reload.
  local function onlyOpenMap(prepare, after)
    marksWorld(withOpenMap); LittleTurtleDB = copy(onlyMarks)
    if prepare then prepare() end
    login("Aly", { wait = false })
    if after then after() end
    runTimers()
    assert(st("mapmarks").status == "applied" and marksSet() and iconsSet(icons().enabled == false) and #errors == 0, "applied all the same")
    identical(store().openmap, openMapBackup); identical(st("mapmarks").parts, fiveParts)
    return ns.reloadNeeded
  end
  assert(onlyOpenMap() == false and openMapRefreshes == 1)
  -- its map is not built yet (it builds it a few seconds after login): nothing to tell, because
  -- it reads its settings when it does
  assert(onlyOpenMap(function() openMapBuilt = false end) == false and openMapRefreshes == 0 and openMapDrawn == nil, "not called before its map is built")
  openMapBuilds(); assert(openMapDrawn.flight == false and openMapDrawn.icons == true and openMapDrawn.guild == false and openMapDrawn.unexplored == "hide", "and it builds its map with the new settings")
  -- its own map switched off in its options: nothing is drawn, nothing to tell. Its settings are
  -- set for the day it is switched on again, but OneForAll keeps the entrances meanwhile
  assert(onlyOpenMap(function() world.openmap = { worldmap = { enabled = false } } end) == false and openMapRefreshes == 0 and openMapModule.enabled == nil)
  assert(world.ofa.qol.lmDungeons == nil and ofaRefreshes == 2 and equal(store().oneforall, { Default = { lmFlight = true, lmTransport = true } }))
  assert(not helpPage("Map marks"):find("OpenMap", 1, true), "and the page gives them to OneForAll with everything else: OpenMap draws nothing")
  -- switched on again in OpenMap's options: /lt mapmarks then hands the entrances over
  icons().enabled = true; lt("mapmarks"); assert(iconsSet() and equal(store().oneforall, { Default = landmarksBackup }))
  assert(helpPage("Map marks"):find("\n- Dungeon entrances and the map itself: OpenMap\n", 1, true))
  -- and switched off after that: the page says nobody draws them, and /lt mapmarks gives them back to OneForAll
  icons().enabled = false; local _, w = helpPage("Map marks")
  assert(w.body._text:find("\n- Dungeon entrances: nobody until your next login or /lt mapmarks\n", 1, true) and not w.body._text:find("OpenMap", 1, true), w.body._text)
  lt("mapmarks"); assert(landmark("lmDungeons") == true and icons().icons == true and not w.body._text:find("nobody", 1, true))
  -- running in another way (it stands back for the Gamepad UI): no knowing what it shows
  assert(onlyOpenMap(nil, function() openMapModule.enabled = false end) == true and openMapRefreshes == 0 and frames.LittleTurtleIntroReload._shown, "a reload is offered")
  -- its refresh raises an error: trapped, and not LittleTurtle's error
  assert(onlyOpenMap(function() openMapError = "openmap exploded" end) == true and openMapRefreshes == 0)
  -- no way to reach it: its namespace, its module, its settings table or its refresh are not what they were in 0.8.15
  assert(onlyOpenMap(nil, function() OpenMap = nil end) == true)
  assert(onlyOpenMap(nil, function() OpenMap = {} end) == true)
  assert(onlyOpenMap(nil, function() OpenMap.GetModule = function() error("no such module") end end) == true)
  assert(onlyOpenMap(nil, function() openMapModule.Refresh = nil end) == true)
  assert(onlyOpenMap(nil, function() openMapModule.db = copy(OpenMapDB.worldmap) end) == true and openMapRefreshes == 0, "its code reads another table than the saved one")
  assert(onlyOpenMap(nil, function() OpenMap.MapStitch = nil end) == true and openMapRefreshes == 0)
  assert(onlyOpenMap(nil, function() OpenMap.MapStitch.IsBuilt = function() error("stitch exploded") end end) == true and openMapRefreshes == 0)
  -- and the same when it is put back
  assert(onlyOpenMap() == false); OpenMap = nil; lt("restore mapmarks"); assert(ns.reloadNeeded == true and equal(icons(), openMapDefaults) and store() == nil)
  -- a OneForAll without its setter: the entrances are written into its saved settings like the other two
  assert(onlyOpenMap() == false); lt("restore mapmarks"); ns.reloadNeeded, ofaRefreshes = false, 0; OneForAll = {}
  lt("mapmarks"); assert(iconsSet() and ofaRefreshes == 0 and ns.reloadNeeded == true and equal(store().oneforall, { Default = landmarksBackup }))

  -- a setting this version of OpenMap does not have: the others are set, and the remark names it
  marksWorld(withOpenMap); login("Aly", { wait = false }); OpenMapDB.worldmap.guild = nil; runTimers()
  assert(icons().guild == nil and icons().flight == false and icons().icons == true and icons().unexplored == "hide" and #errors == 0)
  identical(store().openmap, omb{ flight = true, boats = true, zeppelins = true, unexplored = "show" })
  assert(noted("mapmarks") == "Applied (OpenMap, not in this version of it: guild members)" and said("Except: OpenMap, not in this version of it: guild members"))
  lt("restore mapmarks"); assert(icons().guild == nil and icons().flight == true and icons().unexplored == "show" and store() == nil)
  -- a version without the two that are not switched off. Without its switch for the entrances
  -- there is no knowing that it draws them, so OneForAll's stay
  marksWorld(withOpenMap); login("Aly", { wait = false }); OpenMapDB.worldmap.icons = nil; OpenMapDB.worldmap.unexplored = nil; runTimers()
  assert(icons().icons == nil and icons().unexplored == nil and icons().flight == false and #errors == 0)
  identical(store().openmap, omb{ flight = true, boats = true, zeppelins = true, guild = true })
  assert(noted("mapmarks") == "Applied (OpenMap, not in this version of it: dungeon and raid entrances, unexplored areas)")
  assert(world.ofa.qol.lmDungeons == nil and ofaRefreshes == 2 and equal(store().oneforall, { LittleTurtle = { lmFlight = true, lmTransport = true } }), "OneForAll's entrances are left alone")
  lt("oneforall"); assert(world.ofa.qol.lmDungeons == nil and world.ofa.qol.lmFlight == false, "also after /lt oneforall")
  lt("restore mapmarks"); assert(icons().icons == nil and icons().unexplored == nil and icons().flight == true and store() == nil)

  -- an error in OpenMap's part is reported and recorded, and the other parts still apply
  -- (here its settings can't even be read)
  marksWorld(withOpenMap); login("Aly", { wait = false })
  local realIcons = OpenMapDB.worldmap
  OpenMapDB.worldmap = setmetatable({}, { __index = function() error("openmap is unreadable") end })
  runTimers()
  assert(#errors == 1 and errors[1]:find("openmap is unreadable", 1, true) and st("mapmarks").status == "applied" and marksSet() and equal(realIcons, openMapDefaults))
  identical(st("mapmarks").parts.openmap, { "failed", "openmap is unreadable" })
  assert(store().openmap == nil, "it failed before it changed anything: not set for the account")
  assert(noted("mapmarks") == "Applied (OpenMap couldn't be set: openmap is unreadable)" and said("Except: OpenMap couldn't be set") and allApplied())
  -- OneForAll's part is none the worse: its two landmarks are off, and its entrances stay, because OpenMap's were not set
  identical(st("mapmarks").parts.oneforall, { "applied" }); assert(world.ofa.qol.lmDungeons == nil and world.ofa.qol.lmFlight == false and ofaRefreshes == 2)
  OpenMapDB.worldmap = realIcons; lt("mapmarks")
  assert(iconsSet() and st("mapmarks").note == nil and equal(store().openmap, openMapBackup), "/lt mapmarks tries again")
  -- (and here they can be read but not written: what was saved before the write that failed stays saved)
  marksWorld(withOpenMap); login("Aly", { wait = false })
  realIcons = OpenMapDB.worldmap
  OpenMapDB.worldmap = setmetatable({}, { __index = realIcons, __newindex = function() error("openmap is read only") end })
  runTimers()
  assert(#errors == 1 and st("mapmarks").status == "applied" and marksSet() and equal(realIcons, openMapDefaults) and openMapRefreshes == 0)
  identical(st("mapmarks").parts.openmap, { "failed", "openmap is read only" }); identical(store().openmap, { flight = true })
  assert(world.ofa.qol.lmDungeons == nil and ofaRefreshes == 2, "a part that failed switches nothing off in OneForAll")
  OpenMapDB.worldmap = realIcons; lt("mapmarks"); assert(iconsSet() and equal(store().openmap, openMapBackup))
  -- the same failure once the entrances are off: OneForAll gets them back, since OpenMap's part is not in order
  OpenMapDB.worldmap = setmetatable({}, { __index = realIcons, __newindex = function() error("openmap is read only") end })
  realIcons.flight = true; lt("mapmarks")
  assert(st("mapmarks").parts.openmap[1] == "failed" and landmark("lmDungeons") == true and store().oneforall.LittleTurtle.lmDungeons == nil and world.ofa.qol.lmFlight == false)
  OpenMapDB.worldmap = realIcons; lt("mapmarks"); assert(iconsSet() and equal(store().openmap, openMapBackup) and equal(store().oneforall, { LittleTurtle = landmarksBackup }))
  lt("restore mapmarks"); assert(equal(icons(), openMapDefaults) and store() == nil and landmark("lmDungeons") == true)
  -- when Shortest Path's own part fails, OpenMap is left alone like the other sources
  marksWorld(withOpenMap); login("Aly", { wait = false })
  exploded = false
  ShortestPathForeverDB = setmetatable({}, { __index = world.spf, __newindex = function(_, k, v)
    if not exploded then exploded = true error("shortest path exploded") end
    world.spf[k] = v
  end })
  runTimers()
  assert(exploded and st("mapmarks").status == "failed" and equal(icons(), openMapDefaults) and openMapRefreshes == 0 and store() == nil, "its icons stay: there would be none in their place")
  assert(world.ofa.qol.lmDungeons == nil)

  -- combat: OpenMap is neither written nor told until it ends, and OneForAll's entrances stay
  marksWorld(withOpenMap); login("Aly", { combat = true })
  assert(equal(icons(), openMapDefaults) and openMapRefreshes == 0 and status("mapmarks") == "waiting" and world.ofa.qol.lmDungeons == nil)
  combat = false; fire("PLAYER_REGEN_ENABLED"); assert(iconsSet() and openMapRefreshes == 1 and not openMapInCombat)
  combat = true; openMapRefreshes = 0; lt("disable mapmarks"); assert(iconsSet() and openMapRefreshes == 0 and store().openmap ~= nil)
  combat = false; fire("PLAYER_REGEN_ENABLED"); assert(equal(icons(), openMapDefaults) and openMapRefreshes == 1 and not openMapInCombat and store() == nil and landmark("lmDungeons") == true)

  -- putting back when OpenMap is gone: reported, its backup kept, the rest put back, OneForAll's
  -- entrances among it
  marksWorld(withOpenMap); login("Aly"); world.addons.OpenMap = nil
  logout(); login("Aly"); chat = {}
  lt("restore mapmarks")
  assert(st("mapmarks").restoreError == "these could not be set back: OpenMap (it is not loaded)" and said("couldn't put back what was there before"))
  assert(equal(world.spf, spfDefaults) and equal(me.tracking, trackingDefaults) and equal(pins(), questieDefaults) and landmark("lmFlight") == true and icons().flight == false, "the other four are back")
  assert(landmark("lmDungeons") == true, "OneForAll draws the entrances again")
  identical(store(), { openmap = openMapBackup }, "only OpenMap's backup is kept")
  world.addons.OpenMap = true; logout(); login("Aly"); assert(icons().flight == false and icons().unexplored == "hide" and st("mapmarks").restoreError, "not tried again by itself")
  lt("restore mapmarks"); assert(equal(icons(), openMapDefaults) and store() == nil and st("mapmarks") == nil, "/lt restore tries again")

  -- OpenMap disabled or removed after the setup, with Map marks left on. The pass after the next
  -- login gives OneForAll its entrances back by itself, from the backup, and leaves the rest as
  -- it is. Until it has run nobody draws them, and the help page says so.
  marksWorld(withOpenMap); login("Aly"); world.addons.OpenMap = nil
  logout(); login("Aly", { wait = false })
  assert(world.ofa.qol.lmDungeons == false and ofaRefreshes == 0 and #chat == 0 and #errors == 0, "not before the pass after login")
  local nobody = marksPage(); table.insert(nobody, #nobody, "- Dungeon entrances: nobody until your next login or /lt mapmarks")
  local _, w = helpPage("Map marks"); reads(w.body._text, nobody, "OpenMap gone: nobody draws the entrances until the pass has run")
  -- (not while the player has switched OneForAll's entrances back on by hand)
  world.ofa.qol.lmDungeons = true; reads(helpPage("Map marks"), marksPage(), "OneForAll's entrances on by hand")
  world.ofa.qol.lmDungeons = false; _, w = helpPage("Map marks")
  account = plain(store()); ofaRefreshes, chat = 0, {}
  runTimers()
  assert(landmark("lmDungeons") == true and ofaRefreshes == 1 and world.ofa.qol.lmFlight == false and world.ofa.qol.lmTransport == false, "OneForAll draws the entrances again, by itself")
  identical(store().oneforall, { LittleTurtle = { lmFlight = true, lmTransport = true } }, "their backup has done its job")
  identical(store().openmap, account.openmap, "OpenMap's backup waits for OpenMap"); assert(icons().flight == false and icons().unexplored == "hide")
  assert(st("mapmarks").status == "applied" and st("mapmarks").parts.openmap == nil and marksSet() and not said("OpenMap") and not w.body._text:find("nobody", 1, true))
  assert(#chat == 1 and chat[1]:find("brought up to date: Map marks. /lt help shows the details.", 1, true) and #errors == 0, tostring(chat[1]))
  reads(w.body._text, marksPage(), "and the page follows: the entrances are OneForAll's again, with everything else")
  logout(); login("Aly"); assert(#chat == 0 and ofaRefreshes == 0 and landmark("lmDungeons") == true, "and once is enough")
  ofaRefreshes = 0; lt("mapmarks"); assert(ofaRefreshes == 0 and landmark("lmDungeons") == true, "also when it is asked for")
  -- /lt oneforall without OpenMap leaves the entrances alone
  lt("oneforall"); assert(world.ofa.qol.lmDungeons == nil and world.ofa.qol.lmFlight == false and equal(store().oneforall, { LittleTurtle = { lmFlight = true, lmTransport = true } }))
  -- OpenMap comes back: the next login hands the entrances to OpenMap once more, saved first. Its
  -- own settings are still as LittleTurtle left them, so nothing is written there.
  world.addons.OpenMap = true; logout(); login("Aly")
  assert(iconsSet() and marksSet() and ofaRefreshes == 1 and openMapRefreshes == 0 and #errors == 0); identical(st("mapmarks").parts, fiveParts, "the part is this character's own again")
  identical(store().oneforall, { LittleTurtle = landmarksBackup }); identical(store().openmap, account.openmap)
  assert(#chat == 1 and chat[1]:find("brought up to date: Map marks.", 1, true))
  lt("restore mapmarks"); assert(equal(icons(), openMapDefaults) and landmark("lmDungeons") == true and store() == nil)
  -- /lt mapmarks does the same without a login in between, both ways
  marksWorld(withOpenMap); login("Aly"); world.addons.OpenMap = nil
  logout(); login("Aly", { wait = false }); lt("mapmarks")
  assert(landmark("lmDungeons") == true and equal(store().oneforall, { LittleTurtle = { lmFlight = true, lmTransport = true } }) and st("mapmarks").parts.openmap == nil)
  world.addons.OpenMap = true; logout(); login("Aly", { wait = false }); lt("mapmarks")
  assert(iconsSet() and equal(store().oneforall, { LittleTurtle = landmarksBackup })); identical(st("mapmarks").parts, fiveParts)
  -- /lt oneforall while OpenMap is gone and the entrances are still off (before the pass after
  -- login): the bundled profile comes in with them on, and their backup is dropped with that
  marksWorld(withOpenMap); login("Aly"); world.addons.OpenMap = nil
  logout(); login("Aly", { wait = false }); lt("oneforall")
  assert(landmark("lmDungeons") == true and world.ofa.qol.lmFlight == false and equal(store().oneforall, { LittleTurtle = { lmFlight = true, lmTransport = true } }))
  chat, ofaRefreshes = {}, 0; runTimers(); assert(#chat == 0 and ofaRefreshes == 0 and landmark("lmDungeons") == true, "and the pass after it finds nothing left to do")
  -- the player has switched OpenMap's own entrances off since, in its menu: nobody draws them, the
  -- page says so, and /lt mapmarks switches OpenMap's on again
  marksWorld(withOpenMap); login("Aly"); icons().icons = false
  local _, w = helpPage("Map marks")
  assert(w.body._text:find("\n- Dungeon entrances: nobody until your next login or /lt mapmarks\n- The map itself: OpenMap\n- Everything else: OneForAll", 1, true), w.body._text)
  lt("mapmarks"); assert(iconsSet() and not w.body._text:find("nobody", 1, true) and w.body._text:find("\n- Dungeon entrances and the map itself: OpenMap\n", 1, true))
  -- and /lt oneforall in that state gives them to OneForAll: one of the two draws them
  icons().icons = false; lt("oneforall")
  assert(landmark("lmDungeons") == true and world.ofa.qol.lmFlight == false and icons().icons == false and equal(store().oneforall, { LittleTurtle = { lmFlight = true, lmTransport = true } }))

  -- /lt oneforall with Map marks on and OpenMap there: the bundled profile would switch OneForAll's
  -- entrances back on; they are set off again with the other two, and no backup is touched
  marksWorld(withOpenMap); login("Aly")
  backups = plain(store()); ofaRefreshes = 0
  lt("oneforall")
  assert(world.ofa.qol.lmDungeons == false and world.ofa.qol.lmFlight == false and world.ofa.qol.lmTransport == false and world.ofa.qol.autoAccept == true and ofaRefreshes == 3, "/lt oneforall leaves the entrances off")
  identical(plain(store()), backups, "and the backups alone"); assert(iconsSet() and st("mapmarks").parts.oneforall[1] == "applied" and #errors == 0)
  -- Quest and vendor helpers switched off: back on the earlier profile, where the three go off as well
  lt("restore oneforall")
  assert(me.ofa.profile == "Default" and world.ofa.qol.lmDungeons == false and world.ofa.qol.lmFlight == false and world.ofa.qol.autoAccept == false)
  identical(store().oneforall, { LittleTurtle = landmarksBackup, Default = landmarksBackup })
  -- Map marks off: both profiles get back what they had
  lt("restore mapmarks")
  assert(landmark("lmDungeons") == true and landmark("lmFlight") == true and store() == nil)
  assert(world.ofa.profiles.LittleTurtle.qol.lmDungeons == true and world.ofa.profiles.LittleTurtle.qol.lmFlight == true, "the stored LittleTurtle profile too")
  -- a player who had OneForAll's entrances off before LittleTurtle keeps that through all of it
  marksWorld(withOpenMap); world.ofa.profiles.Default.qol.lmDungeons = false; LittleTurtleDB = copy(onlyMarks); login("Aly")
  assert(iconsSet()); identical(store().oneforall, { Default = { lmFlight = true, lmTransport = true } }, "already off: nothing to save")
  lt("restore mapmarks"); assert(world.ofa.qol.lmDungeons == false and landmark("lmFlight") == true)

  -- an account on which the version before this one was applied: OpenMap's entrances switched
  -- off with the other four icons (their backup says they were on), unexplored areas and
  -- OneForAll's entrances never touched
  local function before()
    marksWorld(withOpenMap); login("Aly")
    icons().icons, icons().unexplored = false, "show"; store().openmap = { flight = true, boats = true, zeppelins = true, icons = true, guild = true }
    for key, old in pairs(openMapOwners) do icons()[key] = old end   -- (and nothing of the owner's settings of 2026-12-02 yet)
    realOneForAll.QoL.Set("lmDungeons", nil); store().oneforall.LittleTurtle.lmDungeons = nil
    legacy()   -- that version kept no ledger: the first login with this one takes things as they are
    logout(); login("Aly")
  end
  before()
  -- neither moves by itself, and until it is applied again OneForAll keeps the entrances (also
  -- after /lt oneforall). What v2 did not set at all comes in at that login, each thing saved first.
  assert(icons().icons == false and icons().unexplored == "show" and world.ofa.qol.lmDungeons == nil and openMapRefreshes == 1 and ofaRefreshes == 0)
  identical(store().openmap, omb{ flight = true, boats = true, zeppelins = true, icons = true, guild = true }); openMapRefreshes = 0
  lt("oneforall"); assert(world.ofa.qol.lmDungeons == nil and world.ofa.qol.lmFlight == false and icons().icons == false)
  -- /lt mapmarks moves to the new targets; the backup keeps what was there before LittleTurtle
  lt("mapmarks")
  assert(iconsSet() and marksSet() and openMapRefreshes == 1 and openMapDrawn.icons == true and openMapDrawn.unexplored == "hide")
  identical(store().openmap, omb{ flight = true, boats = true, zeppelins = true, icons = true, guild = true, unexplored = "show" }, "the first backup of the entrances stays; unexplored areas join it")
  identical(store().oneforall, { LittleTurtle = landmarksBackup })
  lt("restore mapmarks"); assert(equal(icons(), openMapDefaults) and landmark("lmDungeons") == true and store() == nil, "everything as it was before LittleTurtle")
  -- the same account when the player had OpenMap's entrances off before LittleTurtle: that
  -- version saved nothing for them, so this one saves the "off" it finds, and puts that back
  before(); store().openmap.icons = nil
  lt("mapmarks"); assert(iconsSet()); identical(store().openmap, omb{ flight = true, boats = true, zeppelins = true, icons = false, guild = true, unexplored = "show" })
  lt("restore mapmarks"); assert(icons().icons == false and icons().flight == true and icons().unexplored == "show" and landmark("lmDungeons") == true)
  -- and a second character on that account leaves it all as it is, like any part that is set already
  before(); logout(); login("Bo")
  assert(icons().icons == false and icons().unexplored == "show" and world.ofa.qol.lmDungeons == nil and openMapRefreshes == 0 and st("mapmarks").parts.openmap[1] == "kept")

  -- a character with its own choice for unexplored areas ("Only for this character" in OpenMap's
  -- menu): the account's value is set, the character's is left alone and stays in force, and the
  -- status, the chat line and the help page say so. (On an account an earlier version set up:
  -- on a first run the character's choice is switched off like everything else, see "The first
  -- run" at the end of the block about the other addons.)
  marksWorld(withOpenMap); older("Aly", "Bo"); login("Aly", { wait = false })
  OpenMapCharDB.worldmap = { unexploredOwn = true, unexplored = "dim", flights = { 12 } }
  openMapModule.char = OpenMapCharDB.worldmap; local own = copy(OpenMapCharDB)
  runTimers()
  assert(iconsSet() and icons().unexplored == "hide" and openMapDrawn.unexplored == "dim" and #errors == 0, "the account's value is set; the map still shows this character's own")
  identical(OpenMapCharDB, own, "the character's own choice is not written"); identical(store().openmap, openMapBackup)
  identical(st("mapmarks").parts.openmap, { "applied", "this character's own choice keeps unexplored areas darkened" })
  assert(noted("mapmarks") == "Applied (OpenMap, this character's own choice keeps unexplored areas darkened)")
  assert(said("Except: OpenMap, this character's own choice keeps unexplored areas darkened."))
  local ownChoice = copy(withMap)
  for _, line in ipairs({ "", "Left as you have it:", "- Unexplored areas stay darkened: this character's own OpenMap choice." }) do ownChoice[#ownChoice + 1] = line end
  reads(helpPage("Map marks"), ownChoice, "a character's own choice for unexplored areas is the player's: named as left")
  -- another character has none: nothing is said there, and the account's value shows
  logout(); login("Bo"); assert(noted("mapmarks") == "Applied" and st("mapmarks").parts.openmap[2] == nil and icons().unexplored == "hide")
  -- switched off: the account's value goes back, the character's own stays as it is
  logout(); login("Aly"); lt("restore mapmarks")
  assert(icons().unexplored == "show" and openMapDrawn.unexplored == "dim"); identical(OpenMapCharDB, own, "nor is it written when things are put back")
  -- a second character with a choice of its own: said there too, although OpenMap's part is left as it is
  marksWorld(withOpenMap); older("Aly", "Bo"); login("Aly"); logout()
  login("Bo", { wait = false }); OpenMapCharDB.worldmap.unexploredOwn, OpenMapCharDB.worldmap.unexplored = true, "show"; own = copy(OpenMapCharDB); runTimers()
  identical(st("mapmarks").parts.openmap, { "kept", "this character's own choice keeps unexplored areas shown" }); identical(OpenMapCharDB, own)
  assert(noted("mapmarks") == "Applied (OpenMap, this character's own choice keeps unexplored areas shown)" and openMapRefreshes == 0)
  local function fits(what) lt("help"); pagesFit(what) end
  ownChoice[#ownChoice] = "- Unexplored areas stay shown: this character's own OpenMap choice."
  reads(helpPage("Map marks"), ownChoice, "a second character with its own choice: said there too, and nothing about the parts the first one set")
  fits("a second character with its own choice for unexplored areas")
  -- a character that was set up before OpenMap came, with a choice of its own by now: its record has
  -- no part for OpenMap, and its page says it all the same once another character has set the part
  marksWorld(); older("Aly", "Bo"); login("Aly"); world.addons.OpenMap = true; logout(); login("Bo"); logout()
  login("Aly", { wait = false }); OpenMapCharDB.worldmap.unexploredOwn, OpenMapCharDB.worldmap.unexplored = true, "dim"; runTimers()
  identical(st("mapmarks").parts.openmap, { "kept", "this character's own choice keeps unexplored areas darkened" }, "its login looked the feature over and took note of the part")
  ownChoice[#ownChoice] = "- Unexplored areas stay darkened: this character's own OpenMap choice."
  reads(helpPage("Map marks"), ownChoice, "a character set up before OpenMap came")
  -- a choice of its own that hides them as well, or one that is not in force, is nothing to mention
  for _, char in ipairs({ { unexploredOwn = true, unexplored = "hide" }, { unexplored = "show" }, { unexploredOwn = true } }) do
    marksWorld(withOpenMap); login("Aly", { wait = false }); OpenMapCharDB.worldmap = copy(char); runTimers()
    assert(iconsSet() and noted("mapmarks") == "Applied" and not said("Except") and equal(OpenMapCharDB.worldmap, char))
    identical(st("mapmarks").parts, fiveParts)
  end
  -- OpenMap's per-character table missing or not a table: no error
  marksWorld(withOpenMap); login("Aly", { wait = false }); OpenMapCharDB = nil; runTimers(); assert(iconsSet() and #errors == 0 and noted("mapmarks") == "Applied")
  marksWorld(withOpenMap); login("Aly", { wait = false }); OpenMapCharDB = { worldmap = "broken" }; runTimers(); assert(iconsSet() and #errors == 0 and noted("mapmarks") == "Applied")

  -- a OneForAll that is not there: OpenMap's part is set all the same, and nothing raises an error
  marksWorld(withOpenMap); LittleTurtleDB = copy(onlyMarks); login("Aly", { noOneForAll = true })
  assert(st("mapmarks").status == "applied" and #errors == 0 and icons().icons == true and icons().unexplored == "hide" and store().oneforall == nil)
  identical(st("mapmarks").parts.oneforall, { "absent" }); identical(st("mapmarks").parts.openmap, { "applied" })
  assert(helpPage("Map marks"):find("\n\nNot set:\n- OneForAll: not loaded.", 1, true) and helpPage("Map marks"):find("\n- Quest progress on nameplates: Questie\n", 1, true) and #errors == 0, helpPage("Map marks"))
  -- and one that went away after the setup, with its entrances switched off: the page still opens
  marksWorld(withOpenMap); LittleTurtleDB = copy(onlyMarks); login("Aly"); logout(); login("Aly", { noOneForAll = true })
  assert(store().oneforall.Default.lmDungeons == true); local _, w = helpPage("Map marks"); assert(w.heading._text == "Map marks" and not w.body._text:find("nobody", 1, true) and #errors == 0)

  -- the help window and the options: OpenMap for the map itself and for the entrances
  marksWorld(withOpenMap); login("Aly")
  reads(helpPage("Map marks"), withMap, "everything applied, with OpenMap")
  fits("everything applied")
  -- a second character: the same page. That the account's parts were set from the first one is
  -- how it always is, and is in the README.
  logout(); login("Bo"); reads(helpPage("Map marks"), withMap, "a second character"); fits("a second character")
  marksWorld({ Questie = true, OpenMap = true }); login("Aly")
  assert(begins(helpPage("Map marks"), "|cffffd100Needs Shortest Path and QuestieDB.|r\n- Nothing is changed until then.\n\nOne addon draws each kind of mark")
    and helpPage("Map marks"):find("\n- Dungeon entrances and the map itself: OpenMap\n", 1, true) and equal(icons(), openMapDefaults), "what it needs is missing: the page says what it would do")
  assert(world.ofa.qol.lmDungeons == nil, "and OneForAll's entrances are not touched while the feature can't be applied")
  fits("what it needs is missing")
  marksWorld({ ShortestPathForever = true, QuestieDB = true }); login("Aly", { tracking = false }); fits("parts skipped and waiting")
  marksWorld(withOpenMap); login("Aly"); world.addons.OpenMap = nil; logout(); login("Aly", { wait = false })
  assert(helpPage("Map marks"):find("nobody until your next login", 1, true)); fits("OpenMap gone, the entrances with it")
  -- the worst there is for this page: Shortest Path gone since, every other part failed with a
  -- long reason, and the player's own changes and choice left
  marksWorld(withOpenMap); login("Aly"); logout(); login("Aly", { wait = false })
  OpenMapCharDB.worldmap.unexploredOwn, OpenMapCharDB.worldmap.unexplored = true, "show"
  local long = ("this did not work at all and here is why "):rep(6)
  for _, name in ipairs({ "tracking", "questie", "nameplates", "oneforall" }) do st("mapmarks").parts[name] = { "failed", long } end
  st("mapmarks").parts.openmap = { "applied", "not in this version of it: guild members; this character's own choice keeps unexplored areas shown" }
  LittleTurtleDB.account.theirs = { mapmarks = { ["sp.level"] = true, ["q.Mailbox"] = true, ["om.flight"] = true, ["ofa.LittleTurtle.lmFlight"] = true } }
  st("mapmarks").theirs = { ["t.Repair"] = true }; st("mapmarks").updateError = long
  world.addons.ShortestPathForever = nil; ShortestPathForeverDB = nil
  local worst = helpPage("Map marks")
  assert(begins(worst, "|cffffd100Couldn't be brought up to date: this did not work") and worst:find("...|r\n- /lt mapmarks tries again.\n\n|cffffd100The town marks are missing: this needs Shortest Path.|r\n- Enable it again, or switch Map marks off.\n\nOne addon draws", 1, true)
    and worst:find("\n\nNot set:\n- Minimap tracking: failed (this did not work at all and...).\n- Questie: failed (this did not work at all and...).\n- and 3 more\n- /lt mapmarks tries again.\n\n", 1, true)
    and worst:find("\n\nLeft as you have it:\n- Your changes in Shortest Path, the game's minimap tracking, Questie, OneForAll and OpenMap.\n- Unexplored areas stay shown: this character's own OpenMap choice.", 1, true)
    and worst:sub(-15) == "OpenMap choice.", worst)
  fits("everything gone wrong at once")
  -- Shortest Path's Nearby services button on the world map ---------------------------------------
  -- The owner, 2026-12-01: "the nearby services button also doesn't need to be on the big map
  -- since it has the tab on the right side". Off, through its game Setting, whose callback hides
  -- the button at once; saved first, in the ledger, and back with the switch. The tab is not touched.
  local function sps() return (LittleTurtleDB.account.ours or {}).mapmarks and LittleTurtleDB.account.ours.mapmarks["sps.nearbyMapButton"] end
  local nearbyLine = "\n- Town services: Shortest Path\n- Nearby services: the tab on the map's right side\n- Flight masters"
  local marksOnly = { enabled = { Layout = false, Keybinds = false, GameSettings = false, OneForAllSetup = false } }   -- (the other features ask for a reload of their own)
  identical(data().shortestPath.settings, { { "nearbyMapButton", false, "the Nearby services button on the map" } }, "the button, and not the tab")
  marksWorld(); LittleTurtleDB = copy(marksOnly); login("Aly", { wait = false })
  assert(mapButton == true and world.spf.nearbyMapButton == true); runTimers()
  assert(world.spf.nearbyMapButton == false and mapButton == false and mapButtonRefreshes == 1, "off, and hidden at once through its Setting")
  assert(world.spf.nearbyTab == true, "the tab beside the map stays")
  assert(sps() == false and equal(store().shortestpath.settings, { nearbyMapButton = true }) and store().shortestpath.switches.nearbyMapButton == nil, "saved apart from the kinds' switches")
  assert(ns.reloadNeeded == false and st("mapmarks").note == nil and #errors == 0)
  assert(helpPage("Map marks"):find(nearbyLine, 1, true), "the help page says where Nearby services is now: "..helpPage("Map marks"))
  -- nothing again at a later login, nor when asked while it is as set
  logout(); login("Aly"); assert(mapButtonRefreshes == 0 and #chat == 0); lt("mapmarks"); assert(mapButtonRefreshes == 0 and mapButton == false)
  -- switched back on by hand in Shortest Path: left at a later look, named, and the page no longer points at the tab
  Settings.SetValue("ShortestPathForever_nearbyMapButton", true); mapButtonRefreshes = 0
  world.addons.OpenMap = true; logout(); login("Aly")   -- (OpenMap arrives, so the feature is looked at again)
  assert(world.spf.nearbyMapButton == true and mapButton == true and mapButtonRefreshes == 0 and LittleTurtleDB.account.theirs.mapmarks["sps.nearbyMapButton"] == true and sps() == nil, "the player's choice stays")
  assert(helpPage("Map marks"):find("\n\nLeft as you have it:\n- Your changes in Shortest Path.", 1, true) and not helpPage("Map marks"):find("Nearby services", 1, true), helpPage("Map marks"))
  lt("mapmarks"); assert(world.spf.nearbyMapButton == false and mapButton == false and LittleTurtleDB.account.theirs == nil and equal(store().shortestpath.settings, { nearbyMapButton = true }), "/lt mapmarks sets it again; the backup is still from before")
  -- the switch off: the button is back at once
  mapButtonRefreshes = 0; ns.reloadNeeded = false
  tick("LittleTurtle_MapMarks_enabled", false)
  assert(world.spf.nearbyMapButton == true and mapButton == true and mapButtonRefreshes == 1 and store() == nil and world.spf.nearbyTab == true)
  tick("LittleTurtle_MapMarks_enabled", true); assert(mapButton == false and equal(store().shortestpath.settings, { nearbyMapButton = true }))
  -- a player who had switched the button off already: nothing saved, nothing put back
  marksWorld(); world.spf = { nearbyMapButton = false }; login("Aly")
  assert(sps() == false and store().shortestpath.settings == nil and mapButtonRefreshes == 0)
  lt("restore mapmarks"); assert(world.spf.nearbyMapButton == false and mapButton == false and mapButtonRefreshes == 0)
  -- a Shortest Path whose table has no such key yet counts it as on, as Shortest Path reads it
  marksWorld(); login("Aly", { wait = false }); world.spf.nearbyMapButton = nil; runTimers()
  assert(world.spf.nearbyMapButton == false and equal(store().shortestpath.settings, { nearbyMapButton = true }))
  -- a second character: the account's setting is not set again
  marksWorld(); login("Aly"); Settings.SetValue("ShortestPathForever_nearbyMapButton", true); logout(); mapButtonRefreshes = 0
  login("Bo"); assert(world.spf.nearbyMapButton == true and mapButtonRefreshes == 0 and st("mapmarks").parts.shortestpath[1] == "kept", "what the player made of it since stays")
  lt("restore mapmarks"); assert(world.spf.nearbyMapButton == true and store() == nil)
  -- A Shortest Path that does not register the button as a game Setting, or whose Setting raises
  -- an error: written into its table, which shows after a reload. The same on the way back.
  for what, breakIt in pairs({
    ["no such Setting"] = function() spfButtonSetting = false end,
    ["the Setting raises an error"] = function() spfButtonError = "the button exploded" end,
    ["no Settings.SetValue"] = function() Settings.SetValue = nil end,
    ["a Setting that does not write its table"] = function() spfButtonError = "ignored" end,
  }) do
    local realSet = Settings.SetValue
    marksWorld(); LittleTurtleDB = copy(marksOnly); login("Aly", { wait = false }); breakIt(); runTimers()
    assert(world.spf.nearbyMapButton == false and mapButton == true and mapButtonRefreshes == 0 and ns.reloadNeeded == true, what..": written, and a reload asked for")
    assert(st("mapmarks").status == "applied" and sps() == false and equal(store().shortestpath.settings, { nearbyMapButton = true }) and #errors == 0, what)
    ns.reloadNeeded = false; lt("restore mapmarks")
    assert(world.spf.nearbyMapButton == true and ns.reloadNeeded == true and store() == nil and #errors == 0, what..": and back the same way")
    Settings.SetValue = realSet
  end
  -- (nothing to write on the way back when the player has switched the button on again by hand: no reload for it)
  marksWorld(); LittleTurtleDB = copy(marksOnly); login("Aly"); spfButtonSetting = false; world.spf.nearbyMapButton = true; ns.reloadNeeded = false
  lt("restore mapmarks"); assert(ns.reloadNeeded == false and world.spf.nearbyMapButton == true and store() == nil, "nothing written, no reload")
  -- (with the Setting there, no reload: the first test above; on the way back too)
  marksWorld(); LittleTurtleDB = copy(marksOnly); login("Aly"); ns.reloadNeeded = false; lt("restore mapmarks"); assert(ns.reloadNeeded == false and mapButton == true)
  -- the page at its fullest with every line of the list there: it still fits
  marksWorld({ ShortestPathForever = true, QuestieDB = true, Questie = true, OpenMap = true }); login("Aly"); logout(); login("Aly", { wait = false })
  OpenMapCharDB.worldmap.unexploredOwn, OpenMapCharDB.worldmap.unexplored = true, "show"
  for _, name in ipairs({ "tracking", "questie", "nameplates", "oneforall" }) do st("mapmarks").parts[name] = { "failed", ("this did not work at all and here is why "):rep(6) } end
  st("mapmarks").parts.openmap = { "applied", "not in this version of it: guild members; this character's own choice keeps unexplored areas shown" }
  LittleTurtleDB.account.theirs = { mapmarks = { ["sp.level"] = true, ["q.Mailbox"] = true, ["om.flight"] = true, ["ofa.LittleTurtle.lmFlight"] = true } }
  st("mapmarks").theirs = { ["t.Repair"] = true }; st("mapmarks").updateError = ("this did not work at all and here is why "):rep(6)
  world.spf.journeyKey = "alt"   -- (and the journey key on Alt, as the feature sets it: two more lines)
  local full = helpPage("Map marks")
  assert(full:find(nearbyLine, 1, true) and full:find("\n- Quests draw on top of other marks\n- Low-level quests are shown too\n", 1, true) and full:find("\n- Dungeon entrances", 1, true), full)
  assert(full:find("\n- Plan a journey: ", 1, true) and full:find("\n\nOpenMap sends your pins", 1, true), full)
  lt("help"); pagesFit("Map marks with every line and everything gone wrong")

  -- Low-level quests ------------------------------------------------------------------------------
  -- The owner, 2026-12-01: "low level quests should be shown as well". Questie's lowLevelStyle
  -- goes to 2 (all of them), in its one profile, and the game tracks its "trivial quests", per
  -- character. Both are saved first, are in the ledgers, and go back with the switch.
  local function qs() return (LittleTurtleDB.account.ours or {}).mapmarks and LittleTurtleDB.account.ours.mapmarks["qs.lowLevelStyle"] end
  marksWorld(); login("Aly", { wait = false })
  assert(world.questie.lowLevelStyle == 1 and me.tracking.TrivialQuests == false); runTimers()
  assert(world.questie.lowLevelStyle == 2 and qs() == 2 and equal(store().questie.settings, { lowLevelStyle = 1, enableTurnins = true }), "Questie shows them; what it showed is saved")
  assert(levelResets == 1 and levelDraws == 1 and levelDrawn == 2 and not levelsEarly and not levelsInCombat, "told the way its own options do it, once")
  assert(me.tracking.TrivialQuests == true and st("mapmarks").backup.tracking.TrivialQuests == false and st("mapmarks").ours["t.TrivialQuests"] == true, "the game tracks them")
  assert(st("mapmarks").note == nil and #errors == 0)
  assert(helpPage("Map marks"):find("\n- Low-level quests are shown too\n", 1, true), "the help page says so")
  -- nothing again at a later login, nor by /lt mapmarks while it is as set
  logout(); login("Aly"); assert(levelDraws == 0 and trackingSets == 0 and #chat == 0)
  lt("mapmarks"); assert(levelDraws == 0 and world.questie.lowLevelStyle == 2 and equal(store().questie.settings, { lowLevelStyle = 1, enableTurnins = true }), "nothing to tell Questie when nothing changed")
  -- changed by hand since: left at a later look, named on the help page, set again only when asked
  world.questie.lowLevelStyle = 3; me.tracking.TrivialQuests = false
  world.addons.OpenMap = true; logout(); login("Aly")   -- (OpenMap arrives, so the feature is looked at again)
  assert(world.questie.lowLevelStyle == 3 and levelDraws == 0 and LittleTurtleDB.account.theirs.mapmarks["qs.lowLevelStyle"] == true and qs() == nil, "the player's choice in Questie stays")
  assert(me.tracking.TrivialQuests == false and st("mapmarks").theirs["t.TrivialQuests"] == true, "and so does the tracking")
  assert(helpPage("Map marks"):find("\n\nLeft as you have it:\n- Your changes in the game's minimap tracking and Questie.", 1, true), helpPage("Map marks"))
  lt("mapmarks")
  assert(world.questie.lowLevelStyle == 2 and levelDraws == 1 and levelDrawn == 2 and me.tracking.TrivialQuests == true and LittleTurtleDB.account.theirs == nil and st("mapmarks").theirs == nil, "/lt mapmarks sets both again")
  assert(equal(store().questie.settings, { lowLevelStyle = 1, enableTurnins = true }) and st("mapmarks").backup.tracking.TrivialQuests == false, "the backups are still from before LittleTurtle")
  -- the switch off: both back, and Questie told again
  levelResets, levelDraws = 0, 0
  tick("LittleTurtle_MapMarks_enabled", false)
  assert(world.questie.lowLevelStyle == 1 and levelResets == 1 and levelDraws == 1 and levelDrawn == 1 and me.tracking.TrivialQuests == false and store() == nil)
  tick("LittleTurtle_MapMarks_enabled", true); assert(world.questie.lowLevelStyle == 2 and levelDrawn == 2 and me.tracking.TrivialQuests == true)
  -- a player who had picked a range of levels in Questie gets that back, not Questie's default
  marksWorld(); world.questie = { townsfolkConfig = copy(questieDefaults), nameplateEnabled = true, lowLevelStyle = 4, enableTurnins = true }; login("Aly")
  assert(world.questie.lowLevelStyle == 2 and equal(store().questie.settings, { lowLevelStyle = 4, enableTurnins = true }))
  lt("restore mapmarks"); assert(world.questie.lowLevelStyle == 4 and levelDrawn == 4)
  -- one who showed them already, and tracked them: nothing to save, nothing to tell, nothing to put back
  marksWorld(); world.questie = { townsfolkConfig = copy(questieDefaults), nameplateEnabled = true, lowLevelStyle = 2, enableTurnins = false }
  login("Aly", { wait = false }); me.tracking.TrivialQuests = true; runTimers()
  assert(qs() == 2 and store().questie.settings == nil and levelDraws == 0 and st("mapmarks").backup.tracking.TrivialQuests == nil and trackingSets == 6)
  identical(store().questie, { ["Flight Master"] = true, Innkeeper = true, Mailbox = true }, "only the pins")
  lt("restore mapmarks"); assert(world.questie.lowLevelStyle == 2 and me.tracking.TrivialQuests == true and levelDraws == 0)
  -- a second character: Questie's setting is the account's and is not set again; the tracking is its own
  marksWorld(); login("Aly"); world.questie.lowLevelStyle = 1; logout()
  login("Bo")
  assert(world.questie.lowLevelStyle == 1 and levelDraws == 0 and equal(store().questie.settings, { lowLevelStyle = 1, enableTurnins = true }), "what the player made of it since stays")
  assert(me.tracking.TrivialQuests == true and st("mapmarks").backup.tracking.TrivialQuests == false and world.chars.Aly.tracking.TrivialQuests == true)
  lt("restore mapmarks"); assert(world.questie.lowLevelStyle == 1 and me.tracking.TrivialQuests == false and world.chars.Aly.tracking.TrivialQuests == true)
  logout(); login("Aly"); assert(me.tracking.TrivialQuests == false, "the first character's tracking goes back at its next login")

  -- Questie is still starting when the setting is written: it reads it as it draws its quests
  -- for the first time, so nothing is called then, and no reload is asked for. It is told once
  -- when it has started. (The pins are as bundled already here: their own redraw would ask for a reload.)
  local marksAlone = { enabled = { Layout = false, Keybinds = false, GameSettings = false, OneForAllSetup = false } }   -- (the other features ask for a reload of their own)
  local pinsOff = copy(questieDefaults); pinsOff["Flight Master"], pinsOff.Innkeeper, pinsOff.Mailbox = false, false, false
  local function starting()
    marksWorld(); world.questie = { townsfolkConfig = copy(pinsOff), nameplateEnabled = true, lowLevelStyle = 1, enableTurnins = true }; questieStarted = nil
    LittleTurtleDB = copy(marksAlone)
    login("Aly")
    assert(st("mapmarks").status == "applied" and world.questie.lowLevelStyle == 2 and levelResets == 0 and levelDraws == 0 and ns.reloadNeeded == false and #errors == 0, "written, not called")
  end
  starting(); runTimers(); assert(levelDraws == 0, "still starting")
  Questie.started = true; runTimers(); assert(levelResets == 1 and levelDraws == 1 and levelDrawn == 2 and not levelsEarly and #timers == 0 and ns.reloadNeeded == false, "told once it has started")
  runTimers(); lt("mapmarks"); assert(levelDraws == 1, "once")
  -- it finishes starting during a fight: told when the fight is over
  starting(); Questie.started = true; combat = true; runTimers()
  assert(levelDraws == 0 and #timers == 0, "not in combat")
  fire("PLAYER_REGEN_ENABLED"); assert(levelDraws == 0, "(still fighting)")
  combat = false; fire("PLAYER_REGEN_ENABLED"); assert(levelDraws == 1 and not levelsInCombat and levelDrawn == 2)
  assert(registered.PLAYER_REGEN_ENABLED == nil, "and no longer listening")
  fire("PLAYER_REGEN_ENABLED"); assert(levelDraws == 1 and levelResets == 1, "once")
  -- a Questie that never finishes starting: nothing is called, nothing is reported
  starting(); for _ = 1, 40 do runTimers() end; assert(levelDraws == 0 and #timers == 0 and #errors == 0 and ns.reloadNeeded == false)
  -- switched off while Questie is starting: its own value is written back, and it is told when it has started
  starting(); lt("restore mapmarks"); assert(world.questie.lowLevelStyle == 1 and levelDraws == 0)
  runTimers(); runTimers(); assert(levelDraws == 0 and #timers == 1, "still waited for, though there is nothing left to hook")
  Questie.started = true; runTimers(); assert(levelDraws == 1 and levelDrawn == 1 and #timers == 0 and #errors == 0)

  -- The two functions are Questie's inside. One that is missing or raises an error leaves the
  -- setting written and asks for a reload; it is never LittleTurtle's error.
  local function levels(prepare)
    marksWorld(); world.questie = { townsfolkConfig = copy(pinsOff), nameplateEnabled = true, lowLevelStyle = 1, enableTurnins = true }; LittleTurtleDB = copy(marksAlone)
    login("Aly", { wait = false }); prepare(); runTimers()
    assert(st("mapmarks").status == "applied" and st("mapmarks").note == nil and world.questie.lowLevelStyle == 2 and qs() == 2 and #errors == 0, "written all the same")
    return ns.reloadNeeded
  end
  local function without(name, module) return function()
    local real = QuestieLoader.ImportModule
    QuestieLoader.ImportModule = function(self, asked) if asked == name then if module == "error" then error("no such module") end return module end return real(self, asked) end
  end end
  assert(levels(function() end) == false and levelDraws == 1, "told")
  assert(levels(without("AvailableQuests", { private = {} })) == true and levelDraws == 0, "a Questie without the module's functions")
  assert(levels(without("AvailableQuests", { ResetLevelRequirementCache = questieAvailable.ResetLevelRequirementCache })) == true and levelResets == 0, "only one of the two: neither is called")
  assert(levels(without("AvailableQuests", { CalculateAndDrawAll = questieAvailable.CalculateAndDrawAll })) == true and levelDraws == 0, "only the other")
  assert(levels(without("AvailableQuests", "error")) == true and levelDraws == 0, "a loader that raises an error")
  assert(levels(without("AvailableQuests", 42)) == true, "something else under that name")
  assert(levels(function() levelError = "reset" end) == true and levelResets == 0 and levelAttempts == 0, "the first raises an error: the second is not called")
  assert(levels(function() levelError = "draw" end) == true and levelResets == 1 and levelDraws == 0, "the second raises an error")
  assert(levels(function() QuestieLoader.ImportModule = nil end) == true, "a loader without ImportModule")
  -- the same for the function that shows or hides the icons it has drawn (the turn-ins)
  assert(levels(function() end) == false and iconRefreshes == 1 and iconsTurnIns == false, "the icons: told")
  assert(levels(function() iconError = true end) == true and levelDraws == 1 and iconRefreshes == 0 and world.questie.enableTurnins == false, "the icons raise an error")
  assert(levels(without("MapIconVisibility", { private = {} })) == true and levelDraws == 1, "a Questie without MapIconVisibility.Refresh")
  -- a Questie that has no such setting: not given one, and the part says so
  marksWorld(); world.questie = { townsfolkConfig = copy(questieDefaults), nameplateEnabled = true }; login("Aly")
  assert(world.questie.lowLevelStyle == nil and world.questie.enableTurnins == nil and qs() == nil and store().questie.settings == nil and levelDraws == 0 and marksSet() and #errors == 0)
  assert(noted("mapmarks") == "Applied (Questie, not in this version of it: low-level quests, turn-in icons)", noted("mapmarks"))
  assert(helpPage("Map marks"):find("\n\nNot set:\n- Questie: not in this version of it: low-level quests, turn-in icons.", 1, true), helpPage("Map marks"))
  lt("restore mapmarks"); assert(world.questie.lowLevelStyle == nil and #errors == 0)
  -- a client whose tracking has no such kind: the others are set, and the remark names it
  marksWorld(); Enum.MinimapTrackingFilter.TrivialQuests = nil; login("Aly")
  assert(me.tracking.TrivialQuests == false and trackingSets == 6 and noted("mapmarks") == "Applied (the game's minimap tracking, not on this client: low-level quests)")
  -- a setting of Questie's that can't be written fails Questie's part by itself: the pins were set already
  marksWorld(); login("Aly", { wait = false })
  local whole = Questie.db.profile
  Questie.db.profile = setmetatable({}, { __index = whole, __newindex = function(_, key, value) if key ~= "lowLevelStyle" then whole[key] = value return end error("questie's levels are read only") end })
  runTimers(); Questie.db.profile = whole
  assert(#errors == 1 and st("mapmarks").status == "applied" and st("mapmarks").parts.questie[1] == "failed" and world.questie.lowLevelStyle == 1 and qs() == nil and levelDraws == 0)
  assert(pins().Mailbox == false and equal(store().questie, { ["Flight Master"] = true, Innkeeper = true, Mailbox = true }), "the pins and their backup stand")
  lt("mapmarks"); assert(world.questie.lowLevelStyle == 2 and equal(store().questie.settings, { lowLevelStyle = 1, enableTurnins = true }) and st("mapmarks").note == nil, "/lt mapmarks tries again")

  -- Questie's quest icons over the other marks on the world map ---------------------------------
  -- The owner, 2026-12-01: "quest icons should also show up on top of everything other than our
  -- player icon". Questie gives an icon its frame level each time it draws it; Map marks runs
  -- after that, once per session, and raises the quest icons on the world map. Nothing is saved.
  local topLine = "\n- Quests draw on top of other marks\n- Low-level"
  local function onTop() return helpPage("Map marks"):find(topLine, 1, true) ~= nil end
  local function hooked() return questieMap.utils.SetDrawOrder ~= questieDrawOrder end
  local function level(frame) return frame:GetFrameLevel() end
  local function levels(list) local out = {} for i, frame in ipairs(list) do out[i] = level(frame) end return out end
  -- one of each kind, in Questie's order of frames
  local function icons()
    return { questIcon({ kind = "complete" }), questIcon({ kind = "available" }), questIcon({ kind = "monster" }), questIcon({ kind = "object" }),
      questIcon({ kind = "complete", mini = true }), questIcon({ kind = "available", manual = true }), questIcon({ pooled = true }), questIcon({ kind = "event" }) }
  end
  local own = { 2056, 2036, 2036, 2036, 2056, 2016, 1, 2036 }       -- Questie's own levels for them
  local raised = { 3102, 3101, 3100, 3100, 2056, 2016, 1, 3100 }    -- turn-ins over available quests over the rest; the others untouched
  identical(data().questIcons, { turnIn = 3102, available = 3101, other = 3100 }, "the levels are in the data file")

  -- a first login: nothing before the first pass, then every quest icon on the map is raised, and
  -- every one Questie draws from then on. Minimap icons, townsfolk pins and pooled frames are not.
  marksWorld(); login("Aly", { wait = false })
  local before = icons()
  identical(levels(before), own, "not before Map marks is applied"); assert(not hooked())
  runTimers()
  assert(hooked() and st("mapmarks").status == "applied" and #errors == 0)
  identical(levels(before), raised, "the icons that were there are raised when Map marks is applied")
  for i, frame in ipairs(before) do assert(frame:HasFixedFrameLevel() == (i ~= 7), "the level stays fixed, as Questie leaves it: "..i) end
  identical(levels(icons()), raised, "and so is every icon drawn later")
  assert(onTop(), "the help page says so")
  identical(st("mapmarks").parts, allParts, "no part in the record")
  identical(LittleTurtleDB.account.mapmarks, { shortestpath = store().shortestpath, questie = store().questie, nameplates = store().nameplates, oneforall = store().oneforall }, "and nothing saved")
  -- the hook is there once, whatever is applied again or switched off and on
  lt("mapmarks"); lt("mapmarks"); tick("LittleTurtle_MapMarks_enabled", false); tick("LittleTurtle_MapMarks_enabled", true); lt("mapmarks")
  arrowLooks, drawOrders = 0, 0
  local one = questIcon({ kind = "complete" })
  assert(level(one) == 3102 and arrowLooks == 1 and drawOrders == 1, "one hook: it looked at the arrow "..arrowLooks.." times")

  -- under the player's arrow. The game's own map has it lower than the levels in the data file:
  -- the icons then go just under it, in the same order
  marksWorld(); login("Aly"); arrowAt(2770)
  identical(levels(icons()), { 2769, 2768, 2767, 2767, 2056, 2016, 1, 2767 }, "just under the arrow of the game's own map")
  arrowAt(3102); identical(levels(icons()), { 3101, 3100, 3099, 3099, 2056, 2016, 1, 3099 }, "an arrow at the highest level itself")
  arrowAt(3103); identical(levels(icons()), raised, "an arrow one above")
  arrowAt(8540); identical(levels(icons()), raised, "OpenMap's arrow is far above")
  arrowAt(1000); identical(levels(icons()), own, "an arrow below Questie's own levels moves nothing: only ever up")
  arrowAt(2038); identical(levels(icons()), own, "and so does one just above them: an icon is only moved when that is up")
  arrowAt(2057); identical(levels(icons()), { 2056, 2055, 2054, 2054, 2056, 2016, 1, 2054 }, "(the turn-in stays where Questie has it, the others go up)")
  -- the arrow has no level until the map first opens, and Questie draws at login: when the map
  -- opens with the arrow somewhere else than the icons were levelled against, they are levelled again
  marksWorld(); login("Aly")
  local early = icons(); identical(levels(early), raised, "before the map was ever open")
  arrowAt(2770); drawOrders = 0; WorldMapFrame:Show(); runTimers()
  identical(levels(early), { 2769, 2768, 2767, 2767, 2056, 2016, 1, 2767 }, "the map opens: under the arrow")
  assert(drawOrders == 5, "through Questie's own function, for its quest icons on the map only: "..drawOrders)
  drawOrders = 0; WorldMapFrame:Hide(); WorldMapFrame:Show(); runTimers(); assert(drawOrders == 0, "the arrow is where it was: nothing is levelled again")
  arrowAt(8540); WorldMapFrame:Hide(); WorldMapFrame:Show(); runTimers(); identical(levels(early), raised, "OpenMap has moved the arrow up")
  arrowAt(nil); drawOrders = 0; WorldMapFrame:Hide(); WorldMapFrame:Show(); runTimers(); assert(drawOrders == 5 and equal(levels(early), raised), "no arrow any more")
  -- (looked at twice as the map opens, at once and half a second later: the game and OpenMap place the arrow in between)
  arrowAt(nil); WorldMapFrame:Hide(); WorldMapFrame:Show(); runTimers(0); identical(levels(early), raised)
  arrowAt(2770); runTimers(); identical(levels(early), { 2769, 2768, 2767, 2767, 2056, 2016, 1, 2767 }, "the second look")
  -- (several arrow pins: the lowest counts)
  arrowAt(2500); arrowPins[2] = CreateFrame("Frame"); arrowPins[2]:SetFrameLevel(8540); WorldMapFrame:Hide(); WorldMapFrame:Show(); runTimers()
  identical(levels(early), { 2499, 2498, 2497, 2497, 2056, 2016, 1, 2497 }, "under the lowest arrow pin")
  -- (a client without timers looks at once)
  local realTimer = C_Timer; C_Timer = nil
  arrowAt(2770); WorldMapFrame:Hide(); WorldMapFrame:Show(); C_Timer = realTimer
  identical(levels(early), { 2769, 2768, 2767, 2767, 2056, 2016, 1, 2767 }, "without C_Timer")

  -- switched off in the middle of a session: Questie's own levels at once, and nothing raised
  -- from then on; switched on again: raised again. The same for /lt restore and /lt disable.
  for _, off in ipairs({ function() tick("LittleTurtle_MapMarks_enabled", false) end, function() lt("restore mapmarks") end, function() lt("disable mapmarks") end }) do
    marksWorld(); login("Aly")
    local there = icons(); identical(levels(there), raised)
    off()
    identical(levels(there), own, "off: Questie's own levels at once")
    identical(levels(icons()), own, "and nothing is raised any more")
    assert(not onTop() and hooked() and #errors == 0, "the page no longer says it; the hook stays for the session and does nothing")
    WorldMapFrame:Show(); arrowAt(2770); WorldMapFrame:Hide(); drawOrders = 0; WorldMapFrame:Show(); runTimers()
    identical(levels(there), own, "nor when the map opens"); assert(drawOrders == 0, "Questie's function is not run for nothing")
    arrowAt(nil); lt("mapmarks")
    identical(levels(there), raised, "on again: raised again"); identical(levels(icons()), raised); assert(onTop())
  end
  -- in combat the settings wait for the fight to end, the icons do not: nothing protected is touched
  marksWorld(); login("Aly"); local fighting = icons(); combat = true
  tick("LittleTurtle_MapMarks_enabled", false); identical(levels(fighting), own, "off in combat: at once"); assert(store() ~= nil, "(the settings wait)")
  combat = false; fire("PLAYER_REGEN_ENABLED"); assert(store() == nil and #errors == 0)
  -- a later login: raised from the start, before the pass after login has run
  marksWorld(); login("Aly"); logout(); login("Aly", { wait = false })
  assert(hooked()); identical(levels(icons()), raised, "a character that is set up already"); runTimers(); assert(#chat == 0 and #errors == 0)
  -- a second character: the same
  login("Bo"); identical(levels(icons()), raised, "a second character")
  -- switched off for the account: not at the next login either
  lt("restore mapmarks"); logout(); login("Bo"); assert(not hooked()); identical(levels(icons()), own, "off stays off")
  -- Map marks does nothing while Shortest Path is missing, and neither does this
  marksWorld({ QuestieDB = true, Questie = true }); login("Aly")
  assert(not hooked() and status("mapmarks") == "needs" and not onTop()); identical(levels(icons()), own, "not while the feature needs something")
  -- without Questie there is nothing to hook
  marksWorld({ ShortestPathForever = true, QuestieDB = true }); login("Aly"); assert(st("mapmarks").status == "applied" and not onTop() and #timers == 0 and #errors == 0)

  -- OpenMap lifts Questie's icons over its art through a hook on the same function, and only
  -- those that are under it. Whichever hook came first, ours ends on top; and switched off, the
  -- icons are back on OpenMap's levels.
  local function openMapLift()
    hooksecurefunc(questieMap.utils, "SetDrawOrder", function(frame)
      if frame.miniMapIcon == false and level(frame) <= 2100 then
        frame:SetFixedFrameLevel(false); frame:SetFrameLevel(2101 + level(frame) - 2015); frame:SetFixedFrameLevel(true)
      end
    end)
  end
  local lifted = { 2142, 2122, 2122, 2122, 2056, 2102, 1, 2122 }
  marksWorld(); login("Aly"); openMapLift()                          -- OpenMap's hook after ours
  local a = icons(); identical(levels(a), { 3102, 3101, 3100, 3100, 2056, 2102, 1, 3100 }, "OpenMap's hook after ours")
  lt("restore mapmarks"); identical(levels(a), lifted, "off: OpenMap's levels")
  marksWorld(); login("Aly", { wait = false }); openMapLift(); runTimers()   -- OpenMap's hook before ours
  a = icons(); identical(levels(a), { 3102, 3101, 3100, 3100, 2056, 2102, 1, 3100 }, "OpenMap's hook before ours")
  lt("restore mapmarks"); identical(levels(a), lifted, "off: OpenMap's levels")
  -- Questie 12.21.0 with OpenMap 0.8.19.2: OpenMap no longer hooks, it moves the whole range
  -- Questie draws its map icons from (here to 2200, the townsfolk to 2150). Raised as before; and
  -- whenever Map marks runs Questie's function itself (switched off, on again in the session, the
  -- arrow moved), the icons keep that range instead of dropping to Questie's default under
  -- OpenMap's art. Minimap icons keep Questie's own levels throughout.
  local based = { 2240, 2220, 2220, 2220, 2056, 2150, 1, 2220 }
  local basedRaised = { 3102, 3101, 3100, 3100, 2056, 2150, 1, 3100 }
  marksWorld(); login("Aly"); questieSetBase(2200, 2150)
  a = icons(); identical(levels(a), basedRaised, "OpenMap's base: raised as before")
  lt("restore mapmarks"); identical(levels(a), based, "off: OpenMap's range, not Questie's default")
  identical(levels(icons()), based, "and what Questie draws from then on has it too")
  lt("mapmarks"); identical(levels(a), basedRaised, "on again: raised again")
  arrowAt(2770); WorldMapFrame:Show(); runTimers()
  identical(levels(a), { 2769, 2768, 2767, 2767, 2056, 2150, 1, 2767 }, "levelled again under the arrow, the townsfolk on OpenMap's range")
  arrowAt(nil); WorldMapFrame:Hide()
  questieSetBase(nil); identical(levels(a), raised, "OpenMap gives Questie its own levels back")
  lt("restore mapmarks"); identical(levels(a), own, "off: Questie's own levels again")
  -- a minimap icon drawn last says nothing about the world map's base
  marksWorld(); login("Aly"); questieSetBase(2200, 2150); a = icons(); questIcon({ kind = "available", mini = true })
  lt("restore mapmarks"); identical(levels(a), based, "a minimap icon drawn last does not reset it")
  -- a base set before the hook was there is not known until Questie next draws a world map icon
  -- (it keeps the base to itself): raised all the same, and noted from that next draw
  marksWorld(); login("Aly", { wait = false }); a = icons(); questieSetBase(2200, 2150); runTimers()
  identical(levels(a), basedRaised, "a base set before the pass: raised all the same")
  questIcon({ kind = "monster" }); lt("restore mapmarks"); identical(levels(a), based, "and known from Questie's next draw")

  -- Questie is still starting when Map marks is applied: looked at again every two seconds, and
  -- hooked once it has started; the icons that were drawn meanwhile are raised then
  marksWorld(); questieStarted = nil; login("Aly")
  assert(st("mapmarks").status == "applied" and not hooked() and #timers == 1 and timers[1].delay == 2 and not onTop())
  local meanwhile = icons(); identical(levels(meanwhile), own)
  runTimers(); assert(not hooked() and #timers == 1, "still starting: waited for again")
  lt("mapmarks"); assert(#timers == 1, "and asked for again meanwhile: still one timer")
  local _, open = helpPage("Map marks"); assert(not open.body._text:find(topLine, 1, true))
  Questie.started = true; runTimers()
  assert(hooked() and #timers == 0 and #errors == 0); identical(levels(meanwhile), raised, "raised once Questie has started")
  assert(open.body._text:find(topLine, 1, true), "the open help page follows"); assert(onTop())
  -- a Questie that never gets there: given up after thirty looks, without a word
  marksWorld(); questieStarted = nil; login("Aly")
  local looks = 0; while #timers > 0 do looks = looks + 1; assert(looks < 100, "it never stops waiting"); runTimers() end
  assert(looks == 30 and not hooked() and #errors == 0 and #chat > 0 and not said("Questie"), "thirty looks, got "..looks)
  identical(levels(icons()), own)
  -- switched off while waiting: the timer finds nothing to do, also when Questie starts after all
  marksWorld(); questieStarted = nil; login("Aly"); lt("restore mapmarks"); Questie.started = true; runTimers()
  assert(not hooked() and #timers == 0 and #errors == 0)
  -- a client without timers does not wait: the next apply looks again
  marksWorld(); questieStarted = nil; login("Aly", { wait = false }); runTimers(); timers = {}
  realTimer = C_Timer; C_Timer = nil; lt("mapmarks"); C_Timer = realTimer
  assert(not hooked() and #timers == 0 and #errors == 0); Questie.started = true; lt("mapmarks"); assert(hooked())

  -- Everything it works through is Questie's inside. A piece that is missing or has changed
  -- leaves it doing nothing, without an error, and the help page without its line.
  for what, breakIt in pairs({
    ["no loader"] = function() QuestieLoader = nil end,
    ["a loader without ImportModule"] = function() QuestieLoader = {} end,
    ["a loader that raises an error"] = function() local real = QuestieLoader.ImportModule
      QuestieLoader.ImportModule = function(self, name) if name == "QuestieMap" then error("no such module") end return real(self, name) end end,
    ["no such module"] = function() questieMap = nil end,
    ["a module without utils"] = function() questieMap.utils = nil end,
    ["utils without the function"] = function() questieMap.utils.SetDrawOrder = nil end,
    ["the function is something else"] = function() questieMap.utils.SetDrawOrder = "2016" end,
  }) do
    marksWorld(); login("Aly", { wait = false }); breakIt(); runTimers()
    assert(st("mapmarks").status == "applied" and st("mapmarks").note == nil and #errors == 0 and #timers == 0 and marksSet({ questie = QuestieLoader ~= nil and nil }), what)
    assert(not onTop(), what..": the page does not say it")
    lt("restore mapmarks"); assert(#errors == 0 and store() == nil, what..": and off again")
  end
  -- a client without hooksecurefunc
  local realHook = hooksecurefunc
  marksWorld(); login("Aly", { wait = false }); hooksecurefunc = nil; runTimers(); hooksecurefunc = realHook
  assert(st("mapmarks").status == "applied" and #errors == 0 and not hooked() and not onTop())
  -- hooksecurefunc itself raises an error
  marksWorld(); login("Aly", { wait = false }); hooksecurefunc = function() error("hooks are locked") end; runTimers(); hooksecurefunc = realHook
  assert(st("mapmarks").status == "applied" and #errors == 0 and not hooked() and not onTop())
  -- no world map to ask for the arrow, or one that cannot be asked: the levels of the data file
  marksWorld(); login("Aly", { wait = false }); WorldMapFrame = nil; runTimers()
  assert(hooked() and #errors == 0); identical(levels(icons()), raised, "without WorldMapFrame")
  marksWorld(); login("Aly", { wait = false }); WorldMapFrame.EnumeratePinsByTemplate = false; WorldMapFrame.HookScript = false; runTimers()
  assert(hooked() and #errors == 0); identical(levels(icons()), raised, "a map without the function")

  -- What runs inside Questie's drawing never raises an error into it: the icon keeps Questie's level
  marksWorld(); login("Aly")
  arrowError = "the map exploded"; identical(levels(icons()), own, "asking for the arrow raises an error"); assert(#errors == 0)
  WorldMapFrame:Show(); runTimers(); assert(#errors == 0, "also when the map opens")
  arrowError = nil
  arrowPins = { {} }; identical(levels(icons()), own, "an arrow that is not a frame"); arrowAt(nil)
  local odd = questIcon({ kind = "complete", draw = false })
  odd.SetFrameLevel = function(_, to) if to > 2100 then error("levels are locked") end end; odd.GetFrameLevel = function() return 2056 end
  questieMap.utils.SetDrawOrder(odd); assert(#errors == 0, "a frame that cannot be levelled")
  odd = questIcon({ kind = "complete", draw = false }); odd.data = "complete"
  questieMap.utils.SetDrawOrder(odd); assert(level(odd) == 3100 and #errors == 0, "data that is not a table: taken as any other icon")
  odd = questIcon({ kind = "complete", draw = false }); odd.miniMapIcon = nil
  questieMap.utils.SetDrawOrder(odd); assert(level(odd) == 2056, "a frame that does not say it is a map icon is left alone")
  -- Questie's own function raising an error while Map marks runs it over the icons: trapped, and
  -- the switch still does everything else
  marksWorld(); login("Aly"); local stuckIcons = icons()
  drawOrderError = "questie's drawing exploded"; tick("LittleTurtle_MapMarks_enabled", false); drawOrderError = nil
  assert(#errors == 0 and store() == nil and st("mapmarks") == nil and equal(world.spf, spfDefaults), "switched off all the same")
  identical(levels(stuckIcons), raised, "(the icons keep their level until Questie draws them again)")
  identical(levels(icons()), own, "and what Questie draws from then on has its own")
  -- and for one icon only: the others still go back
  marksWorld(); login("Aly"); stuckIcons = icons(); stuckIcons[2].explodes = "this one exploded"
  lt("restore mapmarks"); assert(#errors == 0)
  identical(levels(stuckIcons), { 2056, 3101, 2036, 2036, 2056, 2016, 1, 2036 }, "every icon but the one Questie could not draw")
  -- a frame name that is taken by something else is passed over without an error
  marksWorld(); login("Aly"); local some = icons(); questIconNames[#questIconNames + 1] = "QuestieFrame9"; QuestieFrame9 = "not a frame"
  some[9] = questIcon({ kind = "complete" }); assert(some[9]:GetName() == "QuestieFrame10")
  lt("restore mapmarks"); assert(#errors == 0); identical(levels(some), { 2056, 2036, 2036, 2036, 2056, 2016, 1, 2036, 2056 })

  -- Questie 12.21.0 and later: Questie.API.SetWorldMapIconBaseFrameLevel(level, manualLevel).
  -- Questie then levels every world map icon from that base itself: its quest icons 4 to 7 over
  -- it, its turn-ins 8 over it, its townsfolk from manualLevel. Map marks asks for a base whose
  -- turn-ins are at the data file's turnIn, under the arrow as before, and touches no frame of
  -- Questie's and no function of its insides. The call holds one request for every addon: what
  -- another addon (OpenMap) asked for is kept, Map marks asks again over it only where that is up,
  -- leaves its townsfolk level alone, and gives it back when switched off.
  do
    local api
    local function withApi(o) questieApiSetup = function() api = questieApi(o) return api end end
    local function asked() return api.calls[#api.calls] end
    -- a first login: nothing before the pass, then one request; no hook on Questie's function,
    -- and the icons keep the levels Questie gives them
    marksWorld(); withApi(); login("Aly", { wait = false })
    local before = icons(); identical(levels(before), own); assert(#api.calls == 0 and not onTop())
    runTimers()
    assert(st("mapmarks").status == "applied" and #errors == 0 and not hooked(), "no hook on Questie's function")
    identical(api.calls, { { 3094, 2016 } }, "one request: turn-ins at 3102, quest icons 3098 to 3101, townsfolk where Questie has them")
    identical(levels(before), own, "no frame of Questie's is touched"); identical(levels(icons()), own, "nor one drawn later")
    assert(onTop(), "the help page says so")
    identical(LittleTurtleDB.account.mapmarks, { shortestpath = store().shortestpath, questie = store().questie, nameplates = store().nameplates, oneforall = store().oneforall }, "and nothing saved")
    -- applied again, or switched off and on: no request that is already in force is made again
    lt("mapmarks"); lt("mapmarks"); assert(#api.calls == 1, "asked once")
    -- under the arrow: the turn-ins just under it, the range below them
    arrowAt(2770); WorldMapFrame:Show(); runTimers(); identical(asked(), { 2761, 2016 }, "under the arrow of the game's own map")
    local n = #api.calls; WorldMapFrame:Hide(); WorldMapFrame:Show(); runTimers(); assert(#api.calls == n, "the arrow where it was: nothing asked")
    arrowAt(8540); WorldMapFrame:Hide(); WorldMapFrame:Show(); runTimers(); identical(api.base, { 3094, 2016 }, "OpenMap's arrow is far above")
    arrowAt(1000); WorldMapFrame:Hide(); WorldMapFrame:Show(); runTimers(); assert(api.base == false, "an arrow under Questie's own levels: Questie's own, only ever up")
    arrowAt(nil); WorldMapFrame:Hide(); WorldMapFrame:Show(); runTimers(); identical(api.base, { 3094, 2016 }, "no arrow")
    -- switched off: Questie's own again, at once; on again: asked again
    for _, off in ipairs({ function() tick("LittleTurtle_MapMarks_enabled", false) end, function() lt("restore mapmarks") end, function() lt("disable mapmarks") end }) do
      marksWorld(); withApi(); login("Aly"); identical(api.base, { 3094, 2016 })
      off(); assert(api.base == false and not onTop() and #errors == 0, "off: cleared, Questie's own levels")
      lt("mapmarks"); identical(api.base, { 3094, 2016 }, "on again"); assert(onTop())
    end
    -- another addon asks for its own base (OpenMap does, on its map): Map marks asks again over
    -- it and keeps its townsfolk level; switched off, the other addon's request is in force again
    marksWorld(); withApi(); login("Aly")
    Questie.API.SetWorldMapIconBaseFrameLevel(2102, 2081); identical(api.base, { 3094, 2081 }, "asked again over OpenMap's, its townsfolk level kept")
    Questie.API.SetWorldMapIconBaseFrameLevel(2102); identical(api.base, { 3094, 2102 }, "(a request without a townsfolk level: its townsfolk on its base)")
    Questie.API.SetWorldMapIconBaseFrameLevel(3500, 2081); identical(api.base, { 3500, 2081 }, "one above Map marks' is left: only ever up")
    Questie.API.SetWorldMapIconBaseFrameLevel(2102, 2081); identical(api.base, { 3094, 2081 })
    Questie.API.ClearWorldMapIconBaseFrameLevel(); identical(api.base, { 3094, 2016 }, "another addon's clear: asked again, the townsfolk on Questie's own")
    Questie.API.SetWorldMapIconBaseFrameLevel(2102, 2081); lt("restore mapmarks"); identical(api.base, { 2102, 2081 }, "off: OpenMap's request again")
    Questie.API.SetWorldMapIconBaseFrameLevel(nil); assert(api.base == false, "and nothing of Map marks' while it is off")
    assert(#errors == 0)
    -- the other addon asked as soon as Questie was ready, before Map marks was applied: heard all the same
    marksWorld(); withApi(); login("Aly", { wait = false })
    Questie.API.SetWorldMapIconBaseFrameLevel(2102, 2081); runTimers(); identical(api.base, { 3094, 2081 })
    lt("restore mapmarks"); identical(api.base, { 2102, 2081 }, "and given back")
    -- a later login: asked from the start
    marksWorld(); withApi(); login("Aly"); logout(); login("Aly", { wait = false }); identical(api.base, { 3094, 2016 }, "a character that is set up already")
    -- Questie has started and its API is not ready yet: waited for, then asked
    marksWorld(); withApi({ ready = false }); login("Aly")
    assert(#api.calls == 0 and not onTop() and #timers == 1 and timers[1].delay == 2 and #errors == 0, "waited for")
    api.isReady = true; runTimers(); identical(api.base, { 3094, 2016 }); assert(onTop() and #timers == 0)
    -- (a request another addon makes before Questie is ready changes nothing, and is not kept)
    marksWorld(); withApi({ ready = false }); login("Aly", { wait = false })
    Questie.API.SetWorldMapIconBaseFrameLevel(2102, 2081); api.isReady = true; runTimers(); runTimers(); identical(api.base, { 3094, 2016 })
    -- a call that raises an error: nothing comes of it, without an error of LittleTurtle's
    marksWorld(); withApi({ explodes = "the api exploded" }); login("Aly"); assert(#errors == 0 and st("mapmarks").status == "applied")
    lt("restore mapmarks"); assert(#errors == 0 and store() == nil)
    -- Map marks does nothing while Shortest Path is missing, and neither does this
    marksWorld({ QuestieDB = true, Questie = true }); withApi(); login("Aly"); assert(#api.calls == 0 and not onTop())
  end
  marksWorld(withOpenMap); login("Aly")
  assert(box("LittleTurtle_MapMarks_enabled").tooltip == ns.modules.MapMarks.desc and ns.modules.MapMarks.desc:find("so nothing shows twice", 1, true) and ns.modules.MapMarks.desc:find("OpenMap then sends the pins you drop to your group and adds theirs", 1, true), "the switch's tooltip: what it does, and what OpenMap then sends")
  -- The game's own coordinates, and Shortest Path's guidance (the owner's list, 2026-12-02) -------
  -- "coordinates -> disabled (in all applicable addons/settings)": the game's three settings go
  -- to "0". OpenMap holds two of them at "0" itself while its own coordinates show, and keeps
  -- the player's values aside: they are written after OpenMap has let go, so that what is saved
  -- is the player's value and not OpenMap's "0".
  -- Shortest Path: the arrow's label "distance" (the owner, 2026-12-02: no time under the arrow;
  -- it was "both" in v3), and the journey tracker of the Forever addons loose
  -- at the top left and locked, through the tracker's own functions (a value written into its
  -- store is undone when the Forever addons reconcile their copies at login). And since
  -- 2026-12-03 its journey key Alt, so that Alt-click plans on Questie's icons as well.
  do
    local player, cursor, minimap = "worldMapShowPlayerCoords", "worldMapShowCursorCoords", "minimapShowPlayerCoords"
    local function coords() return { world.cvars[player], world.cvars[cursor], world.cvars[minimap] } end
    local function held() return OpenMapCharDB and OpenMapCharDB.worldmap.cvars or {} end
    -- the journey tracker (ForeverCore's TrackerHost, 1.51.4): plain functions; GetSettings hands
    -- out its settings, and here a copy of them, so that only its own functions change anything
    local tracker, calls
    local function host()
      tracker, calls = tracker or { placement = "under", attached = true, locked = false, scale = 1 }, { save = 0, place = 0, lock = 0 }
      return {
        GetSettings = function(...) assert(select("#", ...) == 0, "host.GetSettings()") return copy(tracker) end,
        SavePosition = function(x, y) assert(type(x) == "number" and type(y) == "number", "host.SavePosition(x, y)") calls.save = calls.save + 1; tracker.x, tracker.y, tracker.attached = x, y, false end,
        SetPlacement = function(value) assert(value == "under" or value == "left", "host.SetPlacement(place)") calls.place = calls.place + 1; tracker.placement, tracker.x, tracker.y, tracker.attached = value, nil, nil, value == "under" end,
        SetAttached = function(value) calls.place = calls.place + 1; tracker.placement, tracker.x, tracker.y, tracker.attached = value and "under" or "left", nil, nil, value and true or false end,
        SetLocked = function(value) assert(type(value) == "boolean", "host.SetLocked(true or false)") calls.lock = calls.lock + 1; tracker.locked = value end,
      }
    end
    -- o.map = false: without OpenMap. The player has their own coordinates: on the map for
    -- themselves, off for the cursor, on at the minimap. The arrow's label is one the player chose, "time".
    local function guideWorld(o)
      o = o or {}
      marksWorld(o.map == false and everything or withOpenMap); LittleTurtleDB = copy(onlyMarks)
      if o.map == false then world.addons.OpenMap = nil end
      world.cvars[player], world.cvars[cursor], world.cvars[minimap] = "1", "0", "1"
      tracker = nil; ForeverCore, ForeverTrackerHost = { TrackerHost = host() }, nil
      arrowLabels, journeyKeys = 0, 0
    end
    local function first(o) login("Aly", { wait = false }); world.spf.arrowLabel, world.spf.journeyKey = o == "default" and "distance" or "time", "shift"; if type(o) == "function" then o() end runTimers() end
    local function marksLines() local n = 0 for _, text in ipairs(chat) do if text:find("Map marks", 1, true) then n = n + 1 end end return n end
    identical(data().coordinates, { { player, "0" }, { cursor, "0" }, { minimap, "0" } }, "the game's three coordinate settings, off")
    identical(data().guidance, { arrowLabel = "distance", tracker = { x = 0, y = 0 }, locked = true, journeyKey = "alt" }, "Shortest Path's guidance")

    -- A new install of OpenMap has no "When reopening the map" saved yet (it reads a missing one
    -- as "player"): the setting is still set, with that as what was there. Its minimap button
    -- follows at once, through the function its own menu runs for it.
    marksWorld(withOpenMap); LittleTurtleDB = copy(onlyMarks); world.openMapFresh = true; login("Aly", { wait = false })
    assert(OpenMapDB.worldmap.reopenView == nil and openMapButton == false, "(a new OpenMap: nothing saved for it, no minimap button)")
    runTimers()
    assert(OpenMapDB.worldmap.reopenView == "zoom" and store().openmap.reopenView == "player" and openMapButton == true and openMapLaunchers == 1, "a new OpenMap: reopening is set, and its minimap button is shown at once")
    assert(OpenMapDB.worldmap.zoomHidePinsOff == true and OpenMapDB.worldmap.softenOff == true, "with OpenMap's two markers, so that its second login does not undo two of them")
    login("Aly"); assert(OpenMapDB.worldmap.soften == true and OpenMapDB.worldmap.zoomHidePins == true and OpenMapDB.worldmap.reopenView == "zoom" and #chat == 0, "a new OpenMap's second login: nothing is undone")
    lt("restore mapmarks"); assert(OpenMapDB.worldmap.reopenView == "player" and OpenMapDB.worldmap.minimapButton == false and openMapButton == false, "off: back, and the button goes")

    -- With OpenMap, its map built: it holds the player's "1" aside at login
    guideWorld(); first(function() assert(world.cvars[player] == "0" and held()[player] == "1" and held()[cursor] == nil, "(OpenMap holds the two while its own coordinates show)") end)
    assert(OpenMapDB.worldmap.coords == false and next(held()) == nil, "OpenMap's coordinates are off, and it has let go")
    identical(coords(), { "0", "0", "0" }, "the game's coordinates are off, all three")
    identical(store().coordinates, { [player] = "1", [minimap] = "1" }, "saved: the player's own values, not OpenMap's 0; nothing for the one that was off already")
    assert(marksLines() == 1 and not said("coordinates follow") and ns.reloadNeeded == false, "one line, nothing about waiting: "..table.concat(chat, " | "))
    -- the arrow's label through the game's Setting, the tracker through its own functions, once each
    assert(world.spf.arrowLabel == "distance" and arrowLabels == 1, "the arrow's label, through its Setting")
    assert(world.spf.journeyKey == "alt" and journeyKeys == 1, "the journey key, through its Setting")
    assert(tracker.x == 0 and tracker.y == 0 and tracker.attached == false and tracker.locked == true and calls.save == 1 and calls.lock == 1 and calls.place == 0, "the tracker loose at the top left and locked, through its own functions")
    identical(store().guidance, { arrow = "time", position = { placement = "under", attached = true }, locked = false, journeyKey = "shift" }, "what was there is saved")
    local plan = "\n- Everything else: OneForAll\n- Plan a journey: Alt-click a quest icon or any spot on the map\n- On the minimap: Ctrl-click a quest icon\n"
    assert(helpPage("Map marks"):find(plan, 1, true), "the help page says how a journey is planned: "..helpPage("Map marks"))
    assert(world.spf.onlyMyProfessions == false, "'only my professions' is not set (the owner, 2026-12-02)")
    -- the next login: nothing again
    login("Aly"); assert(#chat == 0 and calls.save == 1 and calls.lock == 1 and arrowLabels == 1 and journeyKeys == 1 and next(held()) == nil, "nothing at the next login: "..table.concat(chat, " | ")); identical(coords(), { "0", "0", "0" })
    -- a second character: the account's backup stays the first one's
    login("Bo"); identical(store().coordinates, { [player] = "1", [minimap] = "1" }, "a second character does not save LittleTurtle's 0 as what was there"); assert(calls.save == 1 and calls.lock == 1)
    -- changed by hand since: the map's coordinates on again, the tracker dragged and unlocked. A later LittleTurtle leaves all of it
    world.cvars[player] = "1"; tracker.x, tracker.y, tracker.locked = 40, -80, false; world.spf.arrowLabel, world.spf.journeyKey = "both", "shift"; logout()
    newVersion = function(ns) ns.mapMarks.guidance.tracker = { x = 10, y = -10 }; ns.mapMarks.openMap[1][3] = "flight masters!" end
    login("Aly")
    assert(world.cvars[player] == "1" and tracker.x == 40 and tracker.locked == false and world.spf.arrowLabel == "both" and world.spf.journeyKey == "shift" and calls.save == 1 and calls.lock == 1, "what the player changed by hand is left")
    local own = LittleTurtleDB.account.theirs.mapmarks
    assert(own["coords."..player] and own["guide.position"] and own["guide.locked"] and own["guide.arrow"] and own["guide.journeyKey"], "and remembered as theirs")
    assert(not helpPage("Map marks"):find("Plan a journey", 1, true), "with the key on Shift the help page says nothing of it")
    newVersion = nil
    -- switched off: what is still LittleTurtle's goes back, what the player changed stays
    lt("restore mapmarks")
    identical(coords(), { "0", "0", "1" }, "off: the minimap's coordinates are back; the map's, which the player had switched on, are OpenMap's to hold again")
    assert(OpenMapDB.worldmap.coords == true and held()[player] == "1", "OpenMap's own coordinates are back on, and it holds the player's value again")
    assert(tracker.x == 40 and tracker.locked == false and world.spf.arrowLabel == "both" and world.spf.journeyKey == "shift" and store() == nil and #errors == 0, "the tracker, the label and the key the player changed are left")

    -- untouched, then switched off: everything back as it was
    guideWorld(); first(); lt("restore mapmarks")
    assert(OpenMapDB.worldmap.coords == true and held()[player] == "1" and world.cvars[minimap] == "1" and world.cvars[cursor] == "0", "off: the coordinates as before, in OpenMap's hold")
    assert(tracker.placement == "under" and tracker.x == nil and tracker.attached == true and tracker.locked == false and calls.place == 1 and calls.lock == 2 and world.spf.arrowLabel == "time", "the tracker back under the quest tracker, unlocked; the label back")
    assert(world.spf.journeyKey == "shift" and journeyKeys == 2, "and the journey key back on Shift, through its Setting")
    assert(store() == nil and (LittleTurtleDB.account.ours or {}).mapmarks == nil and #errors == 0)
    logout(); identical(coords(), { "1", "0", "1" }, "and at logout OpenMap gives the game its values back")

    -- The arrow's label after v3. The release v3 set "both" (the time left and the distance);
    -- the owner took the time out again on 2026-12-02. A character v3 set up has "distance"
    -- at its next login, through the Setting, said once; what was there before v3 stays saved.
    local function arrowV3(ns) ns.mapMarks.guidance.arrowLabel = "both" end
    guideWorld(); newVersion = arrowV3; first("default")
    assert(world.spf.arrowLabel == "both" and store().guidance.arrow == "distance", "(v3: both, over Shortest Path's default)")
    newVersion = nil; arrowLabels = 0; login("Aly")
    assert(world.spf.arrowLabel == "distance" and arrowLabels == 1, "a v3 setup: the time is gone from under the arrow")
    assert(said("brought up to date: Map marks") and store().guidance.arrow == "distance" and not (LittleTurtleDB.account.theirs.mapmarks or {})["guide.arrow"], table.concat(chat, " | "))
    assert(tracker.x == 0 and tracker.locked == true and calls.save == 1 and calls.lock == 1, "the journey tracker is not touched for it")
    login("Aly"); assert(#chat == 0 and arrowLabels == 1, "once")
    -- one who had chosen "time" by hand since v3: left, and theirs
    guideWorld(); newVersion = arrowV3; first("default"); world.spf.arrowLabel = "time"; logout()
    newVersion = nil; arrowLabels = 0; login("Aly")
    assert(world.spf.arrowLabel == "time" and arrowLabels == 0 and LittleTurtleDB.account.theirs.mapmarks["guide.arrow"], "a label the player chose since is left")
    lt("restore mapmarks"); assert(world.spf.arrowLabel == "time", "also when it is switched off")
    -- a new player on Shortest Path's own "distance": nothing to write or to save; a label
    -- they choose later is theirs
    guideWorld(); first("default")
    assert(world.spf.arrowLabel == "distance" and arrowLabels == 0 and store().guidance.arrow == nil, "already the distance: not written, nothing saved")
    world.spf.arrowLabel = "both"; logout(); login("Aly"); assert(world.spf.arrowLabel == "both" and arrowLabels == 0, "chosen by hand later: left")
    lt("restore mapmarks"); assert(world.spf.arrowLabel == "both")

    -- OpenMap's map is not built yet: it does not let go now. The two it holds wait, the
    -- minimap's is written; the next login, with OpenMap's coordinates off, finishes it.
    guideWorld(); openMapBuilt = false; first()
    assert(OpenMapDB.worldmap.coords == false and held()[player] == "1" and world.cvars[minimap] == "0", "OpenMap still holds: nothing is written over its hold")
    identical(store().coordinates, { [minimap] = "1" }, "and its 0 is not saved as the player's")
    assert(marksLines() == 1 and said("the game's map coordinates follow after OpenMap releases them"), table.concat(chat, " | "))
    logout(); assert(world.cvars[player] == "1", "(OpenMap gives the value back at logout)")
    openMapBuilt = true; login("Aly")
    identical(coords(), { "0", "0", "0" }, "the next login: off"); identical(store().coordinates, { [player] = "1", [minimap] = "1" }, "with the player's value saved")
    assert(marksLines() <= 1 and next(held()) == nil, table.concat(chat, " | "))
    login("Aly"); assert(#chat == 0, "and then nothing more")

    -- Without OpenMap: written at once
    guideWorld({ map = false }); first()
    identical(coords(), { "0", "0", "0" }, "without OpenMap"); identical(store().coordinates, { [player] = "1", [minimap] = "1" })
    lt("restore mapmarks"); identical(coords(), { "1", "0", "1" }, "and back")
    -- a client without one of the settings: the others are set, no error
    guideWorld({ map = false }); world.cvars[minimap] = nil; first()
    assert(world.cvars[player] == "0" and world.cvars[minimap] == nil and store().coordinates[minimap] == nil and #errors == 0, "a setting this client does not have")

    -- The tracker the player had dragged before LittleTurtle came: that place is what comes back
    guideWorld({ map = false }); tracker = { placement = "under", attached = false, x = 300, y = -200, locked = true }; ForeverCore.TrackerHost = host(); first()
    assert(tracker.x == 0 and tracker.y == 0 and calls.save == 1 and calls.lock == 0, "from a dragged place; it was locked already")
    identical(store().guidance, { arrow = "time", position = { x = 300, y = -200 }, journeyKey = "shift" }, "the dragged place is saved; nothing for the lock")
    lt("restore mapmarks"); assert(tracker.x == 300 and tracker.y == -200 and tracker.locked == true and calls.save == 2, "and comes back")
    -- the older global of the Forever addons, and a tracker without some of its functions
    guideWorld({ map = false }); ForeverTrackerHost, ForeverCore = ForeverCore.TrackerHost, nil; first()
    assert(tracker.x == 0 and tracker.locked == true, "the tracker by its other name")
    guideWorld({ map = false }); ForeverCore.TrackerHost.SetLocked = nil; first()
    assert(tracker.x == 0 and tracker.locked == false and store().guidance.locked == nil and #errors == 0, "a tracker without SetLocked: its place only")
    guideWorld({ map = false }); ForeverCore.TrackerHost.SavePosition = nil; first()
    assert(tracker.x == nil and tracker.locked == true and store().guidance.position == nil and #errors == 0, "a tracker without SavePosition: its lock only")
    guideWorld({ map = false }); ForeverCore.TrackerHost.GetSettings = function() error("no") end; first()
    assert(tracker.x == nil and tracker.locked == false and world.spf.arrowLabel == "distance" and st("mapmarks").status == "applied" and #errors == 0, "a tracker that can't be read: the label only")
    guideWorld({ map = false }); ForeverCore = nil; first()
    assert(world.spf.arrowLabel == "distance" and st("mapmarks").status == "applied" and #errors == 0, "no tracker at all")
    -- a Shortest Path without the label, and one that has not registered its Setting
    guideWorld({ map = false }); login("Aly", { wait = false }); runTimers()
    assert(world.spf.arrowLabel == nil and store().guidance.arrow == nil, "a Shortest Path without an arrow label is not given one")
    assert(world.spf.journeyKey == nil and store().guidance.journeyKey == nil and journeyKeys == 0, "nor one without a journey key")
    guideWorld({ map = false }); spfArrowSetting = false; first()
    assert(world.spf.arrowLabel == "distance" and arrowLabels == 0 and ns.reloadNeeded == true, "without its Setting: written into its table, and a reload is wanted"); spfArrowSetting = true
    guideWorld({ map = false }); spfKeySetting = false; first()
    assert(world.spf.journeyKey == "alt" and journeyKeys == 0 and ns.reloadNeeded == true, "the journey key without its Setting: the same"); spfKeySetting = true

    -- A record of v2 (no ledger): the coordinates and the guidance are new to it, saved and set
    guideWorld(); newVersion = asV2; first(); logout(); legacy(); newVersion = nil
    world.cvars[player] = "1"   -- (v2 did not touch them)
    assert(store().coordinates == nil and store().guidance == nil and tracker.x == nil, "(v2 set none of this)")
    login("Aly")
    identical(coords(), { "0", "0", "0" }, "v2: the coordinates follow at the next login"); identical(store().coordinates, { [player] = "1", [minimap] = "1" })
    assert(tracker.x == 0 and tracker.locked == true and marksLines() <= 1 and #errors == 0, "v2: the tracker too: "..table.concat(chat, " | "))
    assert(world.spf.journeyKey == "alt" and store().guidance.journeyKey == "shift", "v2: and the journey key, saved first")
    ForeverCore, ForeverTrackerHost = nil, nil
  end
  -- The docs on what Map marks sends to other players and on the rest of the December settings:
  -- the README in full, the CurseForge description in a line each, with the way out. OpenMap's
  -- menu has the two pin settings under More > Sharing (its Map/Panel.lua, 0.8.15).
  for _, words in ipairs({
    "\"Send new pins to group\" is on", "sends it to everyone in your party or raid: where it is, its colour and the note you typed", "\"Auto-add group's pins\" is on",
    "are added to your pins without asking", "To switch either off: OpenMap's menu > More > Sharing", "| Fade while moving | 80% |", "| When reopening the map | Center on player, keep zoom |",
    "LittleTurtle switches the game's off only after OpenMap has let go", "The step puts it at the top left of the screen and locks it", "\"Only my professions\" is not set",
    "the arrow's label: the distance, without the time left", "The game's objective areas and Questie's objective icons, both",
    -- the journey key and the turn-ins (the owner, 2026-12-03)
    "the key to plan a journey: Alt", "Alt-click a quest icon or any spot on the map to plan a journey", "On the minimap, Ctrl-click a quest icon",
    "Alt-click on one of OpenMap's own map pins still deletes the pin", "\"Key to plan a journey\" in Shortest Path's settings",
    "its turn-in icons off (\"Completed Quests\" in its Icons options), because the game shows its own", "Questie's turn-in icons are off because the game shows its own",
  }) do assert(readme:gsub("\n%s*", " "):find(words, 1, true), "the README does not say: "..words) end
  -- (and, of the keybindings: the game's sound toggle off Ctrl-S, and the way back for silent effects)
  for _, words in ipairs({ "The game binds `Ctrl-S` to its sound toggle", "So LittleTurtle unbinds it", "`Ctrl-M`, the music toggle, stays",
    "Switching Keybindings off puts the sound toggle back on `Ctrl-S`", "unbinds the game's sound toggle on `Ctrl-S`",
  }) do assert(readme:gsub("\n%s*", " "):find(words, 1, true), "the README does not say: "..words) end
  for _, words in ipairs({ "**Pins shared with your group:**", "is sent, with the note you typed, to your party or raid, and the pins they send are added to yours",
    "To switch either off: OpenMap's menu > More > Sharing.", "**No coordinates:**",
    "**Planning a journey:** Alt-click a quest icon or any spot on the map", "On the minimap, Ctrl-click a quest icon.", "**Turn-ins:** Questie's turn-in icons are off, because the game shows its own" }) do
    assert(curseforge:find(words, 1, true), "the CurseForge description does not say: "..words)
  end
  for name, text in pairs({ ["the README"] = readme, ["the CurseForge description"] = curseforge }) do
    assert(not text:find("Pins and quill", 1, true), name.." names a menu OpenMap does not have")
  end
  assert(curseforge:match("\n## ([^\n]+)\n[^#]*$") == "About this addon", "About this addon stays last")
  say("MARKS OK")
end
''')

# ---------------------------------------------------------------------------------------------
# Kept up to date: a later version of LittleTurtle, or an addon that comes or goes, is followed by
# the pass after login without a command; what the player changed by hand is left as it is
lua.execute(r'''
do
  -- what a login said in chat: one line at most
  local function line() assert(#chat <= 1, "more than one line in chat: "..table.concat(chat, " | ")) return chat[1] or "" end
  -- the page of a setup feature in the help window (2 to 6), opened by hand
  local function page(n) lt("help"); local w = intro(); for _ = 2, n do w.next:Click() end return w.body._text end
  local onlyOn = function(name) local e = { Layout = false, Keybinds = false, GameSettings = false, OneForAllSetup = false, MapMarks = false, OtherAddons = false } e[name] = nil return { enabled = e } end

  -- Signatures: the same for the same data whatever order a table is walked in, another when a value differs
  newWorld(); login("Aly")
  local S = ns.Signature
  assert(S({ a = 1, b = { "x", "y" } }) == S({ b = { "x", "y" }, a = 1 }) and S({ a = 1 }) ~= S({ a = 2 }) and S({ a = 1 }) ~= S({ a = "1" }), "tables")
  assert(S({ "x", "y" }) ~= S({ "y", "x" }) and S("ab", "c") ~= S("a", "bc") and S(true) ~= S(false) and S(1.5) == S(1.5) and #S({}) == 12 and S({}):find("^%x+$"), "values")
  -- a ledger keeps a switch, a number and a short text as they are, and a table or a long text as its signature
  local F = ns.Fingerprint
  assert(F(true) == true and F(false) == false and F(0.95) == 0.95 and F("hide") == "hide" and F(nil) == nil and F({ 1 }) == F({ 1 }) and F({ 1 }) ~= F({ 2 })
    and type(F({})) == "string" and #F(("x"):rep(500)) == 13 and F("#abc") ~= "#abc", "fingerprints")
  -- every record holds what it was made against: signature, revision and surroundings
  for _, key in ipairs(featureKeys) do
    local s = st(key)
    assert(type(s.sig) == "string" and #s.sig == 12 and s.rev == 1 and type(s.around) == "string", key.." has no note of what it was made against")
  end
  assert(st("layout").sig ~= st("settings").sig and st("settings").sig ~= st("oneforall").sig and st("keybinds").sig ~= st("layout").sig)
  -- and what LittleTurtle set is written down: for the account what the account shares, with the character the rest
  local ours = LittleTurtleDB.account.ours
  assert(ours.settings.statusTextDisplay == "BOTH" and ours.settings.nameplateShowEnemies == "1" and ours.settings.autoLootDefault == nil, "the account's settings, also one that had the value already")
  assert(st("settings").ours.autoLootDefault == "1" and st("settings").ours.bar2 == true and st("settings").ours.bar3 == true and st("settings").ours.statusTextDisplay == nil, "the character's settings and bars")
  assert(ours.keybinds.Z == "ACTIONBUTTON1" and ours.keybinds["5"] == false and ours.keybinds.SPACE == "JUMP" and ours.keybinds["SHIFT-UP"] == false and ours.keybinds["click:SELFCAST"] == "NONE"
    and ours.keybinds.H == nil and st("keybinds").ours == nil, "every key LittleTurtle sets with what it holds, unbound ones as false; with the account, whose bindings these are")
  assert(type(ours.layout.layout) == "string" and ours.layout.bundle == S(ns.layoutString) and st("layout").ours.active == true, "the installed layout as a signature, and that it is active here")
  assert(ours.oneforall["qol.autoAccept"] == true and ours.oneforall.windowAlpha == 0.95 and type(ours.oneforall["qol.windowPos"]) == "string" and #ours.oneforall["qol.windowPos"] == 13
    and ours.oneforall["browse.hiddenBrackets"] == F({}) and st("oneforall").ours.profile == true, "every value of the profile, a table as its signature")
  assert(LittleTurtleDB.account.theirs == nil and st("settings").theirs == nil, "and nothing is the player's own yet")
  identical(LittleTurtleDB, plain(LittleTurtleDB), "all of it plain data")


  -- Game settings ---------------------------------------------------------------------------------
  -- A later version of LittleTurtle sets other things: one setting gets another value, two are
  -- no longer set (one the account's, one the character's), two are new, and action bar 3 is no
  -- longer shown.
  local function settingsV2(ns)
    for i = #ns.gameSettings, 1, -1 do
      local entry = ns.gameSettings[i]
      if entry[1] == "statusTextDisplay" then entry[2] = "NUMERIC" end
      if entry[1] == "xpBarText" or entry[1] == "showTargetOfTarget" then table.remove(ns.gameSettings, i) end
    end
    table.insert(ns.gameSettings, { "chatBubbles", "0", "chat bubbles off" })
    table.insert(ns.gameSettings, { "lootUnderMouse", "1", "loot window at the mouse" })
    ns.gameSettingsActionBars = { 2 }
  end
  local settingsOnly = onlyOn("GameSettings")
  newWorld(); LittleTurtleDB = copy(settingsOnly); login("Aly")
  assert(world.cvars.statusTextDisplay == "BOTH" and world.cvars.xpBarText == "1" and me.cvars.showTargetOfTarget == "1" and me.cvars.enableMultiActionBars == "3"
    and world.cvars.chatBubbles == "1" and me.cvars.lootUnderMouse == "0", "the first version's settings")
  local sigBefore = st("settings").sig
  -- the next login with the same version: nothing
  login("Aly"); assert(line() == "" and st("settings").sig == sigBefore)
  -- the first login with the new one: brought up to date without a command
  newVersion = settingsV2
  login("Aly", { wait = false })
  assert(world.cvars.statusTextDisplay == "BOTH" and world.cvars.chatBubbles == "1" and #chat == 0, "not before the pass after login")
  runTimers()
  assert(world.cvars.statusTextDisplay == "NUMERIC", "a setting that is still as LittleTurtle set it gets the new value")
  assert(world.cvars.chatBubbles == "0" and me.cvars.lootUnderMouse == "1", "a setting that is new to LittleTurtle is set")
  assert(LittleTurtleDB.account.cvars.chatBubbles == "1" and st("settings").backup.cvars.lootUnderMouse == "0", "after what it was has been saved")
  assert(world.cvars.xpBarText == "0" and me.cvars.showTargetOfTarget == "0" and me.cvars.enableMultiActionBars == "1", "what LittleTurtle no longer sets is given back: the two settings, and action bar 3 hidden again")
  assert(LittleTurtleDB.account.cvars.xpBarText == nil and st("settings").backup.cvars.showTargetOfTarget == nil and st("settings").backup.bars[3] == nil, "and their backups are dropped with the claim")
  assert(LittleTurtleDB.account.cvars.statusTextDisplay == "NONE", "the backup still holds the value from before LittleTurtle, not LittleTurtle's first one")
  local ours = LittleTurtleDB.account.ours.settings
  assert(ours.statusTextDisplay == "NUMERIC" and ours.chatBubbles == "0" and ours.xpBarText == nil and st("settings").ours.bar3 == nil and st("settings").ours.lootUnderMouse == "1", "what LittleTurtle set is written down anew")
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Game settings. /lt help shows the details.", "one line in chat: "..line())
  assert(not intro() and #errors == 0 and status("settings") == "applied" and st("settings").sig ~= sigBefore and ns.reloadNeeded == true, "the help window stays shut; a reload is offered when it is opened")
  -- once: the login after it does nothing and says nothing
  local after = plain(LittleTurtleDB)
  login("Aly"); assert(line() == "" and not intro()); identical(LittleTurtleDB, after, "the record is as it was")
  -- switching it off after the update returns every setting to what it was before LittleTurtle
  lt("restore settings")
  assert(equal(world.cvars, accountDefaults) and equal(me.cvars, charDefaults), "the values from before LittleTurtle, also of what was added or changed by the update")
  identical(LittleTurtleDB.account, {}); identical(LittleTurtleDB.chars["Aly-Realm"].features, {})

  -- The same update where the player has changed things by hand since the setup: each of those
  -- is left as it is. The rest is brought up to date all the same.
  newVersion = nil; newWorld(); LittleTurtleDB = copy(settingsOnly); login("Aly")
  world.cvars.statusTextDisplay = "PERCENT"      -- LittleTurtle has a new value for this one
  world.cvars.xpBarText = "2"                    -- and no longer sets this one
  me.cvars.enableMultiActionBars = "1"           -- nor shows this bar, which the player has hidden again
  newVersion = settingsV2
  login("Aly")
  assert(world.cvars.statusTextDisplay == "PERCENT", "a setting the player changed is not set to the new value")
  assert(world.cvars.xpBarText == "2" and me.cvars.enableMultiActionBars == "1", "nor given back to what it was before LittleTurtle")
  assert(LittleTurtleDB.account.cvars.xpBarText == nil and st("settings").backup.bars[3] == nil, "its backup goes all the same: it is the player's now")
  assert(world.cvars.chatBubbles == "0" and me.cvars.showTargetOfTarget == "0", "the rest is brought up to date")
  identical(LittleTurtleDB.account.theirs, { settings = { statusTextDisplay = true } }, "remembered as the player's own")
  assert(LittleTurtleDB.account.ours.settings.statusTextDisplay == nil)
  -- the update had a new value for something the player changed: said, with the way to take it
  local waitingLine = "|cff4fc37aLittleTurtle|r: brought up to date: Game settings. Game settings has an update waiting for what you changed. /lt reconcile takes LittleTurtle's version."
  assert(line() == waitingLine, line())
  assert(not intro() and status("settings") == "update" and select(2, status("settings")) == "Update waiting")
  identical(LittleTurtleDB.account.missed, { settings = { statusTextDisplay = "told" } }, "the one setting whose new value could not be delivered; the two LittleTurtle let go of are not waiting")
  -- its page in the help window names what was left
  local t = page(4)
  assert(begins(t, "|cffffd100An update is waiting for something you changed.|r\n- /lt reconcile sets what you changed to LittleTurtle's new value.\n\nShows action bar 2 and turns on:\n- Auto-loot\n"),
    "the page says that an update is waiting, and what /lt reconcile does: "..t)
  assert(t:find("\n\nLeft as you have it:\n- health and mana as number and percent", 1, true)
    and not t:find("Experience bar text", 1, true) and not t:find("Target of target", 1, true), "what was left is listed; the short list follows what the later version sets: "..t)
  intro().close:Click()
  -- said once: not at the next login, and not when a still later version changes other things
  login("Aly"); assert(line() == "" and world.cvars.statusTextDisplay == "PERCENT")
  newVersion = function(ns) settingsV2(ns) for _, entry in ipairs(ns.gameSettings) do if entry[1] == "statusTextDisplay" then entry[2] = "VALUE" end if entry[1] == "chatBubbles" then entry[2] = "1" end end end
  login("Aly")
  assert(world.cvars.statusTextDisplay == "PERCENT" and world.cvars.chatBubbles == "1", "still the player's; the other setting follows the newer version")
  assert(line() == waitingLine, "a later version with another value for it again: said again, once: "..line())
  login("Aly"); assert(line() == "")
  -- the player sets it to what LittleTurtle wants: it is LittleTurtle's again from then on, and follows the next change
  world.cvars.statusTextDisplay = "VALUE"
  newVersion = function(ns) settingsV2(ns) for _, entry in ipairs(ns.gameSettings) do if entry[1] == "statusTextDisplay" then entry[2] = "VALUE" end end end
  login("Aly"); assert(LittleTurtleDB.account.theirs == nil and LittleTurtleDB.account.ours.settings.statusTextDisplay == "VALUE" and world.cvars.chatBubbles == "0")
  newVersion = settingsV2
  login("Aly"); assert(world.cvars.statusTextDisplay == "NUMERIC", "back in LittleTurtle's hands")
  -- /lt settings still means all of it, now: also what the player changed by hand
  world.cvars.statusTextDisplay = "PERCENT"; world.cvars.chatBubbles = "1"; me.cvars.lootUnderMouse = "0"
  login("Aly"); assert(line() == "" and world.cvars.statusTextDisplay == "PERCENT", "nothing by itself while nothing of LittleTurtle's has changed")
  lt("settings")
  assert(world.cvars.statusTextDisplay == "NUMERIC" and world.cvars.chatBubbles == "0" and me.cvars.lootUnderMouse == "1" and LittleTurtleDB.account.theirs == nil, "/lt settings sets everything again")
  assert(LittleTurtleDB.account.cvars.statusTextDisplay == "NONE" and LittleTurtleDB.account.cvars.chatBubbles == "1", "and leaves the backups alone")
  -- and switching it off still returns to before LittleTurtle (the setting whose claim was dropped is the player's, and stays)
  lt("restore settings")
  assert(world.cvars.statusTextDisplay == "NONE" and world.cvars.chatBubbles == "1" and world.cvars.xpBarText == "2" and me.cvars.lootUnderMouse == "0" and me.cvars.showTargetOfTarget == "0")
  identical(LittleTurtleDB.account, {})

  -- A feature that is switched off is not touched by an update, and neither is one that was never applied here
  newVersion = nil; newWorld(); LittleTurtleDB = copy(settingsOnly); login("Aly"); lt("restore settings")
  newVersion = settingsV2
  login("Aly"); assert(line() == "" and equal(world.cvars, accountDefaults) and equal(me.cvars, charDefaults) and st("settings") == nil and LittleTurtleDB.account.ours == nil, "switched off: nothing")
  -- switched on again it is applied as the new version has it
  lt("enable settings"); assert(world.cvars.statusTextDisplay == "NUMERIC" and world.cvars.chatBubbles == "0" and world.cvars.xpBarText == "0" and me.cvars.enableMultiActionBars == "1")

  -- A second character after the update: the account's settings are current and are not set
  -- again, its own are set as the new version has them
  login("Bo", { cvars = { showTargetOfTarget = "1" } })
  assert(st("settings").status == "applied" and me.cvars.lootUnderMouse == "1" and me.cvars.showTargetOfTarget == "1" and me.cvars.enableMultiActionBars == "1", "its own settings; nothing for what LittleTurtle no longer sets")
  identical(st("settings").backup, { cvars = { autoLootDefault = "0", combinedBags = "0", lootUnderMouse = "0", raidFramesDisplayClassColor = "0", raidFramesDisplayPowerBars = "0" }, bars = {} })
  -- a character that was set up by the first version and logs in after another one brought the
  -- account up to date: its own things follow, the account's are found current, and it says so once
  newVersion = nil; newWorld(); LittleTurtleDB = copy(settingsOnly); login("Aly"); login("Bo")
  newVersion = settingsV2
  login("Aly"); assert(line():find("brought up to date: Game settings", 1, true))
  local account = plain(LittleTurtleDB.account)
  login("Bo")
  assert(me.cvars.showTargetOfTarget == "0" and me.cvars.lootUnderMouse == "1" and me.cvars.enableMultiActionBars == "1" and line():find("brought up to date: Game settings", 1, true))
  identical(LittleTurtleDB.account, account, "nothing of the account's is set or saved a second time")
  login("Bo"); assert(line() == "")

  -- The revision: a number bumped by hand for a change the data does not show. The feature is
  -- looked at again, once; with nothing to do it says nothing.
  newVersion = function(ns) settingsV2(ns) ns.features.settings.revision = 2 end
  login("Aly"); assert(st("settings").rev == 2 and line() == "" and not intro())
  local looked = 0
  newVersion = function(ns) settingsV2(ns) ns.features.settings.revision = 2 local real = ns.features.settings.apply ns.features.settings.apply = function(...) looked = looked + 1 return real(...) end end
  login("Aly"); assert(looked == 0, "once")
  newVersion = function(ns) settingsV2(ns) ns.features.settings.revision = 3 local real = ns.features.settings.apply ns.features.settings.apply = function(...) looked = looked + 1 return real(...) end end
  login("Aly"); assert(looked == 1 and st("settings").rev == 3)

  -- A setting this client does not have is the feature's surroundings: when the game gets it, it
  -- is set by itself
  newVersion = nil; newWorld(); LittleTurtleDB = copy(settingsOnly); login("Aly")
  assert(st("settings").around == "showSwingTimer showQuestLevel" and noted("settings"):find("not on this client: swing timer", 1, true))
  accountDefaults.showSwingTimer = "0"; world.cvars.showSwingTimer = "0"
  login("Aly")
  assert(world.cvars.showSwingTimer == "1" and LittleTurtleDB.account.cvars.showSwingTimer == "0" and line():find("brought up to date: Game settings", 1, true))
  assert(noted("settings") == "Applied (not on this client: quest levels in the quest log)" and st("settings").around == "showQuestLevel")
  login("Aly"); assert(line() == "")
  lt("restore settings"); assert(equal(world.cvars, accountDefaults))
  accountDefaults.showSwingTimer = nil


  -- Interface layout ------------------------------------------------------------------------------
  -- A later version bundles another layout. The installed one is replaced only while it is still
  -- exactly what LittleTurtle installed.
  local function layoutV2(ns) ns.layoutString = ns.layoutString .. " 0 0 0" end
  local layoutOnly = onlyOn("Layout")
  local function turtle() for i, layout in ipairs(world.layouts) do if layout.layoutName == "LittleTurtle" then return layout, i end end end
  newWorld(); world.layouts = { { layoutName = "Mine", layoutType = 1 } }; LittleTurtleDB = copy(layoutOnly)
  login("Aly", { layout = 3 })
  local first = turtle().length
  assert(me.activeLayout == 4 and first > 100 and layoutSaves == 1)
  login("Aly"); assert(line() == "" and layoutSaves == 0 and editModeReads == 0, "nothing while the bundled layout is the same")
  newVersion = layoutV2
  login("Aly")
  assert(turtle().length == first + 6 and turtle().bundled and turtle().layoutType == 1 and layoutSaves == 1 and #world.layouts == 2 and world.layouts[1].layoutName == "Mine", "the untouched layout is replaced by the newer one, in its place")
  assert(me.activeLayout == 4 and st("layout").backup.index == 3 and st("layout").backup.name == "Mine", "still the active one, and the backup is the layout from before LittleTurtle")
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Interface layout. /lt help shows the details." and not intro() and ns.reloadNeeded == true, line())
  login("Aly"); assert(line() == "" and layoutSaves == 0, "once")
  lt("restore layout"); assert(me.activeLayout == 3 and turtle().length == first + 6, "switched off: back on the layout from before; the new one stays in the list")
  identical(LittleTurtleDB.account, {})

  -- One the player has changed in Edit Mode is left as it is, and the help window says a newer one is to be had
  newVersion = nil; newWorld(); LittleTurtleDB = copy(layoutOnly); login("Aly", { layout = 2 })
  turtle().tweaked = true
  login("Aly"); assert(line() == "" and editModeReads == 0, "an edit by itself is nothing LittleTurtle looks for")
  newVersion = layoutV2
  login("Aly")
  assert(turtle().length == first and turtle().tweaked and layoutSaves == 0 and me.activeLayout == 3, "the edited layout is not replaced")
  identical(LittleTurtleDB.account.theirs, { layout = { layout = true } })
  assert(line() == "|cff4fc37aLittleTurtle|r: Interface layout has an update waiting for what you changed. /lt reconcile takes LittleTurtle's version.", line())
  assert(not intro() and status("layout") == "update")
  t = page(2)
  assert(begins(t, "|cffffd100An update is waiting for something you changed.|r\n- /lt reconcile replaces your LittleTurtle layout with the new one; your edits to it go.\n\n"), "the page says what /lt reconcile would replace: "..t)
  assert(t:find("\n\nLeft as you have it:\n- The layout: you changed it in Edit Mode. /lt layout installs the newer one.", 1, true), t)
  intro().close:Click()
  login("Aly"); assert(line() == "" and turtle().tweaked and status("layout") == "update", "said once; it stays waiting")
  -- /lt layout installs the new one over it
  lt("layout"); assert(turtle().length == first + 6 and not turtle().tweaked and LittleTurtleDB.account.theirs == nil and me.activeLayout == 3)
  assert(not page(2):find("Left as you have it", 1, true)); intro().close:Click()
  -- an edit made in the same session as the install counts too: what is compared is what the game gave back for the layout then
  newVersion = nil; newWorld(); LittleTurtleDB = copy(layoutOnly); login("Aly", { layout = 2 }); world.layouts[1].systems = { { offsetX = 12.5 } }
  newVersion = layoutV2
  login("Aly"); assert(turtle().length == first and layoutSaves == 0)
  -- a position the game gives back a hair off is not an edit
  newVersion = nil; newWorld(); LittleTurtleDB = copy(layoutOnly)
  local realConvert = C_EditMode.ConvertStringToLayoutInfo
  C_EditMode.ConvertStringToLayoutInfo = function(s) local layout = realConvert(s) layout.systems = { { offsetX = -450.5, offsetY = 12 } } return layout end
  login("Aly", { layout = 2 }); world.layouts[1].systems[1].offsetX = -450.5000001
  newVersion = layoutV2
  login("Aly"); assert(turtle().length == first + 6 and layoutSaves == 1, "replaced")
  turtle().systems[1].offsetX = -449.5
  newVersion = function(ns) ns.layoutString = ns.layoutString .. " 1 1 1 1" end
  login("Aly"); assert(turtle().length == first + 6 and layoutSaves == 0, "a frame moved by a pixel is an edit")
  C_EditMode.ConvertStringToLayoutInfo = realConvert

  -- Which layout is active is only changed where LittleTurtle's was the active one. A character
  -- the player has put on another layout stays there; the installed layout is brought up to date all the same.
  newVersion = nil; newWorld(); world.layouts = { { layoutName = "Mine", layoutType = 1 } }; LittleTurtleDB = copy(layoutOnly)
  login("Aly", { layout = 2 }); me.activeLayout = 3   -- "Mine"
  newVersion = layoutV2
  login("Aly")
  assert(turtle().length == first + 6 and me.activeLayout == 3 and layoutSaves == 1, "replaced, and the character stays on the layout it chose")
  identical(st("layout").theirs, { active = true }); assert(st("layout").ours == nil or st("layout").ours.active == nil)
  assert(page(2):find("\n\nLeft as you have it:\n- This character is on another layout.", 1, true)); intro().close:Click()
  -- the player has deleted LittleTurtle's layout: not put back by itself
  newVersion = nil; newWorld(); world.layouts = { { layoutName = "Mine", layoutType = 1 } }; LittleTurtleDB = copy(layoutOnly)
  login("Aly", { layout = 2 }); table.remove(world.layouts, 2); me.activeLayout = 3
  newVersion = layoutV2
  login("Aly"); assert(#world.layouts == 1 and layoutSaves == 0 and me.activeLayout == 3 and #errors == 0, "a deleted layout stays deleted")
  lt("layout"); assert(#world.layouts == 2 and turtle().length == first + 6 and me.activeLayout == 4, "/lt layout brings it back")

  -- A second character after the update: the layout is current, and it is switched to it
  login("Bo", { layout = 1 }); assert(me.activeLayout == 4 and layoutSaves == 0 and st("layout").backup.index == 1 and st("layout").ours.active == true)
  -- ... and one that comes after the player has edited the layout: switched to it as it is
  turtle().tweaked = true
  login("Cy", { layout = 2 }); assert(me.activeLayout == 4 and layoutSaves == 0 and turtle().tweaked and LittleTurtleDB.account.theirs.layout.layout == true)

  -- Edit Mode's layouts arrive during login, and an update waits for them like a first apply.
  -- When they do not come it is not done, and not waited for again: the first login that finds
  -- them there when the pass runs does it.
  newVersion = nil; newWorld(); LittleTurtleDB = copy(layoutOnly); login("Aly", { layout = 2 })
  newVersion = layoutV2
  login("Aly", { layouts = false })
  assert(#timers == 1 and timers[1].delay == 1 and editModeReads == 0, "waits for Edit Mode")
  fire("EDIT_MODE_LAYOUTS_UPDATED"); runTimers(); assert(turtle().length == first + 6 and layoutSaves == 1 and #timers == 0 and line():find("brought up to date: Interface layout", 1, true))
  newVersion = nil; newWorld(); LittleTurtleDB = copy(layoutOnly); login("Aly", { layout = 2 })
  newVersion = layoutV2
  login("Aly", { layouts = false })
  for _ = 1, 10 do assert(#chat == 0); runTimers() end
  assert(turtle().length == first and layoutSaves == 0 and editModeReads == 0 and #timers == 0 and #errors == 0, "they never came: the layout list is left alone")
  local kind, words, more = status("layout")
  assert(kind == "stale" and words == "Applied, not up to date" and #more == 1
    and more[1] == "Couldn't be brought up to date: Edit Mode had not loaded its layouts yet. The next login tries again; /lt layout applies it now.", more[1])
  assert(line() == "|cff4fc37aLittleTurtle|r: Interface layout couldn't be brought up to date (Edit Mode had not loaded its layouts yet. The next login tries again; /lt layout applies it now). /lt help shows the details.", line())
  assert(not intro() and me.activeLayout == 3 and st("layout").status == "applied", "it stays applied, as it was")
  assert(page(1):find("\n- Interface layout: |cffffd100Applied, not up to date|r\n", 1, true) and begins(page(2), "|cffffd100Couldn't be brought up to date: Edit Mode had not loaded its layouts yet.")); intro().close:Click()
  login("Aly", { layouts = false }); assert(#timers == 0 and line() == "" and layoutSaves == 0, "not waited for a second time")
  login("Aly"); assert(turtle().length == first + 6 and layoutSaves == 1 and status("layout") == "applied" and st("layout").updateError == nil and line():find("brought up to date: Interface layout", 1, true), "done at the login that finds them there")
  login("Aly"); assert(line() == "")
  -- the same for a first apply that gave up waiting: it is tried again when the layouts are there
  newVersion = nil; newWorld(); LittleTurtleDB = copy(layoutOnly); login("Aly", { layout = 2, layouts = false })
  for _ = 1, 10 do runTimers() end
  assert(st("layout").status == "failed" and #world.layouts == 0)
  login("Aly", { layouts = false }); assert(#timers == 0 and st("layout").status == "failed" and #chat == 0, "not while they are still missing")
  login("Aly"); assert(st("layout").status == "applied" and me.activeLayout == 3 and said("installed and activated") and not intro(), "applied by itself once they are there")


  -- Quest and vendor helpers ----------------------------------------------------------------------------
  -- A later version bundles another profile: two values changed, one new, two gone, another
  -- window alpha. The stored LittleTurtle profile is brought up to date value by value.
  local function profileV2(ns)
    local qol = ns.oneForAllProfile.qol
    qol.sellJunk = false; qol.lootFeedQuality = 2      -- changed
    qol.brandNew = true                                 -- new
    qol.duelOn = nil; qol.guildGames = nil              -- no longer in the profile
    qol.lootFeedPos = { 10, 20 }                        -- a table, as a whole
    ns.oneForAllProfile.windowAlpha = 0.8
  end
  local ofaOnly = onlyOn("OneForAllSetup")
  local function stored() return world.ofa.profiles.LittleTurtle end
  newWorld(); LittleTurtleDB = copy(ofaOnly); login("Aly")
  assert(me.ofa.profile == "LittleTurtle" and world.ofa.qol.sellJunk == true and world.ofa.qol.duelOn == true and world.ofa.window.alpha == 0.95)
  -- since then: OneForAll has added a setting of its own to the profile, and the player has
  -- changed three in OneForAll's options
  world.ofa.qol.ofaOwn = "added by OneForAll"
  world.ofa.qol.lootFeedQuality = 3; world.ofa.qol.guildGames = false; world.ofa.qol.bagsIgnore = { 6948 }
  logout()
  login("Aly"); assert(line() == "" and stored().qol.lootFeedQuality == 3, "nothing while the bundled profile is the same")
  logout(); newVersion = profileV2
  login("Aly")
  local qol = world.ofa.qol
  assert(qol.sellJunk == false and qol.brandNew == true and world.ofa.window.alpha == 0.8 and equal(qol.lootFeedPos, { 10, 20 }), "what is still as LittleTurtle wrote it follows the new profile; what is new is written")
  assert(qol.duelOn == nil, "a value LittleTurtle no longer has in its profile goes, while it is still what LittleTurtle wrote")
  assert(qol.lootFeedQuality == 3 and qol.guildGames == false and equal(qol.bagsIgnore, { 6948 }), "what the player changed is left: a new value, a value that is gone, a list")
  assert(qol.ofaOwn == "added by OneForAll" and qol.autoAccept == true, "and so is what OneForAll added itself, and everything that did not change")
  assert(stored().qol.sellJunk == false and stored().qol.brandNew == true and stored().qol.duelOn == nil and stored().windowAlpha == 0.8 and stored().qol.lootFeedQuality == 3, "the stored profile is the same as the settings in use")
  assert(me.ofa.profile == "LittleTurtle" and st("oneforall").backup.profile == "Default")
  identical(LittleTurtleDB.account.theirs, { oneforall = { ["qol.lootFeedQuality"] = true, ["qol.bagsIgnore"] = true } }, "what is the player's own; the value that is gone is nobody's any more")
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Quest and vendor helpers. Quest and vendor helpers has an update waiting for what you changed. /lt reconcile takes LittleTurtle's version.", line())
  assert(not intro() and ns.reloadNeeded == true)
  t = page(5)
  assert(t:find("\n\nLeft as you have it:\n- 2 settings you changed in OneForAll.", 1, true), t)
  intro().close:Click()
  logout(); login("Aly"); assert(line() == "" and world.ofa.qol.lootFeedQuality == 3, "once")
  -- /lt oneforall puts the whole profile back to the bundled one, as before
  lt("oneforall"); assert(world.ofa.qol.lootFeedQuality == 2 and world.ofa.qol.ofaOwn == nil and world.ofa.qol.guildGames == nil and LittleTurtleDB.account.theirs == nil)
  -- and switching it off goes back to the profile from before LittleTurtle
  lt("restore oneforall"); assert(me.ofa.profile == "Default" and world.ofa.qol.autoAccept == false and world.ofa.qol.sellJunk == false and world.ofa.window.alpha == 1)
  identical(LittleTurtleDB.account, {})

  -- A character the player has moved to another profile stays on it. The stored LittleTurtle
  -- profile is brought up to date all the same, for the characters that use it.
  newVersion = nil; newWorld(); LittleTurtleDB = copy(ofaOnly); login("Aly"); logout()
  login("Bo"); logout()
  me.ofa.profile = "Mine"; world.ofa.profiles.Mine = { qol = { lootFeed = true } }
  newVersion = profileV2
  login("Bo")
  assert(me.ofa.profile == "Mine" and world.ofa.qol.lootFeed == true and world.ofa.qol.sellJunk == nil and world.ofa.qol.brandNew == nil, "this character and its settings in use are left alone")
  assert(stored().qol.sellJunk == false and stored().qol.brandNew == true and stored().qol.duelOn == nil and stored().windowAlpha == 0.8, "the stored profile is current")
  identical(st("oneforall").theirs, { profile = true })
  assert(page(5):find("\n\nLeft as you have it:\n- This character is on another profile.", 1, true)); intro().close:Click()
  logout(); login("Aly"); assert(world.ofa.qol.sellJunk == false and world.ofa.qol.brandNew == true and me.ofa.profile == "LittleTurtle" and line() == "", "the character that uses it has the new values, with nothing left to do")
  -- the player has deleted the LittleTurtle profile in OneForAll: not put back by itself
  newVersion = nil; newWorld(); LittleTurtleDB = copy(ofaOnly); login("Aly"); logout()
  me.ofa.profile = "Default"; world.ofa.profiles.LittleTurtle = nil
  newVersion = profileV2
  login("Aly"); assert(world.ofa.profiles.LittleTurtle == nil and me.ofa.profile == "Default" and #errors == 0 and st("oneforall").note == "its profile is gone from OneForAll's list")
  -- (the bundled profile has changed and this character is not on it: an update is waiting for it)
  assert(noted("oneforall") == "Update waiting" and line():find("Quest and vendor helpers has an update waiting for what you changed. /lt reconcile takes LittleTurtle's version.", 1, true), line())
  lt("oneforall"); assert(me.ofa.profile == "LittleTurtle" and stored().qol.brandNew == true and status("oneforall") == "applied")

  -- OneForAll's own notes for its node glow (2026-12-02) -----------------------------------------
  -- The bundled profile was a copy of the owner's and carried two of OneForAll's own notes:
  -- nodeGlowCVars (what the game's settings were on the owner's machine before the glow switched
  -- them on) and nodeGlow621 (that its first-time switch-on is done). On another machine
  -- OneForAll then took the switch-on as done and never set what the glow needs. They are out of
  -- the bundled profile; a profile that has them keeps them as they are.
  -- What OneForAll does with them at its login while the glow is on, as its UI/NodeGlow.lua
  -- (6.7.1) says it; written from docs/notes/bundled-data.md, not from its code.
  local glowSettings = { "SoftTargetInteract", "SoftTargetNameplateInteract", "SoftTargetInteractRange", "SoftTargetInteractArc", "SoftTargetInteractOnlyInRange", "SoftTargetIconGameObject" }
  local function glowLogin()
    local qol = world.ofa.qol
    if not qol.nodeGlow then return "off" end
    local forced = false
    if not qol.nodeGlow621 then qol.nodeGlow621 = true; forced = true end
    if not qol.nodeGlowCVars then
      forced = true; qol.nodeGlowCVars = {}
      for _, name in ipairs(glowSettings) do qol.nodeGlowCVars[name] = world.cvars[name] or false end
    end
    if forced then world.cvars.SoftTargetInteract, world.cvars.SoftTargetIconGameObject = "3", "1" end
    world.cvars.SoftTargetInteractRange, world.cvars.SoftTargetInteractArc, world.cvars.SoftTargetInteractOnlyInRange = "15", "2", "0"
    return forced and "forced" or "not forced"
  end
  local ownersNotes = { SoftTargetIconGameObject = "1", SoftTargetInteract = "3", SoftTargetInteractArc = "2", SoftTargetInteractOnlyInRange = "0", SoftTargetInteractRange = "60", SoftTargetNameplateInteract = "0" }
  -- (a version of LittleTurtle from before this: its bundled profile has the owner's notes)
  local function withNotes(ns) ns.oneForAllProfile.qol.nodeGlow621 = true; ns.oneForAllProfile.qol.nodeGlowCVars = copy(ownersNotes) end
  local function friendsMachine()   -- the game's own values for the six, on a machine that is not the owner's
    newWorld(); LittleTurtleDB = copy(ofaOnly)
    world.cvars.SoftTargetInteract, world.cvars.SoftTargetIconGameObject, world.cvars.SoftTargetInteractRange = "1", "0", "10"
    world.cvars.SoftTargetInteractArc, world.cvars.SoftTargetInteractOnlyInRange, world.cvars.SoftTargetNameplateInteract = "0", "1", "0"
  end
  newVersion = nil; newWorld(); login("Aly")
  assert(ns.oneForAllProfile.qol.nodeGlow == true and ns.oneForAllProfile.qol.nodeGlowCVars == nil and ns.oneForAllProfile.qol.nodeGlow621 == nil, "the bundled profile has the glow on, and none of OneForAll's notes for it")
  assert(ns.baseline.oneForAllProfile.qol.nodeGlow621 == true and ns.baseline.oneForAllProfile.qol.nodeGlowCVars.SoftTargetInteractRange == "60", "(the frozen v2 profile still has them: it is what v2 wrote)")
  -- A new player: the profile comes without the notes, so OneForAll does its own first-time
  -- switch-on after the reload, with this machine's values noted as "before"
  friendsMachine(); login("Aly"); assert(world.ofa.qol.nodeGlow == true and world.ofa.qol.nodeGlowCVars == nil and world.ofa.qol.nodeGlow621 == nil and stored().qol.nodeGlowCVars == nil)
  logout(); login("Aly"); assert(glowLogin() == "forced" and world.cvars.SoftTargetIconGameObject == "1" and world.cvars.SoftTargetInteract == "3", "a new player: OneForAll switches on what the glow needs")
  assert(world.ofa.qol.nodeGlowCVars.SoftTargetIconGameObject == "0" and world.ofa.qol.nodeGlowCVars.SoftTargetInteractRange == "10", "and notes this machine's own values, not the owner's")
  -- what OneForAll noted is its own: a later login, an update and /lt oneforall leave it
  local notes = plain(world.ofa.qol.nodeGlowCVars)
  logout(); login("Aly"); assert(line() == "" and (LittleTurtleDB.account.theirs or {}).oneforall == nil, "OneForAll's notes are not a hand change")
  logout(); newVersion = profileV2; login("Aly"); identical(world.ofa.qol.nodeGlowCVars, notes, "an update leaves OneForAll's notes"); assert(world.ofa.qol.nodeGlow621 == true and world.ofa.qol.brandNew == true)
  lt("oneforall"); identical(world.ofa.qol.nodeGlowCVars, notes, "/lt oneforall writes the profile anew and keeps OneForAll's notes"); identical(stored().qol.nodeGlowCVars, notes); assert(world.ofa.qol.nodeGlow621 == true)
  lt("defaults"); identical(world.ofa.qol.nodeGlowCVars, notes, "and so does /lt defaults")
  -- A player whose profile is still what an earlier LittleTurtle wrote, the owner's notes in it
  -- (a friend's machine, where OneForAll never did its switch-on). The update finds nothing to
  -- change: the two notes are left exactly as they are, nothing is written, nothing is said and
  -- no reload is asked for. Only LittleTurtle's claim on them goes.
  friendsMachine(); newVersion = withNotes; login("Aly"); logout(); login("Aly")
  assert(glowLogin() == "not forced" and world.cvars.SoftTargetIconGameObject == "0", "(the fault: with the owner's notes OneForAll takes its switch-on as done here)")
  identical(world.ofa.qol.nodeGlowCVars, ownersNotes); assert(LittleTurtleDB.account.ours.oneforall["qol.nodeGlow621"] == true)
  local profileWas, liveWas = plain(stored()), plain(world.ofa.qol)
  logout(); newVersion = nil; ns.reloadNeeded = false; login("Aly")
  assert(line() == "" and ns.reloadNeeded == false and not intro() and #errors == 0, "an untouched profile of an earlier version: nothing is said, no reload: "..line())
  identical(plain(stored()), profileWas, "the stored profile is exactly as it was"); identical(plain(world.ofa.qol), liveWas, "and the settings in use")
  assert(LittleTurtleDB.account.ours.oneforall["qol.nodeGlowCVars"] == nil and LittleTurtleDB.account.ours.oneforall["qol.nodeGlow621"] == nil and LittleTurtleDB.account.theirs == nil and status("oneforall") == "applied", "they are no longer LittleTurtle's, and nobody's hand change")
  logout(); login("Aly"); assert(line() == "", "once")
  -- (what makes the glow work there is Game settings, which sets the interact icon on objects itself: see the Game settings block)
  -- The same profile with hand changes in it: those stay the player's, and the notes are left too
  friendsMachine(); newVersion = withNotes; login("Aly"); world.ofa.qol.lootFeedQuality = 3; logout()
  newVersion = nil; login("Aly")
  identical(world.ofa.qol.nodeGlowCVars, ownersNotes, "a profile with hand changes: the notes are left"); assert(world.ofa.qol.nodeGlow621 == true and world.ofa.qol.lootFeedQuality == 3)
  -- (the usual line for a hand change that an update comes across; nothing is waiting, since the update has no other value for it)
  assert(line() == "|cff4fc37aLittleTurtle|r: LittleTurtle's setup has changed. What you had changed by hand was left as you have it. /lt help shows the details." and LittleTurtleDB.account.missed == nil, line())
  identical(LittleTurtleDB.account.theirs, { oneforall = { ["qol.lootFeedQuality"] = true } }, "the hand change is the player's; the notes are nobody's")
  -- The owner's machine: the notes in the profile are that machine's own, made by its OneForAll.
  -- They are left as they are, so OneForAll keeps the true "before" values to give back.
  newWorld(); newVersion = withNotes; LittleTurtleDB = copy(ofaOnly); login("Aly"); logout(); newVersion = nil; login("Aly")
  identical(world.ofa.qol.nodeGlowCVars, ownersNotes, "the owner's machine: its own notes are not taken away"); assert(world.ofa.qol.nodeGlow621 == true and glowLogin() == "not forced" and line() == "")
  identical(world.ofa.qol.nodeGlowCVars, ownersNotes, "so OneForAll does not note the glow's own values as \"before\"")
  lt("oneforall"); identical(world.ofa.qol.nodeGlowCVars, ownersNotes, "nor does /lt oneforall take them away"); identical(stored().qol.nodeGlowCVars, ownersNotes)
  -- A record of v2, whose baseline has the notes: left the same way
  newWorld(); newVersion = asV2; LittleTurtleDB = copy(ofaOnly); login("Aly"); logout(); legacy()
  identical(world.ofa.qol.nodeGlowCVars, ownersNotes, "(v2 wrote them)")
  newVersion = nil; login("Aly"); identical(world.ofa.qol.nodeGlowCVars, ownersNotes, "a v2 record: the notes stay"); assert(world.ofa.qol.nodeGlow621 == true and LittleTurtleDB.account.ours.oneforall["qol.nodeGlowCVars"] == nil)
  -- Notes OneForAll has made anew since (the player switched the glow off and on): its own, left
  friendsMachine(); newVersion = withNotes; login("Aly"); world.ofa.qol.nodeGlowCVars = { SoftTargetInteract = "1" }; logout()
  newVersion = nil; login("Aly"); identical(world.ofa.qol.nodeGlowCVars, { SoftTargetInteract = "1" }, "notes OneForAll made itself are left"); assert(line() == "" and LittleTurtleDB.account.theirs == nil)


  -- Keybindings -----------------------------------------------------------------------------------
  -- A later version has another scheme: interact moves from G to H, 5 is no longer freed, and
  -- reply and nameplates are no longer moved to the extra bar's layer (Alt-T, Alt-V).
  local function keysV2(ns)
    local data = ns.keybindData
    for i = #data.fixed, 1, -1 do
      if data.fixed[i][1] == "G" then data.fixed[i][1] = "H" end
      if data.fixed[i][1] == "5" then table.remove(data.fixed, i) end
    end
    for i = #data.extraTail, 1, -1 do
      if data.extraTail[i][2] == "REPLY" or data.extraTail[i][2] == "NAMEPLATES" then table.remove(data.extraTail, i) end
    end
  end
  local keysOnly = onlyOn("Keybinds")
  local function kstore() return LittleTurtleDB.account.keybinds end
  local function done(...) for _, op in ipairs({ ... }) do local found = false for _, o in ipairs(ops) do if o == op then found = true end end assert(found, op.." is not among "..table.concat(ops, ", ")) end return true end
  -- what a first apply of the later version leaves a player who had the game's defaults
  newWorld(); LittleTurtleDB = copy(keysOnly); newVersion = keysV2; login("Aly")
  local fresh = copy(bound)
  local later = scheme("", "CTRL-", "SHIFT-", "ALT-"); later.G, later.H, later["5"], later["ALT-T"], later["ALT-V"] = nil, "INTERACTTARGET", "ACTIONBUTTON5", nil, nil
  identical(fresh, later, "the later scheme, applied in full")
  -- the same player set up by the earlier version, then updated: the same keys in the end
  newVersion = nil; newWorld(); LittleTurtleDB = copy(keysOnly); login("Aly")
  identical(bound, scheme("", "CTRL-", "SHIFT-", "ALT-"))
  login("Aly"); assert(line() == "" and #ops == 0, "nothing while the scheme is the same")
  newVersion = keysV2
  login("Aly", { wait = false }); assert(#ops == 0 and bound.G == "INTERACTTARGET", "not before the pass after login")
  runTimers()
  identical(bound, fresh, "key by key, to what a first apply of the later version gives"); identical(world.bindings, bound, "and saved")
  assert(bound.H == "INTERACTTARGET" and bound.G == nil and bound["5"] == "ACTIONBUTTON5" and bound["ALT-T"] == nil and bound["ALT-V"] == nil)
  assert(#ops == 6 and ops[6] == "save 1" and done("bind H", "unbind G", "bind 5", "unbind ALT-T", "unbind ALT-V") and resets == 0, "only the keys that changed, nothing loaded, saved once: "..table.concat(ops, ", "))
  identical(kstore().snapshot, defaultBindings, "the snapshot is still the keys from before LittleTurtle")
  identical(kstore().touched, differing(defaultBindings, bound), "and the list of changed keys is exactly the keys that differ from it now")
  assert(kstore().touched.H and kstore().touched.G and kstore().touched["5"] == nil and kstore().touched["ALT-T"] == nil)
  local keys = LittleTurtleDB.account.ours.keybinds
  assert(keys.H == "INTERACTTARGET" and keys.G == false and keys["5"] == "ACTIONBUTTON5" and keys["ALT-T"] == nil and keys["ALT-V"] == nil, "what LittleTurtle set is written down anew")
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Keybindings. /lt help shows the details." and not intro() and ns.reloadNeeded == false, line())
  assert(overrides["ALT-1"] == "SHAPESHIFTBUTTON1" and count(overrides) == 8 and not bindingInCombat)
  login("Aly"); assert(line() == "" and #ops == 0, "once")
  -- a second character on the same bindings finds them current
  login("Bo", { class = "HUNTER" }); assert(#ops == 0 and said("already set up from another character") and overrides["ALT-1"] == "BONUSACTIONBUTTON1")
  -- switched off: every key as it was before LittleTurtle
  lt("restore keybinds"); identical(bound, defaultBindings); identical(world.bindings, defaultBindings); assert(kstore() == nil and LittleTurtleDB.account.ours == nil)

  -- A player with keys of their own, who has bound more by hand since the setup
  local function playerWorld() newVersion = nil; newWorld(); LittleTurtleDB = copy(keysOnly); return copy(customise(world.bindings, world.clicks)) end
  local mine = playerWorld(); login("Aly"); identical(bound, applied(mine))
  SetBinding("Z", "MACRO Mine")       -- one of LittleTurtle's keys, also in the later version
  SetBinding("G", "MACRO Gee")        -- one that the later version wants unbound
  SetBinding("ALT-V", "MACRO Vee")    -- one that the later version no longer sets
  SetBinding("H", "MACRO Later")      -- one that was not LittleTurtle's and is in the later version (it held another addon's command at the setup)
  SetBinding("F10", "MACRO Other")    -- one that never is LittleTurtle's
  SaveBindings(1)
  newVersion = keysV2
  login("Aly")
  assert(bound.Z == "MACRO Mine" and bound.G == "MACRO Gee", "a key the player bound to something else since is left alone")
  assert(bound["ALT-V"] == "MACRO Vee" and bound.F10 == "MACRO Other", "also one LittleTurtle no longer sets, and one it never set")
  assert(bound.H == "INTERACTTARGET" and bound["5"] == "ACTIONBUTTON5", "a key that is new to the scheme is bound, and the rest is brought up to date")
  assert(bound["ALT-T"] == "MACRO Focus", "a key the scheme no longer uses has what the player had on it before LittleTurtle")
  identical(world.bindings, bound, "saved")
  identical(LittleTurtleDB.account.theirs, { keybinds = { Z = true, G = true } }, "the player's own by now")
  local snap = copy(mine); snap.H = "MACRO Later"
  identical(kstore().snapshot, snap, "the snapshot: as it was, and for the key that is new to LittleTurtle what the player had on it just before")
  local touched = kstore().touched
  assert(touched.H and touched.Z and touched.G and touched["5"] == nil and touched["ALT-T"] == nil and touched["ALT-V"] == nil and touched.F10 == nil,
    "changed keys: the new one; not the ones that are back on the snapshot, nor the one that is the player's and no longer LittleTurtle's")
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Keybindings. Keybindings has an update waiting for what you changed. /lt reconcile takes LittleTurtle's version.", line())
  t = page(3)
  assert(t:find("\n\nLeft as you have it:\n- G, Z", 1, true), t)
  intro().close:Click()
  login("Aly"); assert(line() == "" and #ops == 0 and bound.Z == "MACRO Mine", "said once, and nothing more")
  -- switched off after the update: the keys LittleTurtle changed go back to the snapshot, the
  -- new one to what the player had on it; the key that is no longer LittleTurtle's stays
  local back = copy(mine); back.H, back["ALT-V"], back.F10 = "MACRO Later", "MACRO Vee", "MACRO Other"
  lt("restore keybinds"); identical(bound, back, "switched off after an update"); identical(world.bindings, back)
  assert(clicks.SELFCAST == "CTRL" and kstore() == nil)
  -- /lt keybinds still binds all of LittleTurtle's keys, also over what the player bound by hand
  mine = playerWorld(); login("Aly"); SetBinding("Z", "MACRO Mine"); SetBinding("G", "MACRO Gee"); SaveBindings(1)
  newVersion = keysV2; login("Aly"); assert(bound.Z == "MACRO Mine" and LittleTurtleDB.account.theirs.keybinds.Z)
  lt("keybinds"); assert(bound.Z == "ACTIONBUTTON1" and bound.G == nil and bound.H == "INTERACTTARGET" and LittleTurtleDB.account.theirs == nil)
  identical(kstore().snapshot, mine, "and the snapshot stays the one from before LittleTurtle")

  -- The game's sound toggle off Ctrl-S (2026-12-02). A bar's modifier is held while moving, and
  -- Ctrl-S, which the game binds to its sound toggle, sits beside Ctrl-Z X C V: what the game
  -- binds by default on W, A, S, D or Space with a modifier a bar uses is unbound.
  -- A character the release v3 set up: at the next login that one key is unbound, key by key,
  -- nothing loaded, saved once, and said in the usual line.
  newWorld(); newVersion = keysOfV3; LittleTurtleDB = copy(keysOnly); login("Aly")
  identical(bound, schemeV3("", "CTRL-", "SHIFT-", "ALT-"), "(v3 left the game's sound toggle on Ctrl-S)"); assert(bound["CTRL-S"] == "TOGGLESOUND" and kstore().touched["CTRL-S"] == nil)
  login("Aly"); assert(line() == "" and #ops == 0)
  newVersion = nil; login("Aly", { wait = false }); assert(#ops == 0 and bound["CTRL-S"] == "TOGGLESOUND", "not before the pass after login")
  runTimers()
  identical(bound, scheme("", "CTRL-", "SHIFT-", "ALT-"), "a v3 setup: the sound toggle is off Ctrl-S"); identical(world.bindings, bound, "and saved")
  assert(#ops == 2 and ops[1] == "unbind CTRL-S" and ops[2] == "save 1" and resets == 0, "that key only, nothing loaded, saved once: "..table.concat(ops, ", "))
  assert(bound["CTRL-S"] == nil and bound.S == "MOVEBACKWARD" and bound.W == "MOVEFORWARD" and bound.SPACE == "JUMP" and bound.A == "STRAFELEFT", "the bare movement keys are as they were")
  assert(bound["CTRL-M"] == "TOGGLEMUSIC", "the music toggle is on no movement key: left")
  assert(kstore().touched["CTRL-S"] and kstore().snapshot["CTRL-S"] == "TOGGLESOUND" and LittleTurtleDB.account.ours.keybinds["CTRL-S"] == false, "written down: changed, and what it had")
  identical(kstore().touched, differing(defaultBindings, bound), "the list of changed keys is still exactly the keys that differ from the snapshot")
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Keybindings. /lt help shows the details." and not intro(), line())
  login("Aly"); assert(line() == "" and #ops == 0, "once")
  login("Bo"); assert(#ops == 0 and bound["CTRL-S"] == nil, "a second character on the same bindings finds them current")
  lt("restore keybinds"); identical(bound, defaultBindings, "switched off: the sound toggle is back on Ctrl-S"); identical(world.bindings, defaultBindings); assert(kstore() == nil)
  -- a v3 player who has put something of their own on Ctrl-S since: left, and theirs
  newWorld(); newVersion = keysOfV3; LittleTurtleDB = copy(keysOnly); login("Aly"); SetBinding("CTRL-S", "MACRO Mine"); SaveBindings(1)
  newVersion = nil; login("Aly")
  assert(bound["CTRL-S"] == "MACRO Mine" and LittleTurtleDB.account.theirs.keybinds["CTRL-S"] and kstore().touched["CTRL-S"] == nil, "a key the player bound by hand since is left")
  lt("restore keybinds"); assert(bound["CTRL-S"] == "MACRO Mine", "also when it is switched off")
  -- one who had unbound it by hand: nothing to do, and switching off leaves it unbound
  newWorld(); newVersion = keysOfV3; LittleTurtleDB = copy(keysOnly); login("Aly"); SetBinding("CTRL-S"); SaveBindings(1)
  newVersion = nil; login("Aly"); assert(bound["CTRL-S"] == nil and #ops == 0 and kstore().touched["CTRL-S"] == nil, "unbound by the player already: no key is written")
  lt("restore keybinds"); assert(bound["CTRL-S"] == nil, "the player's own unbinding stays")
  -- a record of v2 (no ledger): the same key, by the baseline
  newWorld(); newVersion = asV2; LittleTurtleDB = copy(keysOnly); login("Aly"); logout(); legacy()
  assert(bound["CTRL-S"] == "TOGGLESOUND", "(v2 left it)")
  newVersion = nil; login("Aly"); assert(bound["CTRL-S"] == nil and world.bindings["CTRL-S"] == nil and kstore().touched["CTRL-S"] and bound.S == "MOVEBACKWARD", "a v2 setup: off Ctrl-S too")
  lt("restore keybinds"); identical(bound, defaultBindings, "a v2 setup switched off")
  -- A first apply. Every modifier a bar uses counts, and only what the game binds by default:
  -- here the game also has something on Alt-W and Shift-Space, and the player a macro on
  -- Shift-D (not a default: theirs, left) and one on Ctrl-S (a default key: overwritten like any
  -- other, in the snapshot, and back with the switch).
  defaultBindings["ALT-W"], defaultBindings["SHIFT-SPACE"] = "TOGGLEAUTORUN", "TOGGLEAUTORUN"
  newWorld(); LittleTurtleDB = copy(keysOnly); world.bindings["SHIFT-D"], world.bindings["CTRL-S"] = "MACRO Dee", "MACRO Ess"
  local had = copy(world.bindings); login("Aly")
  assert(bound["ALT-W"] == nil and bound["SHIFT-SPACE"] == nil and bound["CTRL-S"] == nil, "with Alt, Shift and Ctrl: unbound")
  assert(bound["SHIFT-D"] == "MACRO Dee" and kstore().touched["SHIFT-D"] == nil, "a key that is not a default is the player's")
  assert(bound.W == "MOVEFORWARD" and bound.SPACE == "JUMP" and bound.NUMLOCK == "TOGGLEAUTORUN", "never a bare key, and the command keeps its other key")
  identical(bound, applied(had)); identical(kstore().snapshot, had)
  lt("restore keybinds"); identical(bound, had, "switched off: all of it back, the player's macro on Ctrl-S too")
  -- with other modifiers the same keys: every modifier is some bar's
  newWorld(); LittleTurtleDB = copy(keysOnly); login("Aly"); lt("keybinds bar1=ctrl bar2=none")
  assert(bound["CTRL-S"] == nil and bound["ALT-W"] == nil and bound["SHIFT-SPACE"] == nil and bound.S == "MOVEBACKWARD" and bound.Z == "MULTIACTIONBAR1BUTTON1", "after a change of modifiers")
  defaultBindings["ALT-W"], defaultBindings["SHIFT-SPACE"] = nil, nil
  -- a key the scheme itself binds is never cleared: a later version with a key of its own on Ctrl-S
  newWorld(); newVersion = function(ns) table.insert(ns.keybindData.fixed, { "CTRL-S", "TOGGLEAUTORUN" }) end; LittleTurtleDB = copy(keysOnly); login("Aly")
  assert(bound["CTRL-S"] == "TOGGLEAUTORUN", "the scheme's own key stays bound")
  -- a later version that clears no movement key any more: the key goes back to what it had
  newVersion = nil; newWorld(); LittleTurtleDB = copy(keysOnly); login("Aly"); assert(bound["CTRL-S"] == nil)
  newVersion = keysOfV3; login("Aly"); assert(bound["CTRL-S"] == "TOGGLESOUND" and kstore().touched["CTRL-S"] == nil, "no longer cleared: the game's default again")
  newVersion = nil

  -- The modifiers are part of the scheme. Changed from a character with its own bindings, the
  -- account's keys follow at the next login of a character that uses them: key by key.
  mine = playerWorld(); login("Aly")
  SetBinding("CTRL-Q", "MACRO Mine"); SaveBindings(1)     -- a key of action bar 2, bound by hand since
  login("Cy", { set = 2, bindings = copy(defaultBindings), clicks = { SELFCAST = "ALT" } })
  lt("keybinds bar2=alt"); assert(bound["ALT-Q"] == "MULTIACTIONBAR1BUTTON5" and world.bindings["CTRL-Z"] == "MULTIACTIONBAR1BUTTON1", "bound on its own keys; the account's wait")
  login("Aly")
  local moved = applied(mine, "", "ALT-", "SHIFT-", "CTRL-"); moved["CTRL-Q"] = "MACRO Mine"
  identical(bound, moved, "the account's keys with the new modifiers, and the key bound by hand as it was"); identical(world.bindings, bound)
  assert(bound["ALT-T"] == "MACRO Focus" and bound["ALT-G"] == nil and bound["CTRL-T"] == "REPLY" and overrides["CTRL-1"] == "SHAPESHIFTBUTTON1" and kstore().modifiers == "NONE ALT SHIFT CTRL")
  identical(kstore().snapshot, mine); assert(resets == 0 and ops[#ops] == "save 1")
  assert(line():find("brought up to date: Keybindings. Keybindings has an update waiting for what you changed.", 1, true), line())
  login("Aly"); assert(line() == "" and #ops == 0)
  login("Cy"); assert(line() == "" and #ops == 0)

  -- A character with its own bindings is brought up to date in those, with its own ledger
  newVersion = nil; newWorld(); LittleTurtleDB = copy(keysOnly); login("Aly")
  login("Cy", { set = 2, bindings = copy(defaultBindings), clicks = { SELFCAST = "ALT" } })
  assert(st("keybinds").ours.Z == "ACTIONBUTTON1" and st("keybinds").ours.G == "INTERACTTARGET", "what LittleTurtle set in its own keys is with the character")
  newVersion = keysV2
  login("Cy")
  identical(bound, fresh); identical(me.bindings, fresh, "saved into its own set"); assert(ops[#ops] == "save 2" and resets == 0 and st("keybinds").ours.H == "INTERACTTARGET")
  identical(world.bindings, scheme("", "CTRL-", "SHIFT-", "ALT-"), "the account's bindings wait for a character that uses them")
  identical(st("keybinds").backup.touched, differing(defaultBindings, bound))
  login("Aly"); identical(bound, fresh); identical(world.bindings, fresh)
  login("Cy"); lt("restore keybinds"); identical(me.bindings, defaultBindings)
  login("Aly"); identical(world.bindings, defaultBindings, "and both go back to before LittleTurtle")

  -- Nothing is bound in combat: the update waits for it to end, without a word
  newVersion = nil; newWorld(); LittleTurtleDB = copy(keysOnly); login("Aly")
  newVersion = keysV2
  login("Aly", { combat = true })
  assert(#ops == 0 and #chat == 0 and bound.G == "INTERACTTARGET" and status("keybinds") == "waiting", "nothing in combat")
  runTimers(); assert(#ops == 0 and #chat == 0 and not bindingInCombat)
  combat = false; fire("PLAYER_REGEN_ENABLED")
  identical(bound, fresh, "when combat ends"); assert(line():find("brought up to date: Keybindings", 1, true) and not bindingInCombat and not intro() and status("keybinds") == "applied")

  -- An update that fails: what is saved is in force again, nothing that is written down has
  -- changed, it is said once, and it is not tried again at every login
  newVersion = nil; newWorld(); LittleTurtleDB = copy(keysOnly); login("Aly")
  local before, saved = plain(LittleTurtleDB), copy(world.bindings)
  newVersion = keysV2
  login("Aly", { wait = false }); bindingError = "binding exploded"; runTimers(); bindingError = nil
  assert(#errors == 1 and errors[1]:find("binding exploded", 1, true), "the error reaches the game's error handler")
  identical(bound, saved, "the saved keybindings are in force again"); identical(world.bindings, saved, "and nothing was saved")
  assert(ops[#ops] == "load 1" and saves == 0)
  identical(kstore(), before.account.keybinds, "the snapshot and the changed keys as before"); identical(LittleTurtleDB.account.ours, before.account.ours, "and what LittleTurtle set, which is still true of the saved keys")
  local kind, words, more = status("keybinds")
  assert(kind == "stale" and words == "Applied, not up to date" and more[1] == "Couldn't be brought up to date: binding exploded." and more[2] == "- /lt keybinds tries again.", more[1])
  assert(line() == "|cff4fc37aLittleTurtle|r: Keybindings couldn't be brought up to date (binding exploded). /lt help shows the details.", line())
  assert(not intro() and st("keybinds").status == "applied" and overrides["ALT-1"] == "SHAPESHIFTBUTTON1", "it stays applied, as far as it was")
  login("Aly"); assert(line() == "" and #ops == 0 and #errors == 0 and (status("keybinds")) == "stale", "not tried again at the next login, although it would work now")
  login("Aly"); assert(#ops == 0 and #chat == 0, "nor at the one after")
  -- the next change of LittleTurtle's keys is a new try, by itself
  newVersion = function(ns) keysV2(ns) table.insert(ns.keybindData.fixed, { "F8", "TOGGLEFPS" }) end
  login("Aly")
  assert(bound.F8 == "TOGGLEFPS" and bound.H == "INTERACTTARGET" and bound.G == nil and status("keybinds") == "applied" and st("keybinds").updateError == nil and line():find("brought up to date: Keybindings", 1, true))
  -- or the player asks
  newVersion = nil; newWorld(); LittleTurtleDB = copy(keysOnly); login("Aly")
  newVersion = keysV2
  login("Aly", { wait = false }); bindingError = "binding exploded"; runTimers(); bindingError = nil
  lt("keybinds"); identical(bound, fresh); assert(status("keybinds") == "applied" and st("keybinds").updateError == nil)
  -- a key the game will not take is left as it is, and the update is done all the same
  newVersion = nil; newWorld(); LittleTurtleDB = copy(keysOnly); login("Aly")
  newVersion = keysV2; refused["INTERACTTARGET"] = true
  login("Aly"); refused = {}
  assert(bound.H == nil and bound.G == nil and bound["5"] == "ACTIONBUTTON5" and noted("keybinds") == "Applied (1 key could not be bound)" and kstore().touched.H == nil and LittleTurtleDB.account.ours.keybinds.H == nil)


  -- Map marks -------------------------------------------------------------------------------------
  -- A later version draws the marks another way. In every part something gets another value,
  -- something is new and something is no longer set.
  local function marksV2(ns)
    local d = ns.mapMarks
    local function drop(list, key) for i = #list, 1, -1 do if list[i][1] == key then table.remove(list, i) end end end
    local function set(list, key, value) for _, line in ipairs(list) do if line[1] == key then line[2] = value end end end
    d.shortestPath.level = "important"                                    -- Shortest Path: another level,
    set(d.shortestPath.kinds, "townServiceStable", true)                   --   stable masters on after all,
    drop(d.shortestPath.kinds, "townServiceRepair")                        --   repair no longer set
    set(d.tracking, "Repair", true)                                        -- the game's tracking: repair back on,
    table.insert(d.tracking, { "Stablemaster", false, "stable masters" })  --   stable masters off (new),
    drop(d.tracking, "Banker")                                             --   bankers no longer set
    table.insert(d.questie, { "Repair", true, "repair" })                  -- Questie: its repair pins on (new),
    drop(d.questie, "Mailbox")                                             --   mailboxes no longer set
    drop(d.oneForAll, "lmTransport")                                       -- OneForAll: boats and zeppelins no longer set
    set(d.openMap, "unexplored", "dim")                                    -- OpenMap: unexplored areas darkened,
    table.insert(d.openMap, { "routes", true, "boat and zeppelin routes" })  --   its routes on (new),
    drop(d.openMap, "guild")                                               --   guild members no longer set
  end
  local withOpenMap = { ShortestPathForever = true, QuestieDB = true, Questie = true, OpenMap = true }
  local marksOnly = onlyOn("MapMarks")
  local function marksWorld(addons) newVersion = nil; newWorld(); world.addons = copy(addons or withOpenMap); LittleTurtleDB = copy(marksOnly) end
  local function mstore() return LittleTurtleDB.account.mapmarks end
  local function pins() return world.questie.townsfolkConfig end
  local function icons() return world.openmap.worldmap end
  local function landmark(key) return realOneForAll.QoL.Get(key) end
  marksWorld(); login("Aly")
  assert(world.spf.townServices == "all" and world.spf.townServiceRepair == true and me.tracking.Repair == false and pins().Mailbox == false and icons().unexplored == "hide" and world.ofa.qol.lmTransport == false)
  logout(); login("Aly"); assert(line() == "" and #painted == 0, "nothing while the data is the same")
  logout(); newVersion = marksV2
  login("Aly", { wait = false }); assert(world.spf.townServices == "all" and #chat == 0)
  runTimers()
  -- Shortest Path: the level and the kind follow; the kind that is no longer set is as it was before LittleTurtle
  assert(world.spf.townServices == "important" and world.spf.townServiceStable == true and world.spf.townServiceRepair == false and world.spf.townServiceBattlemaster == false)
  identical(mstore().shortestpath, { level = "off", switches = { townServiceBattlemaster = true, townServiceTransmog = true, townServiceStable = true }, settings = { nearbyMapButton = true } }, "its backup: the values from before LittleTurtle, without the kind that was given back")
  assert(#painted == 1 and painted[1].townServices == "important" and painted[1].townServiceStable == true and painted[1].townServiceRepair == false, "painted once, with the kinds already written")
  -- the game's tracking, this character's own
  assert(me.tracking.Repair == true and me.tracking.Stablemaster == false and me.tracking.Banker == true and me.tracking.TaxiNode == true and me.tracking.Innkeeper == false)
  identical(st("mapmarks").backup.tracking, { TaxiNode = false, Innkeeper = true, Repair = true, Mailbox = true, TrainerClass = true, Stablemaster = true, TrivialQuests = false })
  -- Questie, told through its own redraw
  assert(pins().Repair == true and pins().Mailbox == true and pins().Innkeeper == false and questieRefreshes == 1 and questieDrawn.Repair == true)
  identical(mstore().questie, { ["Flight Master"] = true, Innkeeper = true, Repair = false, settings = { lowLevelStyle = 1, enableTurnins = true } })
  -- OneForAll: its transport landmarks are back; its entrances stay off, because OpenMap draws them
  assert(landmark("lmTransport") == true and world.ofa.qol.lmFlight == false and world.ofa.qol.lmDungeons == false)
  identical(mstore().oneforall, { Default = { lmFlight = true, lmDungeons = true } })
  -- OpenMap: a text, a new switch, and one given back; told once
  assert(icons().unexplored == "dim" and icons().routes == true and icons().guild == true and icons().flight == false and icons().icons == true)
  identical(mstore().openmap, omb{ flight = true, boats = true, zeppelins = true, unexplored = "show", routes = false })
  assert(openMapRefreshes == 1 and openMapDrawn.unexplored == "dim" and openMapDrawn.routes == true and openMapDrawn.guild == true)
  local marks = LittleTurtleDB.account.ours.mapmarks
  assert(marks["sp.level"] == "important" and marks["sp.townServiceRepair"] == nil and marks["q.Repair"] == true and marks["q.Mailbox"] == nil and marks["om.unexplored"] == "dim"
    and marks["om.guild"] == nil and marks["ofa.Default.lmTransport"] == nil and marks["ofa.Default.lmDungeons"] == false and st("mapmarks").ours["t.Banker"] == nil and st("mapmarks").ours["t.Repair"] == true)
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Map marks. /lt help shows the details." and not intro() and #errors == 0 and ns.reloadNeeded == false, line())
  identical(st("mapmarks").parts, { shortestpath = { "applied" }, tracking = { "applied" }, questie = { "applied" }, nameplates = { "applied" }, oneforall = { "applied" }, openmap = { "applied" } }, "the parts are still this character's own")
  logout(); local after = plain(LittleTurtleDB)
  login("Aly"); assert(line() == "" and #painted == 0 and trackingSets == 0 and questieRefreshes == 0 and openMapRefreshes == 0); identical(LittleTurtleDB, after, "once")
  -- switched off after the update: every source as it was before LittleTurtle
  lt("restore mapmarks")
  assert(equal(world.spf, spfDefaults) and equal(pins(), questieDefaults) and equal(me.tracking, trackingDefaults) and equal(icons(), openMapDefaults), "everything from before LittleTurtle")
  assert(landmark("lmFlight") == true and landmark("lmTransport") == true and landmark("lmDungeons") == true and mstore() == nil)
  identical(LittleTurtleDB.account, {}); identical(LittleTurtleDB.chars["Aly-Realm"].features, {})

  -- The same update where the player has changed things by hand since: in each part one of
  -- those is left as it is, and the rest follows
  marksWorld(); login("Aly")
  world.spf.townServices = "capitals"; world.spf.townServiceKinds.stable = false   -- the level, and a choice on its map's filter menu
  me.tracking.Repair = true; me.tracking.Banker = true                             -- two kinds ticked again in the game's tracking menu
  pins().Mailbox = true; pins().Innkeeper = true                                   -- two of Questie's pins switched back on
  icons().unexplored = "show"; icons().guild = true                                -- OpenMap: unexplored areas shown again, guild members back
  world.ofa.qol.lmTransport = true                                                 -- OneForAll's boats and zeppelins back
  logout(); newVersion = marksV2
  login("Aly")
  assert(world.spf.townServices == "capitals", "the level the player chose stays")
  assert(world.spf.townServiceStable == true and world.spf.townServiceKinds.stable == false, "the kind follows; the player's choice on the filter menu is not cleared by an update")
  assert(me.tracking.Repair == true and me.tracking.Banker == true and me.tracking.Stablemaster == false)
  assert(pins().Innkeeper == true and pins().Mailbox == true and pins().Repair == true, "the pin LittleTurtle still wants off stays as the player has it")
  assert(icons().unexplored == "show" and icons().guild == true and icons().routes == true)
  assert(landmark("lmTransport") == true and world.ofa.qol.lmFlight == false)
  identical(LittleTurtleDB.account.theirs, { mapmarks = { ["sp.level"] = true, ["q.Innkeeper"] = true, ["om.unexplored"] = true } }, "what is the player's own, where LittleTurtle still has a say")
  assert(st("mapmarks").theirs == nil, "the tracking kind the player ticked again has what LittleTurtle wants now")
  assert(mstore().questie.Mailbox == nil and mstore().openmap.guild == nil and mstore().oneforall.Default.lmTransport == nil and st("mapmarks").backup.tracking.Banker == nil, "what LittleTurtle no longer sets has no backup left")
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Map marks. Map marks has an update waiting for what you changed. /lt reconcile takes LittleTurtle's version.", line())
  t = page(6)
  assert(t:find("\n\nLeft as you have it:\n- Your changes in Shortest Path, Questie and OpenMap.", 1, true), t)
  pagesFit("with things left to the player"); intro().close:Click()
  logout(); login("Aly"); assert(line() == "" and world.spf.townServices == "capitals", "said once")
  -- /lt mapmarks sets all of it again, the filter choice included
  lt("mapmarks")
  assert(world.spf.townServices == "important" and world.spf.townServiceKinds.stable == nil and pins().Innkeeper == false and icons().unexplored == "dim" and LittleTurtleDB.account.theirs == nil)
  -- and the switch still goes back to before LittleTurtle, leaving what is no longer LittleTurtle's as the player has it
  lt("restore mapmarks")
  assert(world.spf.townServices == "off" and world.spf.townServiceStable == true and world.spf.townServiceKinds.stable == false and pins().Innkeeper == true and icons().unexplored == "show" and me.tracking.Repair == true)
  assert(pins().Mailbox == true and icons().guild == true and me.tracking.Banker == true and landmark("lmTransport") == true and mstore() == nil)

  -- A second character after the update: the account's parts are current, its own tracking is
  -- set as the later version has it. One with a choice of its own for unexplored areas, on an
  -- account where the player has changed things: the longest page there is, and it still fits.
  marksWorld(); newVersion = marksV2; login("Aly")
  logout(); login("Bo")
  assert(me.tracking.Repair == true and me.tracking.Stablemaster == false and me.tracking.Banker == true and #painted == 0 and questieRefreshes == 0 and openMapRefreshes == 0)
  identical(st("mapmarks").parts, { shortestpath = { "kept" }, tracking = { "applied" }, questie = { "kept" }, nameplates = { "kept" }, oneforall = { "kept" }, openmap = { "kept" } })
  marksWorld(); older("Aly", "Bo"); login("Aly")   -- (an account from before the first-run rule: the character's own choice stays)
  pins().Innkeeper = true; icons().flight = true
  logout(); login("Bo", { wait = false }); OpenMapCharDB.worldmap.unexploredOwn, OpenMapCharDB.worldmap.unexplored = true, "show"; runTimers()
  assert(pins().Innkeeper == true and icons().flight == true and #painted == 0 and questieRefreshes == 0 and openMapRefreshes == 0, "what the player changed is not set again from a second character")
  identical(st("mapmarks").parts, { shortestpath = { "kept" }, tracking = { "applied" }, questie = { "kept" }, nameplates = { "kept" }, oneforall = { "kept" }, openmap = { "kept", "this character's own choice keeps unexplored areas shown" } })
  identical(LittleTurtleDB.account.theirs, { mapmarks = { ["q.Innkeeper"] = true, ["om.flight"] = true } })
  assert(helpPage("Map marks"):find("\n\nLeft as you have it:\n- Your changes in Questie and OpenMap.\n- Unexplored areas stay shown: this character's own OpenMap choice.", 1, true), helpPage("Map marks"))
  pagesFit("a second character with things left to the player")

  -- OpenMap's own entrances switched off by the player (in its menu, or with "Classic" in its
  -- first question): at the next login OneForAll draws them again. OpenMap's switch is the
  -- player's choice, and stays off.
  marksWorld(); login("Aly"); icons().icons = false
  logout(); login("Aly")
  assert(icons().icons == false and landmark("lmDungeons") == true and world.ofa.qol.lmFlight == false and ofaRefreshes == 1 and openMapRefreshes == 0 and #errors == 0)
  identical(mstore().oneforall, { Default = { lmFlight = true, lmTransport = true } }); identical(LittleTurtleDB.account.theirs, { mapmarks = { ["om.icons"] = true } })
  assert(line():find("brought up to date: Map marks. What you had changed by hand was left as you have it.", 1, true), line())
  t = page(6)
  assert(t:find("\n- Dungeon entrances: OneForAll\n- The map itself: OpenMap\n", 1, true) and t:find("\n\nLeft as you have it:\n- Your changes in OpenMap.", 1, true) and not t:find("nobody", 1, true), t)
  intro().close:Click()
  logout(); login("Aly"); assert(line() == "" and icons().icons == false)
  -- switched on again in OpenMap by the player: the next login hands the entrances back to OpenMap
  icons().icons = true
  logout(); login("Aly")
  assert(world.ofa.qol.lmDungeons == false and equal(mstore().oneforall, { Default = { lmFlight = true, lmTransport = true, lmDungeons = true } }) and LittleTurtleDB.account.theirs == nil)
  -- the same with its whole map switched off in its options, and on again
  icons().enabled = false; logout(); login("Aly"); assert(landmark("lmDungeons") == true and mstore().oneforall.Default.lmDungeons == nil and icons().flight == false)
  icons().enabled = true; logout(); login("Aly"); assert(world.ofa.qol.lmDungeons == false and mstore().oneforall.Default.lmDungeons == true)

  -- The character moved to another OneForAll profile by hand: that profile's landmarks are set at
  -- the next login, saved first under its name
  marksWorld(); login("Aly"); logout()
  me.ofa.profile = "Mine"; world.ofa.profiles.Mine = { qol = { lootFeed = true } }
  login("Aly")
  assert(world.ofa.qol.lmFlight == false and world.ofa.qol.lmTransport == false and world.ofa.qol.lmDungeons == false and world.ofa.qol.lootFeed == true and ofaRefreshes == 3)
  identical(mstore().oneforall, { Default = { lmFlight = true, lmTransport = true, lmDungeons = true }, Mine = { lmFlight = true, lmTransport = true, lmDungeons = true } })
  lt("restore mapmarks"); assert(landmark("lmFlight") == true and world.ofa.profiles.Default.qol.lmFlight == true and world.ofa.profiles.Default.qol.lmDungeons == true)

  -- What Map marks can't do without arriving later: applied at the first login that has it, as before
  marksWorld({ QuestieDB = true, Questie = true }); login("Aly"); assert(st("mapmarks") == nil and status("mapmarks") == "needs")
  world.addons.ShortestPathForever = true; logout(); login("Aly")
  assert(st("mapmarks").status == "applied" and world.spf.townServices == "all" and pins().Innkeeper == false and said("town marks now come from Shortest Path"))
  -- and gone again after the setup: nothing is done while it is missing, also not for a later version
  world.addons.ShortestPathForever = nil; logout(); newVersion = marksV2; login("Aly")
  assert(line() == "" and pins().Mailbox == false and me.tracking.Repair == false and status("mapmarks") == "applied")
  world.addons.ShortestPathForever = true; logout(); login("Aly")
  assert(world.spf.townServices == "important" and pins().Mailbox == true and me.tracking.Repair == true and line():find("brought up to date: Map marks", 1, true), "brought up to date once it is back")

  -- An update in which Shortest Path's part fails: the feature stays applied as it was, the
  -- other sources are left alone, and it is not tried at every login
  marksWorld(); login("Aly"); logout(); newVersion = marksV2
  login("Aly", { wait = false })
  local exploded = false
  ShortestPathForeverDB = setmetatable({}, { __index = world.spf, __newindex = function(_, k, v)
    if not exploded then exploded = true error("shortest path exploded") end
    world.spf[k] = v
  end })
  runTimers()
  assert(exploded and #errors == 1 and st("mapmarks").status == "applied" and (status("mapmarks")) == "stale" and st("mapmarks").updateError:find("shortest path exploded", 1, true))
  assert(world.spf.townServices == "all" and pins().Mailbox == false and me.tracking.Repair == false and icons().unexplored == "hide", "nothing else was touched")
  assert(line():find("Map marks couldn't be brought up to date (Shortest Path's town marks couldn't be switched on (shortest path exploded)", 1, true), line())
  logout(); login("Aly"); assert(line() == "" and #errors == 0 and world.spf.townServices == "all" and (status("mapmarks")) == "stale", "not tried again by itself")
  lt("mapmarks"); assert(world.spf.townServices == "important" and pins().Mailbox == true and status("mapmarks") == "applied" and st("mapmarks").updateError == nil)
  -- an error in another part is that part's alone: the rest is brought up to date, and the status says which part was not
  marksWorld(); login("Aly"); logout(); newVersion = marksV2
  login("Aly", { wait = false }); questieError = "questie exploded"
  local realProfile = Questie.db.profile
  Questie.db.profile = { townsfolkConfig = setmetatable({}, { __index = realProfile.townsfolkConfig, __newindex = function() error("questie is read only") end }) }
  runTimers(); questieError = nil
  assert(#errors == 1 and world.spf.townServices == "important" and icons().unexplored == "dim" and me.tracking.Repair == true and pins().Mailbox == false)
  assert(noted("mapmarks") == "Applied (Questie couldn't be set: questie is read only)" and line():find("brought up to date: Map marks", 1, true))
  logout(); login("Aly"); assert(line() == "" and pins().Mailbox == false, "not tried at every login")
  lt("mapmarks"); assert(pins().Mailbox == true and pins().Repair == true and noted("mapmarks") == "Applied")

  -- Combat: nothing is set until it ends, and nothing is said meanwhile
  marksWorld(); login("Aly"); logout(); newVersion = marksV2
  login("Aly", { combat = true })
  assert(#chat == 0 and world.spf.townServices == "all" and me.tracking.Repair == false and #painted == 0 and trackingSets == 0 and openMapRefreshes == 0 and status("mapmarks") == "waiting")
  combat = false; fire("PLAYER_REGEN_ENABLED")
  assert(world.spf.townServices == "important" and me.tracking.Repair == true and icons().unexplored == "dim" and not trackingInCombat and not openMapInCombat and line():find("brought up to date: Map marks", 1, true))


  -- Records from before this version ---------------------------------------------------------------
  -- The releases v1 and v2 kept no note of what LittleTurtle set, and no signature. Their records
  -- are not applied again. At the first login with this version the present state becomes the
  -- baseline: what has LittleTurtle's value counts as LittleTurtle's, what differs as the
  -- player's own; and what was never applied is applied.
  -- everything a blanket apply would have touched
  local function untouchedBy(what)
    assert(#ops == 0 and saves == 0 and resets == 0, what..": the keybindings were loaded, changed or saved: "..table.concat(ops, ", "))
    assert(layoutSaves == 0 and proxyCalls == 0 and #painted == 0 and trackingSets == 0 and questieRefreshes == 0 and nameplateHides == 0, what..": something was set again")
  end
  local function world_() return plain({ bound = bound, saved = world.bindings, clicks = world.clicks, cvars = world.cvars, mine = me.cvars, layouts = world.layouts, active = me.activeLayout,
    profile = me.ofa.profile, spf = world.spf, questie = world.questie, tracking = me.tracking }) end

  -- v2, set up with everything installed: nothing at all is changed, and nothing is said
  newVersion = nil; newWorld(); world.addons = copy(withOpenMap); login("Aly", { layout = 2 }); logout(); legacy()
  assert(st("settings").sig == nil and st("settings").ours == nil and LittleTurtleDB.account.ours == nil and st("mapmarks").parts.openmap[1] == "applied", "as v2 left it")
  local was, backups = world_(), plain({ account = LittleTurtleDB.account, layout = st("layout").backup, settings = st("settings").backup, oneforall = st("oneforall").backup, marks = st("mapmarks").backup })
  local qolWas, iconsWas = plain(world.ofa.profiles.LittleTurtle.qol), plain(icons())
  login("Aly")
  untouchedBy("a v2 install"); identical(world_(), was, "a v2 install is left exactly as it is")
  identical(world.ofa.qol, qolWas); identical(icons(), iconsWas); assert(ofaRefreshes == 0 and openMapRefreshes == 0)
  assert(#chat == 0 and not intro() and #errors == 0 and ns.reloadNeeded == false, "and nothing is said: "..tostring(chat[1]))
  for _, key in ipairs({ "layout", "keybinds", "settings", "oneforall", "mapmarks" }) do
    assert(st(key).status == "applied" and type(st(key).sig) == "string" and st(key).rev == ns.features[key].revision and status(key) == "applied", key.." has its baseline")
  end
  -- the backups are what they were, and what LittleTurtle set is known from now on
  local theirs = LittleTurtleDB.account.theirs
  LittleTurtleDB.account.ours, LittleTurtleDB.account.theirs = nil, nil
  identical(plain({ account = LittleTurtleDB.account, layout = st("layout").backup, settings = st("settings").backup, oneforall = st("oneforall").backup, marks = st("mapmarks").backup }), backups, "no backup is touched")
  assert(theirs == nil, "nothing differs, so nothing is the player's own")
  login("Aly"); assert(#chat == 0 and LittleTurtleDB.account.ours == nil, "the test took the ledger away: without it the records still count as current, and nothing is looked at")
  -- (the same again, leaving the ledger where it is)
  newWorld(); world.addons = copy(withOpenMap); login("Aly", { layout = 2 }); logout(); legacy(); login("Aly")
  local ours = LittleTurtleDB.account.ours
  assert(ours.settings.statusTextDisplay == "BOTH" and ours.keybinds.Z == "ACTIONBUTTON1" and ours.keybinds.SPACE == "JUMP" and ours.layout.bundle == S(ns.layoutString)
    and ours.oneforall["qol.autoAccept"] == true and ours.mapmarks["om.unexplored"] == "hide" and ours.mapmarks["ofa.LittleTurtle.lmDungeons"] == false
    and st("mapmarks").ours["t.Repair"] == false and st("settings").ours.bar3 == true and st("layout").ours.active == true and st("oneforall").ours.profile == true, "what has LittleTurtle's value counts as LittleTurtle's")
  logout(); login("Aly"); assert(#chat == 0); untouchedBy("the login after")
  -- so a later version is followed from there, like on an install of this version
  logout(); newVersion = function(ns) settingsV2(ns) marksV2(ns) keysV2(ns) end
  login("Aly")
  assert(world.cvars.statusTextDisplay == "NUMERIC" and world.spf.townServices == "important" and icons().unexplored == "dim" and bound.H == "INTERACTTARGET" and bound.G == nil)
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Keybindings, Game settings and Map marks. /lt help shows the details.", line())
  lt("restore all")
  assert(equal(bound, defaultBindings) and equal(world.cvars, accountDefaults) and equal(me.cvars, charDefaults) and me.activeLayout == 2 and me.ofa.profile == "Default"
    and equal(world.spf, spfDefaults) and equal(icons(), openMapDefaults), "and switching off still goes back to before LittleTurtle")
  identical(LittleTurtleDB.account, {})

  -- v2, where the player has changed things by hand since the setup: each is left as it is and
  -- counts as the player's own. Nothing is said: LittleTurtle has nothing new for them.
  newVersion = nil; newWorld(); world.addons = copy(withOpenMap); login("Aly", { layout = 2 })
  world.cvars.statusTextDisplay = "PERCENT"; me.cvars.autoLootDefault = "0"; me.cvars.enableMultiActionBars = "1"
  SetBinding("Z", "MACRO Mine"); SetBinding("SPACE", "MACRO Hop"); SaveBindings(1)
  world.layouts[1].tweaked = true
  world.ofa.qol.sellJunk = false; world.ofa.qol.lmFlight = true
  world.spf.townServices = "capitals"; pins().Mailbox = true; me.tracking.Banker = true; icons().unexplored = "dim"
  logout(); legacy()
  was = world_()
  login("Aly")
  untouchedBy("a v2 install with hand changes"); identical(world_(), was, "what the player changed is not set again"); assert(ofaRefreshes == 0 and openMapRefreshes == 0 and not intro())
  -- One thing is said. Of everything the player changed, only the layout has a newer version
  -- than the one v2 installed (the bundled layout is no longer v2's): that update is waiting.
  -- The settings, keys, profile values and marks they changed are what v2 set them to in today's
  -- data too, so nothing is claimed for those.
  assert(line() == "|cff4fc37aLittleTurtle|r: Interface layout has an update waiting for what you changed. /lt reconcile takes LittleTurtle's version.", line())
  identical(LittleTurtleDB.account.missed, { layout = { layout = "told" } }, "the layout, and nothing else"); assert(st("settings").missed == nil and st("mapmarks").missed == nil)
  identical(LittleTurtleDB.account.theirs, { settings = { statusTextDisplay = true }, keybinds = { Z = true, SPACE = true }, layout = { layout = true },
    oneforall = { ["qol.sellJunk"] = true }, mapmarks = { ["sp.level"] = true, ["q.Mailbox"] = true, ["om.unexplored"] = true, ["ofa.LittleTurtle.lmFlight"] = true } }, "the account's things that are the player's own")
  identical(st("settings").theirs, { autoLootDefault = true, bar3 = true }); identical(st("mapmarks").theirs, { ["t.Banker"] = true })
  assert(page(4):find("\n\nLeft as you have it:\n- auto-loot\n- health and mana as number and percent\n- action bar 3", 1, true), page(4))
  -- (the bundled layout is no longer v2's, since the swing timer's visibility: an edited v2 layout is told of the newer one)
  assert(page(2):find("\n\nLeft as you have it:\n- The layout: you changed it in Edit Mode. /lt layout installs the newer one.", 1, true) and page(3):find("\n\nLeft as you have it:\n- SPACE, Z", 1, true))
  assert(page(6):find("\n\nLeft as you have it:\n- Your changes in Shortest Path, the game's minimap tracking, Questie, OneForAll and OpenMap.", 1, true), page(6))
  intro().close:Click()
  -- a later version: what is the player's stays; the rest follows. The later version has other
  -- values for some of what the player changed (the status text, Shortest Path's level, the
  -- layout once more): those updates are waiting, which is said once
  logout(); newVersion = function(ns) settingsV2(ns) marksV2(ns) layoutV2(ns) end
  login("Aly")
  assert(world.cvars.statusTextDisplay == "PERCENT" and world.spf.townServices == "capitals" and icons().unexplored == "dim" and not world.layouts[1].length ~= nil and world.layouts[1].tweaked)
  assert(world.cvars.chatBubbles == "0" and world.spf.townServiceStable == true and pins().Repair == true, "the rest follows")
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Game settings and Map marks. Interface layout, Game settings and Map marks have updates waiting for what you changed. /lt reconcile takes LittleTurtle's version.", line())
  identical(LittleTurtleDB.account.missed, { layout = { layout = "told" }, settings = { statusTextDisplay = "told" }, mapmarks = { ["sp.level"] = "told" } }, "exactly the hand-changed things the later version has another value for")
  login("Aly"); assert(line() == "", "once")

  -- v2 on an account where a character new to LittleTurtle logs in before the one that was set
  -- up: the account's things are taken as they are from there too, and only its own are set
  newVersion = nil; newWorld(); world.addons = copy(withOpenMap); login("Aly", { layout = 2 })
  world.cvars.statusTextDisplay = "PERCENT"; pins().Mailbox = true; icons().flight = true
  logout(); legacy()
  login("Bo", { layout = 1 })
  assert(world.cvars.statusTextDisplay == "PERCENT" and pins().Mailbox == true and icons().flight == true and #painted == 0 and questieRefreshes == 0 and openMapRefreshes == 0 and saves == 0 and layoutSaves == 0,
    "the account's things are not set again from a new character")
  assert(me.cvars.autoLootDefault == "1" and me.activeLayout == 3 and me.ofa.profile == "LittleTurtle" and me.tracking.Repair == false and intro()._shown, "its own are, as on any first login")
  identical(LittleTurtleDB.account.theirs, { settings = { statusTextDisplay = true }, mapmarks = { ["q.Mailbox"] = true, ["om.flight"] = true } })
  logout(); login("Aly"); untouchedBy("the character that was set up"); assert(#chat == 0 and world.cvars.statusTextDisplay == "PERCENT" and st("settings").ours.autoLootDefault == "1")

  -- v1: set up before OpenMap was a dependency, with the keybindings of the first version (its
  -- keys bound over the player's, no default key put back, and a backup of only the keys it
  -- touched). OpenMap has arrived with the update.
  local function v1Install()
    newWorld(); newVersion = asV2; world.addons = { ShortestPathForever = true, QuestieDB = true, Questie = true }   -- (v1 set what v2 set, but for OpenMap)
    local mine = copy(customise(world.bindings, world.clicks))
    LittleTurtleDB = { enabled = { Keybinds = false } }
    login("Aly", { layout = 2 }); logout(); legacy()
    local layered, keys = schemeV3("", "CTRL-", "SHIFT-", "ALT-", mine), {}
    layered.BUTTON5 = nil -- the v1 scheme moved sit away from this key and had no ping binding
    for key in pairs(layered) do if layered[key] ~= mine[key] then keys[key] = mine[key] or "" end end
    for key in pairs(mine) do if layered[key] ~= mine[key] then keys[key] = mine[key] end end
    for _, key in ipairs({ "ALT-1", "ALT-2", "ALT-3", "ALT-4", "ALT-Q", "ALT-E", "ALT-R", "ALT-F" }) do if keys[key] == nil then keys[key] = "" end end
    world.bindings, world.clicks = copy(layered), { SELFCAST = "NONE" }
    LittleTurtleDB.enabled.Keybinds = true
    LittleTurtleDB.account.keybinds = { keys = keys, clicks = { SELFCAST = "CTRL" }, modifiers = "NONE CTRL SHIFT ALT" }
    LittleTurtleDB.chars["Aly-Realm"].features.keybinds = { status = "applied", set = 1, backup = {} }
    world.addons.OpenMap = true
    return mine, layered, plain(LittleTurtleDB.account.keybinds)
  end
  local mine, layered, keysBackup = v1Install()
  login("Aly", { wait = false })
  was = world_(); assert(equal(icons(), openMapDefaults) and mstore().openmap == nil and world.ofa.qol.lmDungeons == nil and LittleTurtleDB.chars["Aly-Realm"].features.mapmarks.parts.openmap == nil, "as v1 left it, with OpenMap new")
  runTimers()
  -- nothing is applied again
  untouchedBy("a v1 install"); identical(world_(), was, "a v1 install: what was set up is left as it is")
  identical(bound, layered); assert(bound.NUMLOCK == "MACRO Autorun" and bound.B == nil, "no default key is put back for a setup that never did that")
  identical(kstore(), keysBackup, "the backup of the first version is as it was"); assert(defaultKeys() == nil, "and the game's defaults are not looked up")
  -- what was missing is brought in: OpenMap's part, with its backup, and OneForAll's entrances with it
  for _, line in ipairs(ns.mapMarks.openMap) do assert(icons()[line[1]] == line[2], "OpenMap's "..line[1]) end
  identical(mstore().openmap, { flight = true, boats = true, zeppelins = true, guild = true, unexplored = "show" }); assert(openMapRefreshes == 1)
  assert(world.ofa.qol.lmDungeons == false and world.ofa.qol.lmFlight == false and ofaRefreshes == 1); identical(mstore().oneforall, { LittleTurtle = { lmFlight = true, lmTransport = true, lmDungeons = true } })
  identical(st("mapmarks").parts, { shortestpath = { "applied" }, tracking = { "applied" }, questie = { "applied" }, nameplates = { "applied" }, oneforall = { "applied" }, openmap = { "applied" } })
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Map marks. /lt help shows the details." and not intro() and #errors == 0, line())
  -- the keys of the scheme count as LittleTurtle's; a key the first version never set is nobody's
  local keys = LittleTurtleDB.account.ours.keybinds
  assert(keys.Z == "ACTIONBUTTON1" and keys["5"] == false and keys.G == "INTERACTTARGET" and keys["ALT-T"] == "REPLY" and keys["SHIFT-UP"] == false and keys.BUTTON5 == false, "its keys, and the keys it took from the commands it unbinds")
  assert(keys.NUMLOCK == nil and keys.SPACE == nil and keys.B == nil and keys.T == nil and LittleTurtleDB.account.theirs == nil, "not the default keys, which that version left alone")
  logout(); login("Aly"); assert(#chat == 0); untouchedBy("the login after")
  -- a later scheme is followed in the first version's own way: no default key is put back, and
  -- each key's earlier command is written into its backup the first time it is changed
  logout(); newVersion = keysV2
  login("Aly")
  local expected = copy(layered); expected.BUTTON5 = "TOGGLEPINGLISTENER"; expected.H, expected.G, expected["5"], expected["ALT-T"], expected["ALT-V"] = "INTERACTTARGET", nil, "ACTIONBUTTON5", "MACRO Focus", nil
  identical(bound, expected, "the later scheme on a v1 setup"); identical(world.bindings, bound); assert(resets == 0 and ops[#ops] == "save 1" and bound.NUMLOCK == "MACRO Autorun")
  local stored = kstore()
  assert(stored.snapshot == nil and stored.keys.H == "OTHERADDON_TOGGLE" and stored.keys.G == "TARGETLASTHOSTILE" and stored.keys["5"] == nil and stored.keys["ALT-T"] == nil and stored.keys["ALT-V"] == nil and stored.keys.Q == "TOGGLEAUTORUN")
  -- (the data files are this version's from here on: the layout v1 installed is replaced by the bundled one, like v2's)
  assert(line():find("brought up to date: Interface layout, Keybindings", 1, true), line())
  lt("restore keybinds"); identical(bound, mine, "and switching off puts back what the player had before LittleTurtle"); identical(world.bindings, mine); assert(clicks.SELFCAST == "CTRL")
  -- /lt keybinds on such a setup still turns it into this version's, as before
  mine, layered = v1Install(); login("Aly"); lt("keybinds")
  movesKept = true; local forcedV2 = applied(mine); movesKept = nil; forcedV2.BUTTON5 = nil   -- (the data files are still v2's here)
  identical(bound, forcedV2); identical(kstore().snapshot, mine); assert(LittleTurtleDB.account.ours.keybinds.NUMLOCK == "TOGGLEAUTORUN" and kstore().keys == nil)
  -- a v1 player who has changed things by hand: left alone, like on v2
  mine, layered = v1Install(); world.bindings.Z = "MACRO Mine"; world.cvars.statusTextDisplay = "PERCENT"; pins().Mailbox = true
  login("Aly")
  assert(bound.Z == "MACRO Mine" and world.cvars.statusTextDisplay == "PERCENT" and pins().Mailbox == true and questieRefreshes == 0 and #ops == 0 and icons().flight == false)
  identical(LittleTurtleDB.account.theirs, { settings = { statusTextDisplay = true }, keybinds = { Z = true }, mapmarks = { ["q.Mailbox"] = true } })
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Map marks. /lt help shows the details.", "nothing about what is the player's: LittleTurtle had nothing new for it: "..line())

  -- A snapshot of the full-reset version (never released) is left as it is until the player
  -- asks, also when the scheme changes: what that version changed is only worked out then
  newVersion = nil; newWorld(); LittleTurtleDB = copy(keysOnly); login("Aly"); logout(); legacy()
  kstore().touched = nil; LittleTurtleDB.modules.Keybinds.defaultKeys = nil
  newVersion = keysV2
  login("Aly"); assert(#ops == 0 and #chat == 0 and bound.G == "INTERACTTARGET" and kstore().touched == nil and LittleTurtleDB.account.ours == nil and status("keybinds") == "applied")
  lt("keybinds"); assert(bound.H == "INTERACTTARGET" and bound.G == nil and bound["5"] == "ACTIONBUTTON5" and kstore().touched ~= nil and LittleTurtleDB.account.ours.keybinds.H == "INTERACTTARGET")
  identical(kstore().snapshot, defaultBindings)

  -- A step that failed under an earlier version is tried again once with this one
  newVersion = nil; newWorld(); LittleTurtleDB = copy(layoutOnly); editModeError = "edit mode exploded"
  login("Aly", { layout = 2 }); editModeError = nil; logout(); legacy()
  assert(st("layout").status == "failed" and st("layout").sig == nil)
  login("Aly"); assert(st("layout").status == "applied" and me.activeLayout == 3 and said("installed and activated") and not intro() and #errors == 0)
  -- (one that fails again is then left, like any other)
  newWorld(); LittleTurtleDB = copy(layoutOnly); editModeError = "edit mode exploded"
  login("Aly", { layout = 2 }); logout(); legacy()
  login("Aly"); assert(st("layout").status == "failed" and #errors == 1 and type(st("layout").sig) == "string")
  login("Aly"); assert(#errors == 0 and editModeReads == 0 and #chat == 0, "not at every login")
  editModeError = nil


  -- All five at once ------------------------------------------------------------------------------
  -- A later version that changes every feature: one pass, in the features' order, one line in
  -- chat, and the help window stays shut
  local function everythingV2(ns) layoutV2(ns) keysV2(ns) settingsV2(ns) profileV2(ns) marksV2(ns) end
  newVersion = nil; newWorld(); world.addons = copy(withOpenMap); login("Aly", { layout = 2 })
  intro().close:Click(); logout()
  newVersion = function(ns)
    everythingV2(ns)
    ns.order = {}
    for _, f in ipairs(ns.featureOrder) do local real = f.apply f.apply = function(state, force) ns.order[#ns.order + 1] = f.key .. (force and "!" or "") return real(state, force) end end
  end
  login("Aly", { wait = false })
  assert(#chat == 0 and #ns.order == 0 and world.cvars.statusTextDisplay == "BOTH", "nothing before the pass after login")
  runTimers()
  assert(table.concat(ns.order, " ") == "layout keybinds settings oneforall mapmarks", "each feature once, in order, and not forced: "..table.concat(ns.order, " "))
  assert(world.layouts[1].length == #ns.layoutString and bound.H == "INTERACTTARGET" and world.cvars.statusTextDisplay == "NUMERIC" and world.ofa.qol.brandNew == true
    and world.spf.townServices == "important" and icons().unexplored == "dim", "all five are brought up to date")
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Interface layout, Keybindings, Game settings, Quest and vendor helpers and Map marks. /lt help shows the details.", line())
  assert(not intro() and #errors == 0 and ns.reloadNeeded == true, "the help window does not open for an update")
  for _, key in ipairs({ "layout", "keybinds", "settings", "oneforall", "mapmarks" }) do assert(status(key) == "applied", key) end
  logout(); login("Aly"); assert(#ns.order == 0 and line() == "" and not intro(), "and the login after it looks at nothing")
  -- opened by hand, the window offers the reload that the layout, the settings and the profile want
  logout(); newVersion = nil; newWorld(); world.addons = copy(withOpenMap); login("Aly", { layout = 2 }); logout()
  newVersion = everythingV2
  login("Aly"); assert(not intro()); lt("help"); assert(frames.LittleTurtleIntroReload and frames.LittleTurtleIntroReload._shown and intro().status._text:find("Reload the interface", 1, true))
  -- and after all of it the switches still go back to before LittleTurtle
  lt("restore all")
  assert(equal(bound, defaultBindings) and equal(world.bindings, defaultBindings) and equal(world.cvars, accountDefaults) and equal(me.cvars, charDefaults) and me.activeLayout == 2
    and me.ofa.profile == "Default" and world.ofa.qol.autoAccept == false and equal(world.spf, spfDefaults) and equal(pins(), questieDefaults) and equal(me.tracking, trackingDefaults)
    and equal(icons(), openMapDefaults) and landmark("lmDungeons") == true, "everything from before LittleTurtle")
  identical(LittleTurtleDB.account, {}); identical(LittleTurtleDB.chars["Aly-Realm"].features, {})
  -- with every feature switched off, a later version touches nothing and says nothing
  logout(); login("Aly")
  assert(line() == "" and equal(bound, defaultBindings) and equal(world.cvars, accountDefaults) and me.activeLayout == 2 and equal(world.spf, spfDefaults) and saves == 0 and layoutSaves == 0 and #painted == 0)
  identical(LittleTurtleDB.account, {}); identical(LittleTurtleDB.chars["Aly-Realm"].features, {})
  -- some on, some off: only the ones that are on are brought up to date
  newVersion = nil; newWorld(); world.addons = copy(withOpenMap); login("Aly", { layout = 2 }); lt("restore keybinds"); lt("restore mapmarks"); logout()
  newVersion = everythingV2
  login("Aly")
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Interface layout, Game settings and Quest and vendor helpers. /lt help shows the details.", line())
  assert(equal(bound, defaultBindings) and saves == 0 and equal(world.spf, spfDefaults) and equal(icons(), openMapDefaults) and #painted == 0 and st("keybinds") == nil and st("mapmarks") == nil, "what is switched off is not touched")
  -- one update, one failure and something left as the player has it: still one line
  newVersion = nil; newWorld(); world.addons = copy(withOpenMap); login("Aly", { layout = 2 })
  world.cvars.statusTextDisplay = "PERCENT"; logout()
  newVersion = everythingV2
  login("Aly", { wait = false }); bindingError = "binding exploded"; runTimers(); bindingError = nil
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Interface layout, Game settings, Quest and vendor helpers and Map marks. Keybindings couldn't be brought up to date (binding exploded). Game settings has an update waiting for what you changed. /lt reconcile takes LittleTurtle's version.", line())
  assert(not intro() and world.spf.townServices == "important" and world.cvars.statusTextDisplay == "PERCENT", "the failure of one does not stop the others")
  -- a character new to LittleTurtle on that version gets its first setup as ever: every line of it, and the window
  login("Bo", { layout = 1 }); assert(intro()._shown and said("this character is set up") and #chat > 1 and me.cvars.lootUnderMouse == "1" and not said("brought up to date"))

  -- A ledger is only saved when the apply went through ---------------------------------------------
  -- A v2 record whose first look fails half-way keeps no half ledger: the next look still takes
  -- everything as it is. (With half a ledger saved, the rest would count as new to LittleTurtle
  -- and be set, over what the player had changed.)
  newVersion = nil; newWorld(); LittleTurtleDB = copy(ofaOnly); login("Aly")
  world.ofa.qol.lootFeedQuality = 3; world.ofa.qol.tipMouse = false
  logout(); legacy()
  login("Aly", { wait = false })
  local realQol, reads = OneForAllDB.qol, 0
  OneForAllDB.qol = setmetatable({}, { __index = function(_, key) reads = reads + 1 if reads == 20 then error("oneforall exploded") end return realQol[key] end, __newindex = realQol })
  runTimers(); OneForAllDB.qol = realQol
  assert(#errors == 1 and (status("oneforall")) == "stale" and LittleTurtleDB.account.ours == nil and LittleTurtleDB.account.theirs == nil and st("oneforall").ours == nil, "no half ledger is kept")
  assert(line():find("Quest and vendor helpers couldn't be brought up to date (oneforall exploded)", 1, true))
  logout(); login("Aly"); assert(line() == "" and #errors == 0 and LittleTurtleDB.account.ours == nil, "not tried again by itself")
  logout(); newVersion = function(ns) ns.oneForAllProfile.qol.brandNew = true end
  login("Aly")
  assert(world.ofa.qol.lootFeedQuality == 3 and world.ofa.qol.tipMouse == false and world.ofa.qol.brandNew == true and status("oneforall") == "applied", "the next look takes things as they are, and sets what is new")
  identical(LittleTurtleDB.account.theirs, { oneforall = { ["qol.lootFeedQuality"] = true, ["qol.tipMouse"] = true } })

  -- The game's tracking, which may finish after the pass ------------------------------------------
  -- Set when the game announces its list, it is written down like the rest, and follows a later version
  marksWorld(); login("Aly", { tracking = false })
  assert(st("mapmarks").parts.tracking[1] == "waiting" and st("mapmarks").ours == nil)
  trackingReady = true; fire("MINIMAP_UPDATE_TRACKING")
  assert(me.tracking.Repair == false and st("mapmarks").ours["t.Repair"] == false and st("mapmarks").ours["t.TaxiNode"] == true and said("minimap tracking is set now"))
  me.tracking.Innkeeper = true   -- ticked again by hand
  logout(); newVersion = marksV2
  login("Aly", { tracking = false })
  assert(world.spf.townServices == "important" and me.tracking.Repair == false and st("mapmarks").parts.tracking[1] == "waiting" and registered.MINIMAP_UPDATE_TRACKING ~= nil, "the other parts are brought up to date; the tracking waits for the game's list")
  chat = {}; trackingReady = true; fire("MINIMAP_UPDATE_TRACKING")
  assert(me.tracking.Repair == true and me.tracking.Stablemaster == false and me.tracking.Banker == true and me.tracking.Innkeeper == true, "then it follows, and what the player ticked stays")
  assert(#chat == 0 and st("mapmarks").parts.tracking[1] == "applied" and st("mapmarks").theirs["t.Innkeeper"] == true, "quietly: it was set here before")


  -- Map marks' landmarks are also set from the OneForAll feature (/lt oneforall). On a v2 record
  -- that has not been looked at yet, that must not leave Map marks with a ledger of the
  -- landmarks alone: the rest of it would then count as new, and be set over the player's changes.
  newVersion = nil; newWorld(); world.addons = copy(withOpenMap); login("Aly", { layout = 2 })
  pins().Mailbox = true; icons().flight = true
  logout(); legacy()
  login("Aly", { wait = false }); lt("oneforall")
  assert(world.ofa.qol.lmFlight == false and LittleTurtleDB.account.ours.oneforall ~= nil and LittleTurtleDB.account.ours.mapmarks == nil, "the profile is put back; Map marks keeps no ledger of its own yet")
  runTimers()
  assert(pins().Mailbox == true and icons().flight == true and questieRefreshes == 0 and openMapRefreshes == 0, "what the player changed is left as it is")
  assert(LittleTurtleDB.account.ours.mapmarks["ofa.LittleTurtle.lmFlight"] == false and LittleTurtleDB.account.theirs.mapmarks["q.Mailbox"] == true and LittleTurtleDB.account.theirs.mapmarks["om.flight"] == true)


  -- Keeping the keys up to date never looks the game's defaults up by itself: after a patch of
  -- the game it uses the ones it has, and no binding set is loaded. The next /lt keybinds looks
  -- them up for the new build, as before.
  newVersion = nil; newWorld(); LittleTurtleDB = copy(keysOnly); login("Aly")
  clientBuild = "58301"; newVersion = keysV2
  login("Aly")
  identical(bound, fresh); assert(resets == 0 and ops[#ops] == "save 1" and defaultKeys().build == "1.60.1.58238" and line():find("brought up to date: Keybindings", 1, true))
  for _, op in ipairs(ops) do assert(not op:find("^load "), "a binding set was loaded: "..op) end
  ops, resets = {}, 0; lt("keybinds"); assert(resets == 1 and ops[1] == "load 0" and ops[2] == "load 1" and defaultKeys().build == "1.60.1.58301")


  -- Smaller things ---------------------------------------------------------------------------------
  -- An update is not a first setup: the help window stays shut also on a character that has
  -- never been shown it (set up by command while the first pass was waiting for combat, say)
  newVersion = nil; newWorld(); LittleTurtleDB = copy(settingsOnly); login("Aly")
  LittleTurtleDB.chars["Aly-Realm"].introShown = nil
  newVersion = settingsV2
  login("Aly"); assert(world.cvars.statusTextDisplay == "NUMERIC" and not intro() and LittleTurtleDB.chars["Aly-Realm"].introShown == nil and not said("this character is set up"))
  -- When only the surroundings changed and nothing had to be done, what turns out to be the
  -- player's own is noted without a word: it is the player who changed things, not LittleTurtle
  marksWorld(); login("Aly")
  pins().Mailbox = true; world.ofa.qol.lmDungeons = true    -- a pin switched back on, and OneForAll's entrances
  world.addons.OpenMap = nil                                 -- and OpenMap disabled
  logout(); login("Aly")
  assert(line() == "" and pins().Mailbox == true and landmark("lmDungeons") == true and ofaRefreshes == 0 and LittleTurtleDB.account.theirs.mapmarks["q.Mailbox"] == true, line())
  assert(page(6):find("\n\nLeft as you have it:\n- Your changes in Questie.", 1, true)); intro().close:Click()
  -- A key that would not take its action in a full apply is written down as what it holds, so
  -- the next look binds it; it does not pass for a key the player has unbound
  newVersion = nil; newWorld(); LittleTurtleDB = copy(keysOnly); refused["MULTIACTIONBAR2BUTTON1"] = true
  login("Aly"); refused = {}
  assert(bound["SHIFT-Z"] == nil and LittleTurtleDB.account.ours.keybinds["SHIFT-Z"] == false and st("keybinds").note == "1 key could not be bound")
  newVersion = function(ns) ns.features.keybinds.revision = 2 end
  login("Aly"); assert(bound["SHIFT-Z"] == "MULTIACTIONBAR2BUTTON1" and world.bindings["SHIFT-Z"] == "MULTIACTIONBAR2BUTTON1" and LittleTurtleDB.account.theirs == nil and noted("keybinds") == "Applied")
  -- /lt keybinds and /lt oneforall forget everything the player had taken over, also what the
  -- feature no longer sets at all
  newVersion = nil; newWorld(); LittleTurtleDB = copy(keysOnly); login("Aly")
  SetBinding("ALT-V", "MACRO Vee"); SetBinding("Z", "MACRO Mine"); SaveBindings(1)
  newVersion = function(ns) ns.features.keybinds.revision = 2 end
  login("Aly"); identical(LittleTurtleDB.account.theirs, { keybinds = { ["ALT-V"] = true, Z = true } })
  newVersion = function(ns) keysV2(ns) ns.features.keybinds.revision = 2 end
  login("Aly", { wait = false }); lt("keybinds")
  assert(LittleTurtleDB.account.theirs == nil and bound.Z == "ACTIONBUTTON1" and bound["ALT-V"] == nil and LittleTurtleDB.account.ours.keybinds["ALT-V"] == nil and kstore().touched["ALT-V"] == nil,
    "nothing is the player's own after /lt keybinds; a key the scheme has left is back on what it had before LittleTurtle, and not LittleTurtle's any more")
  newVersion = nil; newWorld(); LittleTurtleDB = copy(ofaOnly); login("Aly")
  world.ofa.qol.guildGames = false; logout()
  newVersion = function(ns) ns.features.oneforall.revision = 2 end
  login("Aly"); identical(LittleTurtleDB.account.theirs, { oneforall = { ["qol.guildGames"] = true } })
  logout(); newVersion = function(ns) profileV2(ns) ns.features.oneforall.revision = 2 end
  login("Aly", { wait = false }); lt("oneforall")
  assert(LittleTurtleDB.account.theirs == nil and world.ofa.qol.guildGames == nil and world.ofa.qol.brandNew == true)


  -- A client that can write a layout out as the text players share: that text is what "still
  -- exactly what LittleTurtle installed" is measured by. Here it leaves out what the game adds
  -- to a saved layout by itself, which the layout's table would show as a difference.
  newVersion = nil; newWorld(); LittleTurtleDB = copy(layoutOnly)
  C_EditMode.ConvertLayoutInfoToString = function(layout) return ("%d %s"):format(layout.length, layout.tweaked and "moved" or "as bundled") end
  login("Aly", { layout = 2 }); world.layouts[1].addedByTheGame = true
  newVersion = layoutV2
  login("Aly"); assert(turtle().length == first + 6 and layoutSaves == 1, "untouched by the game's measure: replaced")
  turtle().tweaked = true
  newVersion = function(ns) ns.layoutString = ns.layoutString .. " 1 1 1 1" end
  login("Aly"); assert(turtle().length == first + 6 and layoutSaves == 0 and LittleTurtleDB.account.theirs.layout.layout == true, "edited by the game's measure: left")
  -- when that function raises an error, the table is the measure
  newVersion = nil; newWorld(); LittleTurtleDB = copy(layoutOnly)
  C_EditMode.ConvertLayoutInfoToString = function() error("no such layout") end
  login("Aly", { layout = 2 }); newVersion = layoutV2
  login("Aly"); assert(turtle().length == first + 6 and layoutSaves == 1 and #errors == 0)
  C_EditMode.ConvertLayoutInfoToString = nil


  -- A game that adds something of its own to a layout when it is saved: what counts as "what
  -- LittleTurtle installed" is the layout as the game gave it back, so it is still untouched
  newVersion = nil; newWorld(); LittleTurtleDB = copy(layoutOnly)
  local realSave = C_EditMode.SaveLayouts
  C_EditMode.SaveLayouts = function(data) realSave(data) for _, layout in ipairs(world.layouts) do layout.savedByTheGame = true end end
  login("Aly", { layout = 2 }); newVersion = layoutV2
  login("Aly"); assert(turtle().length == first + 6 and layoutSaves == 1 and LittleTurtleDB.account.theirs == nil, "replaced: the game's own addition is not an edit")
  C_EditMode.SaveLayouts = realSave


  -- Records of v1 and v2 that meet a version whose setup has moved on ---------------------------
  -- v1 and v2 kept no note of what they had set. Their data files are kept instead, frozen
  -- (ns.baseline, Modules/BaselineData.lua), and each thing of such a record is judged against
  -- what v2 set: one that v2 did not set is new (saved first, then set), one that is still as v2
  -- left it follows the data files, one that differs is the player's and is left without a word.
  newVersion = nil; newWorld(); login("Aly")
  assert(S(ns.baseline) == "24010f9b3759", "Modules/BaselineData.lua is the data of the release v2, frozen: it must never be edited (its signature is now "..S(ns.baseline)..")")
  for _, feature in ipairs(ns.featureOrder) do assert(type(feature.baseline) == "function", feature.key.." does not say what v2 set") end
  -- what each feature says v2 set is what an apply of v2's data writes into its ledger
  newWorld(); newVersion = asV2; world.addons = copy(withOpenMap); login("Aly", { layout = 2 })
  local absent = { showSwingTimer = true, showQuestLevel = true }   -- settings this client does not have
  for _, feature in ipairs(ns.featureOrder) do
    for _, shared in ipairs({ true, false }) do
      local ours
      if shared then ours = (LittleTurtleDB.account.ours or {})[feature.key] or {} else ours = st(feature.key).ours or {} end
      local base = feature.baseline(shared) or {}
      -- (v2 had no Other addons feature: what this version's first run writes down there, a
      -- question it finds answered included, is nothing v2 set)
      if feature.key == "addons" then ours = {} end
      for id, value in pairs(ours) do
        assert(F(base[id]) == value, feature.key.." "..id..": v2 is said to have set "..tostring(base[id])..", and an apply of its data leaves "..tostring(value))
      end
      for id in pairs(base) do assert(ours[id] ~= nil or absent[id], feature.key.." "..id.." is said to be v2's, and an apply of its data does not set it") end
    end
  end
  assert(count(LittleTurtleDB.account.ours.keybinds) > 80 and count(ns.features.keybinds.baseline(true)) == count(LittleTurtleDB.account.ours.keybinds), "every key, the default ones too: "..count(LittleTurtleDB.account.ours.keybinds).." and "..count(ns.features.keybinds.baseline(true)))

  -- A later version of every feature, met by a record of this version and by the same record as
  -- v2 left it. `hand` changes a few things between the setup and the update.
  -- (all but the first-run marks, which say who made the setup: v2, or this version)
  local function everything()
    local saved = plain(LittleTurtleDB); saved.firstRun = nil
    -- (and what the first run of this version writes down of the other addons' answers it finds
    -- in place, which a v2 account never gets: no claim is made there)
    if saved.account.ours then
      saved.account.ours.addons = nil
      if next(saved.account.ours) == nil then saved.account.ours = nil end
    end
    return plain({ game = world_(), ofa = world.ofa, mine = me.ofa, openmap = world.openmap, saved = saved })
  end
  local function meets(old, version, hand)
    newWorld(); newVersion = asV2; world.addons = copy(withOpenMap); login("Aly", { layout = 2 }); intro().close:Click()
    if hand then hand() end
    logout(); if old then legacy() end
    newVersion = version; login("Aly")
    return everything()
  end
  local function later(ns) layoutV2(ns) keysV2(ns) settingsV2(ns) profileV2(ns) marksV2(ns) end
  local allFive = "brought up to date: Interface layout, Keybindings, Game settings, Quest and vendor helpers and Map marks."
  -- Untouched since the setup: the two end in exactly the same place, ledgers and backups included
  local ledgered = meets(false, later)
  assert(line() == "|cff4fc37aLittleTurtle|r: "..allFive.." /lt help shows the details.", line())
  local adopted = meets(true, later)
  assert(line() == "|cff4fc37aLittleTurtle|r: "..allFive.." /lt help shows the details." and not intro() and #errors == 0, "one line, and the help window stays shut: "..line())
  identical(adopted, ledgered, "a v2 record that meets a later version ends where a record with a ledger does")
  -- (said in full, for the v2 record)
  assert(turtle().length == #ns.layoutString and layoutSaves == 1, "the layout v2 installed is replaced by the newer one")
  assert(bound.H == "INTERACTTARGET" and bound.G == nil and bound["5"] == "ACTIONBUTTON5" and bound["ALT-T"] == nil and ops[#ops] == "save 1", "a key that is as v2 left it follows the later scheme, and one the scheme has left goes back")
  assert(world.cvars.statusTextDisplay == "NUMERIC" and LittleTurtleDB.account.cvars.statusTextDisplay == "NONE", "a setting that is as v2 left it gets the later value; its backup is still from before LittleTurtle")
  assert(world.cvars.chatBubbles == "0" and LittleTurtleDB.account.cvars.chatBubbles == "1" and me.cvars.lootUnderMouse == "1" and st("settings").backup.cvars.lootUnderMouse == "0", "a setting v2 did not set is saved, then set")
  assert(world.cvars.xpBarText == "0" and LittleTurtleDB.account.cvars.xpBarText == nil and me.cvars.enableMultiActionBars == "1" and st("settings").backup.bars[3] == nil, "what v2 set and the later version does not is given back")
  assert(world.ofa.qol.sellJunk == false and world.ofa.qol.brandNew == true and world.ofa.qol.duelOn == nil and world.ofa.window.alpha == 0.8, "the profile v2 stored follows value by value")
  assert(world.spf.townServices == "important" and world.spf.townServiceStable == true and world.spf.townServiceRepair == false and me.tracking.Stablemaster == false and me.tracking.Banker == true
    and pins().Repair == true and pins().Mailbox == true and landmark("lmTransport") == true and icons().unexplored == "dim" and icons().routes == true and icons().guild == true, "every part of Map marks follows")
  identical(mstore().questie, { ["Flight Master"] = true, Innkeeper = true, Repair = false, settings = { lowLevelStyle = 1, enableTurnins = true } }); assert(st("mapmarks").backup.tracking.Stablemaster == true and mstore().openmap.routes == false)
  assert(LittleTurtleDB.account.theirs == nil and st("settings").theirs == nil and st("mapmarks").theirs == nil, "nothing is the player's own")
  login("Aly"); assert(line() == "" and saves == 0 and layoutSaves == 0 and #painted == 0, "once")
  -- and the switches still go back to before LittleTurtle
  lt("restore all")
  assert(equal(bound, defaultBindings) and equal(world.bindings, defaultBindings) and equal(world.cvars, accountDefaults) and equal(me.cvars, charDefaults) and me.activeLayout == 2
    and me.ofa.profile == "Default" and equal(world.spf, spfDefaults) and equal(pins(), questieDefaults) and equal(me.tracking, trackingDefaults) and equal(icons(), openMapDefaults)
    and landmark("lmDungeons") == true, "everything from before LittleTurtle")
  identical(LittleTurtleDB.account, {}); identical(LittleTurtleDB.chars["Aly-Realm"].features, {})

  -- The same with things changed by hand since the setup: each is left, in both records
  local function byHand()
    world.cvars.statusTextDisplay = "PERCENT"                -- a setting whose value the later version changes,
    world.cvars.xpBarText = "2"                              --   one it no longer sets,
    world.cvars.nameplateShowClassColor = "0"                --   one it sets as before,
    me.cvars.autoLootDefault = "0"; me.cvars.enableMultiActionBars = "1"   -- the character's own, and action bar 3 hidden again
    SetBinding("Z", "MACRO Mine"); SetBinding("G", "MACRO Other"); SetBinding("SPACE", "MACRO Hop"); SaveBindings(1)   -- a key of the scheme, one that leaves it, a default key
    world.layouts[1].tweaked = true                          -- the layout, edited in Edit Mode
    world.ofa.qol.lootFeedQuality = 3; world.ofa.qol.guildGames = false; world.ofa.qol.tipMouse = false   -- the profile: a value that changes, one that goes, one that stays
    world.spf.townServices = "capitals"; world.spf.townServiceRepair = false; world.spf.townServiceGear = true   -- Shortest Path: the same three kinds
    pins().Mailbox = true; pins().Innkeeper = true           -- Questie: a pin no longer set, and one still set
    me.tracking.Repair = true; me.tracking.Banker = true; me.tracking.Mailbox = true   -- the tracking (repair is what the later version wants)
    icons().unexplored = "show"; icons().guild = true; icons().boats = true            -- OpenMap
    world.ofa.qol.lmTransport = true; world.ofa.qol.lmFlight = true                   -- OneForAll's landmarks
  end
  ledgered = meets(false, later, byHand)
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Keybindings, Game settings, Quest and vendor helpers and Map marks. Interface layout, Keybindings and 3 more have updates waiting for what you changed. /lt reconcile takes LittleTurtle's version.", line())
  adopted = meets(true, later, byHand)
  identical(adopted, ledgered, "with hand changes, a v2 record ends where a record with a ledger does")
  -- one line, the same as for the record with a ledger: what v2 had set is known from the
  -- baseline, so the later version's other values for what the player changed are known to be
  -- updates that are waiting (the "missed" notes are part of what was compared just above)
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Keybindings, Game settings, Quest and vendor helpers and Map marks. Interface layout, Keybindings and 3 more have updates waiting for what you changed. /lt reconcile takes LittleTurtle's version." and not intro() and #errors == 0, line())
  assert(world.cvars.statusTextDisplay == "PERCENT" and world.cvars.xpBarText == "2" and world.cvars.nameplateShowClassColor == "0" and me.cvars.autoLootDefault == "0" and me.cvars.enableMultiActionBars == "1", "the settings changed by hand")
  assert(bound.Z == "MACRO Mine" and bound.G == "MACRO Other" and bound.SPACE == "MACRO Hop" and turtle().tweaked and turtle().length ~= #ns.layoutString and layoutSaves == 0, "the keys, and the edited layout")
  assert(world.ofa.qol.lootFeedQuality == 3 and world.ofa.qol.guildGames == false and world.ofa.qol.tipMouse == false, "the profile's values")
  assert(world.spf.townServices == "capitals" and world.spf.townServiceRepair == false and world.spf.townServiceGear == true and pins().Mailbox == true and pins().Innkeeper == true
    and me.tracking.Banker == true and me.tracking.Mailbox == true and icons().unexplored == "show" and icons().boats == true and landmark("lmFlight") == true, "what was changed in the other addons")
  -- around them, what is new is set and what is still as v2 left it follows
  assert(world.cvars.chatBubbles == "0" and me.cvars.lootUnderMouse == "1" and bound.H == "INTERACTTARGET" and bound["ALT-T"] == nil and world.ofa.qol.brandNew == true and world.ofa.qol.sellJunk == false
    and world.spf.townServiceStable == true and me.tracking.Stablemaster == false and pins().Repair == true and icons().routes == true, "the rest follows")
  identical(LittleTurtleDB.account.theirs, { settings = { statusTextDisplay = true, nameplateShowClassColor = true }, keybinds = { Z = true, G = true, SPACE = true }, layout = { layout = true },
    oneforall = { ["qol.lootFeedQuality"] = true, ["qol.tipMouse"] = true },
    mapmarks = { ["sp.level"] = true, ["sp.townServiceGear"] = true, ["q.Innkeeper"] = true, ["om.unexplored"] = true, ["om.boats"] = true, ["ofa.LittleTurtle.lmFlight"] = true } }, "what is the player's own from now on")
  identical(st("settings").theirs, { autoLootDefault = true }); identical(st("mapmarks").theirs, { ["t.Mailbox"] = true })
  assert(LittleTurtleDB.account.cvars.xpBarText == nil and mstore().questie.Mailbox == nil and st("mapmarks").backup.tracking.Banker == nil and mstore().openmap.guild == nil, "a thing no longer set and changed by hand keeps its value and loses its backup")
  assert(LittleTurtleDB.account.ours.layout.bundle == S(ns.baseline.layoutString), "the edited layout is known to come from the one v2 bundled")
  login("Aly"); assert(line() == "", "said once")

  -- A character on its own bindings, and one that left LittleTurtle's layout and profile, as v2 left them
  newWorld(); newVersion = asV2; world.addons = copy(withOpenMap); login("Aly", { layout = 2, set = 2 }); intro().close:Click()
  me.activeLayout = 2; logout(); me.ofa.profile = "Default"; legacy()
  newVersion = later; login("Aly")
  assert(me.bindings.H == "INTERACTTARGET" and me.bindings["5"] == "ACTIONBUTTON5" and equal(world.bindings, defaultBindings) and st("keybinds").ours.H == "INTERACTTARGET" and LittleTurtleDB.account.ours.keybinds == nil,
    "the character's own bindings follow, by its own ledger")
  assert(me.activeLayout == 2 and me.ofa.profile == "Default" and turtle().length == #ns.layoutString and world.ofa.profiles.LittleTurtle.qol.brandNew == true, "it stays where the player put it; the layout and the profile follow all the same")
  identical(st("layout").theirs, { active = true }); identical(st("oneforall").theirs, { profile = true })

  -- v2 on an account where a character new to LittleTurtle logs in first, with a later version:
  -- the account's things are judged against what v2 set from there too
  newWorld(); newVersion = asV2; world.addons = copy(withOpenMap); login("Aly", { layout = 2 })
  world.cvars.statusTextDisplay = "PERCENT"; pins().Innkeeper = true
  logout(); legacy()
  newVersion = later; login("Bo", { layout = 1 })
  assert(world.cvars.statusTextDisplay == "PERCENT" and pins().Innkeeper == true, "what the player changed in the account's things is left")
  assert(world.cvars.chatBubbles == "0" and LittleTurtleDB.account.cvars.chatBubbles == "1" and world.spf.townServices == "important" and pins().Repair == true and icons().routes == true and bound.H == "INTERACTTARGET"
    and turtle().length == #ns.layoutString and world.ofa.profiles.LittleTurtle.qol.brandNew == true, "what is new is set, and what is as v2 left it follows")
  assert(me.cvars.lootUnderMouse == "1" and me.activeLayout == 3 and me.ofa.profile == "LittleTurtle" and intro()._shown, "its own things are set as on any first login")
  identical(LittleTurtleDB.account.theirs, { settings = { statusTextDisplay = true }, mapmarks = { ["q.Innkeeper"] = true } })
  logout(); login("Aly"); assert(me.cvars.lootUnderMouse == "1" and me.tracking.Stablemaster == false and me.cvars.enableMultiActionBars == "1" and world.cvars.statusTextDisplay == "PERCENT", "and the character v2 set up follows with its own")

  -- v1 (see above), meeting a later version at its first login: its keys follow in the first
  -- version's own way, its settings and marks like v2's, and OpenMap's part comes in as new
  local mine, layered = v1Install()
  newVersion = function(ns) keysV2(ns) settingsV2(ns) marksV2(ns) end
  world.cvars.nameplateShowClassColor = "0"; pins().Innkeeper = true; world.bindings.Z = "MACRO Mine"
  login("Aly")
  local expected = copy(layered); expected.BUTTON5 = "TOGGLEPINGLISTENER"; expected.H, expected.G, expected["5"], expected["ALT-T"], expected["ALT-V"], expected.Z = "INTERACTTARGET", nil, "ACTIONBUTTON5", "MACRO Focus", nil, "MACRO Mine"
  identical(bound, expected, "the later scheme on a v1 setup, at its first login with it"); assert(resets == 0 and defaultKeys() == nil and bound.NUMLOCK == "MACRO Autorun", "no default key is put back, and none looked up")
  assert(kstore().snapshot == nil and kstore().keys.H == "OTHERADDON_TOGGLE" and kstore().keys.G == "TARGETLASTHOSTILE" and kstore().keys["5"] == nil and kstore().keys["ALT-T"] == nil, "its backup is kept its own way")
  assert(world.cvars.statusTextDisplay == "NUMERIC" and world.cvars.chatBubbles == "0" and LittleTurtleDB.account.cvars.chatBubbles == "1" and world.cvars.xpBarText == "0" and world.cvars.nameplateShowClassColor == "0", "the settings")
  assert(world.spf.townServices == "important" and pins().Repair == true and pins().Innkeeper == true and me.tracking.Stablemaster == false, "the marks v1 set")
  assert(icons().unexplored == "dim" and icons().routes == true and icons().flight == false and icons().guild == true and landmark("lmDungeons") == false, "OpenMap's part, new to this account, as the later version has it")
  identical(mstore().openmap, omb{ flight = true, boats = true, zeppelins = true, unexplored = "show", routes = false })
  identical(LittleTurtleDB.account.theirs, { settings = { nameplateShowClassColor = true }, keybinds = { Z = true }, mapmarks = { ["q.Innkeeper"] = true } })
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Interface layout, Keybindings, Game settings and Map marks. /lt help shows the details." and not intro() and #errors == 0, line())
  lt("restore keybinds"); identical(bound, mine, "and switching off puts back what the player had before LittleTurtle, also on the key bound by hand since")

  -- This version's own setup, met by what v2 left. v2 did not have the power bars on the party
  -- and raid frames: they come by themselves at the first login, saved first, with one line in
  -- chat, and what the player had changed by hand stays.
  newWorld(); newVersion = asV2; LittleTurtleDB = copy(settingsOnly); login("Aly")
  assert(me.cvars.raidFramesDisplayPowerBars == "0" and st("settings").backup.cvars.raidFramesDisplayPowerBars == nil and st("settings").ours.raidFramesDisplayPowerBars == nil, "v2 did not set them")
  world.cvars.statusTextDisplay = "PERCENT"; me.cvars.autoLootDefault = "0"
  logout(); legacy()
  newVersion = nil; login("Aly", { wait = false })
  assert(me.cvars.raidFramesDisplayPowerBars == "0" and #chat == 0, "not before the pass after login"); runTimers()
  assert(me.cvars.raidFramesDisplayPowerBars == "1" and me.cvars.raidFramesDisplayOnlyHealerPowerBars == "0", "the power bars are on, for every role, without a command")
  assert(st("settings").backup.cvars.raidFramesDisplayPowerBars == "0" and st("settings").backup.cvars.raidFramesDisplayOnlyHealerPowerBars == nil, "what it was is saved first; the one that had the value already is not")
  assert(st("settings").ours.raidFramesDisplayPowerBars == "1" and st("settings").ours.raidFramesDisplayOnlyHealerPowerBars == "0" and st("settings").ours.raidFramesDisplayClassColor == "1", "and both are LittleTurtle's from now on")
  assert(world.cvars.statusTextDisplay == "PERCENT" and me.cvars.autoLootDefault == "0" and LittleTurtleDB.account.theirs.settings.statusTextDisplay == true and st("settings").theirs.autoLootDefault == true, "what the player changed stays")
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Game settings. /lt help shows the details." and not intro() and #errors == 0 and proxyCalls == 0, line())
  login("Aly"); assert(line() == "" and me.cvars.raidFramesDisplayPowerBars == "1", "once")
  lt("restore settings"); assert(me.cvars.raidFramesDisplayPowerBars == "0" and equal(me.cvars, charDefaults), "and the switch hides them again")
  -- a player who had limited them to healers gets them for every role, and that back from the switch
  newWorld(); newVersion = asV2; LittleTurtleDB = copy(settingsOnly); login("Aly"); me.cvars.raidFramesDisplayPowerBars = "1"; me.cvars.raidFramesDisplayOnlyHealerPowerBars = "1"; logout(); legacy()
  newVersion = nil; login("Aly")
  assert(me.cvars.raidFramesDisplayOnlyHealerPowerBars == "0" and me.cvars.raidFramesDisplayPowerBars == "1"); identical(st("settings").backup.cvars.raidFramesDisplayOnlyHealerPowerBars, "1")
  assert(st("settings").backup.cvars.raidFramesDisplayPowerBars == nil and line():find("brought up to date: Game settings", 1, true))
  lt("restore settings"); assert(me.cvars.raidFramesDisplayOnlyHealerPowerBars == "1" and me.cvars.raidFramesDisplayPowerBars == "1")
  -- in combat it waits, like everything else (the frames it redraws are protected)
  newWorld(); newVersion = asV2; LittleTurtleDB = copy(settingsOnly); login("Aly"); logout(); legacy()
  newVersion = nil; login("Aly", { combat = true })
  assert(me.cvars.raidFramesDisplayPowerBars == "0" and #chat == 0, "nothing in combat, and not a word about a wait for an update")
  combat = false; fire("PLAYER_REGEN_ENABLED"); assert(me.cvars.raidFramesDisplayPowerBars == "1" and line():find("brought up to date: Game settings", 1, true))
  -- a second character of that account gets them at its own first login with this version
  newWorld(); newVersion = asV2; LittleTurtleDB = copy(settingsOnly); login("Aly"); login("Bo"); logout(); legacy()
  newVersion = nil; login("Aly"); assert(me.cvars.raidFramesDisplayPowerBars == "1" and world.chars.Bo.cvars.raidFramesDisplayPowerBars == "0")
  login("Bo"); assert(me.cvars.raidFramesDisplayPowerBars == "1" and st("settings").backup.cvars.raidFramesDisplayPowerBars == "0" and line():find("brought up to date: Game settings", 1, true))
  -- and so does a setup of v1
  v1Install(); newVersion = nil; login("Aly")
  assert(me.cvars.raidFramesDisplayPowerBars == "1" and st("settings").backup.cvars.raidFramesDisplayPowerBars == "0" and bound.BUTTON5 == "TOGGLEPINGLISTENER" and ops[#ops] == "save 1", "the power bars and ping arrive without a command")
  assert(world.questie.nameplateEnabled == false and equal(mstore().nameplates, { nameplateEnabled = true }), "and Questie's nameplate icons, see below")
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Interface layout, Keybindings, Game settings and Map marks. /lt help shows the details." and not intro(), line())

  -- Questie's quest icons on nameplates, which v2 left on: off at the first login with this
  -- version where OneForAll draws its own quest marks, saved first, without a command
  newWorld(); newVersion = asV2; world.addons = copy(withOpenMap); login("Aly", { layout = 2 })
  assert(world.questie.nameplateEnabled == true and world.ofa.qol.questMarks == true, "v2 did not touch them")
  pins().Innkeeper = true   -- a pin switched back on by hand since
  logout(); legacy(); assert(mstore().nameplates == nil and st("mapmarks").parts.nameplates == nil, "and had no part for them")
  newVersion = nil; login("Aly", { wait = false }); assert(world.questie.nameplateEnabled == true); runTimers()
  assert(world.questie.nameplateEnabled == false and nameplateHides == 1 and LittleTurtleDB.account.ours.mapmarks["qn.nameplateEnabled"] == false, "off, and LittleTurtle's from now on")
  identical(mstore().nameplates, { nameplateEnabled = true }, "what they were is saved first")
  assert(pins().Innkeeper == true and questieRefreshes == 0 and LittleTurtleDB.account.theirs.mapmarks["q.Innkeeper"] == true, "the pin the player switched back on stays")
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Interface layout, Keybindings, Game settings and Map marks. /lt help shows the details." and not intro() and #errors == 0, line())
  login("Aly"); assert(line() == "" and nameplateHides == 0, "once")
  lt("restore mapmarks"); assert(world.questie.nameplateEnabled == true and mstore() == nil, "and the switch brings them back")
  -- a v2 player whose OneForAll draws no quest marks keeps Questie's (the one line is for the
  -- low-level quests, which every v2 player gets: further down)
  newWorld(); newVersion = asV2; world.addons = copy(withOpenMap); LittleTurtleDB = copy(marksOnly); login("Aly"); logout(); legacy()
  newVersion = nil; login("Aly")
  assert(world.questie.nameplateEnabled == true and nameplateHides == 0 and LittleTurtleDB.account.ours.mapmarks["qn.nameplateEnabled"] == nil)
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Map marks. /lt help shows the details.", line())
  -- an install of this version from before they were part of Map marks gets them through its ledger
  newWorld(); world.addons = copy(withOpenMap); newVersion = function(ns) ns.mapMarks.questieWithOneForAll = {} end
  login("Aly", { layout = 2 }); assert(world.questie.nameplateEnabled == true); identical(mstore().nameplates, {})
  logout(); newVersion = nil; login("Aly")
  assert(world.questie.nameplateEnabled == false and nameplateHides == 1 and equal(mstore().nameplates, { nameplateEnabled = true }))
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Map marks. /lt help shows the details." and not intro(), line())
  -- and a later version that no longer sets them gives them back
  logout(); newVersion = function(ns) ns.mapMarks.questieWithOneForAll = {} end; login("Aly")
  assert(world.questie.nameplateEnabled == true and equal(mstore().nameplates, {}) and LittleTurtleDB.account.ours.mapmarks["qn.nameplateEnabled"] == nil and line():find("brought up to date: Map marks", 1, true))

  -- Low-level quests (the owner, 2026-12-01): two settings that are new in parts every earlier
  -- version has set already. Each record gets both at its next login, without a command: saved
  -- first, then set, with one line in chat. What v2 set is frozen and knows neither, which is
  -- what makes them "new to LittleTurtle" for a record without a ledger.
  local upToDate = "|cff4fc37aLittleTurtle|r: brought up to date: Map marks. /lt help shows the details."
  local function lowLevels(what)
    assert(world.questie.lowLevelStyle == 2 and equal(mstore().questie.settings, { lowLevelStyle = 1, enableTurnins = true }) and LittleTurtleDB.account.ours.mapmarks["qs.lowLevelStyle"] == 2, what..": Questie shows low-level quests, saved first")
    assert(levelDraws == 1 and levelDrawn == 2, what..": and was told")
    assert(me.tracking.TrivialQuests == true and st("mapmarks").backup.tracking.TrivialQuests == false and st("mapmarks").ours["t.TrivialQuests"] == true, what..": the game tracks them, saved first")
    assert(#errors == 0 and not intro(), what)
  end
  assert(ns.baseline.mapMarks.questieSettings == nil, "v2 set no such thing")
  for _, kind in ipairs(ns.baseline.mapMarks.tracking) do assert(kind[1] ~= "TrivialQuests", "v2 did not track low-level quests") end
  -- a record of v2
  newWorld(); newVersion = asV2; world.addons = copy(withOpenMap); LittleTurtleDB = copy(marksOnly); login("Aly")
  assert(world.questie.lowLevelStyle == 1 and me.tracking.TrivialQuests == false and mstore().questie.settings == nil, "v2 did not touch them")
  logout(); legacy(); newVersion = nil; login("Aly", { wait = false })
  assert(world.questie.lowLevelStyle == 1 and me.tracking.TrivialQuests == false, "not before the pass"); runTimers()
  lowLevels("a v2 record"); assert(line() == upToDate, line())
  -- (OpenMap is told once: its settings of 2026-12-02 are as new to a v2 record, and come in the same way)
  assert(trackingSets == 1 and #painted == 0 and questieRefreshes == 0 and openMapRefreshes == 1, "and nothing else is set again")
  login("Aly"); assert(line() == "" and levelDraws == 0 and trackingSets == 0, "once")
  lt("restore mapmarks"); assert(world.questie.lowLevelStyle == 1 and levelDrawn == 1 and me.tracking.TrivialQuests == false and mstore() == nil, "and the switch puts both back")
  -- a record of v1 (no OpenMap part)
  v1Install(); newVersion = nil; login("Aly")
  lowLevels("a v1 record"); assert(line():find("Map marks", 1, true), line())
  -- a second character of a v2 account: the account's setting came with the first, its own tracking comes now
  newWorld(); newVersion = asV2; world.addons = copy(withOpenMap); LittleTurtleDB = copy(marksOnly); login("Aly"); login("Bo"); logout(); legacy()
  newVersion = nil; login("Aly"); lowLevels("the first character of a v2 account"); assert(world.chars.Bo.tracking.TrivialQuests == false)
  login("Bo")
  assert(me.tracking.TrivialQuests == true and st("mapmarks").backup.tracking.TrivialQuests == false and levelDraws == 0 and world.questie.lowLevelStyle == 2 and line() == upToDate, "the second: "..line())
  -- a v2 player who had picked a level range in Questie, and who tracks low-level quests already:
  -- neither is what v2 set (it set nothing), so both are new all the same; the range is saved
  newWorld(); newVersion = asV2; world.addons = copy(withOpenMap); LittleTurtleDB = copy(marksOnly); login("Aly")
  world.questie.lowLevelStyle = 4; me.tracking.TrivialQuests = true
  logout(); legacy(); newVersion = nil; login("Aly")
  assert(world.questie.lowLevelStyle == 2 and equal(mstore().questie.settings, { lowLevelStyle = 4, enableTurnins = true }) and st("mapmarks").backup.tracking.TrivialQuests == nil and st("mapmarks").ours["t.TrivialQuests"] == true and trackingSets == 0)
  lt("restore mapmarks"); assert(world.questie.lowLevelStyle == 4 and me.tracking.TrivialQuests == true, "back to the player's own")
  -- a record of the v3 betas (with ledgers, from before the two settings)
  local function beta(ns)
    ns.mapMarks.questieSettings = {}
    for i = #ns.mapMarks.tracking, 1, -1 do if ns.mapMarks.tracking[i][1] == "TrivialQuests" then table.remove(ns.mapMarks.tracking, i) end end
  end
  marksWorld(); newVersion = beta; login("Aly")
  assert(world.questie.lowLevelStyle == 1 and me.tracking.TrivialQuests == false and LittleTurtleDB.account.ours.mapmarks["qs.lowLevelStyle"] == nil and st("mapmarks").ours["t.TrivialQuests"] == nil)
  pins().Mailbox = true   -- changed by hand since: stays
  logout(); newVersion = nil; login("Aly")
  lowLevels("a v3 beta record"); assert(line():find("brought up to date: Map marks. What you had changed by hand was left as you have it.", 1, true) and pins().Mailbox == true and trackingSets == 1 and questieRefreshes == 0, line())
  login("Aly"); assert(line() == "" and levelDraws == 0, "once")
  -- and a later version that no longer sets them gives both back
  logout(); newVersion = beta; login("Aly")
  assert(world.questie.lowLevelStyle == 1 and levelDrawn == 1 and mstore().questie.settings == nil and me.tracking.TrivialQuests == false and st("mapmarks").backup.tracking.TrivialQuests == nil and line() == upToDate, line())
  -- ... unless the player has changed them since: left as they are
  marksWorld(); login("Aly"); world.questie.lowLevelStyle = 3; me.tracking.TrivialQuests = false
  logout(); newVersion = beta; login("Aly")
  assert(world.questie.lowLevelStyle == 3 and me.tracking.TrivialQuests == false and trackingSets == 0 and mstore().questie.settings == nil)
  assert(world.questie.enableTurnins == true and iconsTurnIns == true, "(the turn-in icons, still as LittleTurtle set them, come back)")

  -- Shortest Path's journey key and Questie's turn-in icons (the owner, 2026-12-03): new in two
  -- parts every earlier version has set, with a revision of their own (2). A record of v3
  -- (revision 1, its ledgers, neither setting) gets both at its next login, saved first, with
  -- one line in chat; the switch puts both back.
  local function v3(ns)
    for i = #ns.mapMarks.questieSettings, 1, -1 do if ns.mapMarks.questieSettings[i][1] == "enableTurnins" then table.remove(ns.mapMarks.questieSettings, i) end end
    ns.mapMarks.guidance.journeyKey = nil
    ns.features.mapmarks.revision = 1
  end
  assert(ns.features.mapmarks.revision == 2, "the revision for the two")
  marksWorld(); newVersion = v3; login("Aly", { wait = false }); world.spf.journeyKey = "shift"; runTimers()
  assert(world.questie.enableTurnins == true and world.spf.journeyKey == "shift" and st("mapmarks").rev == 1 and mstore().guidance == nil, "(v3 set neither)")
  logout(); newVersion = nil; journeyKeys = 0; login("Aly")
  assert(world.questie.enableTurnins == false and iconRefreshes == 1 and iconsTurnIns == false, "a v3 record: Questie's turn-in icons go off, and Questie is told")
  assert(world.spf.journeyKey == "alt" and journeyKeys == 1, "and the journey key is Alt, through its Setting")
  assert(equal(mstore().questie.settings, { lowLevelStyle = 1, enableTurnins = true }) and equal(mstore().guidance, { journeyKey = "shift" }), "both saved first")
  assert(LittleTurtleDB.account.ours.mapmarks["qs.enableTurnins"] == false and LittleTurtleDB.account.ours.mapmarks["guide.journeyKey"] == "alt" and st("mapmarks").rev == 2)
  assert(line() == upToDate and #errors == 0 and not intro(), line())
  login("Aly"); assert(line() == "" and iconRefreshes == 0 and journeyKeys == 1, "once")
  lt("restore mapmarks")
  assert(world.questie.enableTurnins == true and iconsTurnIns == true and world.spf.journeyKey == "shift" and journeyKeys == 2 and mstore() == nil, "and the switch puts both back")

  -- Shortest Path's Nearby services button on the map (the owner, 2026-12-01): a new key in a
  -- part every earlier version has set. The same way in: v2's frozen data does not know it, and
  -- neither does a ledger of the betas, so each record gets it at its next login, saved first.
  local function buttonOff(what)
    assert(world.spf.nearbyMapButton == false and mapButton == false and mapButtonRefreshes == 1, what..": off, through its Setting")
    assert(equal(mstore().shortestpath.settings, { nearbyMapButton = true }) and LittleTurtleDB.account.ours.mapmarks["sps.nearbyMapButton"] == false and world.spf.nearbyTab == true, what..": saved first")
    assert(#painted == 0 and world.spf.townServices == "all" and #errors == 0 and not intro(), what..": and the layer is not painted again for it")
  end
  assert(ns.baseline.mapMarks.shortestPath.settings == nil, "v2 set no such thing")
  newWorld(); newVersion = asV2; world.addons = copy(withOpenMap); LittleTurtleDB = copy(marksOnly); login("Aly")
  assert(world.spf.nearbyMapButton == true and mapButton == true and mstore().shortestpath.settings == nil, "v2 did not touch it")
  logout(); legacy(); newVersion = nil; login("Aly")
  buttonOff("a v2 record"); assert(line() == upToDate, line())
  login("Aly"); assert(line() == "" and mapButtonRefreshes == 0, "once")
  -- the second character of that account has nothing left to do for it
  login("Bo"); assert(mapButtonRefreshes == 0 and world.spf.nearbyMapButton == false)
  lt("restore mapmarks"); assert(world.spf.nearbyMapButton == true and mapButton == true, "and the switch brings the button back")
  v1Install(); newVersion = nil; login("Aly"); buttonOff("a v1 record")
  -- a record of the v3 betas
  local function beta3(ns) beta(ns); ns.mapMarks.shortestPath.settings = nil end
  marksWorld(); newVersion = beta3; login("Aly")
  assert(world.spf.nearbyMapButton == true and LittleTurtleDB.account.ours.mapmarks["sps.nearbyMapButton"] == nil and mstore().shortestpath.settings == nil)
  logout(); newVersion = nil; login("Aly"); buttonOff("a v3 beta record"); assert(line() == upToDate, line())
  -- and a later version that no longer sets it gives it back, unless the player has changed it since
  logout(); newVersion = beta3; login("Aly")
  assert(world.spf.nearbyMapButton == true and mapButton == true and mstore().shortestpath.settings == nil and LittleTurtleDB.account.ours.mapmarks["sps.nearbyMapButton"] == nil and line() == upToDate, line())
  marksWorld(); login("Aly"); world.spf.nearbyMapButton = true; mapButton = true   -- (written by hand: its saved table is all there is to see)
  logout(); newVersion = nil; login("Aly"); assert(world.spf.nearbyMapButton == true and mapButtonRefreshes == 0 and line() == "", "a look at the same data leaves it")

  -- The modifiers changed from a character with its own bindings while the account's keys were
  -- as v2 left them: they follow at the first login of a character that uses them, judged against
  -- the modifiers they were last saved with. A key bound by hand since stays.
  newWorld(); newVersion = asV2; LittleTurtleDB = copy(keysOnly); login("Aly")
  SetBinding("CTRL-Q", "MACRO Mine"); SaveBindings(1)
  logout(); legacy()
  LittleTurtleDB.modules.Keybinds.modifiers = { bar1 = "NONE", bar2 = "ALT", bar3 = "SHIFT", extra = "CTRL" }
  newVersion = nil; login("Aly")
  local moved = scheme("", "ALT-", "SHIFT-", "CTRL-"); moved["CTRL-Q"] = "MACRO Mine"
  identical(bound, moved, "the keys v2 bound, with the new modifiers"); identical(world.bindings, bound)
  assert(kstore().modifiers == "NONE ALT SHIFT CTRL" and resets == 0 and ops[#ops] == "save 1" and LittleTurtleDB.account.theirs.keybinds["CTRL-Q"] == true)
  identical(kstore().snapshot, defaultBindings); identical(kstore().touched, differing(defaultBindings, bound))
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Keybindings. Keybindings has an update waiting for what you changed. /lt reconcile takes LittleTurtle's version.", line())   -- (the new modifiers want Ctrl-Q, which the player has bound by hand: that is waiting)

  -- What v2 set is only asked about where v1 or v2 left a record. A feature that was switched off
  -- and on again with this version has no ledger either, but there the layout and the profile
  -- that stayed installed are the player's own: looked at afresh, and not replaced because they
  -- happen to be what v2 bundled. (On an account from before the first-run rule, a beta's: on
  -- one this version set up, on again is a first run again, and both are replaced and saved
  -- first. That is in "The first run", at the end of the block about the other addons.)
  newVersion = nil; newWorld(); older("Aly"); login("Aly", { layout = 2 }); lt("restore layout"); lt("restore oneforall"); logout()
  newVersion = function(ns) layoutV2(ns) profileV2(ns) end
  login("Aly"); lt("enable layout"); lt("enable oneforall")
  assert(turtle().length ~= #ns.layoutString and layoutSaves == 0 and me.activeLayout == 3 and LittleTurtleDB.account.theirs.layout.layout == true and LittleTurtleDB.account.ours.layout.layout == nil,
    "the layout that stayed installed is not replaced on sight; the character goes on it")
  local kept = world.ofa.profiles.LittleTurtle
  assert(kept.qol.lootFeedQuality == 0 and kept.windowAlpha == 0.95 and kept.qol.brandNew == true and me.ofa.profile == "LittleTurtle", "nor are the values of the profile that stayed; only what it lacks is added")

  -- A feature that does not say what v2 set takes everything that differs as the player's, as before
  newWorld(); newVersion = asV2; LittleTurtleDB = copy(settingsOnly); login("Aly"); logout(); legacy()
  newVersion = function(ns) settingsV2(ns) ns.features.settings.baseline = nil end
  login("Aly")
  assert(world.cvars.statusTextDisplay == "BOTH" and world.cvars.chatBubbles == "1" and line() == "" and LittleTurtleDB.account.theirs.settings.chatBubbles == true, "nothing is set without knowing what v2 set")


  -- The tutorials ---------------------------------------------------------------------------------
  -- v1, v2 and v3-beta1 switched the game's tutorials off (showTutorials and showNPETutorials).
  -- The owner took that out on 2026-12-01, because the addon is for new players: "we should
  -- actually probably not disable the tutorial by default". Today's data files no longer have
  -- the two settings, and the frozen baseline still does. So a character that an earlier version
  -- set up gets them back at its first login with this one, without a command: the value from
  -- before LittleTurtle, and only where they are still as LittleTurtle left them.
  do
    -- v3-beta1's data files: today's, with the two lines they still had
    local function asBeta(ns)
      table.insert(ns.gameSettings, { "showTutorials", "0", "tutorials off" })
      table.insert(ns.gameSettings, { "showNPETutorials", "0", "new-player tutorials off" })
    end
    -- Game settings as an earlier version set them up on Aly. `before` changes the world first:
    -- what the player had before LittleTurtle.
    local function setUpBy(version, before)
      newWorld(); if before then before() end
      LittleTurtleDB = copy(settingsOnly)
      if version == "v2" then newVersion = asV2 else newVersion = asBeta end
      login("Aly"); logout()
      if version == "v2" then legacy() end
      newVersion = nil
    end
    -- the settings written while fn runs: how often, by name
    local function written(fn)
      local real, names = C_CVar.SetCVar, {}
      C_CVar.SetCVar = function(name, value) names[name] = (names[name] or 0) + 1 return real(name, value) end
      local ok, problem = pcall(fn)
      C_CVar.SetCVar = real
      assert(ok, problem)
      return names
    end
    local function tutorials() return world.cvars.showTutorials.." "..world.cvars.showNPETutorials end
    -- nothing of the tutorials is in LittleTurtle's books: no claim, nothing left to the player, no backup
    local function letGo(what)
      local account, state = LittleTurtleDB.account, st("settings") or {}
      for _, name in ipairs({ "showTutorials", "showNPETutorials" }) do
        for where, kept in pairs({ ["the account's ledger"] = (account.ours or {}).settings, ["what is the player's"] = (account.theirs or {}).settings, ["the account's backup"] = account.cvars,
          ["the character's ledger"] = state.ours, ["what is the character's own"] = state.theirs, ["the character's backup"] = (state.backup or {}).cvars }) do
          assert((kept or {})[name] == nil, what..": "..name.." is still in "..where)
        end
      end
    end
    local upToDate = "|cff4fc37aLittleTurtle|r: brought up to date: Game settings. /lt help shows the details."
    local names

    for _, version in ipairs({ "v2", "v3-beta1" }) do
      -- Untouched since the setup: both are back on after the pass, with the one line in chat
      setUpBy(version)
      assert(tutorials() == "0 0" and LittleTurtleDB.account.cvars.showTutorials == "1" and LittleTurtleDB.account.cvars.showNPETutorials == "1", version.." switched the tutorials off, and saved that they were on")
      if version == "v2" then
        assert(LittleTurtleDB.account.ours == nil and st("settings").sig == nil, "v2 kept no ledger: what it set is known from the baseline")
      else
        assert(LittleTurtleDB.account.ours.settings.showTutorials == "0" and LittleTurtleDB.account.ours.settings.showNPETutorials == "0", "the beta wrote down that it set them")
      end
      login("Aly", { wait = false })
      assert(tutorials() == "0 0" and #chat == 0, "not before the pass after login")
      names = written(runTimers)
      assert(tutorials() == "1 1" and names.showTutorials == 1 and names.showNPETutorials == 1, version..": the tutorials are back on, without a command")
      letGo(version)
      assert(line() == upToDate and not intro() and #errors == 0 and status("settings") == "applied", version..": one line, and the help window stays shut: "..line())
      assert(not page(4):lower():find("tutorial", 1, true), "the page says nothing of them"); intro().close:Click()
      -- once
      names = written(function() login("Aly") end)
      assert(line() == "" and next(names) == nil and tutorials() == "1 1", "once")
      -- From then on they are the player's alone. Switched off by hand, they stay off: at a
      -- login, with /lt settings, with the switch off and with the switch on again.
      world.cvars.showTutorials = "0"
      names = written(function() login("Aly"); lt("settings"); lt("restore settings") end)
      assert(names.showTutorials == nil and names.showNPETutorials == nil and tutorials() == "0 1", version..": LittleTurtle does not write the tutorials any more")
      world.cvars.showTutorials = "1"
      assert(equal(world.cvars, accountDefaults) and equal(me.cvars, charDefaults), "the switch still puts everything else back")
      identical(LittleTurtleDB.account, {}); identical(LittleTurtleDB.chars["Aly-Realm"].features, {})
      names = written(function() lt("enable settings") end)
      assert(names.showTutorials == nil and names.showNPETutorials == nil and tutorials() == "1 1" and world.cvars.statusTextDisplay == "BOTH"); letGo(version..", switched on again")

      -- The switch after the update, with nothing changed since: the tutorials stay on, and are not written
      setUpBy(version); login("Aly")
      names = written(function() lt("restore settings") end)
      assert(names.showTutorials == nil and names.showNPETutorials == nil and equal(world.cvars, accountDefaults) and equal(me.cvars, charDefaults), version..": switched off after the update")
      identical(LittleTurtleDB.account, {})

      -- One of them switched back on by hand since the setup: it is left, and the other comes back
      setUpBy(version); world.cvars.showTutorials = "1"
      names = written(function() login("Aly") end)
      assert(tutorials() == "1 1" and names.showTutorials == nil and names.showNPETutorials == 1, version..": the one the player changed is not written")
      letGo(version..", one changed by hand"); assert(line() == upToDate, "and nothing is said about it: "..line())

      -- Off before LittleTurtle: nothing was saved for it, so it stays off. The other comes back.
      setUpBy(version, function() world.cvars.showTutorials = "0" end)
      assert(LittleTurtleDB.account.cvars.showTutorials == nil and LittleTurtleDB.account.cvars.showNPETutorials == "1")
      names = written(function() login("Aly") end)
      assert(tutorials() == "0 1" and names.showTutorials == nil and names.showNPETutorials == 1, version..": tutorials that were off before LittleTurtle stay off")
      letGo(version..", off before LittleTurtle"); assert(line() == upToDate)
      names = written(function() lt("restore settings") end)
      assert(tutorials() == "0 1" and names.showTutorials == nil and names.showNPETutorials == nil, "also when the feature is switched off")
    end

    -- Where there is nothing to give back, a beta character hears nothing: both changed by hand
    setUpBy("v3-beta1"); world.cvars.showTutorials, world.cvars.showNPETutorials = "1", "1"
    names = written(function() login("Aly") end)
    assert(next(names) == nil and line() == "" and tutorials() == "1 1" and not intro(), "nothing to do, nothing said"); letGo("the beta, both changed by hand")
    -- ... or both off before LittleTurtle
    setUpBy("v3-beta1", function() world.cvars.showTutorials, world.cvars.showNPETutorials = "0", "0" end)
    assert(LittleTurtleDB.account.ours.settings.showTutorials == "0" and LittleTurtleDB.account.cvars.showTutorials == nil, "the beta counted them as its own, with nothing saved")
    names = written(function() login("Aly") end)
    assert(next(names) == nil and line() == "" and tutorials() == "0 0", "they stay off"); letGo("the beta, off before LittleTurtle")
    login("Aly"); assert(line() == "")

    -- v2, then the beta, then this version: the beta took v2's setup over, backup and all
    setUpBy("v2"); newVersion = asBeta; login("Aly")
    assert(tutorials() == "0 0" and LittleTurtleDB.account.ours.settings.showTutorials == "0" and LittleTurtleDB.account.cvars.showTutorials == "1")
    newVersion = nil; login("Aly")
    assert(tutorials() == "1 1" and line() == upToDate); letGo("v2, then the beta")

    -- v1 (every feature, see above): the same as v2
    v1Install(); newVersion = nil
    assert(tutorials() == "0 0" and LittleTurtleDB.account.cvars.showTutorials == "1" and LittleTurtleDB.account.ours == nil)
    names = written(function() login("Aly") end)
    assert(tutorials() == "1 1" and names.showTutorials == 1 and names.showNPETutorials == 1, "v1: the tutorials are back on, without a command"); letGo("v1")
    assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Interface layout, Keybindings, Game settings and Map marks. /lt help shows the details." and not intro() and #errors == 0, line())
    names = written(function() login("Aly") end); assert(line() == "" and next(names) == nil)
    -- with one changed by hand, and the other off before LittleTurtle (so v1 saved nothing for it)
    v1Install(); newVersion = nil
    world.cvars.showNPETutorials = "1"; LittleTurtleDB.account.cvars.showTutorials = nil
    names = written(function() login("Aly") end)
    assert(tutorials() == "0 1" and names.showTutorials == nil and names.showNPETutorials == nil, "v1: a hand change is left, and what was off before stays off"); letGo("v1, changed by hand")

    -- The account shares the two settings here. On an account v2 set up, a character new to
    -- LittleTurtle that logs in first gives them back from there. The character v2 set up then
    -- finds nothing left to do for them.
    setUpBy("v2")
    names = written(function() login("Bo") end)
    assert(tutorials() == "1 1" and names.showTutorials == 1 and names.showNPETutorials == 1 and intro()._shown, "given back from a new character's first login"); letGo("a new character on a v2 account")
    names = written(function() login("Aly") end)
    assert(names.showTutorials == nil and names.showNPETutorials == nil and tutorials() == "1 1" and line() == upToDate, "Aly follows with her own things (the power bars)"); letGo("the character v2 set up")
    -- two characters of the beta: the second one hears nothing, there is nothing left to do
    newWorld(); LittleTurtleDB = copy(settingsOnly); newVersion = asBeta; login("Aly"); login("Bo"); logout(); newVersion = nil
    login("Aly"); assert(tutorials() == "1 1" and line() == upToDate)
    names = written(function() login("Bo") end)
    assert(next(names) == nil and line() == "" and tutorials() == "1 1" and type(st("settings").sig) == "string"); letGo("the beta's second character")

    -- A character new to LittleTurtle: its tutorials are as the game has them, on or off, and
    -- nothing of them is written, saved or written down
    for _, had in ipairs({ "1", "0" }) do
      newWorld(); world.cvars.showTutorials = had; LittleTurtleDB = copy(settingsOnly)
      names = written(function() login("Aly") end)
      assert(tutorials() == had.." 1" and names.showTutorials == nil and names.showNPETutorials == nil and st("settings").status == "applied", "a new character's tutorials are left alone"); letGo("a new character")
      assert(not page(4):lower():find("tutorial", 1, true)); intro().close:Click()
      names = written(function() lt("settings"); lt("restore settings"); lt("enable settings") end)
      assert(tutorials() == had.." 1" and names.showTutorials == nil and names.showNPETutorials == nil, "whatever is asked of Game settings"); letGo("a new character, switched off and on")
    end

    -- A feature that is switched off is not touched: v2 had put the tutorials back when it was switched off
    setUpBy("v2"); LittleTurtleDB.enabled.GameSettings = false; world.cvars.showTutorials, world.cvars.showNPETutorials = "0", "0"
    LittleTurtleDB.account.cvars, LittleTurtleDB.chars["Aly-Realm"].features.settings = nil, nil
    names = written(function() login("Aly") end); assert(next(names) == nil and tutorials() == "0 0" and line() == "")

    -- Whether the game keeps the two for the account or per character is not known for Forever.
    -- Kept per character, each character gets its own back at its own login, and a new one's is
    -- left alone.
    accountDefaults.showNPETutorials, charDefaults.showNPETutorials = nil, "1"
    newWorld(); LittleTurtleDB = copy(settingsOnly); newVersion = asV2
    login("Aly"); login("Bo", { cvars = { showNPETutorials = "0" } }); logout(); legacy(); newVersion = nil
    assert(world.chars.Aly.cvars.showNPETutorials == "0" and LittleTurtleDB.chars["Aly-Realm"].features.settings.backup.cvars.showNPETutorials == "1"
      and LittleTurtleDB.chars["Bo-Realm"].features.settings.backup.cvars.showNPETutorials == nil and LittleTurtleDB.account.cvars.showNPETutorials == nil, "v2 saved it with the character, where it changed it")
    names = written(function() login("Cy") end)
    assert(me.cvars.showNPETutorials == "1" and names.showNPETutorials == nil and world.cvars.showTutorials == "1" and world.chars.Aly.cvars.showNPETutorials == "0", "a new character: its own is left alone, the account's is given back")
    login("Aly"); assert(me.cvars.showNPETutorials == "1" and st("settings").backup.cvars.showNPETutorials == nil and st("settings").ours.showNPETutorials == nil and line() == upToDate, "Aly's comes back at her login")
    names = written(function() login("Bo") end)
    assert(me.cvars.showNPETutorials == "0" and names.showNPETutorials == nil and st("settings").ours.showNPETutorials == nil and st("settings").theirs == nil, "Bo's was off before LittleTurtle and stays off")
    accountDefaults.showNPETutorials, charDefaults.showNPETutorials = "1", nil
  end


  -- The help window with a great deal left to the player: every page still fits its window, a
  -- long list being cut short
  newVersion = nil; newWorld(); world.addons = copy(withOpenMap); login("Aly", { layout = 2 })
  for _, entry in ipairs(ns.gameSettings) do
    local cvars = charDefaults[entry[1]] ~= nil and me.cvars or world.cvars
    if cvars[entry[1]] ~= nil then cvars[entry[1]] = "7" end
  end
  me.cvars.enableMultiActionBars = "0"
  for _, key in ipairs({ "Z", "X", "C", "V", "Q", "E", "R", "F", "1", "2", "3", "4", "CTRL-Z", "SHIFT-MOUSEWHEELUP" }) do SetBinding(key, "MACRO Mine") end
  SaveBindings(1)
  world.layouts[1].tweaked = true; me.activeLayout = 1
  world.ofa.qol.sellJunk = false; world.spf.townServices = "capitals"; pins().Mailbox = true; me.tracking.Banker = true; icons().unexplored = "dim"; world.ofa.qol.lmFlight = true
  logout(); me.ofa.profile = "Default"
  newVersion = function(ns) for _, feature in ipairs(ns.featureOrder) do feature.revision = 2 end ns.layoutString = ns.layoutString .. " 1" end
  login("Aly")
  -- (Map marks had one thing to do: the landmarks of the OneForAll profile the character is on now)
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Map marks. Interface layout has an update waiting for what you changed. /lt reconcile takes LittleTurtle's version.", line())
  lt("help"); pagesFit("a great deal left to the player")
  local seen = {}
  eachPage(function(heading, text) seen[heading] = text end)
  assert(seen["Game settings"]:find("\n\nLeft as you have it:\n- auto-loot\n- enemy nameplates\n- class colours on enemy nameplates\n- and 27 more", 1, true), seen["Game settings"])
  assert(seen["Keybindings"]:find("\n\nLeft as you have it:\n- 1, 2, 3, 4, C, CTRL-Z, E, F, Q, R and 4 more", 1, true), seen["Keybindings"])
  assert(seen["Interface layout"]:find("\n\nLeft as you have it:\n- The layout: you changed it in Edit Mode. /lt layout installs the newer one.\n- This character is on another layout.", 1, true), seen["Interface layout"])
  assert(seen["Quest and vendor helpers"]:find("\n\nLeft as you have it:\n- This character is on another profile.\n- 1 setting you changed in OneForAll.", 1, true), seen["Quest and vendor helpers"])
  -- (OneForAll is not among them: the landmark the player switched back on is in the profile the character has left)
  assert(seen["Map marks"]:find("\n\nLeft as you have it:\n- Your changes in Shortest Path, the game's minimap tracking, Questie and OpenMap.", 1, true), seen["Map marks"])
  assert(ns.Some({ "a", "b", "c" }, 100) == "a, b, c" and ns.Some({ "a", "b", "c" }, 4) == "a and 2 more" and ns.Some({ "long word" }, 1) == "long word")
  assert(ns.Listed("Things:", {}) == nil and ns.Listed("Things:", { "a" }) == "Things:\n- a" and ns.Listed("Things:", { "a", "b", "c", "d" }) == "Things:\n- a\n- b\n- c\n- d"
    and ns.Listed("Things:", { "a", "b", "c", "d", "e" }) == "Things:\n- a\n- b\n- c\n- and 2 more" and ns.Listed("Things:", { "a", "b", "c" }, 1) == "Things:\n- a\n- and 2 more", "a long list is cut short")

  -- The worst there is, all at once: on top of everything left to the player, every feature
  -- could not be brought up to date and says why at length, keys the game refused, settings this
  -- client lacks, the longest modifier name on the extra bar, a profile that is gone, parts of
  -- Map marks that failed, sharing off. Every page still fits its window.
  intro().close:Click()
  local long = ("after the game's default keybindings were looked up, 12 keys were not as before, and this goes on for a while "):rep(4)
  for _, key in ipairs({ "layout", "keybinds", "settings", "oneforall", "mapmarks" }) do st(key).updateError = long end
  st("keybinds").note = "12 keys could not be bound"; st("oneforall").note = "its profile is gone from OneForAll's list"
  LittleTurtleDB.modules.Keybinds.modifiers = { bar1 = "NONE", bar2 = "CTRL", bar3 = "ALT", extra = "SHIFT" }
  for _, name in ipairs({ "tracking", "questie", "nameplates", "oneforall", "openmap" }) do st("mapmarks").parts[name] = { "failed", long } end
  OpenMapCharDB.worldmap.unexploredOwn, OpenMapCharDB.worldmap.unexplored = true, "show"
  tick("LittleTurtle_PartyQuests_enabled", false)
  lt("help"); pagesFit("everything gone wrong at once")
  seen = {}; eachPage(function(heading, text, w) seen[heading] = text; seen[heading.." lines"] = w.body:GetStringHeight() / 15 end)
  for _, heading in ipairs({ "Interface layout", "Keybindings", "Game settings", "Quest and vendor helpers", "Map marks" }) do
    assert(begins(seen[heading], "|cffffd100Couldn't be brought up to date: after the game's default keybindings were looked up") and seen[heading]:find("...|r\n- /lt ", 1, true), heading..": "..seen[heading])
    assert(seen[heading]:find("\n\nLeft as you have it:\n- ", 1, true), heading.." still says what was left")
  end
  assert(seen["LittleTurtle"]:find("\n- Keybindings: |cffffd100Applied, not up to date|r\n", 1, true) and seen["LittleTurtle"]:find("\n- Party quest sharing: |cff999999Off|r", 1, true))
  assert(seen["Keybindings"]:find("\n- Pet/Stance/Totem: Shift + 1 2 3 4 Q E R F\n", 1, true) and seen["Keybindings"]:find("\n- Shift-G: last target\n", 1, true)
    and seen["Keybindings"]:find("\n\nNot bound:\n- 12 keys could not be bound. /lt keybinds tries again.\n\nLeft as you have it:\n- ", 1, true), seen["Keybindings"])
  assert(seen["Quest and vendor helpers"]:find("\n- The profile: you removed it in OneForAll. /lt oneforall puts it back.\n", 1, true))
  assert(seen["Keybindings lines"] >= 29 and seen["Keybindings lines"] <= 31, "the longest page there can be: "..seen["Keybindings lines"].." lines of 31")
  tick("LittleTurtle_PartyQuests_enabled", true)

  -- The swing timer, only in combat (2026-12-01) -------------------------------------------------
  -- The owner: "i also don't like that the swing bar shows out of combat". The game has a setting
  -- for it in Edit Mode: the swing timer system (29), setting 2 "Visibility", 0 always, 1 in
  -- combat, 2 hidden. The bundled layout has 1 for its three bars, where v2's (and every beta's
  -- up to v3-beta4) had 0. Game settings still switch the swing timer itself on.
  do
    newVersion = nil; newWorld(); login("Aly")
    -- a layout text taken apart: "5 <type> <count>", then ten fields for each system; the last
    -- field is its settings, two characters each (the setting's number and its value, each as
    -- the character 35 above it). The text ends with one NUL (open item 11), which stays.
    local function decode(text)
      assert(text:sub(-1) == "\0" and not text:sub(1, -2):find("%z"), "the one NUL at the end is neither gone nor doubled")
      local fields = {}
      for field in text:sub(1, -2):gmatch("[^ ]+") do fields[#fields + 1] = field end
      assert(fields[1] == "5" and tonumber(fields[3]) * 10 == #fields - 3, "ten fields for each system")
      local systems = {}
      for i = 4, #fields, 10 do
        local settings, packed = {}, fields[i + 9]
        if packed == "#" then packed = "" end   -- (a system without settings)
        assert(#packed % 2 == 0)
        for j = 1, #packed, 2 do settings[packed:byte(j) - 35] = packed:byte(j + 1) - 35 end
        systems[#systems + 1] = { id = fields[i].." "..fields[i + 1], place = table.concat(fields, " ", i + 2, i + 8), settings = settings }
      end
      return systems
    end
    local v2, now = decode(ns.baseline.layoutString), decode(ns.layoutString)
    -- (two bytes shorter than v2's since 2026-12-02: "-6.0" became "0.0" and "660.0" became "-1.0")
    assert(#v2 == 59 and #now == 59 and #ns.layoutString == #ns.baseline.layoutString - 2)
    local changed, moved = {}, {}
    for i, system in ipairs(now) do
      local before = v2[i]
      assert(system.id == before.id, "system "..system.id.." is the one v2 had there")
      if system.place ~= before.place then moved[#moved + 1] = system.id..": "..before.place.." to "..system.place end
      for setting, value in pairs(before.settings) do assert(system.settings[setting] ~= nil, system.id.." lost setting "..setting) end
      for setting, value in pairs(system.settings) do
        assert(before.settings[setting] ~= nil, system.id.." has a new setting "..setting)
        if before.settings[setting] ~= value then changed[#changed + 1] = ("%s: setting %d from %d to %d"):format(system.id, setting, before.settings[setting], value) end
      end
    end
    identical(changed, { "29 0: setting 2 from 0 to 1", "29 1: setting 2 from 0 to 1", "29 2: setting 2 from 0 to 1" }, "exactly the three swing bars' visibility changed, to in combat")
    -- and two systems are somewhere else than in v2: the cast bar and the party frames
    -- (2026-12-02, further down)
    identical(moved, { "1 -1: 0 4 4 UIParent -6.0 -194.0 -1 to 0 4 4 UIParent 0.0 -225.5 -1",
      "3 3: 0 0 0 UIParent 660.0 -787.0 -1 to 0 1 1 UIParent -1.0 -787.0 -1" }, "exactly the cast bar and the party frames moved")
    -- the swing timer itself is still switched on by Game settings, and v2's data is as it was
    local on, onInV2
    for _, line in ipairs(ns.gameSettings) do if line[1] == "showSwingTimer" then on = line[2] end end
    for _, line in ipairs(ns.baseline.gameSettings) do if line[1] == "showSwingTimer" then onInV2 = line[2] end end
    assert(on == "1" and onInV2 == "1")
    assert(readme:find("- The swing timer shows only in combat.", 1, true) and readme:find('click a swing bar, "Visibility"', 1, true), "the README says when it shows, and where to change that")

    local function content(text) return C_EditMode.ConvertStringToLayoutInfo(text).sum end
    local newest, older = content(ns.layoutString), content(ns.baseline.layoutString)
    assert(newest ~= older)
    local both = { Layout = true, GameSettings = true }
    for name in pairs(layoutOnly) do if both[name] == nil then both[name] = false end end
    local function swingWorld() newWorld(); accountDefaults.showSwingTimer = "0"; world.cvars.showSwingTimer = "0"; LittleTurtleDB = { enabled = copy(both) } end
    local upToDateLayout = "|cff4fc37aLittleTurtle|r: brought up to date: Interface layout. /lt help shows the details."
    -- an earlier beta's data: this version's, with the layout as it was (v2's, unchanged up to v3-beta4)
    local function beta4(ns) ns.layoutString = ns.baseline.layoutString end

    -- a new character on a new install: the newest layout at once, the swing timer switched on
    swingWorld(); login("Aly", { layout = 2 })
    assert(turtle().sum == newest and layoutSaves == 1 and me.activeLayout == 3 and world.cvars.showSwingTimer == "1" and LittleTurtleDB.account.cvars.showSwingTimer == "0", "a new install")
    login("Aly"); assert(line() == "" and layoutSaves == 0)
    -- the help page names it where the client has the setting, and not where it has not
    assert(page(4):find("\n- Combined bags\n- Swing timer, only in combat\n- Party power bars\n", 1, true), page(4)); pagesFit("with the swing timer's line"); intro().close:Click()
    accountDefaults.showSwingTimer = nil; newWorld(); login("Aly"); assert(not page(4):find("Swing timer", 1, true) and page(4):find("\n- swing timer\n", 1, true)); intro().close:Click()

    -- a beta install (a ledger), the layout untouched: replaced at the next login, once, with one line;
    -- the character stays on it, and the swing timer's own setting is not written again
    swingWorld(); newVersion = beta4; login("Aly", { layout = 2 }); assert(turtle().sum == older and world.cvars.showSwingTimer == "1")
    login("Bo"); assert(me.activeLayout == 3 and layoutSaves == 0)
    newVersion = nil; login("Aly", { wait = false }); assert(turtle().sum == older and #chat == 0); runTimers()
    assert(turtle().sum == newest and layoutSaves == 1 and #world.layouts == 1 and me.activeLayout == 3 and line() == upToDateLayout and not intro() and #errors == 0, line())
    assert(world.cvars.showSwingTimer == "1" and LittleTurtleDB.account.cvars.showSwingTimer == "0" and LittleTurtleDB.account.ours.layout.bundle == S(ns.layoutString))
    login("Aly"); assert(line() == "" and layoutSaves == 0, "once")
    login("Bo"); assert(line() == "" and layoutSaves == 0 and me.activeLayout == 3 and turtle().sum == newest, "the account's other characters have it too, and nothing is installed twice")
    lt("restore layout"); assert(me.activeLayout == 1 and turtle().sum == newest)
    -- a beta install whose layout the player edited in Edit Mode: left, and the help page says
    -- how to get the newer one
    swingWorld(); newVersion = beta4; login("Aly", { layout = 2 }); world.layouts[1].tweaked = true
    newVersion = nil; login("Aly")
    assert(turtle().sum == older and turtle().tweaked and layoutSaves == 0 and LittleTurtleDB.account.theirs.layout.layout == true, "an edited layout is the player's")
    assert(page(2):find("\n\nLeft as you have it:\n- The layout: you changed it in Edit Mode. /lt layout installs the newer one.", 1, true), page(2)); intro().close:Click()
    login("Aly"); assert(line() == "" and layoutSaves == 0)
    lt("layout"); assert(turtle().sum == newest and not turtle().tweaked and layoutSaves == 1, "/lt layout installs it")

    -- a v2 install (no ledger: judged against the frozen baseline), untouched: replaced the same way
    swingWorld(); newVersion = asV2; login("Aly", { layout = 2 }); assert(turtle().sum == older and world.cvars.showSwingTimer == "1")
    logout(); legacy(); assert(LittleTurtleDB.account.ours == nil)
    newVersion = nil; login("Aly")
    assert(turtle().sum == newest and layoutSaves == 1 and me.activeLayout == 3 and world.cvars.showSwingTimer == "1" and LittleTurtleDB.account.cvars.showSwingTimer == "0", "v2: the layout it installed is replaced")
    assert(line():find("brought up to date: Interface layout, Keybindings and Game settings.", 1, true), line())
    login("Aly"); assert(line() == "" and layoutSaves == 0)
    -- a v2 install with an edited layout: left
    swingWorld(); newVersion = asV2; login("Aly", { layout = 2 }); world.layouts[1].tweaked = true; logout(); legacy()
    newVersion = nil; login("Aly")
    assert(turtle().sum == older and turtle().tweaked and layoutSaves == 0 and LittleTurtleDB.account.theirs.layout.layout == true, "v2, edited: left")
    assert(page(2):find("/lt layout installs the newer one.", 1, true)); intro().close:Click()
    -- a v2 character that is on another layout by now: the installed one is replaced all the
    -- same, and the character stays where it is
    swingWorld(); newVersion = asV2; world.layouts = { { layoutName = "Mine", layoutType = 1 } }; login("Aly", { layout = 3 }); me.activeLayout = 3; logout(); legacy()
    newVersion = nil; login("Aly"); assert(turtle().sum == newest and me.activeLayout == 3 and world.layouts[1].layoutName == "Mine")
    -- the layout switched off: never looked at
    swingWorld(); newVersion = beta4; login("Aly", { layout = 2 }); lt("disable layout")
    newVersion = nil; login("Aly"); assert(turtle().sum == older and layoutSaves == 0 and line() == "")

    -- The cast bar just above the party frames, Spoken's subtitles just above the cast bar ------
    -- The owner, 2026-12-02, after the beta: "i want the bottom of the spoken window to be just
    -- above the cast bar, and the cast bar to be just above the party frames". In the bundled
    -- layout the cast bar's two offsets changed (system 1: CENTER of the screen, -6, -194
    -- before; `moved` above).
    -- The party row and the cast bar in the screen's middle. That build put the cast bar at -5,
    -- taking the party frames (TOPLEFT 660, -787) for a row from x 660 to 1250, 5 left of the
    -- action bars. The owner, the same day: "fix that party row and cast bar". By the game's
    -- source the row was not there: the entry places the system's frame (PartyFrame), which
    -- holds the title "Party" (14 high) and under it the row, 6 in from its left edge, and it
    -- is only as wide as the members that are there (118 each, and 10 around them). Hung from
    -- its top left corner a full party's row was 666 to 1256 and a smaller party's further
    -- left. Now the entry hangs from the screen's top centre (TOP to TOP, -1, -787), so the row
    -- is in the middle for every party size and every screen width, and the cast bar is at 0.
    -- The sums, in UIParent units on a UI 1920 x 1080, y from the top:
    do
      local function system(id) for _, s in ipairs(now) do if s.id == id then return s end end end
      local cast, party = system("1 -1"), system("3 3")
      local cx, cy = cast.place:match("^0 4 4 UIParent (%S+) (%S+) %-1$")
      local px, py = party.place:match("^0 1 1 UIParent (%S+) (%S+) %-1$")
      cx, cy, px, py = tonumber(cx), tonumber(cy), tonumber(px), tonumber(py)
      -- the party frames: raid-style (setting 4), in a row (6), frames of 118 x 72 (the sliders
      -- count from 72 and from 36), the border shown (12), at 100% (16: steps of 5 from 100)
      assert(party.settings[4] == 1 and party.settings[6] == 1 and 72 + party.settings[10] == 118 and 36 + party.settings[11] == 72 and party.settings[12] == 1 and party.settings[16] == 0)
      assert(px == -1 and py == -787, "TOP of the party frames to the TOP of the screen")
      -- the system's frame with n members: 6 left of the row (the border's side), the row, 4
      -- more for the border (`PartyFrameMixin:UpdatePaddingAndLayout`, `CompactRaidGroup_UpdateLayout`);
      -- the border stands 2 past the row on each side
      for members = 1, 5 do
        local width = 6 + members * 118 + 4
        local left = 960 + px - width / 2
        local first, last = left + 6, left + 6 + members * 118
        assert((first + last) / 2 == 960 and ((first - 2) + (last + 2)) / 2 == 960, "the row of "..members.." is in the middle of the screen")
        -- where the earlier anchor (TOPLEFT 660) had it: in the middle for no party size
        assert((660 + 6 + 660 + 6 + members * 118) / 2 ~= 960)
      end
      assert(960 + px - (6 + 5 * 118 + 4) / 2 + 6 == 665 and 665 == (1920 - 590) / 2, "a full party's row is from x 665 to 1255")
      -- on a screen of any width the anchor is its top centre: nothing in the entry counts from an edge
      assert(party.place:find("^0 1 1 UIParent ") and cast.place:find("^0 4 4 UIParent "))
      -- the cast bar: 208 x 11 at its least size (setting 0), not locked under the player frame
      -- (1); the box with the spell's name hangs 12 under it and the border stands 2 around it
      assert(cast.settings[0] == 0 and cast.settings[1] == 0)
      local barTop = 540 - cy - 11 / 2
      local boxBottom, borderTop = barTop + 11 + 12, barTop - 2
      -- (787 is the top of the system's frame, which is the top of the title "Party"; the row
      -- itself starts 14 lower, at 801, and its border at 799)
      assert(barTop == 760 and boxBottom == 783 and -py - boxBottom == 4, "the cast bar's name box ends four units above the party frames, the gap the action bars have")
      assert(cx == 0 and 960 + cx - 208 / 2 == 856, "and its middle is the screen's, which is the party row's: x 856 to 1064")
      -- the action bars the two now line up with were at 0 all along
      for _, id in ipairs({ "0 0", "0 11" }) do assert(system(id).place:find("^0 4 4 UIParent 0%.0 "), id) end
      -- and what else is in the middle is on 0 too, or a pair about it
      local playerX, targetX = system("3 0").place:match("^0 1 1 UIParent (%S+) "), system("3 1").place:match("^0 1 1 UIParent (%S+) ")
      assert(tonumber(playerX) == -398 and tonumber(targetX) == 398 and ns.layoutLootRolls.x == -398)
      -- Spoken's subtitles hang from their top edge, `top` above the bottom of the screen, and
      -- are at most 126 high by themselves (four lines of text): they end four above the cast
      -- bar's border, and one line (81 high) ends higher
      local subtitle = ns.otherAddons.spokenPlayback.Subtitle
      local top = 1080 - subtitle.top
      assert(subtitle.x == 0 and top == 628 and borderTop - (top + 126) == 4 and top + 81 < borderTop, "four lines of subtitles end four units above the cast bar")
      assert(top > 540, "under the middle of the screen, not on it")
    end
    -- The layout an install has before these changes is v2's (v2, and the betas up to v3-beta4:
    -- every case above already ends on `newest`, which has the new places), the one with the
    -- swing timer's change alone, or the one with the cast bar at -5, -225.5 over a party row
    -- that was thought to be there (`current`); the last two were on main and in no release:
    local function earlier(castBar)
      return function(ns)
        local text, count = ns.layoutString:gsub(" 1 %-1 0 4 4 UIParent 0%.0 %-225%.5 %-1 ", function() return " 1 -1 0 4 4 UIParent "..castBar.." -1 " end)
        assert(count == 1)
        text, count = text:gsub(" 3 3 0 1 1 UIParent %-1%.0 %-787%.0 %-1 ", " 3 3 0 0 0 UIParent 660.0 -787.0 -1 ")
        assert(count == 1); ns.layoutString = text
      end
    end
    local beforeCastBar, current = earlier("-6.0 -194.0"), earlier("-5.0 -225.5")
    local waiting = "|cff4fc37aLittleTurtle|r: Interface layout has an update waiting for what you changed. /lt reconcile takes LittleTurtle's version."
    -- untouched: replaced at the next login, once, with one line
    swingWorld(); newVersion = beforeCastBar; login("Aly", { layout = 2 }); local between = turtle().sum
    assert(between ~= newest and between ~= older and #ns.layoutString == #ns.baseline.layoutString, "that layout is neither v2's nor the newest")
    login("Bo"); newVersion = nil; login("Aly")
    assert(turtle().sum == newest and layoutSaves == 1 and #world.layouts == 1 and me.activeLayout == 3 and line() == upToDateLayout and #errors == 0, line())
    login("Aly"); assert(line() == "" and layoutSaves == 0, "once")
    login("Bo"); assert(line() == "" and layoutSaves == 0 and me.activeLayout == 3 and turtle().sum == newest, "for the account")
    -- edited in Edit Mode: left, said once, and /lt reconcile takes the new layout
    swingWorld(); newVersion = beforeCastBar; login("Aly", { layout = 2 }); world.layouts[1].tweaked = true
    newVersion = nil; login("Aly")
    assert(turtle().sum == between and turtle().tweaked and layoutSaves == 0 and line() == waiting, "an edited layout keeps its cast bar, and the update is said: "..line())
    login("Aly"); assert(line() == "" and turtle().sum == between, "said once")
    chat = {}; lt("reconcile"); assert(turtle().sum == newest and not turtle().tweaked and layoutSaves == 1 and me.activeLayout == 3, "/lt reconcile installs the layout with the moved cast bar")
    login("Aly"); assert(line() == "" and layoutSaves == 0)
    -- v2 with an edited layout: the same notice (v2, untouched, is replaced: above)
    swingWorld(); newVersion = asV2; login("Aly", { layout = 2 }); world.layouts[1].tweaked = true; logout(); legacy()
    newVersion = nil; login("Aly"); assert(turtle().sum == older and turtle().tweaked and line():find("Interface layout has an update waiting for what you changed. /lt reconcile takes LittleTurtle's version.", 1, true), line())
    chat = {}; lt("reconcile"); assert(turtle().sum == newest and not turtle().tweaked, "v2, edited: /lt reconcile")
    -- The layout of main before the row and the cast bar went to the middle (`current`): the
    -- same paths. Untouched: replaced at the next login, once, with one line, for the account
    swingWorld(); newVersion = current; login("Aly", { layout = 2 }); local offCentre = turtle().sum
    assert(offCentre ~= newest and offCentre ~= older and offCentre ~= between and #ns.layoutString == #ns.baseline.layoutString, "that layout is none of the others")
    assert(ns.layoutString:find(" 1 -1 0 4 4 UIParent -5.0 -225.5 -1 ##$#%# ", 1, true) and ns.layoutString:find(" 3 3 0 0 0 UIParent 660.0 -787.0 -1 ", 1, true))
    login("Bo"); newVersion = nil; login("Aly")
    assert(turtle().sum == newest and layoutSaves == 1 and #world.layouts == 1 and me.activeLayout == 3 and line() == upToDateLayout and #errors == 0, line())
    login("Aly"); assert(line() == "" and layoutSaves == 0, "once")
    login("Bo"); assert(line() == "" and layoutSaves == 0 and me.activeLayout == 3 and turtle().sum == newest, "for the account")
    -- edited in Edit Mode: left, said once, and /lt reconcile takes the new layout
    swingWorld(); newVersion = current; login("Aly", { layout = 2 }); world.layouts[1].tweaked = true
    newVersion = nil; login("Aly")
    assert(turtle().sum == offCentre and turtle().tweaked and layoutSaves == 0 and line() == waiting, "an edited layout keeps its party frames and cast bar, and the update is said: "..line())
    login("Aly"); assert(line() == "" and turtle().sum == offCentre, "said once")
    chat = {}; lt("reconcile"); assert(turtle().sum == newest and not turtle().tweaked and layoutSaves == 1 and me.activeLayout == 3, "/lt reconcile installs the layout with both in the middle")
    login("Aly"); assert(line() == "" and layoutSaves == 0)
    -- the layout switched off: never looked at
    swingWorld(); newVersion = current; login("Aly", { layout = 2 }); lt("disable layout")
    newVersion = nil; login("Aly"); assert(turtle().sum == offCentre and layoutSaves == 0 and line() == "")
    -- a new install has the new layout at once, and a beta's or v2's untouched one is replaced
    -- by it (the first cases of this block: they end on `newest`)
    -- the frozen baseline still has the cast bar and the party frames where v2 had them
    assert(ns.baseline.layoutString:find(" 1 -1 0 4 4 UIParent -6.0 -194.0 -1 ##$#%# ", 1, true) and not ns.baseline.layoutString:find("-225.5", 1, true))
    assert(ns.baseline.layoutString:find(" 3 3 0 0 0 UIParent 660.0 -787.0 -1 '$(#)$-Q.G/$1#3#5$6(7A8&9* ", 1, true) and not ns.baseline.layoutString:find(" 3 3 0 1 1 ", 1, true))
    accountDefaults.showSwingTimer = nil; newVersion = nil
  end

  do
    -- An update that is waiting, and /lt reconcile ------------------------------------------------
    -- The owner, 2026-12-02: "user has manually changed a setting which is both a part of what we
    -- manage with littleturtle and that section has been updated ... tell the user that this is
    -- the case and prompt them to reconcile if they want littleturtle's update".
    -- /lt reconcile takes LittleTurtle's version of exactly those things: changed by the player
    -- AND given another value by an update. Every other hand change stays.
    local P = "|cff4fc37aLittleTurtle|r: "
    local prompt = " waiting for what you changed. /lt reconcile takes LittleTurtle's version."
    local function missed(key) return (LittleTurtleDB.account.missed or {})[key] end
    newVersion = nil; newWorld(); LittleTurtleDB = copy(settingsOnly); login("Aly")
    -- (the two commands are in the list /lt prints, in plain words)
    chat = {}; lt("commands")
    assert(said("/lt defaults - set everything back to LittleTurtle's setup") and said("/lt reconcile - take LittleTurtle's update for what you changed, and nothing else"), table.concat(chat, " | ")); chat = {}
    world.cvars.statusTextDisplay = "PERCENT"            -- a setting the later version has another value for
    world.cvars.nameplateShowClassColor = "0"            -- and one it sets as before
    logout(); newVersion = settingsV2; login("Aly")
    assert(line() == P.."brought up to date: Game settings. Game settings has an update"..prompt, line())
    identical(missed("settings"), { statusTextDisplay = "told" }, "only the setting with a new value is waiting")
    identical(LittleTurtleDB.account.theirs, { settings = { statusTextDisplay = true, nameplateShowClassColor = true } })
    local backups = plain(LittleTurtleDB.account.cvars)
    assert(backups.statusTextDisplay == "NONE", "(what the setting was before LittleTurtle)")
    -- page 1 of the help window says it in a word
    lt("help"); assert(intro().body._text:find("Game settings: |cffffd100Update waiting|r", 1, true) or intro().body._text:find("Update waiting", 1, true), intro().body._text); pagesFit("an update that is waiting"); intro().close:Click()
    -- in combat it waits for the fight to end, like the other commands
    combat = true; chat = {}; lt("reconcile")
    assert(line() == P.."you're in combat. The waiting updates are taken when combat ends." and world.cvars.statusTextDisplay == "PERCENT", line())
    combat = false; chat = {}; fire("PLAYER_REGEN_ENABLED"); runTimers()
    -- it takes LittleTurtle's value for that setting, and leaves the other hand change alone
    assert(world.cvars.statusTextDisplay == "NUMERIC" and world.cvars.nameplateShowClassColor == "0", "/lt reconcile: the missed setting is LittleTurtle's, the other hand change stays")
    identical(LittleTurtleDB.account.theirs, { settings = { nameplateShowClassColor = true } }); assert(missed("settings") == nil and LittleTurtleDB.account.ours.settings.statusTextDisplay == "NUMERIC" and status("settings") == "applied")
    identical(plain(LittleTurtleDB.account.cvars), backups, "the backups of what was there before LittleTurtle are untouched")
    assert(line() == P.."took LittleTurtle's version: Game settings. Type /reload to finish.", line())
    -- with nothing waiting it says so
    chat = {}; lt("reconcile"); assert(line() == P.."nothing to reconcile: no update is waiting for something you changed." and world.cvars.nameplateShowClassColor == "0", line())
    logout(); login("Aly"); assert(line() == "", "and the next login says nothing")
    -- an update that changes nothing the player touched, while an older hand change exists: no mention
    logout(); newVersion = function(ns) settingsV2(ns) for _, entry in ipairs(ns.gameSettings) do if entry[1] == "chatBubbles" then entry[2] = "1" end end end
    login("Aly"); assert(line() == P.."brought up to date: Game settings. /lt help shows the details." and world.cvars.nameplateShowClassColor == "0" and missed("settings") == nil and status("settings") == "applied", line())
    -- a second update that has a new value for the setting the player changed back: said again, once
    world.cvars.statusTextDisplay = "PERCENT"
    logout(); newVersion = function(ns) settingsV2(ns) for _, entry in ipairs(ns.gameSettings) do if entry[1] == "statusTextDisplay" then entry[2] = "VALUE" end end end
    login("Aly"); assert(line() == P.."brought up to date: Game settings. Game settings has an update"..prompt and world.cvars.statusTextDisplay == "PERCENT", line())
    logout(); login("Aly"); assert(line() == "" and status("settings") == "update", "once; it stays waiting")
    -- /lt defaults sets everything, and nothing is waiting or reported afterwards
    chat = {}; lt("defaults")
    assert(world.cvars.statusTextDisplay == "VALUE" and world.cvars.nameplateShowClassColor == "1" and LittleTurtleDB.account.theirs == nil and LittleTurtleDB.account.missed == nil and LittleTurtleDB.account.seen == nil and status("settings") == "applied", "/lt defaults: everything, and nothing waits")
    identical(plain(LittleTurtleDB.account.cvars), backups, "and the backups still hold what was there before LittleTurtle")
    assert(line() == P.."back on LittleTurtle's setup: Game settings. Type /reload to finish.", line())
    logout(); login("Aly"); assert(line() == "")
    -- /lt settings clears it for its own feature
    world.cvars.statusTextDisplay = "PERCENT"; logout(); newVersion = settingsV2; login("Aly"); assert(status("settings") == "update")
    lt("settings"); assert(world.cvars.statusTextDisplay == "NUMERIC" and missed("settings") == nil and status("settings") == "applied", "/lt settings takes it too")
    -- switched off and on: nothing is left of it
    world.cvars.statusTextDisplay = "PERCENT"; logout(); newVersion = function(ns) settingsV2(ns) for _, entry in ipairs(ns.gameSettings) do if entry[1] == "statusTextDisplay" then entry[2] = "VALUE" end end end
    login("Aly"); assert(status("settings") == "update"); lt("restore settings"); identical(LittleTurtleDB.account, {}, "the switch drops the notes with the ledger")

    -- A ledger of a beta has no note of what a thing was last judged against. For a thing that was
    -- the player's already, the first update with this version claims nothing (it can't know),
    -- and writes the value down; the next update that changes it is said.
    newVersion = nil; newWorld(); LittleTurtleDB = copy(settingsOnly); login("Aly")
    world.cvars.statusTextDisplay = "PERCENT"; logout()
    newVersion = function(ns) table.insert(ns.gameSettings, { "chatBubbles", "0", "chat bubbles off" }) end   -- (an update that does not touch it: it becomes the player's)
    login("Aly"); assert(LittleTurtleDB.account.theirs.settings.statusTextDisplay == true and missed("settings") == nil)
    LittleTurtleDB.account.seen = nil   -- as a beta left it
    logout(); newVersion = settingsV2; login("Aly")
    assert(line() == P.."brought up to date: Game settings. /lt help shows the details." and missed("settings") == nil and LittleTurtleDB.account.seen.settings.statusTextDisplay == "NUMERIC", "a beta's ledger: nothing is claimed, the value is written down: "..line())
    logout(); newVersion = function(ns) settingsV2(ns) for _, entry in ipairs(ns.gameSettings) do if entry[1] == "statusTextDisplay" then entry[2] = "VALUE" end end end
    login("Aly"); assert(line() == P.."Game settings has an update"..prompt, "and the next change of it is said: "..line())

    -- The layout: only the whole can be told. An edited layout and a newer bundled one: the page
    -- says what /lt reconcile replaces, and it does that, as /lt layout would.
    newVersion = nil; newWorld(); LittleTurtleDB = copy(layoutOnly); login("Aly", { layout = 2 })
    turtle().tweaked = true; logout(); newVersion = layoutV2; login("Aly")
    assert(line() == P.."Interface layout has an update"..prompt and turtle().tweaked and status("layout") == "update", line())
    chat = {}; lt("reconcile")
    assert(turtle().length == first + 6 and not turtle().tweaked and layoutSaves == 1 and me.activeLayout == 3 and LittleTurtleDB.account.theirs == nil and missed("layout") == nil and status("layout") == "applied", "/lt reconcile installs the new layout over the edited one")
    assert(line() == P.."took LittleTurtle's version: Interface layout. Type /reload to finish.", line())
    assert(st("layout").backup.index == 2, "and the backup of the layout that was active before LittleTurtle stands")
    logout(); login("Aly"); assert(line() == "" and layoutSaves == 0)
    -- an edited layout while the bundled one is the same: nothing waits, and /lt reconcile leaves it
    turtle().tweaked = true; logout(); login("Aly"); chat = {}; lt("reconcile")
    assert(turtle().tweaked and line() == P.."nothing to reconcile: no update is waiting for something you changed.", line())

    -- OneForAll: a value the player changed and the later version changes too is taken; a value
    -- they changed that stays the same is left. And a character on a profile of its own, when
    -- the bundled profile has changed: the whole, which the page says before.
    newVersion = nil; newWorld(); LittleTurtleDB = copy(ofaOnly); login("Aly")
    world.ofa.qol.lootFeedQuality = 3; world.ofa.qol.tipMouse = false   -- (the later profile has another value for the first, the same for the second)
    logout(); newVersion = profileV2; login("Aly")
    assert(line() == P.."brought up to date: Quest and vendor helpers. Quest and vendor helpers has an update"..prompt, line())
    identical(missed("oneforall"), { ["qol.lootFeedQuality"] = "told" })
    chat = {}; lt("reconcile")
    assert(world.ofa.qol.lootFeedQuality == ns.oneForAllProfile.qol.lootFeedQuality and world.ofa.qol.tipMouse == false and world.ofa.profiles.LittleTurtle.qol.tipMouse == false, "the value with an update is LittleTurtle's; the other hand change stays")
    identical(LittleTurtleDB.account.theirs, { oneforall = { ["qol.tipMouse"] = true } }); assert(missed("oneforall") == nil and status("oneforall") == "applied")
    newVersion = nil; newWorld(); LittleTurtleDB = copy(ofaOnly); login("Aly"); logout()
    world.ofa.profiles.Mine = { qol = { autoAccept = false }, windowAlpha = 1 }; me.ofa.profile = "Mine"
    login("Aly"); assert(line() == "" and me.ofa.profile == "Mine" and st("oneforall").theirs == nil, "(a character moved to a profile of its own: nothing is looked at while nothing changed)")
    logout(); newVersion = profileV2; login("Aly")
    assert(me.ofa.profile == "Mine" and st("oneforall").theirs.profile == true and st("oneforall").missed.profile == "told", "on its own profile, and the bundled one has changed: that is waiting")
    assert(line() == P.."brought up to date: Quest and vendor helpers. Quest and vendor helpers has an update"..prompt, line())
    local t = page(5)
    assert(begins(t, "|cffffd100An update is waiting for something you changed.|r\n- /lt reconcile puts this character on LittleTurtle's profile, with its new values.\n\n"), t); intro().close:Click()
    chat = {}; lt("reconcile")
    assert(me.ofa.profile == "LittleTurtle" and world.ofa.qol.brandNew == true and st("oneforall").theirs == nil and st("oneforall").missed == nil and st("oneforall").backup.profile == "Default", "/lt reconcile puts the character on LittleTurtle's profile; the first backup stands")
    assert(line() == P.."took LittleTurtle's version: Quest and vendor helpers. Type /reload to finish." and world.ofa.profiles.Mine.qol.autoAccept == false, "(the player's own profile is not written): "..line())
    newVersion = nil
  end

  say("UPDATE OK")
end
''')

# ---------------------------------------------------------------------------------------------
# Other addons: the first-time questions of the addons LittleTurtle installs are answered before
# they are asked, each at the moment its addon decides; Forever Fishing keeps the other sounds
# audible; everything is recorded and put back by the switch
lua.execute(r'''
do
  -- (Baganator has a part of its own at the end of this block, with worlds of its own)
  local everyAddon = { ShortestPathForever = true, QuestieDB = true, Questie = true, OpenMap = true, QuestieTrace = true, Spoken = true, ForeverFishing = true }
  -- A new install of everything, as the CurseForge app leaves it: no addon has saved anything.
  -- The game has its own quest objectives on, and the player's sound levels are their own.
  local function fresh(addons)
    newWorld(); world.addons = copy(addons or everyAddon); world.prompts = true
    world.cvars.questPOI = "1"
    world.cvars.Sound_MusicVolume, world.cvars.Sound_AmbienceVolume, world.cvars.Sound_DialogVolume = "0.4", "0.6", "1"
    world.cvars.Sound_SFXVolume, world.cvars.Sound_MasterVolume = "0.5", "0.8"
  end
  local off = { enabled = { OtherAddons = false } }
  local function account() return LittleTurtleDB.account.addons end
  local function mine() return (LittleTurtleDB.account.ours or {}).addons end
  local function theirs() return (LittleTurtleDB.account.theirs or {}).addons end
  local function map() return world.openmap.worldmap end
  local function levels() return ForeverFishing.db.soundFocusVolumes end
  -- Questie's tracker: its own defaults, and what LittleTurtle sets (the sizes of the game's tracker, no play buttons)
  local trackerOwn = { quest = 10, objective = 10, header = 12, padding = 4, play = true, width = 0.20, height = 0.50 }
  local trackerSet = { quest = 12, objective = 12, header = 14, padding = 8, play = false, width = 0.16, height = 0.60 }
  local trackerKeys = { quest = "trackerFontSizeQuest", objective = "trackerFontSizeObjective", header = "trackerFontSizeHeader", padding = "trackerQuestPadding", play = "trackerShowPlayButtons", width = "trackerWidthRatio", height = "trackerHeightRatio" }
  local function tracker() local now = {} for short, name in pairs(trackerKeys) do now[short] = world.questie[name] end return now end
  -- (a player's own Questie settings, with the tracker as LittleTurtle sets it)
  local function withTracker(questie) for short, name in pairs(trackerKeys) do questie[name] = trackerSet[short] end return questie end
  local function line() assert(#chat <= 1, "more than one line in chat: "..table.concat(chat, " | ")) return chat[1] or "" end
  -- what the other addons have saved, as plain data
  local function saved()
    -- (OpenMap's two markers are its own: its second login writes them beside a setting that is
    -- off. They are left out here while that is so; beside a setting that is on they are Map marks')
    local openmap = plain(world.openmap)
    local map = type(openmap) == "table" and openmap.worldmap
    if type(map) == "table" then
      if not map.zoomHidePins then map.zoomHidePinsOff = nil end
      if not map.soften then map.softenOff = nil end
    end
    return plain({ ofa = { welcomeSeen = world.ofa.welcomeSeen, newsSeen = world.ofa.newsSeen }, questie = world.questie, questieGlobal = world.questieGlobal,
      trace = QuestieTrace, openmap = openmap, spoken = world.spoken, profile = me.spoken, spf = world.spf, ff = ForeverFishingDB, poi = world.cvars.questPOI })
  end

  -- The mock by itself, with the feature switched off: this is what a new player met. A window
  -- from OneForAll, Questie's chooser, QuestieTrace's question, Spoken's welcome and its line in
  -- chat at the first login; two questions on OpenMap's map; OneForAll's news at the second.
  fresh(); LittleTurtleDB = copy(off); login("Aly")
  identical(shown, { ofaWelcome = 1, questieChooser = 1, traceConsent = 1, spokenWelcome = 1, spokenInvite = 1 }, "what a new player is shown at the first login")
  openTheMap(); assert(shown.openMapPreset == 1 and shown.openMapShare == nil, "OpenMap's first question, on the map")
  openMapChoose(false); openTheMap(); assert(shown.openMapShare == 1, "then its second"); openMapAnswer(false)
  questieChoose("questie")
  identical(trackerShows, trackerOwn, "Questie's tracker in its own sizes, with play buttons"); identical(tracker(), trackerOwn)
  assert(account() == nil and st("addons") == nil and mine() == nil, "and LittleTurtle has no part in it")
  login("Aly"); identical(shown, { ofaNews = 1, traceConsent = 1, spokenInvite = 1 }, "and at the second: OneForAll's news; QuestieTrace and Spoken's line again")
  assert(ForeverFishing.db.soundFocusVolumes == nil); ffOpenBar()
  assert(world.cvars.Sound_MusicVolume == "0" and world.cvars.Sound_AmbienceVolume == "0" and world.cvars.Sound_DialogVolume == "0" and world.cvars.Sound_SFXVolume == "0.9", "Forever Fishing mutes the other sounds while fishing")
  ffCloseBar(); assert(world.cvars.Sound_MusicVolume == "1" and world.cvars.Sound_SFXVolume == "0.5")

  -- With the feature (on by default), a new install's first login: none of it. The one thing
  -- left is QuestieTrace's line in chat that it is disabled, which nothing of its own hides.
  local only = { enabled = { Layout = false, Keybinds = false, GameSettings = false, OneForAllSetup = false, MapMarks = false } }
  -- (what the addons hold while their own PLAYER_LOGIN handlers run: after LittleTurtle's
  -- ADDON_LOADED and, in the usual order, before its PLAYER_LOGIN)
  local atLogin
  local realLogin = promptsLogin
  promptsLogin = function(o)
    atLogin = plain({ welcomeSeen = OneForAllDB.welcomeSeen, quiet = OneForAll.ShowNews ~= ofaOwnNews, trace = QuestieTrace, map = OpenMapDB.worldmap, spf = ShortestPathForeverDB.whatsNew,
      chosen = Questie.db.global.tutorialObjectiveTypeChosen, theme = Questie.db.profile.iconTheme, title = Questie.db.profile.trackerFontSizeQuest, play = Questie.db.profile.trackerShowPlayButtons, welcomed = world.spoken.global.Welcomed, ff = ForeverFishingDB == nil,
      record = st("addons") ~= nil, chars = count(LittleTurtleDB.chars) })
    realLogin(o)
  end
  fresh(); LittleTurtleDB = copy(only); login("Aly", { wait = false })
  -- At LittleTurtle's ADDON_LOADED, before any addon's PLAYER_LOGIN: what those addons decide then
  assert(atLogin.welcomeSeen == "6.0.0" and atLogin.quiet == true, "OneForAll's setup window marked as seen, and its news function quiet")
  identical(atLogin.trace, { settings = { dataCollectionConsent = false } }, "QuestieTrace's saved table made with the answer in it: it has none on a new install")
  assert(atLogin.map.presetAsked == true and atLogin.map.friendsShare == true and atLogin.map.shareAsked == true and atLogin.spf == false, "OpenMap's two answers, and Shortest Path's notice")
  -- and not yet: what is decided later (Questie, Spoken: at PLAYER_LOGIN), and nothing of the
  -- character's, who is not known then; Forever Fishing's saved table is not made for it
  assert(atLogin.chosen == false and atLogin.theme == "questie" and atLogin.title == 10 and atLogin.play == true and atLogin.welcomed == nil and atLogin.ff == true and atLogin.record == false and atLogin.chars == 0,
    "nothing of Questie, Spoken or Forever Fishing, and no record of a character, before PLAYER_LOGIN")
  -- At PLAYER_LOGIN: Questie and Spoken, before the world has loaded; the rest waits for the pass
  assert(world.questieGlobal.tutorialObjectiveTypeChosen == true and world.questie.iconTheme == "blizzard" and world.questie.enableObjectives == false and world.cvars.questPOI == "1", "Questie: Blizzard objectives")
  assert(world.spoken.global.Welcomed == true and me.spoken.Contribute.HideFeedback == true and me.spoken.Contribute.HideButtons == false, "Spoken: welcomed, the invitation hidden")
  -- Questie's tracker: written before Questie's start-up has drawn it, and Questie is not called
  identical(tracker(), trackerSet, "Questie's tracker: the seven values, at PLAYER_LOGIN"); assert(trackerShows == nil and trackerUpdates == 0 and Questie.started ~= true)
  assert(ForeverFishing.db.soundFocusVolumes == nil and account()["ff.Sound_MusicVolume"] == nil, "Forever Fishing: nothing before the pass")
  -- the character's record exists from PLAYER_LOGIN on (without it, switching off before the
  -- pass could not put anything back), and counts as not applied yet
  assert(st("addons") ~= nil and st("addons").status == nil and status("addons") == "notyet" and count(LittleTurtleDB.chars) == 1 and LittleTurtleDB.chars["Aly-Realm"] ~= nil, "one record, under the character's full name")
  assert(#chat == 0 and not intro(), "and nothing is said yet")
  runTimers()
  identical(shown, { traceLine = 1 }, "no window, no question, no invitation")
  assert(#errors == 0)
  -- OneForAll: its window never opened, so nothing was switched on in it; its news were asked for and not shown
  assert(world.ofa.welcomeSeen == "6.0.0" and OneForAll.WelcomeDue() == false and world.ofa.newsSeen == nil and OneForAll.ShowNews == ofaOwnNews, "and its own news function is back after the quiet seconds")
  -- Questie started with the answer, so nothing had to be redrawn
  identical(questieShows, { objectives = false, theme = "blizzard", poi = "1" }, "Questie started with it"); assert(questieThemes == 0 and questieResets == 0 and Questie.started == true)
  -- and its tracker was first drawn with the sizes of the game's tracker and no play buttons;
  -- nothing else of the tracker's was written
  identical(trackerShows, trackerSet, "the tracker's first draw"); assert(trackerUpdates == 0, "which needed no call")
  for name, value in pairs(withTracker(copy(trackerDefaults))) do assert(world.questie[name] == value, "Questie's "..name.." is "..tostring(world.questie[name])) end
  -- QuestieTrace kept the answer through its own start, in its own table
  identical(QuestieTrace, { schemaVersion = 22, settings = { debug = false, dataCollectionConsent = false } }, "QuestieTrace")
  -- OpenMap: nothing asked on the map, and the place is shared
  openTheMap(); assert(shown.openMapPreset == nil and shown.openMapShare == nil and openMapSends() == true and map().newsSeen == "v0.8.15", "OpenMap")
  assert(map().icons == true and map().unexplored == "show", "the \"OpenMap\" answer changes nothing else")
  -- Forever Fishing: 20% for the three channels, which all sit higher; nothing else of its settings
  identical(levels(), { Sound_MusicVolume = 0.2, Sound_AmbienceVolume = 0.2, Sound_DialogVolume = 0.2 }, "the levels"); assert(ForeverFishing.db.soundFocus == true and ForeverFishing.db.uiSchemaVersion == 6)
  ffOpenBar()
  assert(world.cvars.Sound_MusicVolume == "0.2" and world.cvars.Sound_AmbienceVolume == "0.2" and world.cvars.Sound_DialogVolume == "0.2" and world.cvars.Sound_SFXVolume == "0.9" and world.cvars.Sound_MasterVolume == "0.8",
    "while fishing: the other sounds at 20%, the effects boosted as before, the master volume untouched")
  ffCloseBar(); assert(world.cvars.Sound_MusicVolume == "0.4" and world.cvars.Sound_DialogVolume == "1" and world.cvars.Sound_SFXVolume == "0.5", "and the player's own levels afterwards")
  -- What was there before, each thing once, nil included; with the account what the account
  -- shares, with the character what Spoken keeps per profile. The game's quest objectives were on
  -- already: not written, not saved.
  local backup = { ["ofa.welcomeSeen"] = {}, ["q.chosen"] = { was = false }, ["q.iconTheme"] = { was = "questie" }, ["q.enableObjectives"] = { was = true }, ["qt.consent"] = {},
    ["om.presetAsked"] = { was = false }, ["om.friendsShare"] = { was = false }, ["om.shareAsked"] = {}, ["spoken.Welcomed"] = {}, ["sp.whatsNew"] = { was = true },
    ["ff.Sound_MusicVolume"] = {}, ["ff.Sound_AmbienceVolume"] = {}, ["ff.Sound_DialogVolume"] = {},
    ["qtk.trackerFontSizeQuest"] = { was = 10 }, ["qtk.trackerFontSizeObjective"] = { was = 10 }, ["qtk.trackerFontSizeHeader"] = { was = 12 }, ["qtk.trackerQuestPadding"] = { was = 4 },
    ["qtk.trackerShowPlayButtons"] = { was = true }, ["qtk.trackerWidthRatio"] = { was = 0.20 }, ["qtk.trackerHeightRatio"] = { was = 0.50 } }
  local written = { ["ofa.welcomeSeen"] = "6.0.0", ["q.chosen"] = true, ["q.iconTheme"] = "blizzard", ["q.enableObjectives"] = false, ["qt.consent"] = false,
    ["om.presetAsked"] = true, ["om.friendsShare"] = true, ["om.shareAsked"] = true, ["spoken.Welcomed"] = true, ["sp.whatsNew"] = false,
    ["ff.Sound_MusicVolume"] = 0.2, ["ff.Sound_AmbienceVolume"] = 0.2, ["ff.Sound_DialogVolume"] = 0.2,
    ["qtk.trackerFontSizeQuest"] = 12, ["qtk.trackerFontSizeObjective"] = 12, ["qtk.trackerFontSizeHeader"] = 14, ["qtk.trackerQuestPadding"] = 8, ["qtk.trackerShowPlayButtons"] = false, ["qtk.trackerWidthRatio"] = 0.16, ["qtk.trackerHeightRatio"] = 0.60,
    -- (the first run also writes down what it found in place: the game's quest objectives were
    -- on, and OpenMap had marked its own notes as seen. Nothing is saved for those: see `backup`)
    ["q.questPOI"] = "1", ["om.newsSeen"] = "v0.8.15" }
  identical(account(), backup, "the account's backup"); identical(st("addons").backup, { ["spoken.HideFeedback"] = { was = false } }, "the character's")
  identical(mine(), written, "the account's ledger: what LittleTurtle wrote"); identical(st("addons").ours, { ["spoken.HideFeedback"] = true }, "the character's")
  assert(theirs() == nil and st("addons").theirs == nil and st("addons").status == "applied" and status("addons") == "applied")
  identical(LittleTurtleDB, plain(LittleTurtleDB), "all of it plain data")
  -- one line in chat, which says that OpenMap shares the player's place; then the help window
  assert(#chat == 2 and chat[1]:find("Other addons' setup|r - set up for you: OneForAll, Questie, QuestieTrace, OpenMap, Spoken, Shortest Path and Forever Fishing. "
    .."OpenMap now shares where you are with your guild and friends; /lt help says how to switch that off.", 1, true) and chat[2]:find("this character is set up", 1, true), table.concat(chat, " | "))
  assert(intro()._shown and ns.reloadNeeded == false, "the help window opens; nothing here wants a reload")
  -- its page: what was set, addon by addon; the sharing said in full, with the way out; what is left
  local fullPage = {
    "Set for you in the other addons, so they don't ask:",
    "- OneForAll: setup window skipped, news popup off",
    "- Questie: Blizzard objectives, tracker text sized like the game's, no play buttons",
    "- QuestieTrace: no data collection",
    "- OpenMap: its own map style, sharing on, what's new quiet",
    "- Spoken: welcome skipped, feedback invitation hidden",
    "- Shortest Path: what's new off",
    "- Forever Fishing: other sounds at 20% while fishing, not muted",
    "",
    "OpenMap shares your position, class and level with your guild and with friends who use OpenMap.",
    "- Switch it off: OpenMap's menu > More > Sharing > \"Share where you are\".",
  }
  reads(helpPage("Other addons' setup"), fullPage, "the page after a new install's first login")
  assert(helpPage("LittleTurtle"):find("\n- Other addons' setup: |cff40ff40Applied|r\n", 1, true)); pagesFit("Other addons, everything answered")
  local firstRun = plain({ saved = saved(), db = LittleTurtleDB })

  -- The same whichever PLAYER_LOGIN handler the game runs first, LittleTurtle's or the others':
  -- nothing here depends on that order
  fresh(); LittleTurtleDB = copy(only); login("Aly", { ltFirst = true })
  identical(shown, { traceLine = 1 }, "LittleTurtle's PLAYER_LOGIN first")
  identical(plain({ saved = saved(), db = LittleTurtleDB }), firstRun, "ends in the same place")
  promptsLogin = realLogin

  -- The next login: nothing is written, nothing said, and the windows stay away. OneForAll asks
  -- for its news at every login (they were never marked as seen), and never gets them shown.
  fresh(); LittleTurtleDB = copy(only); login("Aly"); logout()
  local settled = plain({ saved = saved(), db = LittleTurtleDB })
  login("Aly", { wait = false })
  assert(OneForAll.ShowNews ~= ofaOwnNews, "the quiet function is in place again")
  runTimers(6); assert(shown.ofaNews == nil and world.ofa.newsSeen == nil, "OneForAll's own call, 6 seconds after login: nothing")
  ofa("news"); assert(shown.ofaNews == nil, "(a /ofa news typed in the quiet seconds does nothing either)")
  runTimers()
  identical(shown, { traceLine = 1 }, "a later login"); assert(#chat == 0 and not intro() and #errors == 0)
  identical(plain({ saved = saved(), db = LittleTurtleDB }), settled, "nothing written at a later login")
  -- /ofa news works: OneForAll looks its function up when the command is typed
  assert(OneForAll.ShowNews == ofaOwnNews); ofa("news"); assert(shown.ofaNews == 1 and world.ofa.newsSeen == "6.5.0", "/ofa news shows the news")
  ofa("setup"); assert(shown.ofaWelcome == 1, "and /ofa setup the window")
  -- the news seen, OneForAll no longer asks; a later version of it has other news, and asks again
  login("Aly"); assert(shown.ofaNews == nil); ofaNewsId = "6.7.0"; login("Aly"); assert(shown.ofaNews == nil and world.ofa.newsSeen == "6.5.0", "the next news: asked for, not shown")
  -- another addon has put its own function on top of the quiet one: that one is left where it
  -- is, and passes everything on once the quiet seconds are over
  login("Aly", { wait = false })
  local quiet, calls = OneForAll.ShowNews, 0
  OneForAll.ShowNews = function(...) calls = calls + 1 return quiet(...) end
  local theirs2 = OneForAll.ShowNews
  runTimers(); assert(OneForAll.ShowNews == theirs2 and shown.ofaNews == nil, "not replaced")
  ofa("news"); assert(calls == 1 and shown.ofaNews == 1, "and the news show through it")

  -- A second character: the account's answers stand, and nothing of them is saved or written
  -- again. Spoken keeps its invitation per profile: that one is this character's own.
  fresh(); LittleTurtleDB = copy(only); login("Aly"); logout()
  local accountBefore = plain(LittleTurtleDB.account)
  login("Bo")
  identical(shown, { traceLine = 1 }, "the second character"); identical(LittleTurtleDB.account, accountBefore, "the account's backup and ledger as they were")
  assert(me.spoken.Contribute.HideFeedback == true); identical(st("addons").backup, { ["spoken.HideFeedback"] = { was = false } }); identical(st("addons").ours, { ["spoken.HideFeedback"] = true })
  assert(#chat == 2 and chat[1]:find("Other addons' setup|r - set up for you: Spoken.", 1, true) and not chat[1]:find("OpenMap", 1, true), table.concat(chat, " | "))
  -- a character whose Spoken profile already hides the invitation (a profile shared with a
  -- character that is set up, or the player's own doing): nothing to set, nothing saved
  fresh(); LittleTurtleDB = copy(only)
  promptsTweak = function(when, c) if when == "late" and playerName == "Cy" then c.spoken.Contribute.HideFeedback = true end end
  login("Aly"); login("Cy")
  assert(me.spoken.Contribute.HideFeedback == true and st("addons").status == "applied", "nothing of Spoken's set for it")
  -- (found in place on the character's first run: written down, so that a later hand change is told apart)
  identical(st("addons").ours, { ["spoken.HideFeedback"] = true }, "and what was found in place is written down")
  identical(st("addons").backup, {}, "and nothing saved"); assert(#chat == 1 and chat[1]:find("this character is set up", 1, true), "no line of the feature's")

  -- Spoken 3.15.0 (2026-12-17): a line in chat when someone in the guild or group has a newer
  -- voice pack, unless profile.Contribute.HidePackUpdates (false in its defaults). Hidden like the
  -- invitation: per profile, saved first, back with the switch. A Spoken before 3.15.0 (the
  -- Spoken of every other test here) has no such setting: nothing is written for it, and the page
  -- does not name it. Spoken updated in a later session: set at the next login, with no command.
  do
    local function spoken315(when, c)
      if when == "late" and c.spoken.Contribute and c.spoken.Contribute.HidePackUpdates == nil then c.spoken.Contribute.HidePackUpdates = false end
    end
    local spokenLine = "\n- Spoken: welcome skipped, feedback invitation hidden, voice pack notices hidden\n"
    fresh(); LittleTurtleDB = copy(only); promptsTweak = spoken315; login("Aly")
    assert(me.spoken.Contribute.HidePackUpdates == true and me.spoken.Contribute.HideFeedback == true and #errors == 0, "Spoken 3.15.0: the voice pack notices hidden")
    identical(st("addons").backup, { ["spoken.HideFeedback"] = { was = false }, ["spoken.HidePackUpdates"] = { was = false } }, "saved first, in the character's record")
    identical(st("addons").ours, { ["spoken.HideFeedback"] = true, ["spoken.HidePackUpdates"] = true }, "and written down as LittleTurtle's")
    assert(helpPage("Other addons' setup"):find(spokenLine, 1, true), "the page says so")
    -- a second character: its own profile, its own
    login("Bo"); assert(me.spoken.Contribute.HidePackUpdates == true); identical(st("addons").backup, { ["spoken.HideFeedback"] = { was = false }, ["spoken.HidePackUpdates"] = { was = false } })
    -- switched off: back as it was
    lt("disable addons"); assert(me.spoken.Contribute.HidePackUpdates == false and me.spoken.Contribute.HideFeedback == false and #errors == 0, "back with the switch")
    -- shown again by the player: left, also by the next login; /lt addons sets it again
    fresh(); LittleTurtleDB = copy(only); promptsTweak = spoken315; login("Aly")
    me.spoken.Contribute.HidePackUpdates = false; logout(); login("Aly")
    assert(me.spoken.Contribute.HidePackUpdates == false and st("addons").theirs["spoken.HidePackUpdates"] == true, "the player wants the notices")
    lt("addons"); assert(me.spoken.Contribute.HidePackUpdates == true and #errors == 0, "/lt addons sets it again")
    -- a Spoken before 3.15.0, then updated
    fresh(); LittleTurtleDB = copy(only); promptsTweak = nil; login("Aly")
    assert(me.spoken.Contribute.HidePackUpdates == nil and st("addons").backup["spoken.HidePackUpdates"] == nil and st("addons").status == "applied", "a Spoken before 3.15.0: nothing written for it")
    assert(not helpPage("Other addons' setup"):find("voice pack", 1, true), "and the page does not name it")
    logout(); promptsTweak = spoken315; login("Aly")
    assert(me.spoken.Contribute.HidePackUpdates == true and #errors == 0, "Spoken updated: hidden at the next login, with no command")
    identical(st("addons").backup["spoken.HidePackUpdates"], { was = false })
    promptsTweak = nil
  end

  -- Switched off, the early phase does nothing: no answer, no quiet news, no record
  fresh(); LittleTurtleDB = copy(only); LittleTurtleDB.enabled.OtherAddons = false; login("Aly", { wait = false })
  assert(OneForAll.ShowNews == ofaOwnNews and world.ofa.welcomeSeen == nil and QuestieTrace.settings.dataCollectionConsent == nil and map().friendsShare == false and world.spf.whatsNew == true
    and world.questieGlobal.tutorialObjectiveTypeChosen == false and world.spoken.global.Welcomed == nil and account() == nil and LittleTurtleDB.chars["Aly-Realm"] == nil, "nothing while it is switched off")
  runTimers(); identical(shown, { ofaWelcome = 1, questieChooser = 1, traceConsent = 1, spokenWelcome = 1, spokenInvite = 1 }, "the addons ask as they do without LittleTurtle")

  -- Only while pending ------------------------------------------------------------------------------
  -- A player who had the addons before this feature, and has answered everything their own way:
  -- Questie's objectives, QuestieTrace allowed, OpenMap's "Classic" map and no sharing, and a
  -- music level of their own for fishing. Nothing they chose is changed, and nothing recorded
  -- for it. What is set are the settings nobody had been asked about: Spoken's invitation,
  -- Shortest Path's notice, the fishing levels, and Questie's tracker, which they had left on
  -- Questie's defaults.
  fresh(); LittleTurtleDB = copy(only); LittleTurtleDB.enabled.OtherAddons = false; login("Aly")
  questieChoose("questie"); QuestieTrace.settings.dataCollectionConsent = true; openTheMap(); openMapChoose(true); openTheMap(); openMapAnswer(false)
  ForeverFishing.db.soundFocusVolumes = { Sound_MusicVolume = 0.5 }
  login("Aly"); local answered = saved()   -- (a login with a later Shortest Path first, so that it has a version it has seen)
  assert(world.cvars.questPOI == "0" and world.questie.iconTheme == "questie" and map().icons == false)
  LittleTurtleDB.enabled.OtherAddons = nil   -- as saved by a version that had no such feature: it is on by default
  older()                                    -- (and no first-run rule: v1 or v2)
  openMapVersion = "v0.8.16"; answered.openmap.worldmap.newsSeen = "v0.8.16"   -- (and OpenMap was updated meanwhile: its news are kept quiet, without a word)
  local ownQuestie = copy(answered.questie); withTracker(answered.questie)
  login("Aly", { wait = false })
  identical(tracker(), trackerSet, "the tracker's values are there at PLAYER_LOGIN, before Questie draws it"); runTimers()
  identical(trackerShows, trackerSet, "an existing install: the tracker is drawn with them at this login"); assert(trackerUpdates == 0)
  identical(shown, { traceCollects = 1 }, "nothing asked; QuestieTrace collects, as the player allowed")
  local now = saved()
  for _, part in ipairs({ "ofa", "questie", "questieGlobal", "trace", "openmap", "poi" }) do identical(now[part], answered[part], "the player's own "..part) end
  assert(world.spoken.global.Welcomed == true and me.spoken.Contribute.HideFeedback == true and world.spf.whatsNew == false, "set: Spoken's invitation, Shortest Path's notice")
  identical(levels(), { Sound_MusicVolume = 0.5, Sound_AmbienceVolume = 0.2, Sound_DialogVolume = 0.2 }, "and the two levels that were not saved; the player's own stays")
  identical(account(), { ["sp.whatsNew"] = { was = true }, ["ff.Sound_AmbienceVolume"] = {}, ["ff.Sound_DialogVolume"] = {}, ["om.newsSeen"] = { was = "v0.8.15" },
    ["qtk.trackerFontSizeQuest"] = { was = 10 }, ["qtk.trackerFontSizeObjective"] = { was = 10 }, ["qtk.trackerFontSizeHeader"] = { was = 12 }, ["qtk.trackerQuestPadding"] = { was = 4 },
    ["qtk.trackerShowPlayButtons"] = { was = true }, ["qtk.trackerWidthRatio"] = { was = 0.20 }, ["qtk.trackerHeightRatio"] = { was = 0.50 } }, "only what was written is saved")
  identical(mine(), { ["sp.whatsNew"] = false, ["ff.Sound_AmbienceVolume"] = 0.2, ["ff.Sound_DialogVolume"] = 0.2, ["om.newsSeen"] = "v0.8.16",
    ["qtk.trackerFontSizeQuest"] = 12, ["qtk.trackerFontSizeObjective"] = 12, ["qtk.trackerFontSizeHeader"] = 14, ["qtk.trackerQuestPadding"] = 8, ["qtk.trackerShowPlayButtons"] = false, ["qtk.trackerWidthRatio"] = 0.16, ["qtk.trackerHeightRatio"] = 0.60 })
  identical(st("addons").backup, { ["spoken.HideFeedback"] = { was = false } })
  assert(chat[1]:find("Other addons' setup|r - set up for you: Questie, Spoken, Shortest Path and Forever Fishing.", 1, true) and not chat[1]:find("shares", 1, true), chat[1])
  -- its page lists what LittleTurtle did, and says nothing of a sharing that is off
  reads(helpPage("Other addons' setup"), {
    "Set for you in the other addons, so they don't ask:",
    "- OneForAll: news popup off",
    "- Questie: tracker text sized like the game's, no play buttons",
    "- OpenMap: what's new quiet",
    "- Spoken: feedback invitation hidden",
    "- Shortest Path: what's new off",
    "- Forever Fishing: music 50%, ambience 20%, dialogue 20% while fishing",
  }, "the page of a player who had answered already")
  -- /lt addons answers no question a second time: the player's answers stand. It does set the
  -- settings again, also the level the player had chosen, which is saved first.
  chat = {}; lt("addons")
  now = saved(); for _, part in ipairs({ "ofa", "questie", "questieGlobal", "trace", "openmap", "poi" }) do identical(now[part], answered[part], "after /lt addons, the player's own "..part) end
  identical(levels(), { Sound_MusicVolume = 0.2, Sound_AmbienceVolume = 0.2, Sound_DialogVolume = 0.2 }, "/lt addons sets the levels again"); assert(account()["ff.Sound_MusicVolume"].was == 0.5)
  assert(line():find("set up for you: Forever Fishing.", 1, true), line())
  -- and switching it off gives the level back
  lt("disable addons"); identical(levels(), { Sound_MusicVolume = 0.5 }, "the player's level again, the other two gone"); assert(world.spf.whatsNew == true and me.spoken.Contribute.HideFeedback == false)
  answered.openmap.worldmap.newsSeen = "v0.8.15"   -- (OpenMap's news are unseen again, as they were)
  answered.questie = ownQuestie                     -- (and Questie's tracker has Questie's sizes and its play buttons again)
  now = saved(); for _, part in ipairs({ "ofa", "questie", "questieGlobal", "trace", "openmap", "poi" }) do identical(now[part], answered[part], "after switching off, the player's own "..part) end

  -- Changed by the player afterwards ------------------------------------------------------------
  -- Sharing switched off in OpenMap's menu, Shortest Path's notice switched on again, a music
  -- level chosen in Forever Fishing: each is left at the next login, remembered as the player's,
  -- and named on the page by its addon. Nothing is said in chat.
  fresh(); LittleTurtleDB = copy(only); login("Aly")
  map().friendsShare = false; world.spf.whatsNew = true; levels().Sound_MusicVolume = 0.6; me.spoken.Contribute.HideFeedback = false
  logout(); login("Aly")
  assert(map().friendsShare == false and map().shareAsked == true and not openMapSends() and world.spf.whatsNew == true and levels().Sound_MusicVolume == 0.6 and #chat == 0, "left as the player has them")
  assert(me.spoken.Contribute.HideFeedback == false and st("addons").theirs["spoken.HideFeedback"] == true and shown.spokenInvite == 1, "Spoken's invitation too: the player wants it")
  assert(theirs()["om.friendsShare"] == true and theirs()["sp.whatsNew"] == true and mine()["om.friendsShare"] == nil and mine()["om.shareAsked"] == true, "and remembered as theirs")
  openTheMap(); assert(shown.openMapShare == nil, "OpenMap does not ask again: the question is answered")
  -- (a level is only looked at in the pass, which runs when something has changed: here it has not)
  assert(mine()["ff.Sound_MusicVolume"] == 0.2 and theirs()["ff.Sound_MusicVolume"] == nil)
  local page = helpPage("Other addons' setup")
  assert(page:find("\n- OpenMap: its own map style, what's new quiet\n", 1, true) and not page:find("shares your position", 1, true) and not page:find("Shortest Path: what's new off", 1, true), page)
  assert(page:find("\n\nLeft as you have it:\n- Your changes in OpenMap, Spoken, Shortest Path and Forever Fishing.", 1, true), page)
  assert(page:find("\n- Spoken: welcome skipped\n", 1, true), page)
  -- /lt addons: the settings again; the question the player answered their own way stays answered
  chat = {}; lt("addons")
  assert(map().friendsShare == false and world.spf.whatsNew == false and levels().Sound_MusicVolume == 0.2 and me.spoken.Contribute.HideFeedback == true, "/lt addons sets the notice, the level and the invitation, and does not switch the sharing on")
  assert(theirs()["om.friendsShare"] == true and theirs()["sp.whatsNew"] == nil and account()["sp.whatsNew"].was == true and account()["ff.Sound_MusicVolume"].was == nil, "the first backup stays")
  -- changed back by hand, a thing is LittleTurtle's again
  map().friendsShare = true; logout(); login("Aly"); assert(theirs() == nil and mine()["om.friendsShare"] == true and #chat == 0)

  -- Put back by the switch ----------------------------------------------------------------------
  -- Everything gets back what it held, nil included, where it still holds what LittleTurtle
  -- wrote. Questie has started by now: it is told to draw again, and no reload is wanted.
  fresh(); LittleTurtleDB = copy(only); login("Aly"); intro().close:Click(); chat = {}
  lt("disable addons")
  assert(world.ofa.welcomeSeen == nil and world.questieGlobal.tutorialObjectiveTypeChosen == false and world.questie.iconTheme == "questie" and world.questie.enableObjectives == true and world.cvars.questPOI == "1",
    "OneForAll's window is due again, Questie's chooser open again")
  assert(QuestieTrace.settings.dataCollectionConsent == nil and map().presetAsked == false and map().friendsShare == false and map().shareAsked == nil and not openMapSends(), "QuestieTrace and OpenMap not answered")
  assert(world.spoken.global.Welcomed == nil and me.spoken.Contribute.HideFeedback == false and world.spf.whatsNew == true and levels() == nil, "Spoken, Shortest Path and Forever Fishing as they were")
  assert(questieResets == 1 and questieThemes == 0 and ns.reloadNeeded == false, "Questie drew again, once, with its own function")
  identical(LittleTurtleDB.account, {}, "no backup and no ledger left"); assert(st("addons") == nil and status("addons") == "off")
  assert(#chat == 2 and chat[1]:find("Other addons' setup|r - the other addons have back what LittleTurtle had answered for you.", 1, true), table.concat(chat, " | "))
  -- the next login is a new player's again
  login("Aly"); identical(shown, { ofaWelcome = 1, questieChooser = 1, traceConsent = 1, spokenWelcome = 1, spokenInvite = 1 }, "and they ask again")
  openTheMap(); assert(shown.openMapPreset == 1, "OpenMap too, on its map")
  -- Switched on again in the middle of a session: what is still open is answered at once (the
  -- windows that are up stay up, and what the player clicks in them is theirs). Questie has
  -- started, so its own function applies the answer and draws; a fresh backup is taken.
  shown = {}; chat = {}; world.questieGlobal.tutorialObjectiveTypeChosen = false; world.ofa.welcomeSeen = nil; world.spoken.global.Welcomed = nil   -- (not answered in the meantime)
  lt("enable addons")
  assert(world.questie.iconTheme == "blizzard" and world.questie.enableObjectives == false and world.questieGlobal.tutorialObjectiveTypeChosen == true and questieThemes == 1 and questieResets == 0, "Questie's own function, once")
  identical(questieShows, { objectives = false, theme = "blizzard", poi = "1" }, "and it draws with the answer"); assert(ns.reloadNeeded == false)
  assert(world.ofa.welcomeSeen == "6.0.0" and map().presetAsked == true and openMapSends() and QuestieTrace.settings.dataCollectionConsent == false and levels().Sound_MusicVolume == 0.2)
  identical(account(), backup, "a fresh backup"); identical(mine(), written)
  -- Questie's function missing, or raising an error: the values are written all the same, and a reload is wanted
  for _, broken in ipairs({ "missing", "error" }) do
    fresh(); LittleTurtleDB = copy(only); LittleTurtleDB.enabled.OtherAddons = false; login("Aly")
    if broken == "missing" then questieUtils.ExecuteTheme, questieKept = nil, questieUtils.ExecuteTheme else questieThemeError = "questie changed" end
    lt("enable addons")
    assert(world.questie.iconTheme == "blizzard" and world.questie.enableObjectives == false and ns.reloadNeeded == true and #errors == 0, "Questie's function "..broken..": written, and a reload offered")
    lt("help"); assert(frames.LittleTurtleIntroReload and frames.LittleTurtleIntroReload._shown)
    if questieKept then questieUtils.ExecuteTheme, questieKept = questieKept, nil end
    questieResetError = "questie changed"; ns.reloadNeeded = false
    lt("disable addons"); assert(world.questie.iconTheme == "questie" and world.questie.enableObjectives == true and ns.reloadNeeded == true and #errors == 0, "the same when it is put back")
  end

  -- One answer goes back together or not at all. The player switched the sharing off: OpenMap's
  -- question stays answered when the feature goes, and is not asked again. The same for Questie
  -- after another theme was picked in its options.
  fresh(); LittleTurtleDB = copy(only); login("Aly")
  map().friendsShare = false; questieChoose("questie")
  lt("disable addons")
  assert(map().friendsShare == false and map().shareAsked == true, "the sharing answer stays the player's")
  assert(world.questieGlobal.tutorialObjectiveTypeChosen == true and world.questie.iconTheme == "questie" and world.questie.enableObjectives == true and world.cvars.questPOI == "0", "Questie stays as the player chose")
  assert(map().presetAsked == false and world.ofa.welcomeSeen == nil, "the answers that were not touched go back")
  identical(LittleTurtleDB.account, {}); login("Aly"); openTheMap(); openMapChoose(false); openTheMap(); assert(shown.questieChooser == nil and shown.openMapShare == nil, "neither asks again")
  -- Forever Fishing's levels are three settings: each goes back by itself
  fresh(); LittleTurtleDB = copy(only); login("Aly"); levels().Sound_AmbienceVolume = 0.7
  lt("disable addons"); identical(levels(), { Sound_AmbienceVolume = 0.7 }, "the level the player chose stays, the other two go")

  -- Switched off before the pass has run (a click in the options in the first seconds): what
  -- was answered at the load is put back all the same, because the character has its record
  fresh(); LittleTurtleDB = copy(only); login("Aly", { wait = false })
  assert(world.ofa.welcomeSeen == "6.0.0" and map().friendsShare == true and me.spoken.Contribute.HideFeedback == true)
  lt("disable addons")
  assert(world.ofa.welcomeSeen == nil and map().friendsShare == false and map().shareAsked == nil and map().presetAsked == false and me.spoken.Contribute.HideFeedback == false
    and world.spoken.global.Welcomed == nil and world.spf.whatsNew == true and world.questie.iconTheme == "questie" and QuestieTrace.settings.dataCollectionConsent == nil, "everything back")
  identical(LittleTurtleDB.account, {}); assert(st("addons") == nil)
  -- OneForAll's own news function is back at once, and the news it had asked for show: the feature is off
  assert(OneForAll.ShowNews == ofaOwnNews); runTimers(); assert(st("addons") == nil and levels() == nil and shown.ofaNews == 1, "and the pass leaves it alone")
  -- the same without Spoken, where nothing of the character's is set at the login: the record is made for the account's answers
  local noSpoken = copy(everyAddon); noSpoken.Spoken = nil
  fresh(noSpoken); LittleTurtleDB = copy(only); login("Aly", { wait = false })
  assert(st("addons") ~= nil and st("addons").status == nil and next(st("addons").backup) == nil and world.ofa.welcomeSeen == "6.0.0")
  lt("disable addons"); assert(world.ofa.welcomeSeen == nil and map().friendsShare == false and st("addons") == nil, "put back without Spoken too"); identical(LittleTurtleDB.account, {})
  -- an addon that is gone when the feature is switched off: its things wait for it, the rest go back
  fresh(); LittleTurtleDB = copy(only); login("Aly"); world.addons.OpenMap = nil; login("Aly"); chat = {}
  lt("disable addons")
  assert(said("couldn't put back what was there before: these could not be set back: OpenMap's map question (it is not loaded), OpenMap's sharing question (it is not loaded)"), table.concat(chat, " | "))
  assert(status("addons") == "failed" and world.ofa.welcomeSeen == nil and account()["om.friendsShare"].was == false and account()["ofa.welcomeSeen"] == nil and mine()["om.friendsShare"] == true, "OpenMap's backup stays")
  world.addons.OpenMap = true; login("Aly"); assert(map().friendsShare == true, "(nothing by itself while it is off)")
  lt("restore addons"); assert(map().friendsShare == false and map().presetAsked == false and st("addons") == nil, "and /lt restore addons finishes it"); identical(LittleTurtleDB.account, {})
  -- in combat a switch waits, like every feature's
  fresh(); LittleTurtleDB = copy(only); login("Aly"); combat = true; chat = {}
  lt("disable addons"); assert(map().friendsShare == true and status("addons") == "waiting" and said("combat"))
  combat = false; fire("PLAYER_REGEN_ENABLED"); assert(map().friendsShare == false and st("addons") == nil)

  -- Questie, when its answer can't be given at the login --------------------------------------
  -- Switched on while Questie is still starting: half of it has read the old settings, so
  -- nothing of Questie's is written. Its chooser comes up, the page says that the answer
  -- follows, and the next login gives it before Questie starts.
  fresh(); LittleTurtleDB = copy(only); LittleTurtleDB.enabled.OtherAddons = false; login("Aly", { wait = false })
  assert(Questie.started == false); lt("enable addons")
  assert(world.questieGlobal.tutorialObjectiveTypeChosen == false and world.questie.iconTheme == "questie" and world.questie.enableObjectives == true and questieThemes == 0, "Questie is left alone while it starts")
  assert(world.ofa.welcomeSeen == "6.0.0" and map().friendsShare == true and world.spoken.global.Welcomed == true, "the others are answered")
  assert(helpPage("Other addons' setup"):find("\n\nFollows at your next login:\n- Questie's objective question", 1, true) and not helpPage("Other addons' setup"):find("Blizzard objectives", 1, true), helpPage("Other addons' setup"))
  -- Its tracker is another matter: the values are only read when the tracker is drawn, so they
  -- are written at once, and Questie is not called while it starts. It draws with them when it gets there.
  identical(tracker(), trackerSet, "the tracker's values are written while Questie starts"); assert(trackerUpdates == 0 and trackerShows == nil and ns.reloadNeeded == false, "and Questie is not called")
  assert(helpPage("Other addons' setup"):find("\n- Questie: tracker text sized like the game's, no play buttons\n", 1, true), helpPage("Other addons' setup"))
  intro().close:Click(); runTimers(); assert(shown.questieChooser == 1, "its chooser comes up, this once")
  identical(trackerShows, trackerSet, "the tracker's first draw has them"); assert(trackerUpdates == 0 and not trackerEarly)
  login("Aly"); assert(shown.questieChooser == nil and world.questie.iconTheme == "blizzard" and world.questie.enableObjectives == false and account()["q.iconTheme"].was == "questie", "the next login answers it")
  assert(helpPage("Other addons' setup"):find("\n- Questie: Blizzard objectives, tracker text sized like the game's, no play buttons\n", 1, true) and not helpPage("Other addons' setup"):find("Follows", 1, true))
  -- A login in combat with the game's own objectives switched off: that setting is not changed
  -- in combat, and an answer is not given by half. Questie asks; the other answers are tables
  -- only, and are given.
  fresh(); LittleTurtleDB = copy(only); world.cvars.questPOI = "0"; login("Aly", { combat = true })
  assert(world.cvars.questPOI == "0" and world.questieGlobal.tutorialObjectiveTypeChosen == false and world.questie.iconTheme == "questie" and shown.questieChooser == 1, "nothing of Questie's in combat")
  assert(world.ofa.welcomeSeen == "6.0.0" and map().friendsShare == true and world.spoken.global.Welcomed == true and shown.ofaWelcome == nil and shown.spokenWelcome == nil, "the rest is answered at the load")
  -- out of combat the setting is set with the answer, and saved first
  fresh(); LittleTurtleDB = copy(only); world.cvars.questPOI = "0"; login("Aly")
  assert(world.cvars.questPOI == "1" and account()["q.questPOI"].was == "0" and mine()["q.questPOI"] == "1" and shown.questieChooser == nil, "the game's objectives switched on with the answer")
  lt("disable addons"); assert(world.cvars.questPOI == "0", "and off again with the switch")
  -- a client without the game's own quest objectives: Questie never asks there, and nothing is answered
  fresh(); LittleTurtleDB = copy(only); world.cvars.questPOI = nil; login("Aly")
  assert(shown.questieChooser == nil and world.questieGlobal.tutorialObjectiveTypeChosen == false and world.questie.iconTheme == "questie" and account()["q.chosen"] == nil)

  -- Forever Fishing's levels --------------------------------------------------------------------
  -- 20%, or the player's own level where that is lower: nobody's music gets louder while fishing
  fresh(); LittleTurtleDB = copy(only); world.cvars.Sound_MusicVolume, world.cvars.Sound_AmbienceVolume = "0.1", "0.15000000596046"; login("Aly")
  identical(levels(), { Sound_MusicVolume = 0.1, Sound_AmbienceVolume = 0.15, Sound_DialogVolume = 0.2 }, "the lower of the two, in whole percent")
  assert(levels().Sound_MasterVolume == nil and levels().Sound_SFXVolume == nil, "the master volume and the effects are not written")
  ffOpenBar(); assert(world.cvars.Sound_MusicVolume == "0.1" and world.cvars.Sound_AmbienceVolume == "0.15000000596046" and world.cvars.Sound_DialogVolume == "0.2", "nothing is louder while fishing"); ffCloseBar()
  assert(helpPage("Other addons' setup"):find("\n- Forever Fishing: music 10%, ambience 15%, dialogue 20% while fishing\n", 1, true), helpPage("Other addons' setup"))
  -- music switched off altogether stays off; a level between two percent is rounded down, never up
  fresh(); LittleTurtleDB = copy(only); world.cvars.Sound_MusicVolume, world.cvars.Sound_AmbienceVolume = "0", "0.146"; login("Aly")
  assert(levels().Sound_MusicVolume == 0 and levels().Sound_AmbienceVolume == 0.14 and levels().Sound_DialogVolume == 0.2)
  -- With its fishing bar open at the login (a pole equipped), the game's variables hold Forever
  -- Fishing's own mix: the player's levels are in its record of what to put back.
  fresh(); LittleTurtleDB = copy(only); world.cvars.Sound_MusicVolume = "0.1"; login("Aly", { fishing = true, wait = false })
  assert(world.cvars.Sound_MusicVolume == "0" and world.cvars.Sound_DialogVolume == "0" and ForeverFishing.db.soundRestore.Sound_MusicVolume.old == "0.1", "its mix is in force")
  runTimers(); identical(levels(), { Sound_MusicVolume = 0.1, Sound_AmbienceVolume = 0.2, Sound_DialogVolume = 0.2 }, "from its record, not from the muted variables")
  ffCloseBar(); ffOpenBar(); assert(world.cvars.Sound_MusicVolume == "0.1" and world.cvars.Sound_DialogVolume == "0.2", "from the next time the bar opens"); ffCloseBar()
  -- Where its record does not have a channel's level, that channel waits: for a login that
  -- finds the mix released. Nothing is guessed from a muted variable.
  fresh(); LittleTurtleDB = copy(only)
  local realOpen = ffOpenBar
  ffOpenBar = function()   -- (its record of the music is in a form LittleTurtle can't read)
    realOpen(); local entry = ForeverFishing.db.soundRestore.Sound_MusicVolume
    entry.old, entry.hidden = nil, entry.old
  end
  login("Aly", { fishing = true })
  identical(levels(), { Sound_AmbienceVolume = 0.2, Sound_DialogVolume = 0.2 }, "the channel whose level can't be told is not written"); assert(account()["ff.Sound_MusicVolume"] == nil)
  assert(helpPage("Other addons' setup"):find("\n\nFollows at your next login:\n- Forever Fishing's sound levels", 1, true), helpPage("Other addons' setup"))
  intro().close:Click(); logout(); login("Aly", { fishing = true }); assert(levels().Sound_MusicVolume == nil and #chat == 0, "still fishing at the next login: still waiting, and not a word")
  ffOpenBar = realOpen
  logout(); login("Aly"); assert(levels().Sound_MusicVolume == 0.2 and line():find("brought up to date: Other addons' setup.", 1, true), "the first login that finds the mix released writes it: "..line())
  logout(); login("Aly"); assert(#chat == 0)
  -- Its author changes the format of its settings, and its reset drops the levels: LittleTurtle
  -- set them, now they are gone, so they are written again, with one line in chat
  fresh(); LittleTurtleDB = copy(only); login("Aly"); logout(); ffSchema = 7
  login("Aly", { wait = false }); assert(ForeverFishing.db.soundFocusVolumes == nil and ForeverFishing.db.uiSchemaVersion == 7, "its reset")
  runTimers(); identical(levels(), { Sound_MusicVolume = 0.2, Sound_AmbienceVolume = 0.2, Sound_DialogVolume = 0.2 }, "written again")
  assert(line():find("brought up to date: Other addons' setup.", 1, true) and not intro(), line()); identical(account(), backup, "the first backup stands")
  logout(); login("Aly"); assert(#chat == 0, "once")
  -- a level the player chose is not a reset: left, at whatever login looks at it
  levels().Sound_DialogVolume = 0.9; logout(); ffSchema = 8; login("Aly")
  identical(levels(), { Sound_MusicVolume = 0.2, Sound_AmbienceVolume = 0.2, Sound_DialogVolume = 0.2 }, "(its reset took the player's level too: nothing is saved, so 20% again)")
  levels().Sound_DialogVolume = 0.9; levels().Sound_MusicVolume = nil; logout(); login("Aly")
  identical(levels(), { Sound_MusicVolume = 0.2, Sound_AmbienceVolume = 0.2, Sound_DialogVolume = 0.9 }, "one level gone, one chosen: the first is written, the second left")
  assert(theirs()["ff.Sound_DialogVolume"] == true and line():find("brought up to date: Other addons' setup.", 1, true))
  -- once the levels are there, a login with the fishing bar open is like any other: the feature
  -- is not looked at again for it
  fresh(); LittleTurtleDB = copy(only); login("Aly"); local around = st("addons").around; logout()
  login("Aly", { fishing = true }); assert(st("addons").around == around and #chat == 0 and world.cvars.Sound_MusicVolume == "0.2"); ffCloseBar()
  -- Never before the pass: a saved table made at the load would look like an old save to
  -- Forever Fishing, and its reset would drop the levels at once
  fresh(); LittleTurtleDB = copy(only); login("Aly", { world = false, wait = false })
  assert(ForeverFishingDB.soundFocusVolumes == nil and next(ForeverFishingDB) ~= nil and ForeverFishing.db.uiSchemaVersion == 6, "nothing of LittleTurtle's in it at the load")
  -- its settings not built yet when the pass runs (no login of its own): nothing is written into them
  fresh(); LittleTurtleDB = copy(only); promptsTweak = function(when) if when == "early" then ForeverFishing = { db = nil } end end
  local realPrompts = promptsLogin
  promptsLogin = function(o) local ff = ForeverFishing ForeverFishing = nil realPrompts(o) ForeverFishing = ff end
  login("Aly"); promptsLogin = realPrompts
  assert(ForeverFishingDB == nil and account()["ff.Sound_MusicVolume"] == nil and #errors == 0)
  assert(helpPage("Other addons' setup"):find("\n\nNot set:\n- Forever Fishing's sound levels: not in this version of it.", 1, true), helpPage("Other addons' setup"))

  -- Questie's tracker ---------------------------------------------------------------------------
  -- The owner (2026-12-01): "can we make the sizing more like the default tracker?", and of the
  -- play button before each quest: "i want that spoken button on the quests gone". Seven values
  -- of Questie's profile by now, as settings. (A new install, an account v2 set up, a player with
  -- answers of their own and Questie still starting are above.)
  identical(ns.otherAddons.questieTracker, { trackerFontSizeQuest = 12, trackerFontSizeObjective = 12, trackerFontSizeHeader = 14, trackerQuestPadding = 8, trackerShowPlayButtons = false, trackerWidthRatio = 0.16, trackerHeightRatio = 0.60 }, "the seven values, and no other")
  local function qtk(short) return "qtk."..trackerKeys[short] end
  local function trackerLine() return helpPage("Other addons' setup"):match("\n(%- Questie:[^\n]*)\n") end
  -- An install of the beta (v3-beta1 had the feature, without this): its record exists. The
  -- next login writes the values at PLAYER_LOGIN, Questie draws its tracker with them, and the
  -- pass says its one line. No command, no help window, once.
  local function beta(ns) ns.otherAddons.questieTracker = nil end
  fresh(); LittleTurtleDB = copy(only); older("Aly"); newVersion = beta; login("Aly"); intro().close:Click(); logout()
  identical(tracker(), trackerOwn, "(the beta set nothing of the tracker's)"); assert(account()[qtk("quest")] == nil and st("addons").status == "applied" and trackerLine() == "- Questie: Blizzard objectives")
  local betaRecord = plain(LittleTurtleDB)
  newVersion = nil; login("Aly", { wait = false })
  identical(tracker(), trackerSet, "a beta record: written at PLAYER_LOGIN"); assert(trackerShows == nil and #chat == 0)
  runTimers(); identical(trackerShows, trackerSet, "and the tracker is first drawn with them"); assert(trackerUpdates == 0 and #errors == 0)
  assert(line():find("brought up to date: Other addons' setup. /lt help shows the details.", 1, true) and not intro(), "one line, the help window shut: "..line())
  for short in pairs(trackerKeys) do assert(account()[qtk(short)].was == trackerOwn[short] and mine()[qtk(short)] == trackerSet[short], short.." saved first, and in the ledger") end
  assert(trackerLine() == "- Questie: Blizzard objectives, tracker text sized like the game's, no play buttons", trackerLine())
  logout(); login("Aly"); assert(#chat == 0 and trackerUpdates == 0, "once")
  -- the beta's second character, logging in first with this version: the same, once for the account
  LittleTurtleDB = copy(betaRecord); for short, name in pairs(trackerKeys) do world.questie[name] = trackerOwn[short] end
  login("Bo"); identical(trackerShows, trackerSet); assert(chat[1]:find("set up for you: Questie and Spoken.", 1, true), chat[1])
  login("Aly"); assert(#chat == 0 and mine()[qtk("header")] == 14, "the first character has nothing left to do, and says nothing")
  -- a beta player who had sized the tracker themselves and switched the buttons off: nothing is
  -- written, nothing recorded, nothing said
  LittleTurtleDB = copy(betaRecord); local own = { quest = 16, objective = 14, header = 18, padding = 2, play = false, width = 0.30, height = 0.80 }
  for short, name in pairs(trackerKeys) do world.questie[name] = own[short] end
  login("Aly"); identical(tracker(), own, "the player's own sizes stay"); assert(#chat == 0 and account()[qtk("quest")] == nil and mine()[qtk("play")] == nil and (theirs() or {})[qtk("quest")] == nil)
  assert(trackerLine() == "- Questie: Blizzard objectives", "and the page does not claim them: "..tostring(trackerLine()))
  -- one size chosen before LittleTurtle, on a first run: it is saved and set like the others
  -- (the owner, 2026-12-02), and the switch gives it back
  fresh(); LittleTurtleDB = copy(only); promptsTweak = function(when) if when == "early" then world.questie.trackerFontSizeQuest = 14 end end
  login("Aly"); identical(tracker(), trackerSet, "a first run sets every size"); assert(account()[qtk("quest")].was == 14 and mine()[qtk("quest")] == 12 and account()[qtk("objective")].was == 10)
  lt("disable addons"); identical(tracker(), { quest = 14, objective = 10, header = 12, padding = 4, play = true, width = 0.20, height = 0.50 }, "and the switch gives back the player's size with the rest")
  -- the same on an account an earlier version set up: that one is left, the others are set
  fresh(); LittleTurtleDB = copy(only); older("Aly"); promptsTweak = function(when) if when == "early" then world.questie.trackerFontSizeQuest = 14 end end
  login("Aly"); identical(tracker(), { quest = 14, objective = 12, header = 14, padding = 8, play = false, width = 0.16, height = 0.60 }); assert(account()[qtk("quest")] == nil and mine()[qtk("quest")] == nil and account()[qtk("objective")].was == 10)
  lt("disable addons"); identical(tracker(), { quest = 14, objective = 10, header = 12, padding = 4, play = true, width = 0.20, height = 0.50 }, "and the switch gives back what it wrote, no more")

  -- Changed by the player afterwards: a size, and the play buttons back on. Left at the next
  -- login, remembered as theirs, the page names Questie. Also when the change is back to
  -- Questie's own default: it was LittleTurtle's value, so that is a choice.
  fresh(); LittleTurtleDB = copy(only); login("Aly")
  world.questie.trackerFontSizeQuest = 10; world.questie.trackerFontSizeHeader = 20; world.questie.trackerShowPlayButtons = true
  logout(); login("Aly")
  identical(tracker(), { quest = 10, objective = 12, header = 20, padding = 8, play = true, width = 0.16, height = 0.60 }, "left as the player has it"); assert(#chat == 0 and trackerUpdates == 0)
  assert(theirs()[qtk("quest")] == true and theirs()[qtk("header")] == true and theirs()[qtk("play")] == true and mine()[qtk("quest")] == nil and mine()[qtk("objective")] == 12 and account()[qtk("quest")].was == 10)
  assert(trackerLine() == "- Questie: Blizzard objectives" and helpPage("Other addons' setup"):find("\n\nLeft as you have it:\n- Your changes in Questie.", 1, true), helpPage("Other addons' setup"))
  logout(); login("Aly"); assert(world.questie.trackerFontSizeQuest == 10 and #chat == 0, "and at every later login")
  -- /lt addons sets them again, over the player's; the first backup stays; Questie has started,
  -- so it is told through its own function and draws
  chat = {}; lt("addons")
  identical(tracker(), trackerSet, "/lt addons sets the tracker again"); identical(trackerShows, trackerSet, "and Questie has drawn it")
  assert(trackerUpdates == 2 and theirs() == nil and account()[qtk("quest")].was == 10 and account()[qtk("header")].was == 12 and account()[qtk("play")].was == true and ns.reloadNeeded == false, "the first backup stays")
  assert(line():find("set up for you: Questie.", 1, true), line())
  -- the play buttons alone switched back on: the sizes are still LittleTurtle's, and said so
  world.questie.trackerShowPlayButtons = true; logout(); login("Aly")
  assert(trackerLine() == "- Questie: Blizzard objectives, tracker text sized like the game's", tostring(trackerLine()))
  -- The switch: each value goes back by itself, where it still holds what LittleTurtle wrote.
  -- The buttons are the player's and stay; so does a size they change now.
  world.questie.trackerQuestPadding = 6
  lt("disable addons")
  identical(tracker(), { quest = 10, objective = 10, header = 12, padding = 6, play = true, width = 0.20, height = 0.50 }, "the sizes back, the player's padding left"); identical(trackerShows, tracker(), "and Questie drew it")
  assert(trackerUpdates == 1 and ns.reloadNeeded == false and account() == nil and mine() == nil and #errors == 0, "one call, for the sizes; nothing left behind")
  -- untouched, everything goes back and the tracker is Questie's own again (the switch on a new install is above)
  fresh(); LittleTurtleDB = copy(only); login("Aly"); lt("disable addons")
  identical(tracker(), trackerOwn); identical(trackerShows, trackerOwn, "Questie's own tracker again"); assert(trackerUpdates == 2 and not trackerInCombat and not trackerEarly)
  -- switched on in the middle of a session: written, and Questie told
  lt("enable addons"); identical(tracker(), trackerSet); identical(trackerShows, trackerSet, "switched on in mid-session: drawn at once"); assert(trackerUpdates == 4 and ns.reloadNeeded == false)

  -- Questie's function missing, raising an error, or its loader failing: the values are written
  -- and put back all the same, no error reaches the game, and no reload is wanted. Questie reads
  -- them the next time it draws its tracker, so the page says what it says otherwise.
  for _, broken in ipairs({ "missing", "error", "loader" }) do
    fresh(); LittleTurtleDB = copy(only); LittleTurtleDB.enabled.OtherAddons = false; older("Aly"); login("Aly")
    questieChoose("questie")   -- (its chooser answered by the player, on an account from before the first-run rule: only the tracker is LittleTurtle's here)
    local kept = questieTracker.Update
    if broken == "missing" then questieTracker.Update = nil elseif broken == "error" then trackerError = "questie changed"
    else QuestieLoader.ImportModule = function() error("questie changed") end end
    lt("enable addons")
    identical(tracker(), trackerSet, "Questie's tracker function "..broken..": written"); identical(trackerShows, trackerOwn, "(not drawn yet)")
    assert(#errors == 0 and ns.reloadNeeded == false and trackerUpdates == (broken == "error" and 2 or 0), "no error, no reload: "..broken)
    assert(trackerLine():find("tracker text sized like the game's, no play buttons", 1, true) and not helpPage("Other addons' setup"):find("Not set", 1, true), helpPage("Other addons' setup"))
    lt("disable addons"); identical(tracker(), trackerOwn, "and put back: "..broken); assert(#errors == 0 and ns.reloadNeeded == false and account() == nil)
    questieTracker.Update = kept
  end
  -- Not in combat, and not before Questie has started: Questie's function would do nothing
  -- then. (A switch waits for combat to end, like every feature's; this is a login in combat
  -- on a Questie that says it has started.)
  fresh(); LittleTurtleDB = copy(only); promptsTweak = function(when) if when == "early" then Questie.started = true end end
  login("Aly", { combat = true, ltFirst = true, wait = false })
  identical(tracker(), trackerSet, "written in combat: a table of Questie's, not a game setting"); assert(trackerUpdates == 0 and not trackerInCombat, "Questie is not called in combat")
  fresh(); LittleTurtleDB = copy(only); login("Aly", { combat = true }); identical(trackerShows, trackerSet, "a login in combat: drawn with them all the same"); assert(trackerUpdates == 0)
  combat = false; fire("PLAYER_REGEN_ENABLED"); runTimers(); assert(trackerUpdates == 0 and st("addons").status == "applied" and #errors == 0)
  fresh(); LittleTurtleDB = copy(only); login("Aly"); combat = true; lt("addons"); assert(trackerUpdates == 0 and not trackerInCombat); combat = false

  -- Questie not there: nothing of it, no error. Arriving later, its tracker is set at that login.
  local noQuestie = copy(everyAddon); noQuestie.Questie = nil
  fresh(noQuestie); LittleTurtleDB = copy(only); login("Aly"); intro().close:Click()
  assert(world.questie == nil and account()[qtk("quest")] == nil and mine()[qtk("quest")] == nil and #errors == 0 and trackerLine() == nil and not helpPage("Other addons' setup"):find("Questie's", 1, true))
  logout(); world.addons.Questie = true; login("Aly")
  identical(trackerShows, trackerSet, "Questie installed later: its tracker at the next login"); assert(line():find("brought up to date: Other addons' setup.", 1, true), line())
  -- gone when the feature is switched off: its values wait for it
  world.addons.Questie = nil; login("Aly"); chat = {}; lt("disable addons")
  assert(said("Questie's tracker text (it is not loaded)") and said("Questie's play buttons (it is not loaded)") and account()[qtk("quest")].was == 10 and world.questie.trackerFontSizeQuest == 12, table.concat(chat, " | "))
  world.addons.Questie = true; login("Aly"); lt("restore addons"); identical(tracker(), trackerOwn, "and go back once it is there"); identical(LittleTurtleDB.account, {})
  -- a Questie without one of the values: that one is not written, the rest is
  fresh(); LittleTurtleDB = copy(only); promptsTweak = function(when) if when == "early" then world.questie.trackerQuestPadding, world.questie.trackerShowPlayButtons = nil, nil end end
  login("Aly"); assert(world.questie.trackerQuestPadding == nil and world.questie.trackerShowPlayButtons == nil and account()[qtk("padding")] == nil and mine()[qtk("play")] == nil and #errors == 0, "a setting Questie does not have is not made")
  assert(world.questie.trackerFontSizeQuest == 12 and trackerLine() == "- Questie: Blizzard objectives, tracker text sized like the game's", tostring(trackerLine()))
  lt("addons"); assert(world.questie.trackerQuestPadding == nil and world.questie.trackerShowPlayButtons == nil and account()[qtk("padding")] == nil and mine()[qtk("play")] == nil, "nor by /lt addons")
  -- a value of another kind (a later Questie): not Questie's default, so not LittleTurtle's to set
  fresh(); LittleTurtleDB = copy(only); promptsTweak = function(when) if when == "early" then world.questie.trackerFontSizeHeader = "large" end end
  login("Aly"); assert(world.questie.trackerFontSizeHeader == "large" and account()[qtk("header")] == nil and world.questie.trackerFontSizeQuest == 12 and #errors == 0)

  -- A later version of LittleTurtle: another header size, and the play buttons left to the
  -- player. The size follows, the buttons get back what they were; a size the player chose stays.
  local function resized(ns) ns.otherAddons.questieTracker.trackerFontSizeHeader = 13; ns.otherAddons.questieTracker.trackerShowPlayButtons = nil end
  fresh(); LittleTurtleDB = copy(only); login("Aly"); world.questie.trackerFontSizeObjective = 11; logout(); newVersion = resized; login("Aly")
  identical(trackerShows, { quest = 12, objective = 11, header = 13, padding = 8, play = true, width = 0.16, height = 0.60 }, "a later version: followed, given back, and the player's left")
  assert(account()[qtk("play")] == nil and mine()[qtk("play")] == nil and mine()[qtk("header")] == 13 and account()[qtk("header")].was == 12 and theirs()[qtk("objective")] == true and trackerUpdates == 0)
  assert(line():find("brought up to date: Other addons' setup.", 1, true), line()); newVersion = nil

  -- The width, added after v3-beta2 (which set the four sizes and the play buttons): a setting
  -- added to a group that an install already has. Its id is new, so nothing has claimed it: the
  -- next login writes it at PLAYER_LOGIN, before Questie draws, with no command. What it held
  -- is saved, the ledger has it, the pass says its one line, once. The manual size is not touched.
  -- (v3-beta2's data had neither the width nor the height; the height came after v3-beta3 and is tested below)
  local function beta2(ns) ns.otherAddons.questieTracker.trackerWidthRatio = nil; ns.otherAddons.questieTracker.trackerHeightRatio = nil end
  fresh(); LittleTurtleDB = copy(only); older("Aly"); newVersion = beta2; login("Aly"); intro().close:Click(); logout()
  local narrow = copy(trackerSet); narrow.width = 0.20; narrow.height = 0.50
  identical(tracker(), narrow, "(v3-beta2 set the sizes and left the width)"); assert(account()[qtk("width")] == nil and mine()[qtk("width")] == nil and mine()[qtk("quest")] == 12 and st("addons").status == "applied")
  local beta2Record, beta2Questie = plain(LittleTurtleDB), copy(world.questie)
  newVersion = nil; login("Aly", { wait = false })
  identical(tracker(), trackerSet, "a v3-beta2 record: the width written at PLAYER_LOGIN"); assert(trackerShows == nil and #chat == 0)
  runTimers(); identical(trackerShows, trackerSet, "and the tracker is first drawn with it"); assert(trackerUpdates == 0 and #errors == 0)
  assert(line():find("brought up to date: Other addons' setup. /lt help shows the details.", 1, true) and not intro(), "one line, the help window shut: "..line())
  assert(account()[qtk("width")].was == 0.20 and mine()[qtk("width")] == 0.16 and account()[qtk("quest")].was == 10 and theirs() == nil, "saved first, in the ledger, the sizes' backups as they were")
  assert(world.questie.TrackerWidth == 0 and world.questie.TrackerHeight == 0 and account()[qtk("height")].was == 0.50 and mine()[qtk("height")] == 0.60, "the manual size is left; the height, which v3-beta2 did not have either, came with it")
  assert(trackerLine() == "- Questie: Blizzard objectives, tracker text sized like the game's, no play buttons", trackerLine())
  logout(); login("Aly"); assert(#chat == 0 and trackerUpdates == 0 and world.questie.trackerWidthRatio == 0.16, "once")
  -- a tracker the player has sized by hand: the ratio is still written, the size is still theirs
  LittleTurtleDB = copy(beta2Record); world.questie = copy(beta2Questie); world.questie.TrackerWidth, world.questie.TrackerHeight = 300, 400
  login("Aly"); assert(world.questie.trackerWidthRatio == 0.16 and world.questie.TrackerWidth == 300 and world.questie.TrackerHeight == 400, "TrackerWidth and TrackerHeight are never written")
  lt("addons"); assert(world.questie.trackerWidthRatio == 0.16 and world.questie.TrackerWidth == 300 and world.questie.TrackerHeight == 400, "nor by /lt addons")
  -- a v3-beta2 player who had chosen a width (and a height): left, nothing recorded, nothing said
  LittleTurtleDB = copy(beta2Record); world.questie = copy(beta2Questie); world.questie.trackerWidthRatio = 0.30; world.questie.trackerHeightRatio = 0.80
  login("Aly"); assert(world.questie.trackerWidthRatio == 0.30 and #chat == 0 and account()[qtk("width")] == nil and mine()[qtk("width")] == nil and (theirs() or {})[qtk("width")] == nil, "the player's own width stays")
  assert(trackerLine() == "- Questie: Blizzard objectives, tracker text sized like the game's, no play buttons", "the sizes are still LittleTurtle's: "..tostring(trackerLine()))
  -- /lt addons sets it over the player's own, and Questie draws; the switch gives the 0.30 back
  lt("addons"); assert(world.questie.trackerWidthRatio == 0.16 and trackerShows.width == 0.16 and account()[qtk("width")].was == 0.30)
  lt("disable addons"); assert(world.questie.trackerWidthRatio == 0.30 and trackerShows.width == 0.30 and world.questie.TrackerWidth == 0 and account() == nil and #errors == 0, "nor does the switch touch the manual size")
  -- changed by the player afterwards, also back to Questie's own 0.20: left at every later login
  fresh(); LittleTurtleDB = copy(only); login("Aly"); world.questie.trackerWidthRatio = 0.20; logout(); login("Aly")
  assert(world.questie.trackerWidthRatio == 0.20 and #chat == 0 and theirs()[qtk("width")] == true and world.questie.trackerFontSizeQuest == 12, "their choice, the sizes untouched")
  logout(); login("Aly"); assert(world.questie.trackerWidthRatio == 0.20 and #chat == 0)

  -- The height, added after v3-beta3 (which set the four sizes, the play buttons and the
  -- width): the same again, one setting later. The owner: "width looks good! lets make the
  -- height similar too". Its id is new, so the next login writes it at PLAYER_LOGIN, before
  -- Questie draws, with no command. Saved first, in the ledger, one line, once. The width and
  -- the sizes keep their backups; the manual size is not touched.
  local function beta3(ns) ns.otherAddons.questieTracker.trackerHeightRatio = nil end
  fresh(); LittleTurtleDB = copy(only); older("Aly"); newVersion = beta3; login("Aly"); intro().close:Click(); logout()
  local short = copy(trackerSet); short.height = 0.50
  identical(tracker(), short, "(v3-beta3 set the sizes and the width, and left the height)"); assert(account()[qtk("height")] == nil and mine()[qtk("height")] == nil and mine()[qtk("width")] == 0.16 and st("addons").status == "applied")
  local beta3Record, beta3Questie = plain(LittleTurtleDB), copy(world.questie)
  newVersion = nil; login("Aly", { wait = false })
  identical(tracker(), trackerSet, "a v3-beta3 record: the height written at PLAYER_LOGIN"); assert(trackerShows == nil and #chat == 0)
  runTimers(); identical(trackerShows, trackerSet, "and the tracker is first drawn with it"); assert(trackerUpdates == 0 and #errors == 0)
  assert(line():find("brought up to date: Other addons' setup. /lt help shows the details.", 1, true) and not intro(), "one line, the help window shut: "..line())
  assert(account()[qtk("height")].was == 0.50 and mine()[qtk("height")] == 0.60 and account()[qtk("width")].was == 0.20 and mine()[qtk("width")] == 0.16 and account()[qtk("quest")].was == 10 and theirs() == nil, "saved first, in the ledger, the other backups as they were")
  assert(world.questie.TrackerWidth == 0 and world.questie.TrackerHeight == 0, "the manual size is left")
  assert(trackerLine() == "- Questie: Blizzard objectives, tracker text sized like the game's, no play buttons", trackerLine())
  logout(); login("Aly"); assert(#chat == 0 and trackerUpdates == 0 and world.questie.trackerHeightRatio == 0.60, "once")
  -- its second character: nothing left to do, nothing said
  login("Bea"); assert(world.questie.trackerHeightRatio == 0.60 and mine()[qtk("height")] == 0.60 and account()[qtk("height")].was == 0.50 and trackerUpdates == 0 and #errors == 0, "the account's, so the next character finds it done")
  -- a tracker the player has sized by hand: the ratio is still written, the size is still theirs
  LittleTurtleDB = copy(beta3Record); world.questie = copy(beta3Questie); world.questie.TrackerWidth, world.questie.TrackerHeight = 300, 400
  login("Aly"); assert(world.questie.trackerHeightRatio == 0.60 and world.questie.TrackerWidth == 300 and world.questie.TrackerHeight == 400, "TrackerWidth and TrackerHeight are never written")
  lt("addons"); assert(world.questie.trackerHeightRatio == 0.60 and world.questie.TrackerWidth == 300 and world.questie.TrackerHeight == 400, "nor by /lt addons")
  -- a v3-beta3 player who had chosen a height: left, nothing recorded, nothing said
  LittleTurtleDB = copy(beta3Record); world.questie = copy(beta3Questie); world.questie.trackerHeightRatio = 0.80
  login("Aly"); assert(world.questie.trackerHeightRatio == 0.80 and #chat == 0 and account()[qtk("height")] == nil and mine()[qtk("height")] == nil and (theirs() or {})[qtk("height")] == nil, "the player's own height stays")
  assert(world.questie.trackerWidthRatio == 0.16 and mine()[qtk("width")] == 0.16 and trackerLine() == "- Questie: Blizzard objectives, tracker text sized like the game's, no play buttons", "the rest is still LittleTurtle's: "..tostring(trackerLine()))
  -- /lt addons sets it over the player's own, and Questie draws; the switch gives the 0.80 back
  lt("addons"); assert(world.questie.trackerHeightRatio == 0.60 and trackerShows.height == 0.60 and account()[qtk("height")].was == 0.80)
  world.questie.TrackerWidth, world.questie.TrackerHeight = 300, 400
  lt("disable addons"); assert(world.questie.trackerHeightRatio == 0.80 and trackerShows.height == 0.80 and world.questie.trackerWidthRatio == 0.20 and world.questie.TrackerWidth == 300 and world.questie.TrackerHeight == 400 and account() == nil and #errors == 0, "nor does the switch touch the manual size")
  -- changed by the player afterwards, also back to Questie's own 0.50: left at every later login
  fresh(); LittleTurtleDB = copy(only); login("Aly"); world.questie.trackerHeightRatio = 0.50; logout(); login("Aly")
  assert(world.questie.trackerHeightRatio == 0.50 and #chat == 0 and theirs()[qtk("height")] == true and world.questie.trackerWidthRatio == 0.16 and world.questie.trackerFontSizeQuest == 12, "their choice, the width and the sizes untouched")
  logout(); login("Aly"); assert(world.questie.trackerHeightRatio == 0.50 and #chat == 0)

  -- A value LittleTurtle had set gets another target (2026-12-01): v3-beta4 set the height to
  -- 0.66, and the owner wanted a gap above the bars at the bottom ("better but should still have
  -- a gap between the tracker and the stuff at the bottom"): 0.60. The earlier values were only
  -- ever added. A changed one moves while it still holds what LittleTurtle wrote, at
  -- PLAYER_LOGIN, before Questie draws, with no command; the backup stays what it was before
  -- LittleTurtle.
  assert(ns.otherAddons.questieTracker.trackerHeightRatio == 0.60, "648 of 1080: a full tracker ends near 923, clear of the bag bar at 1015")
  local function beta4(ns) ns.otherAddons.questieTracker.trackerHeightRatio = 0.66 end
  fresh(); LittleTurtleDB = copy(only); older("Aly"); newVersion = beta4; login("Aly"); intro().close:Click(); logout()
  assert(world.questie.trackerHeightRatio == 0.66 and mine()[qtk("height")] == 0.66 and account()[qtk("height")].was == 0.50, "(v3-beta4 set 0.66)")
  local beta4Record, beta4Questie = plain(LittleTurtleDB), copy(world.questie)
  newVersion = nil; login("Aly", { wait = false })
  identical(tracker(), trackerSet, "a v3-beta4 record: the new height written at PLAYER_LOGIN"); assert(trackerShows == nil and #chat == 0)
  runTimers(); identical(trackerShows, trackerSet, "and the tracker is first drawn with it"); assert(trackerUpdates == 0 and #errors == 0)
  assert(line() == "|cff4fc37aLittleTurtle|r: brought up to date: Other addons' setup. /lt help shows the details." and not intro(), "one line, the help window shut: "..line())
  assert(mine()[qtk("height")] == 0.60 and account()[qtk("height")].was == 0.50 and theirs() == nil, "the ledger has the new value; the backup is still what it was before LittleTurtle")
  assert(mine()[qtk("width")] == 0.16 and account()[qtk("width")].was == 0.20 and world.questie.TrackerHeight == 0, "nothing else moved")
  logout(); login("Aly"); assert(#chat == 0 and trackerUpdates == 0 and world.questie.trackerHeightRatio == 0.60, "once")
  login("Bea"); assert(world.questie.trackerHeightRatio == 0.60 and mine()[qtk("height")] == 0.60 and trackerUpdates == 0 and #errors == 0, "the account's: the next character finds it done")
  -- the switch still gives Questie's own value back, not the 0.66 in between
  lt("disable addons"); assert(world.questie.trackerHeightRatio == 0.50 and account() == nil)
  -- a v3-beta4 player who changed the height by hand: left, taken as theirs, and the rest stays LittleTurtle's
  for _, own in ipairs({ 0.80, 0.50, 0.65 }) do
    LittleTurtleDB = copy(beta4Record); world.questie = copy(beta4Questie); world.questie.trackerHeightRatio = own
    login("Aly"); assert(world.questie.trackerHeightRatio == own and theirs()[qtk("height")] == true and mine()[qtk("height")] == nil and account()[qtk("height")].was == 0.50, "a height of "..own.." chosen by hand is left")
    assert(world.questie.trackerWidthRatio == 0.16 and mine()[qtk("width")] == 0.16)
    logout(); login("Aly"); assert(world.questie.trackerHeightRatio == own and #chat == 0, "and at every later login")
  end
  -- /lt addons sets it over their own; the switch then goes back to before LittleTurtle
  lt("addons"); assert(world.questie.trackerHeightRatio == 0.60 and mine()[qtk("height")] == 0.60 and theirs() == nil and account()[qtk("height")].was == 0.50)
  lt("disable addons"); assert(world.questie.trackerHeightRatio == 0.50)
  -- a v3-beta4 player who had already set 0.60 by hand: it is the target, nothing is written or said about it
  LittleTurtleDB = copy(beta4Record); world.questie = copy(beta4Questie); world.questie.trackerHeightRatio = 0.60
  login("Aly"); assert(world.questie.trackerHeightRatio == 0.60 and mine()[qtk("height")] == 0.60 and (theirs() or {})[qtk("height")] == nil and account()[qtk("height")].was == 0.50 and #errors == 0)
  -- a tracker sized by hand: the ratio moves, the size stays theirs
  LittleTurtleDB = copy(beta4Record); world.questie = copy(beta4Questie); world.questie.TrackerWidth, world.questie.TrackerHeight = 300, 400
  login("Aly"); assert(world.questie.trackerHeightRatio == 0.60 and world.questie.TrackerWidth == 300 and world.questie.TrackerHeight == 400)
  -- with the feature switched off nothing moves
  LittleTurtleDB = copy(beta4Record); world.questie = copy(beta4Questie); LittleTurtleDB.enabled.OtherAddons = false
  login("Aly"); assert(world.questie.trackerHeightRatio == 0.50 and #errors == 0, "(switched off while logged out: put back at login, as ever)")
  -- a v3-beta3 record (no height yet) and a new install get 0.60 directly: above, with trackerSet
  assert(trackerSet.height == 0.60)
  -- the README says the value and the sum
  assert(readme:find("60% of 1080 is 648", 1, true) and not readme:find("66%", 1, true) and not readme:find("713", 1, true), "the README's sum is the new one")
  -- a Questie without the setting: the key is not made, the rest is set
  fresh(); promptsTweak = function(when) if when == "early" then world.questie.trackerHeightRatio = nil end end
  login("Aly"); assert(world.questie.trackerHeightRatio == nil and world.questie.trackerWidthRatio == 0.16 and mine()[qtk("height")] == nil and account()[qtk("height")] == nil and #errors == 0, "no key that Questie does not have")

  -- Kept up to date -------------------------------------------------------------------------------
  -- An addon that arrives after the setup (OpenMap, for a character set up before it was
  -- installed): its questions are answered at the load of the next login, and the pass says in
  -- its one line that the feature was brought up to date. The page then tells of the sharing.
  local noMap = copy(everyAddon); noMap.OpenMap = nil
  fresh(noMap); LittleTurtleDB = copy(only); login("Aly"); intro().close:Click()
  assert(not helpPage("Other addons' setup"):find("OpenMap", 1, true), "no word of an addon that is not there"); intro().close:Click()
  logout(); world.addons.OpenMap = true; login("Aly")
  assert(map().presetAsked == true and map().friendsShare == true and account()["om.friendsShare"].was == false and mine()["om.shareAsked"] == true, "answered at the next login")
  openTheMap(); assert(shown.openMapPreset == nil and shown.openMapShare == nil)
  assert(line():find("brought up to date: Other addons' setup.", 1, true) and not intro(), line())
  assert(helpPage("Other addons' setup"):find("\n\nOpenMap shares your position, class and level with your guild and with friends who use OpenMap.\n- Switch it off: ", 1, true))
  logout(); login("Aly"); assert(#chat == 0, "once")
  -- OpenMap is updated: its "what's new" is marked as seen at the load, so it neither says so in
  -- chat nor pulses its button. Not a word from LittleTurtle either. The switch gives it back.
  logout(); openMapVersion = "v0.8.16"; login("Aly")
  assert(shown.openMapNews == nil and map().newsSeen == "v0.8.16" and account()["om.newsSeen"].was == "v0.8.15" and mine()["om.newsSeen"] == "v0.8.16" and #chat == 0, "OpenMap's news, quiet")
  logout(); openMapVersion = "v0.8.17"; login("Aly"); assert(shown.openMapNews == nil and map().newsSeen == "v0.8.17" and account()["om.newsSeen"].was == "v0.8.15", "and the next; the first backup stands")
  lt("disable addons"); assert(map().newsSeen == "v0.8.15"); login("Aly"); assert(shown.openMapNews == 1, "switched off, OpenMap tells of its update again")
  -- Shortest Path is updated: nothing said, its notice being off (with it on, it says so)
  fresh(); LittleTurtleDB = copy(only); login("Aly"); logout(); spfVersion = "1.51.4"; login("Aly"); assert(shown.spfNews == nil)
  fresh(); LittleTurtleDB = copy(only); LittleTurtleDB.enabled.OtherAddons = false; login("Aly"); logout(); spfVersion = "1.51.4"; login("Aly"); assert(shown.spfNews == 1, "(the mock: it does, without the feature)")
  -- the notice is switched off at the load, so also at the login the feature first runs on an existing install
  LittleTurtleDB.enabled.OtherAddons = true; spfVersion = "1.51.5"; login("Aly"); assert(shown.spfNews == nil and world.spf.whatsNew == false)
  -- A later version of LittleTurtle answers differently: 30% for the fishing levels, the
  -- invitation of Spoken's left to the player, and no answer to OpenMap's sharing question. A
  -- thing that still holds what LittleTurtle wrote follows; a line taken out is given back.
  local function later(ns)
    ns.otherAddons.foreverFishing.level = 0.3
    ns.otherAddons.spoken.hideFeedback = nil
    ns.otherAddons.openMap.friendsShare = nil
  end
  fresh(); LittleTurtleDB = copy(only); login("Aly"); levels().Sound_AmbienceVolume = 0.5; logout()
  newVersion = later; login("Aly")
  identical(levels(), { Sound_MusicVolume = 0.3, Sound_AmbienceVolume = 0.5, Sound_DialogVolume = 0.3 }, "the levels follow, the one the player chose does not")
  assert(map().friendsShare == false and map().shareAsked == nil and account()["om.friendsShare"] == nil and mine()["om.friendsShare"] == nil and not openMapSends(), "the sharing answer is taken back")
  assert(me.spoken.Contribute.HideFeedback == false and st("addons").backup["spoken.HideFeedback"] == nil and st("addons").ours["spoken.HideFeedback"] == nil, "and so is Spoken's setting")
  assert(map().presetAsked == true and world.ofa.welcomeSeen == "6.0.0", "the rest stays")
  assert(line():find("brought up to date: Other addons' setup. What you had changed by hand was left as you have it.", 1, true), line())
  openTheMap(); assert(shown.openMapShare == 1, "OpenMap asks the question LittleTurtle no longer answers")
  logout(); login("Aly"); assert(#chat == 0, "once")
  -- the player had switched the sharing off: a line taken out leaves that alone
  fresh(); LittleTurtleDB = copy(only); login("Aly"); map().friendsShare = false; logout(); newVersion = later; login("Aly")
  assert(map().friendsShare == false and map().shareAsked == true, "left as the player has it: the question stays answered, and OpenMap does not ask again")
  assert(account()["om.shareAsked"] == nil and account()["om.friendsShare"] == nil and mine()["om.shareAsked"] == nil and (theirs() or {})["om.friendsShare"] == nil, "and it is no longer LittleTurtle's")
  openTheMap(); assert(shown.openMapShare == nil)
  newVersion = nil

  -- An account that an earlier release set up (v2: no such feature, no record of it), whose
  -- player has met and answered every window. The first login with this version: the feature
  -- is applied for the first time, changes nothing they chose, sets the settings (Questie's
  -- tracker among them, before Questie draws it), and says so in one line; the help window
  -- stays shut.
  fresh(); LittleTurtleDB = copy(off); login("Aly"); intro().close:Click()
  questieChoose("questie"); QuestieTrace.settings.dataCollectionConsent = false; openTheMap(); openMapChoose(false); openTheMap(); openMapAnswer(false)
  logout(); login("Aly"); local chose = saved()
  logout(); LittleTurtleDB.enabled.OtherAddons = nil; legacy(); withTracker(chose.questie)
  login("Aly")
  identical(shown, { traceLine = 1 }); assert(not intro() and st("addons").status == "applied")
  identical(trackerShows, trackerSet, "a v2 account: Questie's tracker drawn in the game's sizes at the first login with this version"); assert(trackerUpdates == 0 and account()["qtk.trackerFontSizeHeader"].was == 12)
  now = saved(); for _, part in ipairs({ "ofa", "questie", "questieGlobal", "trace", "openmap", "poi" }) do identical(now[part], chose[part], "a v2 player's own "..part) end
  assert(not openMapSends() and me.spoken.Contribute.HideFeedback == true and world.spf.whatsNew == false and levels().Sound_MusicVolume == 0.2)
  assert(line():find("Other addons' setup|r - set up for you: Questie, Spoken, Shortest Path and Forever Fishing.", 1, true), line())
  logout(); login("Aly"); assert(#chat == 0 and not intro())

  -- Never breaks another addon, and never raises an error because one changed --------------------
  -- Each case: a piece of an addon that is not what it was. The prompt that needs it does
  -- nothing, no error reaches the game, the other prompts are answered, and the page says what
  -- was not found.
  local function without(what, tweak, check, notSet)
    fresh(); LittleTurtleDB = copy(only); promptsTweak = tweak
    login("Aly")
    assert(#errors == 0, what..": an error reached the game: "..tostring(errors[1]))
    assert(world.spf.whatsNew == false or what:find("Shortest Path"), what..": the other prompts are still answered")
    check()
    local page = helpPage("Other addons' setup")
    if notSet then assert(page:find("\nNot set:\n", 1, true) and page:find("\n- "..notSet..": not in this version of it.", 1, true), what..": "..page) end
    pagesFit(what); intro().close:Click()
    -- and switching off is as safe
    lt("disable addons"); assert(#errors == 0 and st("addons") == nil, what..": switching off")
  end
  without("OneForAll without WelcomeDue", function(when) if when == "early" then OneForAll.WelcomeDue = nil end end,
    function() assert(world.ofa.welcomeSeen == nil and account()["ofa.welcomeSeen"] == nil and map().friendsShare == true) end, "OneForAll's setup window")
  without("a WelcomeDue that raises an error", function(when) if when == "early" then OneForAll.WelcomeDue = function() error("changed") end end end,
    function() assert(world.ofa.welcomeSeen == nil and account()["ofa.welcomeSeen"] == nil) end)
  -- a later OneForAll with another setup window: the id LittleTurtle knows does not mark it as
  -- seen. The write is taken back, nothing is recorded, and the window shows itself.
  without("OneForAll with a newer setup window", function(when) if when == "early" then ofaWelcomeId = "7.0.0" end end,
    function() assert(shown.ofaWelcome == 1 and account()["ofa.welcomeSeen"] == nil and mine()["ofa.welcomeSeen"] == nil, "the write is undone and its window shows") end)
  without("OneForAll without ShowNews", function(when) if when == "early" then OneForAll.ShowNews = nil end end,
    function() assert(OneForAll.ShowNews == nil and world.ofa.welcomeSeen == "6.0.0") end, "OneForAll's news popup")
  without("Questie with a placeholder for its settings", function(when) if when == "early" then Questie.db = { profile = { minimap = {} } } end end,
    function() assert(account()["q.chosen"] == nil and world.questie.iconTheme == "questie" and account()["qtk.trackerFontSizeQuest"] == nil and world.questie.trackerFontSizeQuest == 10, "nor its tracker") end, "Questie's tracker text")
  without("a Questie whose settings raise an error", function(when) if when == "early" then Questie.db.global = setmetatable({}, { __index = function() error("questie changed") end, __newindex = function() error("questie changed") end }) end end,
    function() assert(account()["q.chosen"] == nil and world.questie.iconTheme == "questie") end, "Questie's objective question")
  without("an OpenMap whose settings raise an error", function(when) if when == "early" then OpenMapDB.worldmap = setmetatable({}, { __index = function() error("openmap changed") end, __newindex = function() error("openmap changed") end }) end end,
    function() assert(account()["om.friendsShare"] == nil and account()["om.presetAsked"] == nil and world.ofa.welcomeSeen == "6.0.0") end, "OpenMap's map question")
  without("an OpenMap without sharing", function(when) if when == "early" then OpenMapDB.worldmap.friendsShare = nil end end,
    function() assert(map().friendsShare == nil and map().shareAsked == nil and map().presetAsked == true) end, "OpenMap's sharing question")
  without("an OpenMap without its notes", function(when) if when == "early" then OpenMap.MapChangelog = nil end end,
    function() assert(map().presetAsked == true and map().friendsShare == true) end, "OpenMap's what's new")
  -- an OpenMap that does not say whether it is a new install: its first question can't be told
  -- from a setting that is not there at the load. OpenMap marks it as not asked at its login,
  -- and the pass answers it then, a few seconds into the session.
  local function noFresh(when) if when == "early" then openMapModule.fresh = nil end end
  without("an OpenMap without `fresh`", noFresh,
    function() assert(map().presetAsked == true and account()["om.presetAsked"].was == false and map().friendsShare == true); openTheMap(); assert(shown.openMapPreset == nil, "answered by the pass") end)
  fresh(); LittleTurtleDB = copy(only); promptsTweak = noFresh; login("Aly", { wait = false })
  assert(map().presetAsked == false and account()["om.presetAsked"] == nil and map().friendsShare == true, "(not at the load)"); runTimers(); assert(map().presetAsked == true)
  without("a Spoken without its settings object", function(when) if when == "late" then SpokenEnv.Addon = nil end end,
    function() assert(world.spoken.global.Welcomed == nil and st("addons").backup["spoken.HideFeedback"] == nil) end, "Spoken's welcome")
  without("a Spoken without the invitation's settings", function(when) if when == "late" then SpokenEnv.Addon.db.profile.Contribute = nil end end,
    function() assert(world.spoken.global.Welcomed == true and st("addons").ours == nil) end, "Spoken's feedback invitation")
  without("a Shortest Path without the setting", function(when) if when == "early" then ShortestPathForeverDB.whatsNew = nil end end,
    function() assert(world.spf.whatsNew == nil and account()["sp.whatsNew"] == nil and map().friendsShare == true) end, "Shortest Path's what's new")
  -- an install of an older OpenMap, with settings and no note of the first question: OpenMap
  -- answers that itself, and LittleTurtle writes nothing for it
  fresh(); world.openmap = { worldmap = { friendsShare = false } }; LittleTurtleDB = copy(only); login("Aly")
  assert(map().presetAsked == true and account()["om.presetAsked"] == nil and account()["om.friendsShare"].was == false and map().friendsShare == true)
  -- none of the addons there, and OneForAll itself gone: nothing happens, and nothing is raised
  fresh({}); LittleTurtleDB = copy(only); login("Aly", { noOneForAll = true })
  assert(#errors == 0 and account() == nil and st("addons").status == "applied")
  reads(helpPage("Other addons' setup"), { "Set for you in the other addons, so they don't ask:", "- Nothing was waiting for an answer." }, "with no addon at all")
  -- a client without the game's timers (gone by LittleTurtle's PLAYER_LOGIN here): OneForAll's
  -- function is put back at once, not held back for good, and nothing errors
  fresh(); LittleTurtleDB = copy(only)
  local timer, withTimers = C_Timer, promptsLogin
  promptsLogin = function(o) withTimers(o); C_Timer = nil end
  login("Aly", { world = false, wait = false }); C_Timer, promptsLogin = timer, withTimers
  assert(OneForAll.ShowNews == ofaOwnNews and #errors == 0, "the news function is OneForAll's own again")

  -- The page in its other states ----------------------------------------------------------------
  -- switched off: what it would set, and that the sharing comes with it
  fresh(); LittleTurtleDB = copy(only); LittleTurtleDB.enabled.OtherAddons = false; login("Aly", { wait = false })
  reads(helpPage("Other addons' setup"), {
    "|cff999999Off. Switch it on in the options.|r",
    "",
    "Sets these in the other addons, so they don't ask:",
    "- OneForAll: setup window skipped, news popup off",
    "- Questie: Blizzard objectives, tracker text sized like the game's, no play buttons",
    "- QuestieTrace: no data collection",
    "- OpenMap: its own map style, sharing on, what's new quiet",
    "- Spoken: welcome skipped, feedback invitation hidden",
    "- Shortest Path: what's new off",
    "- Forever Fishing: other sounds at 20% while fishing, not muted",
    "",
    "With this on, OpenMap shares your position, class and level with your guild and with friends who use OpenMap.",
    "- Switch it off: OpenMap's menu > More > Sharing > \"Share where you are\".",
  }, "the page while it is switched off")
  assert(helpPage("LittleTurtle"):find("\n- Other addons' setup: |cff999999Off|r\n", 1, true))
  -- The worst there is for its room: every addon there, its page under a status with a long
  -- reason, things of four addons not found, one waiting, and the player's own changes in two.
  fresh(); LittleTurtleDB = copy(only)
  promptsTweak = function(when)
    if when == "early" then OneForAll.WelcomeDue, OneForAll.ShowNews, OpenMap.MapChangelog, ShortestPathForeverDB.whatsNew = nil, nil, nil, nil end
    if when == "late" then SpokenEnv.Addon.db.profile.Contribute = nil end
  end
  login("Aly"); questieChoose("questie"); map().friendsShare = false
  ffOpenBar(); ForeverFishing.db.soundRestore.Sound_MusicVolume = {}; levels().Sound_MusicVolume = nil   -- (a level is gone, and can't be worked out while its bar is open)
  st("addons").updateError = ("an addon said this and that about its settings "):rep(8)
  local worst = helpPage("Other addons' setup")
  assert(worst:find("^|cffffd100Couldn't be brought up to date: ") and worst:find("\n- /lt addons tries again.\n\n", 1, true), worst)
  assert(worst:find("\n\nNot set:\n- OneForAll's setup window: not in this version of it.\n- OneForAll's news popup: not in this version of it.\n- OpenMap's what's new: not in this version of it.\n- and 2 more\n", 1, true), worst)
  assert(worst:find("\n\nFollows at your next login:\n- Forever Fishing's sound levels\n\nLeft as you have it:\n- Your changes in Questie and OpenMap.", 1, true), worst)
  pagesFit("Other addons at its worst")
  eachPage(function(heading, text)
    if heading ~= "Other addons' setup" then return end
    local lines = intro().body:GetStringHeight() / 15
    assert(lines >= 21 and lines <= 31, "the longest Other addons page: "..lines.." lines of 31")
  end)
  -- the page has lists, short lines and no dash as an aside, like the others
  for _, text in ipairs({ worst, table.concat(fullPage, "\n") }) do
    assert(text:find("\n- ", 1, true) and not text:find("\226\128\148", 1, true) and not text:find(" - ", 1, true))
    for l in (text.."\n"):gmatch("(.-)\n") do assert(#l <= 120 or l:find("^|cffffd100Couldn't"), "a long line: "..l) end
  end

  -- With every feature on (a real new install) ---------------------------------------------------
  -- All six are applied, in order, with Other addons last; its line is one of the six.
  fresh(); login("Aly")
  for _, key in ipairs({ "layout", "keybinds", "settings", "oneforall", "mapmarks", "addons" }) do assert(st(key).status == "applied", key.." is "..tostring(st(key).status)) end
  identical(shown, { traceLine = 1 }); assert(#errors == 0 and #chat == 7 and chat[6]:find("Other addons' setup|r - set up for you: ", 1, true) and intro()._shown, table.concat(chat, " | "))
  reads(helpPage("Other addons' setup"), fullPage, "the same page with everything on"); pagesFit("a new install, every feature and every addon")
  identical(mine(), written, "the same answers")
  -- Map marks' page follows what really draws the quests. LittleTurtle's answer to Questie's
  -- chooser: quest givers from Questie, the objectives from the game, and the turn-ins too since
  -- Map marks switches Questie's off (the owner, 2026-12-03).
  local function quests() return helpPage("Map marks"):match("\n(%- Quests[^\n]*)\n") end
  assert(world.questie.enableTurnins == false and quests() == "- Quests: Questie (givers), the game (turn-ins, objectives)", quests())
  -- the player picks "Questie Objectives" in Questie's options after all
  questieChoose("questie"); assert(quests() == "- Quests: Questie (givers, objectives). Turn-ins are off", quests())
  -- both draw them (Questie's default before its chooser is answered), or neither
  world.cvars.questPOI = "1"; assert(quests() == "- Quests: Questie, with the game's own turn-ins and objectives", quests())
  world.questie.enableObjectives = false; world.cvars.questPOI = "0"; assert(quests() == "- Quests: Questie (givers). Turn-ins and objectives are off", quests())
  -- and with Questie's turn-ins on again, by the player
  world.questie.enableTurnins = true; assert(quests() == "- Quests: Questie (givers, turn-ins). Objectives are off", quests())
  world.cvars.questPOI = "1"; assert(quests() == "- Quests: Questie (givers, turn-ins), the game (objectives)", quests())
  world.questie.enableObjectives = true; assert(quests() == "- Quests: Questie, and the game draws objectives too", quests())
  world.cvars.questPOI = "0"; assert(quests() == "- Quests on the map and minimap: Questie", quests())
  pagesFit("Map marks with the game's objectives")
  -- and with the feature off on a new install, Questie's chooser decides: unanswered, both draw
  fresh(); LittleTurtleDB = copy(off); login("Aly"); assert(quests() == "- Quests: Questie, with the game's own turn-ins and objectives", quests())
  -- a second character with everything on
  fresh(); login("Aly"); login("Bo"); identical(shown, { traceLine = 1 }); assert(st("addons").status == "applied" and me.spoken.Contribute.HideFeedback == true and #errors == 0)

  -- The framework's early phase -----------------------------------------------------------------
  -- It runs the `early` of every feature that has one and is switched on, at the load and at
  -- the login, with errors trapped; a record made early counts as not applied yet.
  fresh(); LittleTurtleDB = copy(only); login("Aly")
  local moments = {}
  ns.features.addons.early = function(moment) moments[#moments + 1] = moment if moment == "login" then error("early exploded") end end
  ns:RunEarly("loaded"); ns:RunEarly("login")
  assert(table.concat(moments, " ") == "loaded login" and #errors == 1 and errors[1]:find("early exploded", 1, true), "both moments, and an error is trapped and reported")
  ns.db.enabled.OtherAddons = false; ns:RunEarly("loaded"); assert(#moments == 2, "not for a feature that is switched off")
  for _, key in ipairs(featureKeys) do assert(ns.features[key].early == nil, key.." has no early phase") end
  fresh(); login("Aly", { world = false, wait = false })
  local early = ns:EarlyState("layout")
  assert(early == st("layout") and early.status == nil and type(early.backup) == "table" and status("layout") == "notyet" and ns:EarlyState("layout") == early, "a record made early: there, without a status, and not applied yet")

  -- The manifest: an answer given at the load needs its addon loaded before LittleTurtle.
  -- QuestieTrace is listed for that (its saved table is made or read then); OpenMap, Questie and
  -- Shortest Path were there for Map marks, OneForAll is a dependency.
  local deps = toc:match("## OptionalDeps:([^\n]*)") or ""
  for _, addon in ipairs({ "QuestieTrace", "OpenMap", "Questie", "ShortestPathForever" }) do assert((deps..","):find(" "..addon..",", 1, true), addon.." is not in the .toc's OptionalDeps: "..deps) end
  assert(toc:find("## Dependencies: OneForAll, SpokenAll", 1, true) and toc:find("Modules\\OtherAddonsData.lua\nModules\\OtherAddonsBaganatorData.lua\nModules\\OtherAddonsBaganator.lua\nModules\\OtherAddonsQuestie.lua\nModules\\OtherAddons.lua\n", 1, true), "the feature's files, the data first")

  -- The docs ------------------------------------------------------------------------------------
  -- The README has the feature, each answer, the sharing with its way out, the fishing levels
  -- and what the switch does; the CurseForge description says what is answered, that OpenMap
  -- shares the player's place and where to stop that, and the sizes.
  for _, words in ipairs({
    "## Other addons' setup", "`/lt addons`", "marked as seen, and nothing in it is switched on", "\"Blizzard Objectives\"", "data collection: no", "\"OpenMap\", which changes nothing",
    "OpenMap then sends your position, class and level to your guild and to friends who use OpenMap", "OpenMap's menu > More > Sharing > \"Share where you are\"",
    "20%, or your own level where that is lower", "only where it still holds what LittleTurtle wrote", "A question you answered yourself is never answered again",
    "`/ofa news`", "`/qlt consent`", "restore <layout\\|keybinds\\|settings\\|oneforall\\|mapmarks\\|addons\\|all>",
    "Questie's options > Tracker > \"Show Play Buttons\"",
    -- Questie's profile (2026-12-02): what it sets, when it is switched, and the ways back
    "LittleTurtle makes a Questie profile called \"LittleTurtle\", once for the account, and switches each character to it", "Your old profile stays in Questie's list",
    "quest titles and objectives 12 (Questie's own 10), the header 14 (12), 8 between quests (4)", "| Show Play Buttons | off |", "| Show Quest Focus Buttons | off |",
    "| Tracker Width Ratio | 15% (Questie's own 20%) |", "| Tracker Height Ratio | 60% (Questie's own 50%) |", "| Objective Sorting | By Proximity |", "| Show Map Coordinates | off |",
    "Blizzard objectives and Questie's, both", "once Questie has finished starting", "It needs no reload",
    "A profile called \"LittleTurtle\" that was there already gets LittleTurtle's values on a first run", "A character you move to another profile in Questie's Profiles tab stays there",
    "`/lt addons` sets every value of the profile again", "A character that is still on the profile goes back to the one it was on",
    "Each of those goes back to what it was when the character moves to the new profile", "Not in the profile: where the tracker is",
    -- Spoken's settings
    "\"Read Quest Lines Once per Account\" on", "\"Show Story Beside Map\" off, \"Include Places Found Before\" off", "\"Stop When Book Closes\" on", "above the cast bar, and \"Lock Position\" on",
    "A place you had dragged them to before the first run is saved and comes back with the switch",
    -- The first run (2026-12-02): what a player already had is LittleTurtle's after it, saved
    -- first; what a first run is; the earlier accounts; the exception about sharing
    "### If you already had some of these addons", "On the first run you still get LittleTurtle's setup, not a mix", "What you had is saved first, and switching the step off gives it back",
    "\"First run\" means the first time LittleTurtle gets to a thing, on an account it has not set up before, or on a character that is new to it",
    "Switching a step off and on again is a first run again", "An account that LittleTurtle v1, v2 or a v3 beta set up keeps the earlier way",
    "If you had told OpenMap not to share where you are, sharing stays off", "LittleTurtle only ever answers it with \"no\"", "\"Location sharing: left off, as you had it\"",
    "A profile called \"LittleTurtle\" that was there already is replaced by LittleTurtle's on a first run", "On a first run every answer is given, also where you had answered the question yourself before",
    -- /lt defaults and /lt reconcile
    "| `/lt defaults` | Set everything back to LittleTurtle's setup", "A step that is switched off stays off", "What you had before LittleTurtle stays saved",
    "| `/lt reconcile` | Take LittleTurtle's update for what you changed, and nothing else", "has an update waiting for what you changed. /lt reconcile takes LittleTurtle's version.",
    "`/lt reconcile` takes LittleTurtle's version of exactly those things. Everything else you changed stays as you have it",
    "a LittleTurtle layout you edited is replaced by the new one (your edits to it go)", "It is said once per update",
  }) do assert(readme:gsub("\n%s*", " "):find(words, 1, true), "the README does not say: "..words) end   -- (a sentence may run over two lines there)
  for _, words in ipairs({
    "OpenMap shares your position, class and level with your guild and with friends who use OpenMap", "OpenMap's menu > More > Sharing > \"Share where you are\"",
    "about 3.1 GB", "about 230 MB", "20%",
    "LittleTurtle puts it on a profile of its own: Questie's icons beside the game's objective areas and turn-ins, and a quest tracker with text sized like the game's, the quests of your zone, and no play buttons",
    "puts Questie and Baganator on a profile of their own",
  }) do assert(curseforge:find(words, 1, true), "the CurseForge description does not say: "..words) end
  assert(not curseforge:find("OpenMap's first question", 1, true) and not curseforge:find("Pick **OpenMap**", 1, true), "OpenMap's first question is answered for the player now")

  -- The rename of 2026-12-01: "OneForAll settings" became "Quest and vendor helpers" and "Other
  -- addons" became "Other addons' setup". Only the name the player reads changed. A character
  -- that was set up under the old names is not set up again and is told nothing: a title is in no
  -- signature, no revision, no ledger and no saved setting.
  local oldTitles = { oneforall = "OneForAll settings", addons = "Other addons" }
  local newTitles = { oneforall = "Quest and vendor helpers", addons = "Other addons' setup" }
  local function oldNames(ns) for key, title in pairs(oldTitles) do ns.features[key].title = title; ns.features[key].module.title = title end end
  fresh(); newVersion = oldNames; login("Aly")
  assert(helpPage("LittleTurtle"):find("\n- OneForAll settings: |cff40ff40Applied|r\n- Map marks: ", 1, true) and helpPage("LittleTurtle"):find("\n- Other addons: |cff40ff40Applied|r\n", 1, true), "set up under the old names")
  intro().close:Click()
  for _, feature in ipairs(ns.featureOrder) do assert(st(feature.key).status == "applied", feature.key) end
  logout()
  local savedBefore, ofaBefore, questieBefore = plain(copy(LittleTurtleDB)), plain(copy(world.ofa)), plain(copy(world.questie))
  -- the version with the new names
  newVersion = nil
  local applies, realApply = {}, {}
  login("Aly", { wait = false })
  for _, feature in ipairs(ns.featureOrder) do
    realApply[feature] = feature.apply
    feature.apply = function(...) applies[#applies+1] = feature.key return realApply[feature](...) end
  end
  chat = {}; runTimers()
  for _, feature in ipairs(ns.featureOrder) do feature.apply = realApply[feature] end
  assert(#applies == 0, "nothing is applied again for a new name: "..table.concat(applies, " "))
  assert(#chat == 0 and not intro() and #errors == 0, "and nothing is said: "..table.concat(chat, " | "))
  for key, title in pairs(newTitles) do assert(ns.features[key].title == title and ns.features[key].module.title == title) end
  for _, feature in ipairs(ns.featureOrder) do
    local was = savedBefore.chars["Aly-Realm"].features[feature.key]
    assert(st(feature.key).sig == was.sig and st(feature.key).rev == was.rev and st(feature.key).around == was.around and st(feature.key).status == "applied", feature.key.." is the same record")
  end
  logout()
  identical(plain(copy(LittleTurtleDB)), savedBefore, "the saved data is what it was")
  identical(plain(copy(world.ofa)), ofaBefore, "OneForAll's too"); identical(plain(copy(world.questie)), questieBefore, "and Questie's")
  -- neither name is anywhere in what is saved, so there is nothing to carry over
  local function holds(value, text)
    if type(value) == "string" then return value:find(text, 1, true) ~= nil end
    if type(value) ~= "table" then return false end
    for k, v in pairs(value) do if holds(k, text) or holds(v, text) then return true end end
    return false
  end
  for _, title in ipairs({ "OneForAll settings", "Other addons", "Quest and vendor helpers", "Other addons' setup" }) do
    assert(not holds(LittleTurtleDB, title), "a title is saved: "..title)
  end
  -- what does not change with the name: the keys, the modules, the commands
  identical({ ns.features.oneforall.module.name, ns.features.addons.module.name, ns.features.oneforall.key, ns.features.addons.key }, { "OneForAllSetup", "OtherAddons", "oneforall", "addons" })
  assert(ns.commands.oneforall and ns.commands.addons and LittleTurtleDB.enabled.OneForAllSetup == true and LittleTurtleDB.enabled.OtherAddons == true)
  -- where the new names show: the help window's first page and page titles, the chat lines, /lt list
  login("Aly")
  assert(helpPage("LittleTurtle"):find("\n- Quest and vendor helpers: |cff40ff40Applied|r\n- Map marks: ", 1, true) and helpPage("LittleTurtle"):find("\n- Other addons' setup: |cff40ff40Applied|r\n", 1, true))
  helpPage("Quest and vendor helpers"); helpPage("Other addons' setup"); intro().close:Click()
  chat = {}; lt("disable oneforall"); assert(said("Quest and vendor helpers switched off.")); lt("enable OneForAllSetup"); assert(said("Quest and vendor helpers switched on."))
  chat = {}; lt("list")
  assert(said("   OneForAllSetup [|cff40ff40on|r] - Quest and vendor helpers: Sets up the OneForAll addon") and said("   OtherAddons [|cff40ff40on|r] - Other addons' setup: Answers the other addons' first-time questions"), table.concat(chat, " | "))
  assert(said("   MinimapButtons [|cff40ff40on|r] - Minimap buttons: Tidies") and said("   Layout [|cff40ff40on|r] - Interface layout: Arranges"))
  for _, text in ipairs(chat) do assert(not text:find("OneForAll settings", 1, true) and not text:find("Other addons:", 1, true), text) end
  -- and a later version of one of the two is said under its new name
  newVersion = function(ns) ns.otherAddons.questieTracker.trackerFontSizeHeader = 13 end
  logout(); chat = {}; login("Aly"); assert(#chat == 1 and chat[1]:find("brought up to date: Other addons' setup. /lt help shows the details.", 1, true), table.concat(chat, " | "))
  newVersion = nil
  -- the docs carry the new names and none of the old
  for _, doc in ipairs({ readme, curseforge }) do
    assert(doc:find("Quest and vendor helpers", 1, true) and doc:find("Other addons' setup", 1, true))
    assert(not doc:find("OneForAll settings", 1, true) and not doc:find("Other addons[^']"), "an old name is left in the docs")
  end
  assert(readme:find("\n## Quest and vendor helpers\n", 1, true) and readme:find("| Modifier keys [Change] | Opens the Keybindings page |", 1, true) and readme:find("`/lt debug` switches them", 1, true))
  assert(curseforge:find("\n## About this addon\n[^#]*$"), "About this addon stays the last section")

  do
  -- Baganator's profile ---------------------------------------------------------------------------
  -- Other addons' setup makes a Baganator profile "LittleTurtle" from its data file, through
  -- Baganator's public import, and puts each character on it (Modules\OtherAddonsBaganator.lua).
  local bagsOnly = { Baganator = true }
  local withBags = copy(everyAddon); withBags.Baganator = true
  local NAME = "LittleTurtle"
  local function profiles() return BAGANATOR_CONFIG.Profiles end
  local function bags() return BAGANATOR_CONFIG.Profiles[NAME] end
  local function onIt() return BAGANATOR_CURRENT_PROFILE == NAME end
  local function liveOn(name) return bagsLive ~= nil and bagsLive == BAGANATOR_CONFIG.Profiles[name] end
  local function views() return bags().bag_view_type .. " " .. bags().bank_view_type end
  -- every value of the data file is in the profile as it is
  local function bundled(profile, what) for key, value in pairs(ns.baganatorProfile) do identical(profile[key], value, (what or "the profile").." at "..key) end end
  local bagsLine = "- Baganator: categories, sorted when opened"
  local welcomeLeft = "\n\nLeft to you:\n- Baganator's welcome window: close it. A view picked there lasts until your next login."
  local function bagsPage() return helpPage("Other addons' setup") end
  local function has(text, words) return text:find(words, 1, true) ~= nil end
  local thanks = "Baganator: thanks"
  local function thanked() local n = 0 for _, text in ipairs(chat) do if text == thanks then n = n + 1 end end return n end

  -- The mock by itself, with the feature off: a new install shows Baganator's welcome window a
  -- frame after login, and the bags are one grid on its "DEFAULT" profile.
  fresh(bagsOnly); LittleTurtleDB = copy(off); login("Aly")
  assert(shown.bagsWelcome == 1 and Baganator_WelcomeFrame:IsShown() and BAGANATOR_CURRENT_PROFILE == "DEFAULT" and liveOn("DEFAULT") and bagsLive.bag_view_type == "single" and bagsLive.seen_welcome == 1)
  assert(bags() == nil and bagsImports == 0 and st("addons") == nil and mine() == nil, "and LittleTurtle has no part in it")
  bagsChoose("single"); login("Aly"); assert(shown.bagsWelcome == nil and bags() == nil and BAGANATOR_CURRENT_PROFILE == "DEFAULT", "its welcome shows once; nothing of LittleTurtle's")

  -- The data file: the owner's profile, and nothing personal in it. No window positions, no
  -- open tabs, no currencies, no saved searches, no debug switches, and no text that could be a
  -- character's name (those have a realm after a dash): only identifiers, and the divider.
  fresh(bagsOnly); LittleTurtleDB = copy(only); login("Aly", { wait = false })
  assert(ns.baganatorProfileName == NAME and count(ns.baganatorProfile) == 25, "the profile's name, and "..count(ns.baganatorProfile).." settings")
  local function clean(value, path)
    if type(value) == "string" then assert(value == "----" or value:find("^[%a%d_]+$"), path.." holds \""..value.."\"") end
    if type(value) ~= "table" then return end
    for key, inner in pairs(value) do
      if type(key) == "string" then
        assert(key:find("^[%a%d_]+$"), path.." has the key \""..key.."\"")
        for _, personal in ipairs({ "position", "current_tab", "currenc", "saved_searches", "debug", "CharacterSpecific" }) do assert(not key:find(personal, 1, true), path.." has "..key) end
      end
      clean(inner, path.."."..tostring(key))
    end
  end
  clean(ns.baganatorProfile, "the Baganator profile")
  assert(not bagsDataFile:find('%["[^"\n]*[ %-][^"\n]*"%]'), "a key with a space or a dash in the data file: a character's name?")
  -- the owner's choices, each against Baganator's default
  local data = ns.baganatorProfile
  assert(data.bag_view_type == "category" and data.bank_view_type == "category" and data.category_horizontal_spacing_2 == 2 and data.reduce_spacing == true and data.current_skin == "blizzard_black"
    and data.icon_grey_junk == true and data.icon_mark_unusable == true and data.auto_sort_on_open == true and data.sort_method == "blizzard" and data.seen_welcome == 1, "the owner's choices")
  identical(data.buttons, { bank = "show", customise = "hide", allCharacters = "hide", bagSlots = "hide", swap = "show", sort = "show", guild = "hide", lockItems = "hide", toggleGrouping = "hide", transfer = "default" }, "the buttons, all ten")
  for _, entry in ipairs(data.category_display_order) do assert(entry ~= "default_auto_recents", "the Recent category is in the list") end
  assert(data.category_display_order[1] == "default_hearthstone" and #data.category_display_order == 26 and data.category_migration == 5 and data.category_default_import == 3 and data.category_sections["1"].name == "EQUIPMENT")
  assert(data.automatic_categories_added.default_auto_recents == true and data.category_hidden.default_hearthstone == false and data.category_modifications.default_hearthstone.priority == -1, "the category keys travel with the list")
  assert(data.junk_plugin == "oneforall_junk" and data.icon_top_left_corner_array[1] == "oneforall_upgrade" and data.icon_corners_auto_insert_applied.oneforall_upgrade == true, "OneForAll's two plugins")
  assert(data.auto_open.merchant == true and data.auto_open.mail == false and count(data.auto_open) == 13)

  -- The text handed to Baganator: strict JSON, an object with addon, version and kind beside
  -- every setting of the data file; lists as arrays, the rest as objects; the same text each time.
  local text = ns.bags.Text()
  assert(text:sub(1, 20) == '{"addon":"Baganator"' and text == ns.bags.Text() and not text:find("\n", 1, true), text:sub(1, 60))
  local decoded = jsonDecode(text); assert(type(decoded) == "table", "the text is not valid JSON")
  assert(decoded.addon == "Baganator" and decoded.version == 3 and decoded.kind == "profile", "what Baganator's import looks at first")
  decoded.addon, decoded.version, decoded.kind = nil, nil, nil
  identical(decoded, ns.baganatorProfile, "every bundled key comes back out of the JSON, and nothing else")
  assert(text:find('"category_display_order":["default_hearthstone","default_consumable"', 1, true) and text:find('"category_sections":{"1":{"name":"EQUIPMENT"},"2":', 1, true)
    and text:find('"category_horizontal_spacing_2":2,', 1, true) and text:find('"seen_welcome":1,', 1, true) and text:find('"reduce_spacing":true', 1, true), "arrays, objects, numbers and switches as JSON has them")
  -- text that needs escaping survives it
  ns.baganatorProfile = { odd = "a \"quote\", a \\ and a\nline\tbreak\1", list = { 1.5, false, "x" } }
  local odd = jsonDecode(ns.bags.Text()); assert(odd ~= nil and odd.odd == ns.baganatorProfile.odd and odd.list[1] == 1.5 and odd.list[2] == false and odd.list[3] == "x" and #odd.list == 3, "escaped text")
  -- and something that is no data is refused, not written out
  ns.baganatorProfile = { bad = function() end }; assert(not pcall(ns.bags.Text)); ns.baganatorProfile = { [5] = "x", [7] = "y" }; assert(not pcall(ns.bags.Text), "a key that is no text")

  -- A new install's first character. Baganator's welcome opens a frame after login, before the
  -- pass: it is not hidden. The pass then imports the profile behind it: made, switched to live,
  -- with every bundled value, and Baganator's own defaults for the rest.
  fresh(bagsOnly); LittleTurtleDB = copy(only); login("Aly", { wait = false })
  assert(bags() == nil and bagsImports == 0 and BAGANATOR_CURRENT_PROFILE == "DEFAULT" and st("addons").backup["bg.profile"] == nil, "nothing of Baganator's before the pass: not at the load, not at login")
  local movesBefore = bagsSortMoves
  runTimers()
  assert(shown.bagsWelcome == 1 and Baganator_WelcomeFrame:IsShown(), "Baganator's welcome is shown, and left open")
  assert(bagsImports == 1 and not bagsInCombat and not bagsTooEarly and not bagsNotAProfile and #errors == 0, "one import, after its windows were built, taken as a profile")
  identical(bagsImported, ns.baganatorProfile, "what Baganator was handed: the data file, nothing more")
  assert(type(bags()) == "table" and onIt() and liveOn(NAME), "the profile is there, the character is on it, and Baganator works with it at once")
  bundled(bags()); assert(bags().bag_view_width == 12 and bags().bag_view_position[2] == -30, "Baganator's own defaults for what the data file does not name")
  assert(views() == "category category" and bags().seen_welcome == 1)
  -- the keys that travel: the list keeps its sections' names and stays without "Recent", and the sort method is not migrated again
  assert(bags().category_sections["1"].name == "EQUIPMENT" and bags().category_display_order[1] == "default_hearthstone" and bagsSortMoves == movesBefore, "none of Baganator's migrations ran on it")
  -- OneForAll's two plugins are in it, though OneForAll registered them before the profile was made
  assert(bags().junk_plugin == "oneforall_junk" and bags().icon_top_left_corner_array[1] == "oneforall_upgrade" and #bags().icon_top_left_corner_array == 3)
  -- and the bags still open at a merchant: that table is whole
  assert(bags().auto_open.merchant == true and bags().auto_open.bank == true)
  -- "DEFAULT" is as Baganator left it
  assert(profiles().DEFAULT.bag_view_type == "single" and profiles().DEFAULT.current_skin == "blizzard" and count(profiles()) == 2)
  -- recorded: the profile the character was on, that it was put on this one, that LittleTurtle
  -- made the profile, and that Baganator's welcome was open at that moment
  identical(st("addons").backup, { ["bg.profile"] = { was = "DEFAULT" } }); identical(st("addons").ours, { ["bg.on"] = true })
  assert(type(mine()["bg.profile"]) == "string" and mine()["bg.profile"]:sub(1, 1) == "#" and mine()["bg.welcome"] == true and theirs() == nil and st("addons").status == "applied")
  identical(LittleTurtleDB, plain(LittleTurtleDB), "all of it plain data")
  -- chat: Baganator's own thanks, once, and LittleTurtle's line; no reload is wanted
  assert(thanked() == 1 and said("Other addons' setup|r - set up for you: OneForAll and Baganator.") and not said("/reload") and ns.reloadNeeded == false, table.concat(chat, " | "))
  -- the page: the line, and what is left to the player while the welcome was open
  reads(bagsPage(), {
    "Set for you in the other addons, so they don't ask:",
    "- OneForAll: setup window skipped, news popup off",
    bagsLine,
    "",
    "Left to you:",
    "- Baganator's welcome window: close it. A view picked there lasts until your next login.",
  }, "the page after the first login with Baganator")
  -- a second pass in the same session does nothing
  chat = {}; ns:RunSetup(); assert(bagsImports == 1 and #chat == 0)
  -- the welcome is closed with its X: the next login finds everything as it is, and does nothing
  bagsCloseWelcome(); local profileBefore = plain(bags())
  logout(); login("Aly")
  assert(shown.bagsWelcome == nil and bagsImports == 0 and #chat == 0 and onIt() and liveOn(NAME) and ns.reloadNeeded == false and #errors == 0, "the next login: no welcome, nothing to do")
  identical(bags(), profileBefore, "the profile as it was"); assert(mine()["bg.welcome"] == nil and mine()["bg.profile"] ~= nil, "the look is over")
  assert(has(bagsPage(), "\n"..bagsLine) and not has(bagsPage(), "Left to you"), "and the page no longer speaks of the welcome")

  -- A second character: the profile is there, so nothing is imported. Its pointer is set, which
  -- Baganator reads at its next load, and one reload is asked for.
  logout(); local accountBefore = plain(LittleTurtleDB.account); bags().bag_view_width = 20   -- (a hand change by the first character)
  login("Bo")
  assert(bagsImports == 0 and thanked() == 0 and onIt() and liveOn("DEFAULT") and ns.reloadNeeded == true, "pointed at it, not switched live, and a reload wanted")
  assert(bags().bag_view_width == 20 and views() == "category category", "the profile is not written")
  identical(st("addons").backup, { ["bg.profile"] = { was = "DEFAULT" } }); identical(st("addons").ours, { ["bg.on"] = true }); identical(LittleTurtleDB.account, accountBefore, "the account's record as it was")
  assert(said("Other addons' setup|r - set up for you: Baganator. Baganator shows its bags that way after a /reload."), table.concat(chat, " | "))
  assert(has(bagsPage(), "\n"..bagsLine) and intro().reload._shown, "the help window offers the reload")
  chat = {}; ns.reloadNeeded = false; ns:RunSetup(); assert(#chat == 0 and ns.reloadNeeded == false and bagsImports == 0, "asked once")
  login("Bo"); assert(liveOn(NAME) and onIt() and bagsImports == 0 and #chat == 0 and ns.reloadNeeded == false, "after the reload Baganator is on it, and nothing more is asked")
  -- a character that was on a profile of its own goes back to that one (see the restore below)
  login("Cy", { bags = "DEFAULT" }); assert(st("addons").backup["bg.profile"].was == "DEFAULT")

  -- The owner's machine: a profile of that name made by hand, with the character on it. Nothing
  -- is imported, nothing written, nothing saved, no reload; it is not LittleTurtle's profile.
  local hand = { seen_welcome = 1, bag_view_type = "single", bank_view_type = "category", reduce_spacing = false,
    bag_view_position = { "TOPLEFT", 10, -10 }, mine = "yes", auto_open = { merchant = true, bank = true, mail = false },
    junk_plugin = "oneforall_junk", icon_top_left_corner_array = { "oneforall_upgrade", "junk", "item_level" },
    icon_corners_auto_insert_applied = { oneforall_upgrade = true } }
  local function ownerWorld()
    fresh(bagsOnly); LittleTurtleDB = copy(only); older("Aly", "Bo")   -- (an account a v3 beta set up, like the owner's)
    world.bags = { Profiles = { DEFAULT = { seen_welcome = 1 }, [NAME] = copy(hand) }, CharacterSpecific = {}, Version = 1 }
  end
  local asLoaded
  ownerWorld(); promptsTweak = function(when) if when == "early" then asLoaded = plain(BAGANATOR_CONFIG) end end
  login("Aly", { bags = NAME })
  assert(bagsImports == 0 and thanked() == 0 and onIt() and liveOn(NAME) and ns.reloadNeeded == false and #errors == 0)
  identical(BAGANATOR_CONFIG, asLoaded, "Baganator's settings exactly as it loaded them"); assert(bags().mine == "yes" and bags().bag_view_type == "single")
  assert(st("addons").backup["bg.profile"] == nil and st("addons").ours["bg.on"] == true and mine()["bg.profile"] == nil and mine()["bg.welcome"] == nil and not said("Baganator"), "a character already on it needs nothing")
  -- its second character is pointed at the hand-made profile, which stays as it is
  login("Bo"); assert(bagsImports == 0 and onIt() and liveOn("DEFAULT") and ns.reloadNeeded == true and bags().mine == "yes" and bags().bag_view_type == "single" and mine()["bg.profile"] == nil)
  identical(bags(), asLoaded.Profiles[NAME], "the hand-made profile, untouched")
  -- switched off: the first character was on it before LittleTurtle, and stays; the second goes back
  login("Aly", { bags = NAME }); lt("disable addons"); assert(onIt() and ns.reloadNeeded == false and bags().mine == "yes", "not LittleTurtle's to move")
  login("Bo"); assert(BAGANATOR_CURRENT_PROFILE == "DEFAULT" and ns.reloadNeeded == true and bags().mine == "yes", "the second character goes back at its next login")
  -- a later version with other values changes nothing in it, and says nothing
  ownerWorld(); login("Aly", { bags = NAME }); logout()
  newVersion = function(ns) ns.baganatorProfile.reduce_spacing = false; ns.baganatorProfile.sort_method = "type" end
  login("Aly", { bags = NAME }); assert(#chat == 0 and bagsImports == 0 and bags().mine == "yes"); newVersion = nil

  -- The same profile on a first run (an account LittleTurtle has no record of: the player made
  -- a profile of that name, or an earlier install left it behind). It is the player's like
  -- everything else they had: the bundled one is imported over it, also for a character that
  -- is on it already, and the whole profile is saved first and comes back with the switch.
  local function namesakeWorld()
    fresh(bagsOnly); LittleTurtleDB = copy(only)
    world.bags = { Profiles = { DEFAULT = { seen_welcome = 1 }, [NAME] = copy(hand) }, CharacterSpecific = {}, Version = 1 }
  end
  namesakeWorld(); login("Aly", { bags = NAME })
  assert(bagsImports == 1 and thanked() == 1 and onIt() and liveOn(NAME) and bags().mine == nil and views() == "category category" and #errors == 0, "a first run: imported over the profile of that name")
  assert(account()["bg.replaced"].was.mine == "yes" and account()["bg.replaced"].was.bank_view_type == "category" and account()["bg.replaced"].was.bag_view_type == "single", "which is saved whole first")
  assert(st("addons").backup["bg.profile"] == nil and st("addons").ours["bg.on"] == true and mine()["bg.profile"] ~= nil, "the character was on it: nothing to point back; the profile is LittleTurtle's now")
  -- a later login, and a second character: nothing is imported again, and the backup stands
  local replaced = plain(account()["bg.replaced"])
  logout(); login("Aly", { bags = NAME }); assert(bagsImports == 0 and #chat == 0); identical(account()["bg.replaced"], replaced)
  bags().bag_view_width = 20   -- (a hand change after the first run)
  login("Bo"); assert(bagsImports == 0 and onIt() and bags().bag_view_width == 20, "a second character is pointed at it; the hand change stays"); identical(account()["bg.replaced"], replaced, "and the backup is not written over")
  -- /lt defaults imports again, and still does not write over the backup
  login("Aly", { bags = NAME }); lt("defaults"); assert(bagsImports == 1 and bags().bag_view_width == 12); identical(account()["bg.replaced"], replaced, "/lt defaults: the backup stands")
  -- switched off: the profile the player had is back, whole
  lt("disable addons"); assert(bags().mine == "yes" and bags().bag_view_type == "single" and bags().bank_view_type == "category" and onIt() and account() == nil and ns.reloadNeeded == true, "off: the player's own profile again, after a reload")
  login("Bo"); assert(BAGANATOR_CURRENT_PROFILE == "DEFAULT" and bags().mine == "yes", "and the second character goes back at its next login")
  -- an import that fails leaves no backup behind
  namesakeWorld(); bagsImportError = "early"; login("Aly", { bags = NAME }); assert(bags().mine == "yes" and account()["bg.replaced"] == nil and #errors == 0, "a failed import: the profile and no backup"); bagsImportError = nil

  -- Switched off: a character that is still on the profile is pointed back at the one it was
  -- on, and a reload is asked for. The profile stays in Baganator's list, as the player's.
  local function mineWorld()   -- a player with a profile "Mine" of their own, and a new LittleTurtle
    fresh(bagsOnly); LittleTurtleDB = copy(only)
    world.bags = { Profiles = { DEFAULT = { seen_welcome = 1 }, Mine = { seen_welcome = 1, bag_view_width = 9 } }, CharacterSpecific = {}, Version = 1 }
  end
  mineWorld(); login("Aly", { bags = "Mine" })
  assert(bagsImports == 1 and onIt() and liveOn(NAME) and st("addons").backup["bg.profile"].was == "Mine" and shown.bagsWelcome == nil and mine()["bg.welcome"] == nil, "from a profile of the player's own, with no welcome open")
  bags().bag_view_width = 20; chat = {}
  lt("disable addons")
  assert(BAGANATOR_CURRENT_PROFILE == "Mine" and ns.reloadNeeded == true and bagsImports == 1 and #errors == 0, "the pointer goes back, and a reload is wanted")
  assert(type(bags()) == "table" and bags().bag_view_width == 20 and liveOn(NAME), "the profile stays in Baganator's list as it is; nothing is switched live")
  assert(st("addons") == nil and mine() == nil and account() == nil, "nothing of LittleTurtle's is left")
  login("Aly"); assert(liveOn("Mine") and bagsLive.bag_view_width == 9 and bagsImports == 0, "after the reload: the old profile")
  -- switched on again, which is a first run again (the switch dropped every note): the bundled
  -- profile is imported over the one that stayed, which is saved whole first and comes back
  -- with the switch
  lt("enable addons"); assert(bagsImports == 1 and onIt() and liveOn(NAME) and bags().bag_view_width == 12 and mine()["bg.profile"] ~= nil and st("addons").backup["bg.profile"].was == "Mine")
  assert(account()["bg.replaced"].was.bag_view_width == 20, "what the profile held is saved first")
  lt("disable addons"); assert(BAGANATOR_CURRENT_PROFILE == "Mine" and bags().bag_view_width == 20 and account() == nil and mine() == nil, "and is back when the feature goes off again")
  -- on an account an earlier version set up, a profile that is there is the player's by now: not imported over
  mineWorld(); older("Aly"); login("Aly", { bags = "Mine" }); bags().bag_view_width = 20; lt("disable addons"); login("Aly")
  lt("enable addons"); assert(bagsImports == 0 and onIt() and liveOn("Mine") and ns.reloadNeeded == true and bags().bag_view_width == 20 and mine()["bg.profile"] == nil and st("addons").backup["bg.profile"].was == "Mine")
  -- the old profile is gone when it is time to go back: Baganator's "DEFAULT"
  mineWorld(); login("Aly", { bags = "Mine" }); profiles().Mine = nil; lt("disable addons"); assert(BAGANATOR_CURRENT_PROFILE == "DEFAULT" and ns.reloadNeeded == true)
  -- a character that had no profile name saved at all goes back to "DEFAULT" too
  fresh(bagsOnly); LittleTurtleDB = copy(only); login("Aly"); st("addons").backup["bg.profile"] = {}; lt("disable addons"); assert(BAGANATOR_CURRENT_PROFILE == "DEFAULT")
  -- the player has moved on to another profile since: left there, and no reload
  mineWorld(); login("Aly", { bags = "Mine" }); profiles().Other = { seen_welcome = 1 }; BAGANATOR_CURRENT_PROFILE = "Other"
  assert(has(bagsPage(), "Left as you have it:\n- Your changes in Baganator.") and not has(bagsPage(), bagsLine), "the page says so"); intro().close:Click()
  ns.reloadNeeded = false; lt("disable addons"); assert(BAGANATOR_CURRENT_PROFILE == "Other" and ns.reloadNeeded == false and st("addons") == nil and type(bags()) == "table")
  -- and while the feature stays on, a pass leaves that character where the player put it
  mineWorld(); login("Aly", { bags = "Mine" }); profiles().Other = { seen_welcome = 1 }; BAGANATOR_CURRENT_PROFILE = "Other"; logout()
  newVersion = function(ns) ns.otherAddons.oneForAll.quietNews = nil end   -- (something else of the feature changed: the pass looks at it)
  login("Aly"); assert(BAGANATOR_CURRENT_PROFILE == "Other" and liveOn("Other") and bagsImports == 0 and st("addons").theirs["bg.on"] == true and st("addons").ours["bg.on"] == nil and ns.reloadNeeded == false, "the player's choice of profile is kept")
  assert(has(bagsPage(), "Left as you have it:\n- Your changes in Baganator.")); intro().close:Click(); newVersion = nil
  -- /lt addons is "all of it again": the profile is made again and the character is back on it
  bags().bag_view_width = 20; chat = {}; lt("addons")
  assert(bagsImports == 1 and onIt() and liveOn(NAME) and bags().bag_view_width == 12 and thanked() == 1 and st("addons").ours["bg.on"] == true and st("addons").theirs == nil and mine()["bg.profile"] ~= nil, "imported over the player's changes, when they ask")
  assert(st("addons").backup["bg.profile"].was == "Mine", "the first backup stands")
  -- An update that is waiting for a character the player moved to another Baganator profile, when
  -- the bundled profile changes: said once, and /lt reconcile imports the bundled profile again
  -- and puts the character on it, as /lt addons would
  mineWorld(); login("Aly", { bags = "Mine" }); profiles().Other = { seen_welcome = 1 }; BAGANATOR_CURRENT_PROFILE = "Other"; logout()
  newVersion = function(ns) ns.baganatorProfile.reduce_spacing = not ns.baganatorProfile.reduce_spacing end
  login("Aly")
  assert(BAGANATOR_CURRENT_PROFILE == "Other" and bagsImports == 0 and st("addons").theirs["bg.on"] == true and st("addons").missed["bg.on"] == "told", "on a profile of its own, and the bundled one has changed: waiting")
  assert(said("Other addons' setup has an update waiting for what you changed. /lt reconcile takes LittleTurtle's version."), table.concat(chat, " | "))
  login("Aly"); assert(#chat == 0, "once")
  chat = {}; lt("reconcile")
  assert(bagsImports == 1 and onIt() and liveOn(NAME) and bags().reduce_spacing == ns.baganatorProfile.reduce_spacing and st("addons").missed == nil and st("addons").theirs == nil, "/lt reconcile: imported again, the character on it")
  assert(st("addons").backup["bg.profile"].was == "Mine" and said("took LittleTurtle's version: Other addons' setup."), table.concat(chat, " | "))
  newVersion = nil

  -- Baganator is not loaded when the feature is switched off: the pointer can't be written, the
  -- backup stays, and /lt restore addons finishes it at a login that has Baganator
  mineWorld(); login("Aly", { bags = "Mine" }); world.addons.Baganator = nil; login("Aly"); chat = {}
  lt("disable addons"); assert(said("these could not be set back: Baganator's profile (it is not loaded)") and st("addons").backup["bg.profile"].was == "Mine" and st("addons").restoreError ~= nil, table.concat(chat, " | "))
  world.addons.Baganator = true; login("Aly"); assert(onIt() and liveOn(NAME))
  lt("restore addons"); assert(BAGANATOR_CURRENT_PROFILE == "Mine" and st("addons") == nil and ns.reloadNeeded == true)
  -- a restore that is stuck on another addon still lets Baganator go, and forgets the claim
  fresh({ Baganator = true, Spoken = true }); LittleTurtleDB = copy(only); login("Aly"); SpokenEnv = nil
  lt("disable addons"); assert(st("addons") ~= nil and st("addons").restoreError ~= nil and BAGANATOR_CURRENT_PROFILE == "DEFAULT" and st("addons").backup["bg.profile"] == nil and (st("addons").ours or {})["bg.on"] == nil, "Baganator's part of a half restore")

  -- Guards. Baganator's API is missing or changed: nothing is done, the page says so, and it
  -- is no error. It is set up at the first login that has the function.
  for _, broken in ipairs({ "import", "api", "global", "profiles", "config" }) do
    fresh(bagsOnly); LittleTurtleDB = copy(only)
    promptsTweak = function(when)
      if when ~= "early" then return end
      if broken == "import" then Baganator.API.ImportString = nil elseif broken == "api" then Baganator.API = nil elseif broken == "global" then Baganator = nil
      elseif broken == "profiles" then BAGANATOR_CONFIG.Profiles = nil elseif broken == "config" then BAGANATOR_CONFIG = "old" end
    end
    login("Aly"); bagsRan = false   -- (what the test broke is not what Baganator saves)
    assert(#errors == 0 and bagsImports == 0 and st("addons").status == "applied" and st("addons").backup["bg.profile"] == nil and (st("addons").ours or {})["bg.on"] == nil and not said("Baganator"), "nothing done: "..broken)
    assert(has(bagsPage(), "\n\nNot set:\n- Baganator's bags: not in this version of it.") and not has(bagsPage(), bagsLine), "the page: "..broken); intro().close:Click()
    lt("disable addons"); assert(#errors == 0 and st("addons") == nil, "and nothing to put back: "..broken)
    promptsTweak = nil; LittleTurtleDB.enabled.OtherAddons = true; login("Aly"); assert(bagsImports == 1 and onIt() and liveOn(NAME), "set up once the function is there: "..broken)
  end
  -- a Baganator whose settings raise an error when they are read
  fresh(bagsOnly); LittleTurtleDB = copy(only)
  promptsTweak = function(when) if when == "early" then BAGANATOR_CONFIG = setmetatable({}, { __index = function() error("baganator broke") end }) end end
  login("Aly"); bagsRan = false; assert(#errors == 0 and bagsImports == 0 and st("addons").status == "applied" and world.ofa.welcomeSeen == "6.0.0", "no error, and the other addons are answered")
  assert(has(bagsPage(), "Baganator's bags: not in this version of it.")); intro().close:Click(); lt("disable addons"); assert(#errors == 0)
  -- the data file has no profile: Baganator is left to the player, and nothing is said of it
  fresh(bagsOnly); LittleTurtleDB = copy(only); newVersion = function(ns) ns.baganatorProfile = nil end
  login("Aly"); assert(bagsImports == 0 and bags() == nil and not has(bagsPage(), "Baganator") and #errors == 0); intro().close:Click()
  newVersion = function(ns) ns.baganatorProfileName = nil end; login("Bo"); assert(bagsImports == 0 and #errors == 0 and not has(bagsPage(), "Baganator")); newVersion = nil

  -- The import fails. It raises an error before it does anything, or does nothing and says
  -- nothing: not done, nothing recorded, the page says how to try again, and no error. It is
  -- not tried again at every login.
  for _, how in ipairs({ "early", "nothing" }) do
    fresh(bagsOnly); LittleTurtleDB = copy(only); bagsImportError = how; login("Aly")
    assert(bagsImports == 1 and bags() == nil and BAGANATOR_CURRENT_PROFILE == "DEFAULT" and #errors == 0 and st("addons").status == "applied" and ns.reloadNeeded == false, "the import failed: "..how)
    assert(st("addons").backup["bg.profile"] == nil and (st("addons").ours or {})["bg.on"] == nil and mine()["bg.profile"] == nil and mine()["bg.welcome"] == nil and not said("Baganator"), "nothing is recorded or said: "..how)
    assert(has(bagsPage(), "\n\nNot set:\n- Baganator's bags: /lt addons tries again.") and not has(bagsPage(), bagsLine) and not has(bagsPage(), "Left to you"), "the page: "..how); intro().close:Click()
    login("Aly"); assert(bagsImports == 0 and bags() == nil, "not tried again by itself: "..how)
    bagsImportError = nil; lt("addons"); assert(bagsImports == 1 and onIt() and liveOn(NAME) and st("addons").backup["bg.profile"].was == "DEFAULT" and said("set up for you: Baganator."), "/lt addons tries again: "..how)
  end
  -- It raises an error after the profile was made and switched to: Baganator's saved data is on
  -- the profile, so that counts, and a reload is asked for.
  fresh(bagsOnly); LittleTurtleDB = copy(only); bagsImportError = "late"; login("Aly")
  assert(#errors == 0 and onIt() and type(bags()) == "table" and ns.reloadNeeded == true and st("addons").ours["bg.on"] == true and st("addons").backup["bg.profile"].was == "DEFAULT" and mine()["bg.profile"] ~= nil)
  -- /lt addons on a character that is on the profile, and the import raises an error: that can't
  -- be told from an import that did nothing. Not counted, nothing said, nothing lost.
  fresh(bagsOnly); LittleTurtleDB = copy(only); login("Aly"); bagsCloseWelcome(); logout(); login("Aly")
  local claim = mine()["bg.profile"]
  for _, how in ipairs({ "early", "late" }) do
    bagsImportError = how; chat = {}; ns.reloadNeeded = false; lt("addons")
    assert(#errors == 0 and not said("Baganator") and ns.reloadNeeded == false and st("addons").ours["bg.on"] == true and st("addons").backup["bg.profile"].was == "DEFAULT" and mine()["bg.profile"] == claim and mine()["bg.welcome"] == nil, "a forced import that failed: "..how)
  end
  bagsImportError = nil
  -- Baganator's settings are something LittleTurtle's text can't be made from: no import, no error
  fresh(bagsOnly); LittleTurtleDB = copy(only); newVersion = function(ns) ns.baganatorProfile.broken = function() end end
  login("Aly"); assert(bagsImports == 0 and #errors == 0 and bags() == nil and has(bagsPage(), "Baganator's bags: /lt addons tries again.")); intro().close:Click(); newVersion = nil

  -- Combat: the pass waits, and with it the import. Nothing of Baganator's is touched in combat.
  fresh(bagsOnly); LittleTurtleDB = copy(only); login("Aly", { combat = true })
  assert(bagsImports == 0 and bags() == nil and BAGANATOR_CURRENT_PROFILE == "DEFAULT" and st("addons").backup["bg.profile"] == nil, "in combat: nothing")
  combat = false; fire("PLAYER_REGEN_ENABLED"); assert(bagsImports == 1 and not bagsInCombat and onIt() and liveOn(NAME), "when combat ends: imported")
  -- and the way back waits for the end of combat too
  combat = true; lt("disable addons"); assert(onIt(), "not pointed back in combat"); combat = false; fire("PLAYER_REGEN_ENABLED"); assert(BAGANATOR_CURRENT_PROFILE == "DEFAULT")

  -- Switched on in the middle of a session: imported at once, live
  fresh(bagsOnly); LittleTurtleDB = copy(only); LittleTurtleDB.enabled.OtherAddons = false; login("Aly"); bagsCloseWelcome()
  assert(bagsImports == 0 and bags() == nil); lt("enable addons"); assert(bagsImports == 1 and onIt() and liveOn(NAME) and not bagsTooEarly and mine()["bg.welcome"] == nil and not has(bagsPage(), "Left to you"))

  -- Baganator's welcome window. The import arrives behind it, and a click on one of its
  -- "Choose" buttons then writes both view types of LittleTurtle's profile. The next login
  -- looks once, before Baganator builds a bag window: when only the two view types differ from
  -- the data file, they are set back.
  local atBagsLogin
  local plainLogin = promptsLogin
  promptsLogin = function(o) atBagsLogin = BAGANATOR_CONFIG and bags() and views() or nil; plainLogin(o) end
  local function behindWelcome() fresh(bagsOnly); LittleTurtleDB = copy(only); login("Aly"); assert(Baganator_WelcomeFrame:IsShown() and mine()["bg.welcome"] == true and views() == "category category") end
  behindWelcome(); bagsChoose("single"); assert(views() == "single single" and liveOn(NAME), "the click lands in LittleTurtle's profile, and holds for the session")
  logout(); login("Aly")
  assert(atBagsLogin == "category category" and views() == "category category" and bagsLive.bag_view_type == "category", "put back before Baganator's own login, in the profile it works with")
  assert(mine()["bg.welcome"] == nil and bagsImports == 0 and #chat == 0 and #errors == 0 and ns.reloadNeeded == false, "by a plain write: no import, nothing said, no reload")
  -- once: a view the player picks in Baganator's settings afterwards stays
  bags().bag_view_type, bags().bank_view_type = "single", "single"; logout(); login("Aly"); assert(views() == "single single" and atBagsLogin == "single single", "the player's own choice later stays")
  -- only one of the two differs (the player changed the bank's view back by hand): still set back
  behindWelcome(); bagsChoose("single"); bags().bank_view_type = "category"; logout(); login("Aly"); assert(views() == "category category")
  -- something else in the profile was changed too: the profile is the player's, and is left
  behindWelcome(); bagsChoose("single"); bags().reduce_spacing = false; logout(); login("Aly"); assert(views() == "single single" and mine()["bg.welcome"] == nil, "left, and not looked at again")
  bags().reduce_spacing = true; logout(); login("Aly"); assert(views() == "single single", "one look only")
  behindWelcome(); bagsChoose("single"); table.remove(bags().category_display_order, 1); logout(); login("Aly"); assert(views() == "single single", "a changed list counts as touched")
  behindWelcome(); bagsChoose("single"); bags().buttons.extra = "show"; logout(); login("Aly"); assert(views() == "single single", "so does a value added to a table")
  -- (what Baganator fills in beside the bundled values does not count as a change)
  behindWelcome(); bagsChoose("single"); bags().bag_view_width = 20; logout(); login("Aly"); assert(views() == "category category")
  -- the welcome closed with its X, or "category" chosen: nothing to set back, and the look is over
  behindWelcome(); bagsCloseWelcome(); logout(); login("Aly"); assert(views() == "category category" and mine()["bg.welcome"] == nil)
  behindWelcome(); bagsChoose("category"); logout(); login("Aly"); assert(views() == "category category" and mine()["bg.welcome"] == nil)
  -- another character logs in next: the profile is the account's, so the look happens there
  behindWelcome(); bagsChoose("single"); logout(); login("Bo"); assert(views() == "category category" and mine()["bg.welcome"] == nil)
  -- Baganator is not loaded at the next login: the look waits for one that has it
  behindWelcome(); bagsChoose("single"); world.addons.Baganator = nil; login("Aly"); assert(mine()["bg.welcome"] == true and #errors == 0)
  world.addons.Baganator = true; login("Aly"); assert(views() == "category category" and mine()["bg.welcome"] == nil)
  -- the profile is gone by then (the player deleted it): nothing to do, and no error
  behindWelcome(); bagsChoose("single"); BAGANATOR_CURRENT_PROFILE = "DEFAULT"; profiles()[NAME] = nil; logout(); login("Aly"); assert(#errors == 0 and bags() == nil and mine()["bg.welcome"] == nil)
  -- the feature was switched off and on in between: on again is a first run again, so the bundled
  -- profile is imported over the one with their click, which is saved and comes back with the switch
  behindWelcome(); bagsChoose("single"); lt("disable addons"); lt("enable addons"); logout(); login("Aly"); assert(views() == "category category")
  lt("disable addons"); assert(views() == "single single", "off again: the profile with their click")
  -- (on an account an earlier version set up, the profile is the player's by then, with their click)
  behindWelcome(); older(); bagsChoose("single"); lt("disable addons"); lt("enable addons"); logout(); login("Aly"); assert(views() == "single single")
  -- no welcome was open when the profile was made (a player who closed it before the pass):
  -- nothing is noted, and a view chosen later stays
  fresh(bagsOnly); LittleTurtleDB = copy(only); login("Aly", { wait = false }); runTimers(0); assert(Baganator_WelcomeFrame:IsShown()); bagsChoose("single"); runTimers()
  assert(bagsImports == 1 and views() == "category category" and mine()["bg.welcome"] == nil and not has(bagsPage(), "Left to you"), "the import comes after the click: LittleTurtle's views")
  bags().bag_view_type = "single"; logout(); login("Aly"); assert(bags().bag_view_type == "single")
  -- /lt addons with the welcome closed takes an old note with it
  behindWelcome(); bagsChoose("single"); lt("addons"); assert(mine()["bg.welcome"] == nil and views() == "category category")
  -- a welcome frame that can't be asked whether it is shown: the import goes ahead without the note
  fresh(bagsOnly); LittleTurtleDB = copy(only); bagsWelcomeBroken = true; login("Aly"); assert(bagsImports == 1 and onIt() and #errors == 0 and mine()["bg.welcome"] == nil)
  fresh(bagsOnly); LittleTurtleDB = copy(only); login("Aly", { wait = false }); runTimers(0); Baganator_WelcomeFrame = "odd"; runTimers(); assert(bagsImports == 1 and onIt() and #errors == 0 and mine()["bg.welcome"] == nil)
  promptsLogin = plainLogin

  -- A later version of LittleTurtle with other values in its data file. A profile that exists
  -- is the player's: nothing in it changes and nothing is said. A new character is still only pointed at it. /lt addons imports the new values.
  fresh(bagsOnly); LittleTurtleDB = copy(only); login("Aly"); bagsCloseWelcome(); logout(); login("Aly"); logout()
  local sigBefore = st("addons").sig
  local looked = 0
  newVersion = function(ns)
    ns.baganatorProfile.reduce_spacing = false; ns.baganatorProfile.brand_new = 7
    local real = ns.features.addons.apply; ns.features.addons.apply = function(...) looked = looked + 1 return real(...) end
  end
  login("Aly")
  -- (the pass looks at the feature once, since 2026-12-02: a character on a profile of its own is
  -- told that the bundled one has changed. The profile itself is still not written, and for a
  -- character that is on it nothing is said)
  assert(#chat == 0 and bagsImports == 0 and looked == 1 and st("addons").sig ~= sigBefore and bags().reduce_spacing == true and bags().brand_new == nil, "an existing profile is not brought up to date")
  login("Bo"); assert(bagsImports == 0 and onIt() and bags().reduce_spacing == true and bags().brand_new == nil, "a new character: the profile as it is")
  bags().bag_view_width = 20; lt("addons"); assert(bagsImports == 1 and bags().reduce_spacing == false and bags().brand_new == 7 and bags().bag_view_width == 12 and liveOn(NAME), "/lt addons: the new values, live")
  newVersion = nil

  -- An install that has the feature already (v3-beta) gets the Baganator part with the update:
  -- the pass sees that there is something new to work with, and says its one line.
  fresh(bagsOnly); LittleTurtleDB = copy(only); newVersion = function(ns) ns.bags.Around = function() return nil end; ns.bags.Apply = function() end end   -- (a version without the part)
  login("Aly"); bagsCloseWelcome(); intro().close:Click(); assert(bags() == nil and st("addons").status == "applied")
  newVersion = nil; logout(); login("Aly")
  assert(bagsImports == 1 and onIt() and liveOn(NAME) and #chat == 2 and chat[1] == thanks and chat[2]:find("brought up to date: Other addons' setup. /lt help shows the details.", 1, true) and not intro(), table.concat(chat, " | "))
  assert(st("addons").backup["bg.profile"].was == "DEFAULT" and mine()["bg.welcome"] == nil)
  login("Aly"); assert(#chat == 0 and bagsImports == 0, "once")
  -- Baganator is installed after the setup: the same at the first login that has it
  fresh({}); LittleTurtleDB = copy(only); login("Aly"); world.addons.Baganator = true; login("Aly")
  assert(bagsImports == 1 and onIt() and said("brought up to date: Other addons' setup."), table.concat(chat, " | "))
  -- and removed again: nothing happens, and nothing is an error; with it back, the character is still on the profile
  world.addons.Baganator = nil; login("Aly"); assert(#errors == 0 and not has(bagsPage(), "Baganator")); intro().close:Click()
  world.addons.Baganator = true; login("Aly"); assert(bagsImports == 0 and onIt() and liveOn(NAME) and #errors == 0)

  -- A new install with every addon and every feature: Baganator is named last in the one line,
  -- the page has its line, and everything fits the window.
  fresh(withBags); login("Aly")
  assert(said("Other addons' setup|r - set up for you: OneForAll, Questie, QuestieTrace, OpenMap, Spoken, Shortest Path, Forever Fishing and Baganator. OpenMap now shares where you are"), table.concat(chat, " | "))
  identical(shown, { traceLine = 1, bagsWelcome = 1 }, "the one window left is Baganator's welcome")
  local everyPage = copy(fullPage); table.insert(everyPage, 9, bagsLine)
  for _, extra in ipairs({ "", "Left to you:", "- Baganator's welcome window: close it. A view picked there lasts until your next login." }) do everyPage[#everyPage + 1] = extra end
  reads(bagsPage(), everyPage, "the page with every addon"); pagesFit("a new install with Baganator")
  for l in (bagsPage().."\n"):gmatch("(.-)\n") do assert(#l <= 120 and not l:find(" - ", 1, true), "a long line, or a dash as an aside: "..l) end
  assert(onIt() and liveOn(NAME) and #errors == 0 and ns.reloadNeeded == true, "(the reload is OneForAll's profile's)")
  -- switched off, the page says what it would do
  lt("disable addons"); assert(has(bagsPage(), "Sets these in the other addons, so they don't ask:") and has(bagsPage(), "\n"..bagsLine)); intro().close:Click()
  -- the worst page there is, with Baganator not set as well: it still fits
  fresh(withBags); LittleTurtleDB = copy(only)
  promptsTweak = function(when)
    if when == "early" then OneForAll.WelcomeDue, OneForAll.ShowNews, OpenMap.MapChangelog, ShortestPathForeverDB.whatsNew, Baganator.API.ImportString = nil, nil, nil, nil, nil end
    if when == "late" then SpokenEnv.Addon.db.profile.Contribute = nil end
  end
  login("Aly"); questieChoose("questie"); map().friendsShare = false
  st("addons").updateError = ("an addon said this and that about its settings "):rep(8)
  assert(has(bagsPage(), "\n- and 3 more\n")); pagesFit("Other addons at its worst, with Baganator")

  -- The manifest: Baganator loads before LittleTurtle, so that the look after its welcome
  -- window finds its settings at LittleTurtle's own load.
  assert((deps..","):find(" Baganator,", 1, true), "Baganator is not in the .toc's OptionalDeps: "..deps)
  -- The docs: what is set, how to get back, where Baganator's settings are now, the welcome
  for _, words in ipairs({ "makes a Baganator profile called \"LittleTurtle\"", "Bags and bank as category groups", "The theme \"Blizzard Black\"", "sorted when they open", "Open Baganator's settings with `/bgr`",
    "A later character is pointed at the profile that is there", "It is saved whole first, and comes back when the step is switched off", "An update of LittleTurtle does not change it", "`/lt addons` makes the profile again",
    "goes back to the one it was on, after a reload", "Baganator's welcome window opens once on a new install", "A view picked in it lasts until your next login", "Not in the profile: where the windows are",
    "`Modules\\OtherAddonsBaganatorData.lua`", "and the Questie and Baganator profile the character was on",
  }) do assert(readme:gsub("\n%s*", " "):find(words, 1, true), "the README does not say: "..words) end
  assert(not readme:find("asks once which bag view", 1, true) and not curseforge:find("asks once which bag view", 1, true), "Baganator no longer asks for the view")
  assert(curseforge:find("LittleTurtle sets it up with categories, sorted when opened", 1, true) and curseforge:find("Baganator's welcome window still opens once", 1, true))

  end

  -- Questie's profile (Modules\OtherAddonsQuestie.lua) ----------------------------------------
  -- Everything above ran with a Questie whose settings object has no profiles to switch: the
  -- way the v3 betas saw every Questie, and what is left for a Questie that has none. From here
  -- Questie is as it really is (see promptsEarly): AceDB profiles, a start-up that ends after
  -- the pass, its handlers for a profile change, and its migrations at every load.
  do
  -- Questie's own defaults for everything LittleTurtle sets in it (QuestieOptionsDefaults.lua, 12.17.0)
  local questieOwn = { iconTheme = "questie", enableObjectives = true, questObjectiveColors = false, questMinimapObjectiveColors = false,
    hideIconsOnContinents = false, hideUnexploredMapIcons = false, mapCoordinatesEnabled = true, minimapCoordinatesEnabled = false, showPartyQuestObjectives = true,
    trackerFollowSuperTracking = false, trackerShowOnlyCurrentZoneQuests = false, hideCompletedQuestObjectives = false,
    trackerColorObjectives = "minimal", trackerSortObjectives = "byZone", sizerHidden = false, trackerShowQuestFocusButtons = true,
    trackerShowPlayButtons = true, trackerFadeMinMaxButtons = false, trackerFontSizeQuest = 10, trackerFontSizeObjective = 10, trackerFontSizeHeader = 12,
    trackerQuestPadding = 4, trackerWidthRatio = 0.20, trackerHeightRatio = 0.50, nameplateEnabled = true, lowLevelStyle = 1, migrationVersion = 0,
    trackerLocked = true, trackerEnabled = true, enableTurnins = true }
  -- What the owner asked for (2026-12-02), value by value: the profile as Other addons' setup
  -- makes it, and what Map marks adds to it (the low-level quests, the nameplate icons, three
  -- kinds of townsfolk). Written out here, not read from the data files.
  local wanted = { mapCoordinatesEnabled = false, enableObjectives = true, questObjectiveColors = true, questMinimapObjectiveColors = true, iconTheme = "custom",
    hideIconsOnContinents = true, hideUnexploredMapIcons = true, showPartyQuestObjectives = false, trackerFollowSuperTracking = true,
    trackerShowOnlyCurrentZoneQuests = true, hideCompletedQuestObjectives = true, trackerColorObjectives = "whiteAndGreen", trackerSortObjectives = "byProximity",
    sizerHidden = true, trackerShowQuestFocusButtons = false, trackerShowPlayButtons = false, trackerFadeMinMaxButtons = true,
    trackerFontSizeQuest = 12, trackerFontSizeObjective = 12, trackerFontSizeHeader = 14, trackerQuestPadding = 8, trackerHeightRatio = 0.60, trackerWidthRatio = 0.15 }
  do -- the data file has exactly these, and Questie's own coordinates at the minimap, which are off by default and stay off
    local bundled = copy(wanted); bundled.minimapCoordinatesEnabled = false
    identical(ns.otherAddons.questieProfile, bundled, "the profile's values in the data file: what was asked for, and nothing that must not be bundled")
  end
  local fromMarks = { lowLevelStyle = 2, enableTurnins = false }   -- (and the nameplate icons, where OneForAll draws its own: further down)
  local pinsOff = { "Flight Master", "Innkeeper", "Mailbox" }
  local neverSet = { "TrackerLocation", "ldbDisplayText", "minimap", "tutorialShowRunesDone", "TrackerWidth", "TrackerHeight" }
  local marksToo = { enabled = { Layout = false, Keybinds = false, GameSettings = false, OneForAllSetup = false } }
  -- o.zone = false: Questie 12.16.0, which has no "only the current zone" setting.
  -- o.db: LittleTurtle's switches (Map marks and Other addons' setup on, unless said).
  local function profileWorld(o)
    o = o or {}
    fresh(o.addons or { Questie = true, QuestieDB = true, ShortestPathForever = true })
    LittleTurtleDB = o.db ~= false and copy(o.db or marksToo) or nil
    local defaults = copy(questieOwn)
    defaults.townsfolkConfig = copy(questieDefaults)
    if o.zone == false then defaults.trackerShowOnlyCurrentZoneQuests = nil end
    world.questieProfileDefaults, world.questieProfiles = defaults, o.profiles or {}
  end
  local function profiles() return world.questieProfiles end
  -- what a profile holds that is not Questie's default, of the settings looked at here: what
  -- its saved file would have of them
  local function differs(profile)
    local out, defaults = {}, world.questieProfileDefaults
    for key, value in pairs(profile) do
      if defaults[key] == nil then   -- (a setting of the mock that no test here looks at)
      elseif type(value) == "table" then
        local inner = {}
        for k, v in pairs(value) do if type(defaults[key]) ~= "table" or defaults[key][k] ~= v then inner[k] = v end end
        if next(inner) ~= nil then out[key] = inner end
      elseif defaults[key] ~= value then out[key] = value end
    end
    return out
  end
  local function on() return Questie.db:GetCurrentProfile() end
  -- every timer, also the ones a timer starts: Questie's start-up, the pass, the look for Questie
  local function settle() for _ = 1, 40 do if #timers == 0 then return end runTimers() end error("the timers never end") end
  local function clean(what) assert(questieReloads == 0 and questieThemes == 0 and #errors == 0, (what or "").." (no reload of the UI, no theme function, no error): "..tostring(errors[1])) end
  -- the profile holds exactly what was asked for, and nothing of what must not be bundled
  -- (a profile that is not in use holds only what differs from Questie's defaults)
  local function asWanted(profile, what, zone)
    for key, value in pairs(wanted) do
      local has = profile[key]
      if has == nil then has = world.questieProfileDefaults[key] end
      if key == "trackerShowOnlyCurrentZoneQuests" and zone == false then
        assert(has == nil, what..": a Questie without the zone setting is not given it")
      else
        assert(has == value, what..": "..key.." is "..tostring(has))
      end
    end
    for _, key in ipairs(neverSet) do assert(profile[key] == nil, what..": "..key.." is not LittleTurtle's to set") end
  end
  local function marksIn(profile, what)
    for key, value in pairs(fromMarks) do assert(profile[key] == value, what..": Map marks' "..key.." is "..tostring(profile[key])) end
    for _, pin in ipairs(pinsOff) do assert(profile.townsfolkConfig[pin] == false, what..": Map marks' townsfolk, "..pin) end
  end
  local function addonLines() local n = 0 for _, text in ipairs(chat) do if text:find("Other addons' setup", 1, true) or text:find("Questie is on", 1, true) then n = n + 1 end end return n end
  local function ours(shared) if shared then return mine() or {} end return st("addons").ours or {} end

  -- A new install's first login. At PLAYER_LOGIN the chooser is answered and nothing else is
  -- touched. At the pass Questie is still starting: no profile is made, nothing is switched.
  profileWorld(); login("Aly", { wait = false })
  assert(on() == "Default" and Questie.db.global.tutorialObjectiveTypeChosen == true and world.cvars.questPOI == "1" and profiles().LittleTurtle == nil, "at PLAYER_LOGIN: the chooser's flag, the game's objectives stay on")
  runTimers()
  assert(Questie.started == true and questieSwitches == 0 and on() == "Default" and profiles().LittleTurtle == nil, "the pass ran while Questie was starting: nothing made, nothing switched")
  assert(st("addons").status == "applied" and st("addons").around:find("questie-profiles:starting", 1, true) and st("addons").backup["qp.active"] == nil, "the feature is applied, and waits")
  assert(st("mapmarks").parts.questie[1] == "profile" and st("mapmarks").parts.nameplates[1] == "profile", "Map marks leaves Questie for the profile")
  identical(profiles().Default.townsfolkConfig, questieDefaults, "and writes nothing into the player's profile")
  assert(helpPage("Other addons' setup"):find("\n- Questie: Blizzard and Questie objectives, its LittleTurtle profile once it has started\n", 1, true), helpPage("Other addons' setup"))
  assert(helpPage("Map marks"):find("\n- Questie: follows once Questie has started.\n", 1, true), helpPage("Map marks"))
  assert(addonLines() == 1 and said("set up for you: OneForAll, Questie and Shortest Path.") and not said("follows once"), "one line, and none about waiting: "..table.concat(chat, " | "))
  -- Then Questie has started: the profile is made and the character switched, without a word
  settle()
  local made = profiles().LittleTurtle
  assert(on() == "LittleTurtle" and questieSwitches == 1 and Questie.db.profile == made, "switched once, through Questie's own SetProfile")
  asWanted(made, "the new profile"); marksIn(made, "the new profile")
  assert(made.migrationVersion == questieMigration, "Questie's migration number is carried over from the profile the character left")
  assert(made.minimapCoordinatesEnabled == false and made.trackerLocked == true, "(what was not asked for is on Questie's own default)")
  identical(profiles().Default, { migrationVersion = questieMigration }, "the profile the character left holds nothing of LittleTurtle's")
  assert(st("addons").backup["qp.active"] == "Default" and ours()["qp.active"] == true and ours(true)["qp.created"] == true and ours(true)["qp.trackerWidthRatio"] == 0.15, "the old profile's name is saved; the ledgers")
  assert(st("addons").around:find("questie-profiles", 1, true) and not st("addons").around:find("starting", 1, true) and st("mapmarks").parts.questie[1] == "applied")
  assert(world.cvars.questPOI == "1" and shown.questieChooser == nil and questieShows.objectives == true and questieShows.theme == "custom" and questieShows.poi == "1", "the game's areas and Questie's icons, both")
  assert(trackerShows.width == 0.15 and trackerShows.play == false and levelDrawn == 2, "Questie drew with the profile")
  assert(addonLines() == 1 and not said("brought up to date"), "the switch says nothing more: "..table.concat(chat, " | "))
  assert(helpPage("Other addons' setup"):find("\n- Questie: Blizzard and Questie objectives, its LittleTurtle profile\n", 1, true), helpPage("Other addons' setup"))
  assert(helpPage("Map marks"):find("\n- Quests: Questie, with the game's own turn-ins and objectives\n", 1, true) and not helpPage("Map marks"):find("Not set", 1, true), helpPage("Map marks"))
  pagesFit("Questie's profile"); clean("a new install")

  -- The next login: Questie loads on the profile, and its migrations do not run on it (they
  -- would give the play and focus buttons back). Nothing is done, nothing is said.
  login("Aly"); settle()
  assert(questieMigrated == 0 and questieSwitches == 0 and on() == "LittleTurtle" and #chat == 0, "nothing at the second login: "..table.concat(chat, " | "))
  asWanted(profiles().LittleTurtle, "at the second login"); marksIn(profiles().LittleTurtle, "at the second login")
  assert(not st("addons").around:find("starting", 1, true), "and the feature does not look stale because Questie starts after the pass"); clean("the second login")
  login("Aly"); settle(); assert(#chat == 0 and questieSwitches == 0, "nor at the third")

  -- A second character: the profile is there, the character is switched to it, nothing in it changes
  local before = copy(profiles().LittleTurtle)
  login("Bo"); settle()
  assert(on() == "LittleTurtle" and questieSwitches == 1 and profiles().LittleTurtle == made and st("addons").backup["qp.active"] == "Default", "a second character joins the profile")
  identical(profiles().LittleTurtle, before, "which stays as it was"); clean("a second character")

  -- A later LittleTurtle with another value: what is still as LittleTurtle wrote it follows,
  -- what the player changed in the profile stays
  made.trackerHeightRatio = 0.70; logout()
  newVersion = function(ns) ns.otherAddons.questieProfile.trackerWidthRatio, ns.otherAddons.questieProfile.trackerHeightRatio = 0.18, 0.55 end
  login("Bo"); settle()
  assert(made.trackerWidthRatio == 0.18 and made.trackerHeightRatio == 0.70, "the untouched value follows, the player's own stays")
  assert((theirs() or {})["qp.trackerHeightRatio"] == true and ours(true)["qp.trackerWidthRatio"] == 0.18 and addonLines() <= 1, "and is remembered as theirs: "..table.concat(chat, " | "))
  assert(trackerShows.width == 0.18, "Questie is told"); clean("an update")
  -- /lt addons sets every value again
  lt("addons"); assert(made.trackerHeightRatio == 0.55 and (theirs() or {})["qp.trackerHeightRatio"] == nil, "/lt addons sets the profile's values again")
  newVersion = nil

  -- A character the player moved to another profile stays there, and nothing is written into
  -- that profile, also not by Map marks
  login("Aly"); settle(); Questie.db:SetProfile("Mine"); profiles().Mine.trackerWidthRatio, profiles().Mine.migrationVersion = 0.25, 57; logout()
  newVersion = function(ns) ns.otherAddons.questieProfile.trackerWidthRatio = 0.17 end
  login("Aly"); settle()
  assert(on() == "Mine" and questieSwitches == 0 and profiles().Mine.trackerWidthRatio == 0.25 and profiles().Mine.townsfolkConfig.Mailbox == true, "the player's own profile is left alone")
  assert((st("addons").theirs or {})["qp.active"] == true and made.trackerWidthRatio == 0.18, "(the profile is brought up to date by a character that is on it)")
  lt("mapmarks")   -- also when Map marks is asked for again
  assert(st("mapmarks").parts.questie[1] == "ownprofile" and st("mapmarks").parts.nameplates[1] == "ownprofile" and profiles().Mine.townsfolkConfig.Mailbox == true and profiles().Mine.lowLevelStyle == 1, "Map marks leaves it alone too")
  assert(not said("Questie"), "and says nothing of it in chat: "..table.concat(chat, " | "))
  assert(helpPage("Map marks"):find("\n- Questie: this character is on another Questie profile.", 1, true), helpPage("Map marks")); clean("a character on its own profile")
  login("Bo"); settle(); assert(on() == "LittleTurtle" and made.trackerWidthRatio == 0.17, "a character that is on the profile brings it up to date")
  newVersion = nil
  -- switched off on the character that left the profile: it is not moved
  login("Aly"); settle(); lt("disable addons"); assert(on() == "Mine" and st("addons") == nil, "off on a character that left the profile: it stays where it is")
  -- (on again is a first apply: the character is put on the profile, and "Mine" is what it goes back to)
  lt("enable addons"); settle(); assert(on() == "LittleTurtle" and st("addons").backup["qp.active"] == "Mine", "on again: applied afresh")
  lt("disable addons"); assert(on() == "Mine", "and off: back on the player's profile"); lt("enable addons"); settle()
  -- on a character that is still on it: back on the one it was on
  login("Bo"); settle(); assert(on() == "LittleTurtle")
  lt("disable addons")
  assert(on() == "Default" and questieSwitches == 1 and profiles().LittleTurtle == made and st("addons") == nil, "off: back on the profile it was on; the LittleTurtle profile stays in Questie's list")
  assert(made.trackerShowPlayButtons == false and made.trackerWidthRatio == 0.17 and made.iconTheme == "custom", "with its values"); clean("switched off")
  -- and on again, which is a first run again: LittleTurtle's values are filled into the profile
  -- that stayed, what it held is saved first, and the switch gives that back
  made.trackerWidthRatio = 0.30; lt("enable addons"); settle()
  assert(on() == "LittleTurtle" and profiles().LittleTurtle.trackerWidthRatio == 0.15 and ours(true)["qp.created"] == true and ours(true)["qp.trackerWidthRatio"] == 0.15, "on again: the profile that is there gets LittleTurtle's values")
  identical(LittleTurtleDB.account.addons["qp.trackerWidthRatio"], { was = 0.30 }, "and what it held is saved first")
  lt("disable addons"); assert(on() == "Default" and profiles().LittleTurtle.trackerWidthRatio == 0.30 and LittleTurtleDB.account.addons == nil, "off again: the profile has the player's value back")
  clean("off and on again")

  -- The profile it was on is gone by the time it is switched off: Questie's "Default"
  profileWorld({ profiles = { Old = { migrationVersion = 57 } } }); world.chars = {}; login("Aly", { wait = false }); me.questieProfile = "Old"
  login("Aly"); settle(); assert(on() == "LittleTurtle" and st("addons").backup["qp.active"] == "Old", "from a profile of the player's own")
  profiles().Old = nil; lt("disable addons"); assert(on() == "Default", "the profile it was on is gone: Questie's Default"); clean("a profile that is gone")

  -- A profile called LittleTurtle that the player made, on an account an earlier version set up:
  -- joined, never written over (the first run is in the block "The first run" below)
  profileWorld({ profiles = { LittleTurtle = { trackerWidthRatio = 0.28, migrationVersion = 57 } } }); older("Aly"); login("Aly"); settle()
  assert(on() == "LittleTurtle" and profiles().LittleTurtle.trackerWidthRatio == 0.28 and profiles().LittleTurtle.trackerShowPlayButtons == true, "the player's own profile of that name is not written over")
  assert(ours(true)["qp.created"] == nil and ours(true)["qp.trackerWidthRatio"] == nil, "and nothing in it is LittleTurtle's")
  newVersion = function(ns) ns.otherAddons.questieProfile.trackerWidthRatio = 0.17 end
  login("Aly"); settle(); assert(profiles().LittleTurtle.trackerWidthRatio == 0.28, "nor at an update"); newVersion = nil; clean("the player's own LittleTurtle profile")

  -- Questie 12.16.0 has no "only the current zone": not written
  profileWorld({ zone = false }); login("Aly"); settle()
  assert(on() == "LittleTurtle"); asWanted(profiles().LittleTurtle, "Questie 12.16.0", false); clean("Questie 12.16.0")

  -- Never before Questie has started, and never in combat (Questie would reload the UI)
  profileWorld(); questieSlow = 100; login("Aly", { wait = false })
  for _ = 1, 40 do runTimers(60) end   -- (a minute and more of looking: forty looks, two seconds apart)
  assert(Questie.started == false and on() == "Default" and profiles().LittleTurtle == nil and #timers > 0, "a Questie that takes its time: looked for, not switched"); clean("a slow Questie")
  settle(); assert(on() == "LittleTurtle" and questieSwitches == 1, "and switched when it has started"); clean("a slow Questie, started")
  -- (a session that ended before Questie had started is picked up by the next login)
  profileWorld(); questieSlow = 100; login("Aly", { wait = false }); runTimers(60); assert(st("addons").around:find("starting", 1, true))
  questieSlow = 5; login("Aly"); settle()
  assert(on() == "LittleTurtle", "the next login picks it up"); clean("a session that ended early")
  profileWorld(); login("Aly", { combat = true }); settle()
  assert(on() == "Default" and questieSwitches == 0, "in combat: nothing"); clean("combat")
  combat = false; fire("PLAYER_REGEN_ENABLED"); settle(); assert(on() == "LittleTurtle", "after combat"); clean("after combat")
  -- (combat begins between the pass and Questie's start)
  profileWorld(); login("Aly"); combat = true; settle()
  assert(on() == "Default" and questieSwitches == 0, "combat at the moment Questie has started: it waits"); clean("combat later")
  combat = false; fire("PLAYER_REGEN_ENABLED"); settle(); assert(on() == "LittleTurtle"); clean("combat later, over")

  -- Switched off while Questie is still starting (right after a login): no switch then either.
  -- It is said, the backup stays, and /lt restore addons finishes it once Questie has started.
  profileWorld(); login("Aly"); settle(); login("Aly", { wait = false }); assert(Questie.started == false and on() == "LittleTurtle")
  lt("disable addons")
  assert(questieSwitches == 0 and on() == "LittleTurtle" and st("addons").restoreError ~= nil and st("addons").backup["qp.active"] == "Default" and said("Questie could not switch back"), "off before Questie has started: it waits: "..table.concat(chat, " | "))
  clean("switched off too early"); settle(); lt("restore addons")
  assert(on() == "Default" and st("addons") == nil, "and /lt restore addons finishes it"); clean("switched off, finished later")

  -- Questie refuses the switch: nothing is left behind, no error, and the feature stays applied
  profileWorld(); world.questieSwitchFails = true; login("Aly"); settle()
  assert(on() == "Default" and profiles().LittleTurtle == nil and st("addons").status == "applied" and st("addons").backup["qp.active"] == nil and #errors == 0, "a switch that fails leaves nothing")
  world.questieSwitchFails = nil; lt("addons"); assert(on() == "LittleTurtle", "/lt addons tries again")
  -- its saved profiles can't be read, or its functions are gone: nothing, no error
  for _, broken in ipairs({ "sv", "current", "loader" }) do
    profileWorld(); promptsTweak = function(when)
      if when ~= "early" then return end
      if broken == "sv" then Questie.db.sv = nil; QuestieConfig = nil
      elseif broken == "current" then Questie.db.GetCurrentProfile = function() error("no") end
      else QuestieLoader = nil end
    end
    login("Aly"); settle()
    assert(#errors == 0 and questieReloads == 0 and st("addons").status == "applied", broken..": no error")
    if broken ~= "loader" then assert(on == nil or profiles().LittleTurtle == nil, broken..": no profile is made") end
    promptsTweak = nil
  end

  -- Without Other addons' setup, Map marks writes into the profile in use, as before
  profileWorld({ db = { enabled = { Layout = false, Keybinds = false, GameSettings = false, OneForAllSetup = false, OtherAddons = false } } }); login("Aly"); settle()
  assert(on() == "Default" and profiles().LittleTurtle == nil and profiles().Default.townsfolkConfig.Mailbox == false and profiles().Default.lowLevelStyle == 2, "Map marks alone: the profile in use"); clean("Map marks alone")
  -- switched on later: Map marks' values move into the profile, and the old profile gets its own back
  lt("enable addons"); settle()
  assert(on() == "LittleTurtle" and profiles().Default.townsfolkConfig.Mailbox == true and profiles().Default.townsfolkConfig.Innkeeper == true and profiles().Default.lowLevelStyle == 1, "Map marks' values leave the old profile")
  assert(LittleTurtleDB.account.mapmarks.questieProfile == "LittleTurtle", "and its backup is the new profile's from here on")
  marksIn(profiles().LittleTurtle, "moved"); clean("Other addons' setup switched on later")
  -- Map marks off: its values in the profile go back to Questie's defaults; the profile is kept
  lt("disable mapmarks"); assert(on() == "LittleTurtle" and profiles().LittleTurtle.townsfolkConfig.Mailbox == true and profiles().LittleTurtle.lowLevelStyle == 1, "Map marks off: its values in the profile are back")
  asWanted(profiles().LittleTurtle, "and the profile's own stay")

  -- Quest icons on top and the low-level quests still follow after a switch
  profileWorld(); login("Aly"); settle()
  assert(questieMap.utils.SetDrawOrder ~= questieDrawOrder and helpPage("Map marks"):find("\n- Quests draw on top of other marks\n", 1, true), "the draw-order hook is in")
  assert(levelDrawn == 2 and levelResets >= 1 and levelResets == levelDraws and not levelsEarly and not levelsInCombat, "the low-level quests were worked out again, after Questie had started"); clean("after a switch")

  -- An install of a v3 beta. The betas wrote into the profile in use: the chooser's two values
  -- and the tracker's seven (Other addons' setup), the townsfolk, the low-level quests and the
  -- nameplate icons (Map marks). Their records are made here by a Questie without profiles.
  -- At the first login with this version each goes back to what it was where it still holds
  -- the beta's value, and what the player changed since stays.
  profileWorld(); local defaults = world.questieProfileDefaults; world.questieProfiles = nil
  login("Aly"); settle()
  local old = world.questie
  assert(old.iconTheme == "blizzard" and old.enableObjectives == false and old.trackerFontSizeHeader == 14 and old.trackerWidthRatio == 0.16 and old.townsfolkConfig.Mailbox == false and old.lowLevelStyle == 2, "(the beta's values in the one profile)")
  old.trackerFontSizeQuest = 15; old.townsfolkConfig.Innkeeper = true; logout()
  world.questieProfiles, world.questieProfileDefaults = { Default = old }, defaults
  old.migrationVersion = 57
  login("Aly", { wait = false })
  assert(old.iconTheme == "questie" and old.enableObjectives == true and world.cvars.questPOI == "1", "at PLAYER_LOGIN the chooser's two profile values are back, before Questie reads them")
  settle()
  assert(on() == "LittleTurtle" and questieSwitches == 1)
  identical(differs(profiles().Default), { trackerFontSizeQuest = 15, migrationVersion = 57 }, "the old profile: everything the beta wrote is back, the player's own size stays")
  asWanted(profiles().LittleTurtle, "after a beta"); marksIn(profiles().LittleTurtle, "after a beta")
  assert(account()["qtk.trackerFontSizeHeader"] == nil and account()["q.iconTheme"] == nil and ours(true)["qtk.trackerFontSizeHeader"] == nil and ours(true)["q.iconTheme"] == nil, "and the beta's backups and claims are gone")
  assert(LittleTurtleDB.account.mapmarks.questieProfile == "LittleTurtle" and LittleTurtleDB.account.mapmarks.questie.Mailbox == true, "Map marks' backup is the new profile's")
  assert(addonLines() <= 1, "one line at most: "..table.concat(chat, " | ")); clean("a beta install")
  login("Aly"); settle(); assert(#chat == 0 and questieMigrated == 0, "and nothing at the login after"); clean("a beta install, the login after")
  -- the beta's second character, still on the old profile: joins, and nothing is written twice
  login("Bo"); settle(); assert(on() == "LittleTurtle"); identical(differs(profiles().Default), { trackerFontSizeQuest = 15, migrationVersion = 57 }, "a second character changes nothing in the old profile"); clean("a beta's second character")

  -- An install of the release v2: Map marks had put the townsfolk off in the one profile, and
  -- there was no Other addons feature. The record has no ledger. The first login with this
  -- version: v2's values leave the old profile, the character is on the new one with all of it.
  local v2Only = { enabled = { Layout = false, Keybinds = false, GameSettings = false, OneForAllSetup = false, OtherAddons = false } }
  local function wasV2() logout(); legacy(); newVersion = nil; LittleTurtleDB.enabled.OtherAddons = nil end   -- (v2 had no such switch: on by default)
  profileWorld({ db = v2Only }); defaults = world.questieProfileDefaults; world.questieProfiles = nil
  newVersion = asV2; login("Aly"); settle(); wasV2()
  old = world.questie
  assert(old.townsfolkConfig.Mailbox == false and old.trackerFontSizeHeader == 12 and st("addons") == nil and (LittleTurtleDB.account.ours or {}).mapmarks == nil, "(v2: the townsfolk, no tracker, no ledger)")
  world.questieProfiles, world.questieProfileDefaults = { Default = old }, defaults
  old.migrationVersion = 57
  login("Aly"); settle()
  assert(on() == "LittleTurtle" and questieSwitches == 1, "v2: switched")
  identical(differs(profiles().Default), { migrationVersion = 57 }, "v2: what it wrote into the old profile is back")
  asWanted(profiles().LittleTurtle, "after v2"); marksIn(profiles().LittleTurtle, "after v2")
  assert(addonLines() <= 1, "v2: one line at most: "..table.concat(chat, " | ")); clean("a v2 install")
  login("Aly"); settle(); assert(#chat == 0, "v2: nothing at the login after: "..table.concat(chat, " | "))
  -- a player of v2 who had put the mailboxes back by hand: that is theirs, in the old profile
  profileWorld({ db = v2Only }); defaults = world.questieProfileDefaults; world.questieProfiles = nil
  newVersion = asV2; login("Aly"); settle(); world.questie.townsfolkConfig.Mailbox = true; world.questie.townsfolkConfig.Banker = true; wasV2()
  old = world.questie; world.questieProfiles, world.questieProfileDefaults = { Default = old }, defaults; old.migrationVersion = 57
  login("Aly"); settle()
  identical(differs(profiles().Default), { migrationVersion = 57, townsfolkConfig = { Banker = true } }, "v2: the player's own pins stay in the old profile"); clean("a v2 install with hand changes")

  -- Everything installed and every feature on: the nameplate icons too (OneForAll draws its
  -- own, with the bundled profile), Baganator beside it, one line in chat per feature
  profileWorld({ addons = everyAddon, db = false }); world.addons.Baganator = true; LittleTurtleDB = nil
  login("Aly"); settle()
  assert(on() == "LittleTurtle" and BAGANATOR_CURRENT_PROFILE == "LittleTurtle" and profiles().LittleTurtle.nameplateEnabled == false, "the whole setup: both profiles, Questie's nameplate icons off")
  asWanted(profiles().LittleTurtle, "the whole setup"); marksIn(profiles().LittleTurtle, "the whole setup")
  assert(OpenMapDB.worldmap.pinsShareGroup == true and OpenMapDB.worldmap.pinsGroupAdd == true and world.cvars.Sound_MusicVolume == "1" and levels().Sound_MusicVolume == 0.2, "(and the rest of the December setup beside it)")
  for _, title in ipairs({ "Interface layout", "Keybindings", "Game settings", "Quest and vendor helpers", "Map marks", "Other addons' setup" }) do
    local n = 0
    for _, text in ipairs(chat) do if text:find("|cffaaaaaa"..title.."|r", 1, true) then n = n + 1 end end
    assert(n == 1, title..": "..n.." lines in chat at the first login")
  end
  lt("help"); pagesFit("both profiles with the whole setup"); clean("the whole setup")
  login("Aly"); settle(); assert(#chat == 0 and questieSwitches == 0, "the whole setup: nothing at the second login: "..table.concat(chat, " | "))
  -- (Baganator's profile does not wait for Questie)
  profileWorld({ db = only }); world.addons.Baganator = true; questieSlow = 100; login("Aly", { wait = false }); runTimers(60)
  assert(on() == "Default" and BAGANATOR_CURRENT_PROFILE == "LittleTurtle", "waiting for Questie does not hold the Baganator profile back")

  -- The first run, and a profile called LittleTurtle that was there already -----------------------
  -- On an account LittleTurtle has no record of, such a profile is the player's own (or what an
  -- earlier install left behind). LittleTurtle's values are filled into it, each value it held
  -- saved first, and the switch gives them back. (The owner, 2026-12-02: on the first run the
  -- player must end up with LittleTurtle's setup, not a mix.)
  local namesake = { trackerWidthRatio = 0.28, trackerFontSizeQuest = 16, trackerSortObjectives = "byLevel", migrationVersion = 57 }
  profileWorld({ profiles = { LittleTurtle = copy(namesake) } }); login("Aly"); settle()
  assert(on() == "LittleTurtle" and questieSwitches == 1, "joined"); asWanted(profiles().LittleTurtle, "a first run fills LittleTurtle's values into the profile of that name"); marksIn(profiles().LittleTurtle, "and Map marks' too")
  local saved = LittleTurtleDB.account.addons
  identical(saved["qp.trackerWidthRatio"], { was = 0.28 }, "what it held is saved first"); assert(saved["qp.trackerFontSizeQuest"].was == 16 and saved["qp.trackerSortObjectives"].was == "byLevel")
  assert(saved["qp.trackerQuestPadding"].was == 4 and saved["qp.iconTheme"].was == "questie" and ours(true)["qp.created"] == true and ours(true)["qp.trackerWidthRatio"] == 0.15 and st("addons").backup["qp.active"] == "Default", "(and Questie's defaults in it, which the player had not changed)")
  assert(profiles().LittleTurtle.migrationVersion == 57, "its own migrations stay its own"); clean("the namesake profile on a first run")
  -- a later login changes nothing; a hand change after the first run is left; an update follows what is still LittleTurtle's
  local backups = plain(saved)
  login("Aly"); settle(); assert(#chat == 0 and questieSwitches == 0, "once: "..table.concat(chat, " | ")); identical(LittleTurtleDB.account.addons, backups)
  profiles().LittleTurtle.trackerFontSizeQuest = 20; logout()
  newVersion = function(ns) ns.otherAddons.questieProfile.trackerWidthRatio = 0.17; ns.otherAddons.questieProfile.trackerFontSizeQuest = 13 end
  login("Aly"); settle(); assert(profiles().LittleTurtle.trackerFontSizeQuest == 20 and profiles().LittleTurtle.trackerWidthRatio == 0.17, "a hand change is left, the rest follows a later version")
  identical(LittleTurtleDB.account.addons, backups, "and the backup stays what was there before LittleTurtle"); newVersion = nil
  -- switched off: back on the profile it was on, and the namesake holds what the player had in
  -- it; the one value they changed since stays as they have it
  logout(); login("Aly"); settle(); lt("restore all")
  local back = copy(namesake); back.trackerFontSizeQuest = 20
  assert(on() == "Default" and LittleTurtleDB.account.addons == nil and LittleTurtleDB.account.ours == nil, "off: nothing of LittleTurtle's is left")
  identical(differs(profiles().LittleTurtle), back, "off: the namesake profile holds what the player had in it"); clean("the namesake profile switched off")
  -- a character that was on the namesake already: filled in place, nothing to switch, and back in place
  profileWorld({ profiles = { LittleTurtle = copy(namesake) } }); world.chars = {}; login("Aly", { wait = false }); me.questieProfile = "LittleTurtle"
  login("Aly"); settle()
  assert(on() == "LittleTurtle" and questieSwitches == 0 and st("addons").backup["qp.active"] == nil and LittleTurtleDB.account.addons["qp.trackerWidthRatio"].was == 0.28, "already on it: filled in place"); asWanted(profiles().LittleTurtle, "already on the namesake")
  lt("restore all"); assert(on() == "LittleTurtle" and questieSwitches == 0, "off: it stays where the player had it")
  identical(differs(profiles().LittleTurtle), namesake, "with the values the player had"); clean("already on the namesake")
  -- /lt defaults on an account an earlier version set up, where the namesake was used as it is:
  -- the command is a first run, so it fills the profile and saves what was there
  profileWorld({ profiles = { LittleTurtle = copy(namesake) } }); older("Aly"); login("Aly"); settle()
  assert(profiles().LittleTurtle.trackerWidthRatio == 0.28 and ours(true)["qp.created"] == nil, "(an earlier version's account: used as it is)")
  chat = {}; lt("defaults"); asWanted(profiles().LittleTurtle, "/lt defaults fills the namesake"); assert(LittleTurtleDB.account.addons["qp.trackerWidthRatio"].was == 0.28 and ours(true)["qp.created"] == true)
  assert(not ns:Redoing() and not ns:FirstRun(true) and not ns:FirstRun(false), "the command is a first run only while it runs: the account is an earlier version's again afterwards")
  lt("restore all"); identical(differs(profiles().LittleTurtle), namesake, "and the switch still gives back what was there"); clean("/lt defaults on the namesake")
  -- A character that is new to LittleTurtle, on an account an earlier version set up: the
  -- account's things stay as that account has them, the character's own things are its first run
  profileWorld({ addons = { Questie = true, QuestieDB = true, ShortestPathForever = true, OpenMap = true } }); older("Aly"); login("Aly"); settle()
  map().moveFade = 0.5   -- (a hand change of the account's, which stays the player's)
  login("Bo", { wait = false }); OpenMapCharDB.worldmap.unexploredOwn, OpenMapCharDB.worldmap.unexplored = true, "dim"; settle()
  identical(LittleTurtleDB.firstRun, { account = false, ["Aly-Realm"] = false, ["Bo-Realm"] = true }, "the account is an earlier version's, the new character is not")
  assert(not OpenMapCharDB.worldmap.unexploredOwn and st("mapmarks").backup.unexploredOwn == true and map().moveFade == 0.5, "its own choice for unexplored areas is switched off, saved first; the account's hand change stays")
  login("Aly", { wait = false }); OpenMapCharDB.worldmap.unexploredOwn, OpenMapCharDB.worldmap.unexplored = true, "dim"; settle()
  login("Aly"); settle(); assert(OpenMapCharDB.worldmap.unexploredOwn == true, "and the character the earlier version set up keeps its own"); clean("a new character on an earlier version's account")

  -- The first run with everything installed and used before, every feature on --------------------
  -- OneForAll with a profile called LittleTurtle of the player's own, an Edit Mode layout of that
  -- name, a character's own choice for unexplored areas in OpenMap, the settings of OpenMap,
  -- Shortest Path and Questie set the player's way, game settings and the minimap tracking off
  -- LittleTurtle's values. After the first login all of it is LittleTurtle's; every previous
  -- value is in a backup; switching everything off gives every one of them back.
  local function used()
    profileWorld({ addons = everyAddon, db = false }); world.addons.Baganator = true
    LittleTurtleDB = { enabled = { Layout = false, Keybinds = false, GameSettings = false, OneForAllSetup = false, MapMarks = false, OtherAddons = false } }
    login("Aly", { layout = 3 }); settle()   -- the addons without LittleTurtle's setup: the player uses them
    -- a layout and a OneForAll profile that carry LittleTurtle's name, and are the player's
    world.layouts = { { layoutName = "LittleTurtle", layoutType = 1, mine = "layout" }, { layoutName = "Raid", layoutType = 1 } }; me.activeLayout = 4
    world.ofa.profiles.LittleTurtle = { qol = { autoAccept = false, mine = "profile" }, windowAlpha = 0.5 }
    -- OpenMap, Shortest Path and Questie the player's way
    local om = world.openmap.worldmap
    om.flight, om.unexplored, om.playerArrowOnTop, om.moveFade, om.pinsShareGroup, om.pinsGroupAdd = true, "dim", false, 0.3, false, false
    OpenMapCharDB.worldmap.unexploredOwn, OpenMapCharDB.worldmap.unexplored = true, "show"
    world.spf.townServices, world.spf.townServiceRepair, world.spf.nearbyMapButton, world.spf.townServiceKinds = "city", false, true, { repair = false }
    Questie.db.profile.townsfolkConfig.Mailbox, Questie.db.profile.lowLevelStyle, Questie.db.profile.trackerFontSizeQuest = true, 3, 16
    -- the game: a setting off LittleTurtle's value, and the minimap tracking
    world.cvars.statusTextDisplay = "PERCENT"; me.tracking.Repair, me.tracking.TaxiNode = true, false
    logout(); login("Aly"); settle()
    LittleTurtleDB = nil   -- LittleTurtle is installed
  end
  local function state()
    local om, q = world.openmap.worldmap, profiles().Default
    return plain({ layout = world.layouts[1], active = me.activeLayout, ofa = world.ofa.profiles.LittleTurtle, ofaOn = me.ofa.profile,
      om = { flight = om.flight, unexplored = om.unexplored, arrow = om.playerArrowOnTop, fade = om.moveFade, send = om.pinsShareGroup, add = om.pinsGroupAdd, own = OpenMapCharDB.worldmap.unexploredOwn, ownValue = OpenMapCharDB.worldmap.unexplored },
      spf = { level = world.spf.townServices, repair = world.spf.townServiceRepair, button = world.spf.nearbyMapButton, kinds = world.spf.townServiceKinds },
      questie = differs(q), questieOn = on(), loot = world.cvars.statusTextDisplay, tracking = { Repair = me.tracking.Repair, TaxiNode = me.tracking.TaxiNode }, bagsOn = BAGANATOR_CURRENT_PROFILE })
  end
  used(); local had = state()
  assert(had.layout.mine == "layout" and had.active == 4 and had.ofa.qol.mine == "profile" and had.questie.trackerFontSizeQuest == 16 and had.om.own == true and had.questieOn == "Default", "(the player's own setup, before LittleTurtle)")
  login("Aly"); settle()
  -- the layout and the OneForAll profile of LittleTurtle's name are the bundled ones now, the character on them
  assert(world.layouts[1].bundled == true and world.layouts[1].length == #ns.layoutString and world.layouts[1].mine == nil and me.activeLayout == 3, "the layout of that name is replaced by the bundled one, and active")
  assert(world.ofa.profiles.LittleTurtle.qol.autoAccept == true and world.ofa.profiles.LittleTurtle.qol.mine == nil and me.ofa.profile == "LittleTurtle", "the OneForAll profile of that name is the bundled one")
  assert(LittleTurtleDB.account.layout.replaced.mine == "layout" and LittleTurtleDB.account.oneforall.stored.qol.mine == "profile" and LittleTurtleDB.account.oneforall.stored.windowAlpha == 0.5, "both saved whole first")
  assert(LittleTurtleDB.account.ours.layout.layout ~= nil and LittleTurtleDB.account.ours.oneforall["qol.autoAccept"] == true and (LittleTurtleDB.account.theirs or {}).layout == nil and (LittleTurtleDB.account.theirs or {}).oneforall == nil, "and in the ledger as LittleTurtle's, nothing as the player's")
  -- OpenMap, Shortest Path, Questie, the game
  assert(map().flight == false and map().unexplored == "hide" and map().playerArrowOnTop == true and map().moveFade == 0.8 and map().pinsShareGroup == true and map().pinsGroupAdd == true, "OpenMap's settings are LittleTurtle's")
  assert(not OpenMapCharDB.worldmap.unexploredOwn and OpenMapCharDB.worldmap.unexplored == "show" and openMapDrawn.unexplored == "hide" and st("mapmarks").backup.unexploredOwn == true and st("mapmarks").ours["omc.unexploredOwn"] == false,
    "the character's own choice for unexplored areas is switched off, saved first: the account's value shows")
  assert(st("mapmarks").parts.openmap[2] == nil and not helpPage("Map marks"):find("own OpenMap choice", 1, true), "and nothing is said to be left")
  assert(world.spf.townServices == ns.mapMarks.shortestPath.level and world.spf.townServiceRepair == true and world.spf.nearbyMapButton == false and world.spf.townServiceKinds.repair == nil, "Shortest Path's layer, its switch, its button, and the filter choice that said otherwise")
  assert(on() == "LittleTurtle" and profiles().LittleTurtle.townsfolkConfig.Mailbox == false and profiles().LittleTurtle.lowLevelStyle == 2, "Questie: on LittleTurtle's profile"); asWanted(profiles().LittleTurtle, "the first run")
  identical(differs(profiles().Default), had.questie, "the player's own Questie profile is not written")
  assert(world.cvars.statusTextDisplay == "BOTH" and me.tracking.Repair == false and me.tracking.TaxiNode == true and BAGANATOR_CURRENT_PROFILE == "LittleTurtle", "the game's settings, the tracking, Baganator")
  for _, key in ipairs({ "layout", "keybinds", "settings", "oneforall", "mapmarks", "addons" }) do assert(status(key) == "applied", key.." is "..tostring(status(key))) end
  lt("help"); pagesFit("the first run over a player's own setup"); clean("the first run over a player's own setup")
  -- a later login changes nothing, and a hand change after the first run is left
  local ledgers = plain(LittleTurtleDB.account)
  login("Aly"); settle(); assert(#chat == 0, "a later login says nothing: "..table.concat(chat, " | ")); identical(plain(LittleTurtleDB.account), ledgers, "and records nothing new")
  map().moveFade = 0.5; world.cvars.statusTextDisplay = "PERCENT"; OpenMapCharDB.worldmap.unexploredOwn = true
  login("Aly"); settle(); assert(map().moveFade == 0.5 and world.cvars.statusTextDisplay == "PERCENT" and OpenMapCharDB.worldmap.unexploredOwn == true and #chat == 0, "hand changes after the first run are left")
  -- a second character: the account's things are done (the hand changes stay); its own things are its first run
  login("Bo", { layout = 2 }); OpenMapCharDB.worldmap.unexploredOwn, OpenMapCharDB.worldmap.unexplored = true, "dim"; settle()
  login("Bo"); settle()
  assert(map().moveFade == 0.5 and world.cvars.statusTextDisplay == "PERCENT" and me.activeLayout == 3 and me.ofa.profile == "LittleTurtle" and world.layouts[1].bundled == true and layoutSaves == 0, "a second character: the account's things as they are")
  assert(LittleTurtleDB.account.layout.replaced.mine == "layout" and LittleTurtleDB.account.oneforall.stored.qol.mine == "profile", "the backups are not written over")
  -- /lt defaults: the hand changes are LittleTurtle's values again, and the backups still hold what was there before LittleTurtle
  login("Aly"); settle(); chat = {}; lt("defaults")
  assert(map().moveFade == 0.8 and world.cvars.statusTextDisplay == "BOTH" and not OpenMapCharDB.worldmap.unexploredOwn and LittleTurtleDB.account.theirs == nil, "/lt defaults: everything is LittleTurtle's again, and nothing is marked as the player's")
  assert(LittleTurtleDB.account.layout.replaced.mine == "layout" and LittleTurtleDB.account.oneforall.stored.qol.mine == "profile" and LittleTurtleDB.account.mapmarks.openmap.moveFade == 0.3 and LittleTurtleDB.account.cvars.statusTextDisplay == "PERCENT", "and the backups are what was there before LittleTurtle")
  -- switched off, all of it: every previous value is back
  lt("restore all"); settle()
  local now = state()
  had.ofaOn = "Default"   -- (as before; listed for the comparison below)
  identical(now, had, "everything off: the player's own setup is back, every value of it")
  identical(LittleTurtleDB.account, {}, "and LittleTurtle keeps nothing"); clean("everything off")
  login("Bo"); settle(); assert(OpenMapCharDB.worldmap.unexploredOwn == true and me.activeLayout == 2 and me.ofa.profile == "Default", "the second character puts its own things back at its next login")

  -- /lt defaults ----------------------------------------------------------------------------------
  -- The owner, 2026-12-02: "one of our commands should apply everything as if it were a first
  -- run". After hand changes in every feature and in each other addon it sets all of it to
  -- LittleTurtle's values again; the backups still hold what was there before LittleTurtle, so
  -- switching everything off afterwards gives that back; a feature that is switched off is not
  -- touched; in combat it waits; one line in chat.
  used(); had = state(); login("Aly"); settle()
  lt("disable gamesettings"); world.cvars.statusTextDisplay = "VALUE"; had.loot = "VALUE"   -- (a feature that is off, and a setting of its own the player sets then)
  SetBinding("Z", "MACRO Mine"); SaveBindings(1)                                             -- a key of the scheme
  world.layouts[1].tweaked = true; me.activeLayout = 4                                       -- the layout edited, and another one active
  world.ofa.qol.autoAccept = false                                                           -- OneForAll's profile
  map().moveFade = 0.5; world.spf.townServices = "capitals"; me.tracking.Repair = true       -- Map marks: OpenMap, Shortest Path, the tracking,
  profiles().LittleTurtle.townsfolkConfig.Mailbox = true; map().pinsShareGroup, map().pinsGroupAdd = false, false   --   Questie's pins, and both pin settings switched off
  profiles().LittleTurtle.trackerFontSizeQuest = 20; levels().Sound_MusicVolume = 0.7        -- the other addons: Questie's profile, Forever Fishing,
  world.spf.whatsNew = true; me.spoken.Contribute.HideFeedback = false                       --   Shortest Path's notice, Spoken's invitation
  logout(); login("Aly"); settle(); assert(#chat == 0 and bound.Z == "MACRO Mine" and map().moveFade == 0.5 and levels().Sound_MusicVolume == 0.7, "(by itself LittleTurtle leaves all of that)")
  combat = true; chat = {}; lt("defaults")
  assert(#chat == 1 and chat[1]:find("you're in combat. LittleTurtle's setup is put back when combat ends.", 1, true) and bound.Z == "MACRO Mine" and map().moveFade == 0.5, "in combat: said, and nothing done")
  combat = false; chat = {}; fire("PLAYER_REGEN_ENABLED"); settle()
  assert(bound.Z == "ACTIONBUTTON1" and world.layouts[1].bundled == true and not world.layouts[1].tweaked and me.activeLayout == 3 and world.ofa.qol.autoAccept == true, "/lt defaults: the key, the layout, OneForAll's profile")
  assert(map().moveFade == 0.8 and world.spf.townServices == ns.mapMarks.shortestPath.level and me.tracking.Repair == false and profiles().LittleTurtle.townsfolkConfig.Mailbox == false, "Map marks' parts")
  assert(profiles().LittleTurtle.trackerFontSizeQuest == 12 and levels().Sound_MusicVolume == 0.2 and world.spf.whatsNew == false and me.spoken.Contribute.HideFeedback == true, "the other addons")
  -- (the sharing exception: pin sending the player switched off after LittleTurtle had set it stays off)
  assert(map().pinsShareGroup == false and map().pinsGroupAdd == true, "pin sending stays off; receiving is no sharing and is set")
  identical(LittleTurtleDB.account.theirs, { mapmarks = { ["om.pinsShareGroup"] = true } }, "every other \"left as you have it\" mark is gone")
  for _, key in ipairs({ "layout", "keybinds", "oneforall", "mapmarks", "addons" }) do assert(st(key).theirs == nil and status(key) == "applied", key) end
  -- the feature that is off was not touched, and has no record
  assert(world.cvars.statusTextDisplay == "VALUE" and st("settings") == nil and status("settings") == "off", "a feature that is switched off stays off and untouched")
  -- one line
  assert(#chat == 2 and chat[1]:find("Baganator: thanks", 1, true) and chat[2] == "|cff4fc37aLittleTurtle|r: back on LittleTurtle's setup: Interface layout, Keybindings, Quest and vendor helpers, Map marks and Other addons' setup. Type /reload to finish.", table.concat(chat, " | "))
  -- the backups are what was there before LittleTurtle, not what the player had made of things since
  assert(LittleTurtleDB.account.layout.replaced.mine == "layout" and LittleTurtleDB.account.oneforall.stored.qol.mine == "profile" and LittleTurtleDB.account.mapmarks.openmap.moveFade == 0.3
    and LittleTurtleDB.account.mapmarks.shortestpath.level == "city" and st("layout").backup.index == 4 and LittleTurtleDB.account.keybinds.snapshot.Z ~= "MACRO Mine", "the backups still hold what was there before LittleTurtle")
  -- a second character: its own things, and the account's once more
  login("Bo"); settle(); me.tracking.Repair = true; map().moveFade = 0.5; chat = {}; lt("defaults")
  assert(me.tracking.Repair == false and map().moveFade == 0.8 and LittleTurtleDB.account.mapmarks.openmap.moveFade == 0.3, "a second character: /lt defaults sets its own things and the account's; the backup stands")
  login("Aly"); settle(); assert(#chat == 0, "and the first character has nothing to do at its next login: "..table.concat(chat, " | "))
  -- switched off afterwards: what was there before LittleTurtle is back
  lt("restore all"); settle(); had.ofaOn = "Default"
  identical(state(), had, "everything off after /lt defaults: the player's own setup is back"); clean("/lt defaults")
  -- with every part switched off there is nothing to do
  chat = {}; lt("defaults"); assert(#chat == 1 and chat[1]:find("every part is switched off", 1, true), chat[1])

  -- An update that is waiting in Questie's profile, and /lt reconcile -----------------------------
  -- A value of the profile the player changed, which a later version changes too: waiting, and
  -- taken by /lt reconcile. One they changed that stays the same: left.
  local waits = "Other addons' setup has an update waiting for what you changed. /lt reconcile takes LittleTurtle's version."
  profileWorld(); login("Aly"); settle()
  profiles().LittleTurtle.trackerWidthRatio, profiles().LittleTurtle.trackerFontSizeQuest = 0.30, 20; logout()
  newVersion = function(ns) ns.otherAddons.questieProfile.trackerWidthRatio = 0.17 end
  login("Aly"); settle()
  assert(profiles().LittleTurtle.trackerWidthRatio == 0.30 and said(waits) and status("addons") == "update", table.concat(chat, " | "))
  identical(LittleTurtleDB.account.missed, { addons = { ["qp.trackerWidthRatio"] = "told" } }, "the value with an update, not the other hand change")
  login("Aly"); settle(); assert(#chat == 0, "said once")
  chat = {}; lt("reconcile"); settle()
  assert(profiles().LittleTurtle.trackerWidthRatio == 0.17 and profiles().LittleTurtle.trackerFontSizeQuest == 20 and LittleTurtleDB.account.missed == nil and status("addons") == "applied", "/lt reconcile takes that value and leaves the other")
  identical(LittleTurtleDB.account.theirs, { addons = { ["qp.trackerFontSizeQuest"] = true } }); assert(said("took LittleTurtle's version: Other addons' setup."), table.concat(chat, " | ")); clean("reconcile in Questie's profile")
  -- A character on a Questie profile of its own, when the bundled profile changes: the whole
  -- is waiting, the page says what /lt reconcile does, and it puts the character on the profile
  newVersion = nil; profileWorld(); login("Aly"); settle(); Questie.db:SetProfile("Mine"); profiles().Mine.trackerWidthRatio, profiles().Mine.migrationVersion = 0.25, 57; logout()
  login("Aly"); settle(); assert(#chat == 0 and on() == "Mine", "(nothing while nothing of LittleTurtle's changed)")
  newVersion = function(ns) ns.otherAddons.questieProfile.trackerWidthRatio = 0.17 end
  login("Aly"); settle()
  assert(on() == "Mine" and st("addons").missed["qp.active"] == "told" and said(waits), table.concat(chat, " | "))
  assert(begins(helpPage("Other addons' setup"), "|cffffd100An update is waiting for something you changed.|r\n- /lt reconcile puts this character on LittleTurtle's profile, with its new values.\n\n"), helpPage("Other addons' setup"))
  lt("help"); pagesFit("an update waiting for a character on its own Questie profile"); intro().close:Click()
  chat = {}; lt("reconcile"); settle()
  assert(on() == "LittleTurtle" and profiles().LittleTurtle.trackerWidthRatio == 0.17 and profiles().Mine.trackerWidthRatio == 0.25 and st("addons").missed == nil and st("addons").theirs == nil, "/lt reconcile: on LittleTurtle's profile, the player's own untouched")
  assert(st("addons").backup["qp.active"] == "Default" and st("mapmarks").parts.questie[1] ~= "ownprofile" and profiles().LittleTurtle.townsfolkConfig.Mailbox == false, "the first backup stands, and Map marks follows"); clean("reconcile for a character on its own Questie profile")
  newVersion = nil
  assert((questieReloadsEver or 0) == 0, "Questie never had to reload the UI in any of this")
  end

  do
    -- Spoken's settings (the owner's list, 2026-12-02) ------------------------------------------
    -- Quest lines read once for the account (Spoken Quests' own settings object, the account's);
    -- the story panel beside the map off, places found before not read again, books stop when
    -- closed, the narrator locked (Spoken's profile, which is the character's own); and the
    -- subtitles just above the cast bar, { top = 452, x = 0 }, one place for the account, written
    -- only while the player has not dragged them. Written at PLAYER_LOGIN, when Spoken and its
    -- modules have made their tables.
    local quests, setters
    -- o.modules = false: Spoken without its Places and Readables modules; o.quests = false: without Spoken Quests
    local function spokenWorld(o)
      o = o or {}
      fresh({ Spoken = true }); LittleTurtleDB = copy(only); quests, setters = {}, { skip = 0, panel = 0 }
      promptsTweak = function(when)
        if when ~= "late" then return end
        local profile = SpokenEnv.Addon.db.profile
        if o.modules ~= false then
          profile.Modules = profile.Modules or { Places = { showMapPanel = true, autoplayExplored = false }, Readables = { stopOnClose = false } }
          -- (Spoken Places switches "places found before" on once per profile when it loads, behind a marker)
          local places = profile.Modules.Places
          if not places.autoplayExploredTurnedOn then places.autoplayExplored, places.autoplayExploredTurnedOn = true, true end
          SpokenPlaces = { SetMapPanelShown = function(self, shown)
            assert(self == SpokenPlaces and type(shown) == "boolean", "SpokenPlaces:SetMapPanelShown(shown)")
            setters.panel = setters.panel + 1; places.showMapPanel = shown
          end }
        else SpokenPlaces = nil end
        profile.Frame = profile.Frame or { LockFrame = false }
        SpokenEnv.Subtitle = { frame = {}, placed = 0, Place = function(self) assert(self == SpokenEnv.Subtitle, "Subtitle:Place()") self.placed = self.placed + 1 end }
        VoiceOver = o.quests ~= false and setmetatable({ Addon = { db = { global = quests }, SetSkipsHeardQuestLines = function(self, on)
          assert(self == VoiceOver.Addon, "Addon:SetSkipsHeardQuestLines(on)")
          setters.skip = setters.skip + 1; self.db.global.SkipHeardQuestLines = on and true or false
        end } }, { __index = _G }) or nil
      end
    end
    local function sp() return SpokenEnv.Addon.db end
    local function has(text, words) return text:find(words, 1, true) ~= nil end
    local function asSet(what)
      local profile = sp().profile
      assert(quests.SkipHeardQuestLines == true, what..": quest lines once per account")
      assert(profile.Modules.Places.showMapPanel == false and profile.Modules.Places.autoplayExplored == false, what..": the story panel and the places found before")
      assert(profile.Modules.Readables.stopOnClose == true and profile.Frame.LockFrame == true, what..": books stop when closed; the narrator is locked")
    end
    identical(ns.otherAddons.spokenPlayback, { SkipHeardQuestLines = true, showMapPanel = false, autoplayExplored = false, stopOnClose = true, LockFrame = true, Subtitle = { top = 452, x = 0 } }, "what is set in Spoken")

    spokenWorld(); login("Aly", { wait = false })
    asSet("at PLAYER_LOGIN, before the pass"); identical(sp().global.Layout.Subtitle, { top = 452, x = 0 }, "the subtitles just above the cast bar")
    assert(setters.skip == 1 and setters.panel == 1 and SpokenEnv.Subtitle.placed == 1, "through Spoken's own setters where it has them, and the subtitle is placed")
    assert(account()["spoken.SkipHeardQuestLines"] ~= nil and account()["spoken.SkipHeardQuestLines"].was == nil and account()["spoken.Subtitle"] ~= nil and account()["spoken.showMapPanel"] == nil, "the account's two are saved for the account")
    local backup = st("addons").backup
    assert(backup["spoken.showMapPanel"].was == true and backup["spoken.autoplayExplored"].was == true and backup["spoken.stopOnClose"].was == false and backup["spoken.LockFrame"].was == false, "the profile's four with the character")
    runTimers(); assert(#errors == 0 and has(helpPage("Other addons' setup"), "subtitles just above the cast bar"), helpPage("Other addons' setup"))
    login("Aly"); asSet("the next login"); assert(#chat == 0 and setters.skip == 1 and setters.panel == 1 and SpokenEnv.Subtitle.placed == 0, "nothing again: "..table.concat(chat, " | "))
    -- a second character has a Spoken profile of its own: its four are set; the account's two are there
    login("Bo"); asSet("a second character"); assert(setters.skip == 1 and setters.panel == 2 and st("addons").backup["spoken.LockFrame"].was == false and st("addons").backup["spoken.Subtitle"] == nil)
    -- changed by hand since: the lock off, the subtitles dragged. A later LittleTurtle leaves both
    sp().profile.Frame.LockFrame = false; sp().global.Layout.Subtitle = { top = 300, x = 20 }; logout()
    newVersion = function(ns) ns.otherAddons.spokenPlayback.Subtitle = { top = 600, x = 0 }; ns.otherAddons.spokenPlayback.stopOnClose = false end
    login("Bo")
    assert(sp().profile.Frame.LockFrame == false and sp().profile.Modules.Readables.stopOnClose == false, "the player's own lock stays; what is still LittleTurtle's follows")
    identical(sp().global.Layout.Subtitle, { top = 300, x = 20 }, "subtitles the player dragged are left where they are")
    -- /lt addons sets the settings again, but never moves subtitles the player placed
    lt("addons"); assert(sp().profile.Frame.LockFrame == true, "/lt addons locks it again"); identical(sp().global.Layout.Subtitle, { top = 300, x = 20 }, "and leaves the subtitles")
    newVersion = nil
    -- subtitles that are still where LittleTurtle put them follow a later LittleTurtle
    spokenWorld(); login("Aly"); logout(); newVersion = function(ns) ns.otherAddons.spokenPlayback.Subtitle = { top = 600, x = 0 } end
    login("Aly"); identical(sp().global.Layout.Subtitle, { top = 600, x = 0 }, "subtitles still as LittleTurtle placed them follow"); newVersion = nil
    -- The place itself moved on 2026-12-02, from { top = 528, x = 0 } (over the character: "a
    -- little too right in the middle") to { top = 452, x = 0 }. An account an earlier build
    -- placed them on: moved at the next login, without a command, placed through Spoken, once;
    -- what is saved for the switch is still what was there before LittleTurtle (nothing)
    local function at528(ns) ns.otherAddons.spokenPlayback.Subtitle = { top = 528, x = 0 } end
    spokenWorld(); newVersion = at528; login("Aly"); identical(sp().global.Layout.Subtitle, { top = 528, x = 0 }, "an earlier build's place")
    login("Bo"); logout(); newVersion = nil; login("Aly", { wait = false })
    identical(sp().global.Layout.Subtitle, { top = 452, x = 0 }, "the earlier build's place moves to the new one at the next login")
    assert(SpokenEnv.Subtitle.placed == 1 and account()["spoken.Subtitle"].was == nil and #errors == 0, "placed through Spoken, the backup as it was")
    runTimers(); login("Aly"); identical(sp().global.Layout.Subtitle, { top = 452, x = 0 }, "and stays"); assert(#chat == 0 and SpokenEnv.Subtitle.placed == 0, "once: "..table.concat(chat, " | "))
    login("Bo"); identical(sp().global.Layout.Subtitle, { top = 452, x = 0 }, "the account's other characters find it there"); assert(SpokenEnv.Subtitle.placed == 0)
    lt("restore addons"); assert(sp().global.Layout.Subtitle == nil, "off: Spoken's own place, as before LittleTurtle")
    -- subtitles dragged off the earlier build's place: theirs, left by the new build and by /lt addons
    spokenWorld(); newVersion = at528; login("Aly"); sp().global.Layout.Subtitle = { top = 500, x = 0 }; logout()
    newVersion = nil; login("Aly"); identical(sp().global.Layout.Subtitle, { top = 500, x = 0 }, "dragged subtitles stay where they are over the move")
    assert(table.concat(chat, " | ") == "|cff4fc37aLittleTurtle|r: Other addons' setup has an update waiting for what you changed. /lt reconcile takes LittleTurtle's version.", "the new place is said to be waiting, once: "..table.concat(chat, " | "))
    lt("addons"); identical(sp().global.Layout.Subtitle, { top = 500, x = 0 }, "also for /lt addons"); assert(SpokenEnv.Subtitle.placed == 0)
    logout(); login("Aly"); assert(#chat == 0, "said once"); identical(sp().global.Layout.Subtitle, { top = 500, x = 0 }, "still theirs")
    lt("reconcile"); identical(sp().global.Layout.Subtitle, { top = 452, x = 0 }, "/lt reconcile takes the new place"); assert(SpokenEnv.Subtitle.placed == 1)
    -- a new install has the new place at once (the first case of this block)
    -- subtitles the player had placed before LittleTurtle came, on an account an earlier version
    -- set up: never touched, nothing saved
    spokenWorld(); world.spoken = { global = { Layout = { Subtitle = { top = 400, x = -30 } } } }; older("Aly"); login("Aly")
    identical(sp().global.Layout.Subtitle, { top = 400, x = -30 }, "the player's own place"); assert((account() or {})["spoken.Subtitle"] == nil and SpokenEnv.Subtitle.placed == 0)
    -- quest lines the player had switched off themselves before LittleTurtle came (Spoken saves
    -- nothing until then): theirs, and left, on such an account
    spokenWorld(); quests.SkipHeardQuestLines = false; older("Aly"); login("Aly")
    assert(quests.SkipHeardQuestLines == false and setters.skip == 0 and (account() or {})["spoken.SkipHeardQuestLines"] == nil, "a choice the player made in Spoken Quests is left")
    -- On a first run both are LittleTurtle's (the owner, 2026-12-02): saved first, set, in the
    -- ledger; the switch gives them back
    spokenWorld(); world.spoken = { global = { Layout = { Subtitle = { top = 400, x = -30 } } } }; quests.SkipHeardQuestLines = false; login("Aly")
    identical(sp().global.Layout.Subtitle, { top = 452, x = 0 }, "a first run places the subtitles over the player's own place"); assert(SpokenEnv.Subtitle.placed == 1)
    identical(account()["spoken.Subtitle"], { was = { top = 400, x = -30 } }, "which is saved first")
    assert(quests.SkipHeardQuestLines == true and setters.skip == 1 and account()["spoken.SkipHeardQuestLines"].was == false and mine()["spoken.SkipHeardQuestLines"] == true, "and the quest lines, over the player's no")
    logout(); login("Aly"); assert(#chat == 0 and SpokenEnv.Subtitle.placed == 0, "once")
    lt("restore addons"); identical(sp().global.Layout.Subtitle, { top = 400, x = -30 }, "off: the player's own place again"); assert(quests.SkipHeardQuestLines == false, "and their quest lines")
    -- switched off: everything back as it was
    spokenWorld(); login("Aly"); lt("restore addons")
    assert(quests.SkipHeardQuestLines == nil or quests.SkipHeardQuestLines == false, "off: quest lines as before")
    assert(sp().profile.Modules.Places.showMapPanel == true and sp().profile.Modules.Places.autoplayExplored == true and sp().profile.Modules.Readables.stopOnClose == false and sp().profile.Frame.LockFrame == false, "off: the profile's four as before")
    assert(sp().global.Layout.Subtitle == nil and SpokenEnv.Subtitle.placed == 2 and st("addons") == nil and #errors == 0, "off: the subtitles back on Spoken's own place")
    -- and off with subtitles the player dragged since: they stay
    spokenWorld(); login("Aly"); sp().global.Layout.Subtitle = { top = 300, x = 20 }; lt("restore addons"); identical(sp().global.Layout.Subtitle, { top = 300, x = 20 }, "off: dragged subtitles stay")
    -- Spoken without its modules: what is there is set, nothing is made up, no error
    spokenWorld({ modules = false, quests = false }); login("Aly")
    assert(sp().profile.Modules == nil and sp().profile.Frame.LockFrame == true and sp().global.Layout.Subtitle.top == 452 and VoiceOver == nil and #errors == 0, "without Places, Readables and Quests: the lock and the subtitles")
    -- a Spoken whose pieces are not what they were: each is skipped by itself
    for _, broken in ipairs({ "frame", "subtitle", "setter", "panel" }) do
      spokenWorld(); local late = promptsTweak
      promptsTweak = function(when)
        late(when); if when ~= "late" then return end
        if broken == "frame" then sp().profile.Frame = nil
        elseif broken == "subtitle" then SpokenEnv.Subtitle = nil
        elseif broken == "setter" then VoiceOver.Addon.SetSkipsHeardQuestLines = function() error("no") end
        else SpokenPlaces.SetMapPanelShown = function() error("no") end end
      end
      login("Aly"); assert(#errors == 0 and st("addons").status == "applied", broken..": no error")
      if broken == "frame" then assert(sp().profile.Frame == nil and sp().profile.Modules.Readables.stopOnClose == true, "no Frame table: none is made")
      elseif broken == "subtitle" then assert(sp().global.Layout == nil, "no subtitle to place: its place is not written")
      elseif broken == "setter" then assert(quests.SkipHeardQuestLines == nil and (account() or {})["spoken.SkipHeardQuestLines"] == nil, "a setter that fails: nothing written, nothing saved")
      else assert(sp().profile.Modules.Places.showMapPanel == true and sp().profile.Modules.Places.autoplayExplored == true and st("addons").backup["spoken.autoplayExplored"] == nil
        and sp().profile.Modules.Readables.stopOnClose == true, "a setter that fails: its two settings are left as they were, the others are set") end
    end
    promptsTweak, VoiceOver, SpokenPlaces = nil, nil, nil

    -- Game settings: the owner's list of 2026-12-02 --------------------------------------------
    -- Twelve settings, from the game's own defaults (and the owner's own Lua error pop-ups, which
    -- were on). Eleven are kept for the account or the machine, and saved once for the account;
    -- action targeting is the character's. Written out here, not read from the data file.
    local gameOwn = { SoftTargetInteract = "1", SoftTargetIconGameObject = "0", cameraSmoothStyle = "4", occludedSilhouettePlayer = "0", profanityFilter = "1", autoAcceptQuickJoinRequests = "0",
      pingMode = "0", Sound_EnableSoundWhenGameIsInBG = "0", Sound_NumChannels = "64", Sound_MusicVolume = "0.4", Sound_AmbienceVolume = "0.6", scriptErrors = "1" }
    local gameAsked = { SoftTargetInteract = "3", SoftTargetIconGameObject = "1", cameraSmoothStyle = "1", occludedSilhouettePlayer = "1", profanityFilter = "0", autoAcceptQuickJoinRequests = "1",
      pingMode = "1", Sound_EnableSoundWhenGameIsInBG = "1", Sound_NumChannels = "128", Sound_MusicVolume = "1", Sound_AmbienceVolume = "1", scriptErrors = "0" }
    local settingsOnly = { enabled = { Layout = false, Keybinds = false, OneForAllSetup = false, MapMarks = false, OtherAddons = false } }
    local own = { cvars = { SoftTargetEnemy = "1" } }   -- (the character's: action targeting on the game's default)
    local function gameWorld() fresh({}); LittleTurtleDB = copy(settingsOnly); for name, value in pairs(gameOwn) do world.cvars[name] = value end end
    local function asAsked(what) for name, value in pairs(gameAsked) do assert(world.cvars[name] == value, what..": "..name.." is "..tostring(world.cvars[name])) end end
    local function asBefore(what) for name, value in pairs(gameOwn) do assert(world.cvars[name] == value, what..": "..name.." is "..tostring(world.cvars[name])) end end
    local function saved() local out = {} for name in pairs(gameOwn) do out[name] = (LittleTurtleDB.account.cvars or {})[name] end return out end
    do
      local set = {}
      for _, entry in ipairs(ns.gameSettings) do set[entry[1]] = entry[2] end
      for name, value in pairs(gameAsked) do assert(set[name] == value, "the data file sets "..name.." to "..tostring(set[name])) end
      assert(set.SoftTargetEnemy == "3" and set.worldMapShowPlayerCoords == nil and set.minimapShowPlayerCoords == nil, "action targeting too; the coordinates are Map marks'")
      -- (the interact icon on objects came on 2026-12-02, with OneForAll's notes of its node glow
      -- leaving the bundled profile: it is in gameAsked above)
    end
    gameWorld(); login("Aly", own)
    asAsked("a first login"); assert(me.cvars.SoftTargetEnemy == "3", "action targeting, for the character")
    identical(saved(), gameOwn, "each of the account's is saved for the account, as it was"); assert(st("settings").backup.cvars.SoftTargetEnemy == "1" and st("settings").backup.cvars.pingMode == nil, "the character's with the character")
    assert(helpPage("Game settings"):find("\n- Interact key, action targeting and Relaxed Ping", 1, true), helpPage("Game settings"))
    -- a second character: its own action targeting; the account's backup is not written over with LittleTurtle's values
    login("Bo", own); assert(me.cvars.SoftTargetEnemy == "3" and st("settings").backup.cvars.SoftTargetEnemy == "1"); identical(saved(), gameOwn, "a second character keeps the account's backup")
    -- changed by hand since: left, also when a later LittleTurtle sets something else
    world.cvars.profanityFilter, world.cvars.Sound_MusicVolume, me.cvars.SoftTargetEnemy = "1", "0.7", "0"; logout()
    newVersion = function(ns) for _, entry in ipairs(ns.gameSettings) do if entry[1] == "Sound_NumChannels" then entry[2] = "96" end end end
    login("Bo")
    assert(world.cvars.profanityFilter == "1" and world.cvars.Sound_MusicVolume == "0.7" and me.cvars.SoftTargetEnemy == "0" and world.cvars.Sound_NumChannels == "96", "the player's own stay; what is LittleTurtle's follows")
    newVersion = nil
    -- switched off: every setting goes back to what was saved for it (as for every game setting)
    login("Bo"); lt("restore settings")
    assert(world.cvars.profanityFilter == "1" and world.cvars.Sound_MusicVolume == "0.4" and me.cvars.SoftTargetEnemy == "1" and world.cvars.SoftTargetInteract == "1" and world.cvars.scriptErrors == "1" and world.cvars.Sound_NumChannels == "64" and world.cvars.pingMode == "0", "off: the account's settings as they were")
    assert(LittleTurtleDB.account.cvars == nil and (LittleTurtleDB.account.ours or {}).settings == nil and #errors == 0, "and the account's backup and ledger are gone")
    gameWorld(); login("Aly", own); lt("restore settings"); asBefore("untouched, then off"); assert(me.cvars.SoftTargetEnemy == "1" and LittleTurtleDB.account.cvars == nil)
    -- a record of v2 (no ledger): the twelve are new to it, saved and set at the next login, in one line
    gameWorld(); newVersion = asV2; login("Aly", own); logout(); legacy(); newVersion = nil
    asBefore("(v2 set none of them)"); assert(me.cvars.SoftTargetEnemy == "1")
    login("Aly"); asAsked("after v2"); identical(saved(), gameOwn, "v2: saved first"); assert(me.cvars.SoftTargetEnemy == "3" and #chat == 1 and said("brought up to date: Game settings."), table.concat(chat, " | "))
    login("Aly"); assert(#chat == 0, "v2: once")
    -- a client without some of them: the others are set, and the help page says which are missing
    gameWorld(); world.cvars.pingMode, world.cvars.occludedSilhouettePlayer = nil, nil; login("Aly", own)
    assert(world.cvars.SoftTargetInteract == "3" and world.cvars.pingMode == nil and st("settings").status == "applied" and #errors == 0, "a client without two of them")
    assert(helpPage("Game settings"):find("Relaxed Ping mode", 1, true), "and the page names what is missing")

    -- The ping key (the keybinding feature): mouse button 5, and off the key it had. Which key
    -- the game gives ping on Forever is not known; here the player's account has it on Ctrl-G.
    fresh({}); LittleTurtleDB = { enabled = { Layout = false, GameSettings = false, OneForAllSetup = false, MapMarks = false, OtherAddons = false } }
    world.bindings["CTRL-G"] = "TOGGLEPINGLISTENER"; login("Aly")
    assert(bound.BUTTON5 == "TOGGLEPINGLISTENER" and bound["CTRL-G"] == nil and select("#", GetBindingKey("TOGGLEPINGLISTENER")) == 1, "ping is on mouse button 5, and on no other key")
    assert(helpPage("Keybindings"):find("\n- Mouse button 5: ping\n", 1, true), helpPage("Keybindings"))
    lt("restore keybinds"); assert(bound["CTRL-G"] == "TOGGLEPINGLISTENER" and bound.BUTTON5 == nil, "off: ping is back on its own key")

    -- Music and ambience while Forever Fishing's mix is on: neither judged nor saved. They
    -- follow at the next login outside the mix.
    fresh({ ForeverFishing = true })
    LittleTurtleDB = copy(only)
    LittleTurtleDB.enabled.GameSettings, LittleTurtleDB.enabled.OtherAddons = true, false
    login("Aly", { fishing = true })
    assert(world.cvars.Sound_MusicVolume == "0" and world.cvars.Sound_AmbienceVolume == "0")
    assert(not (LittleTurtleDB.account.cvars or {}).Sound_MusicVolume, "do not back up the temporary mix")
    ffCloseBar()
    login("Aly")
    assert(world.cvars.Sound_MusicVolume == "1" and world.cvars.Sound_AmbienceVolume == "1")
    assert(LittleTurtleDB.account.cvars.Sound_MusicVolume == "0.4" and LittleTurtleDB.account.cvars.Sound_AmbienceVolume == "0.6")
    login("Bo")
    assert(LittleTurtleDB.account.cvars.Sound_MusicVolume == "0.4", "keep the original account backup")
    lt("restore settings")
    assert(world.cvars.Sound_MusicVolume == "0.4" and world.cvars.Sound_AmbienceVolume == "0.6")
    -- the fishing bar opens later in a session: a later LittleTurtle does not take the mix's 0
    -- for the player's own change, and switching off waits with the two until the mix is over
    fresh({ ForeverFishing = true }); LittleTurtleDB = copy(only); LittleTurtleDB.enabled.GameSettings, LittleTurtleDB.enabled.OtherAddons = true, false
    login("Aly"); assert(world.cvars.Sound_MusicVolume == "1"); logout()
    newVersion = function(ns) for _, entry in ipairs(ns.gameSettings) do if entry[1] == "Sound_NumChannels" then entry[2] = "96" end end end
    login("Aly", { fishing = true })
    assert(world.cvars.Sound_MusicVolume == "0" and world.cvars.Sound_NumChannels == "96" and ((LittleTurtleDB.account.theirs or {}).settings or {}).Sound_MusicVolume == nil, "the mix's level is not taken for the player's own")
    lt("restore settings")
    assert(st("settings") ~= nil and st("settings").restoreError and LittleTurtleDB.account.cvars.Sound_MusicVolume == "0.4" and LittleTurtleDB.account.cvars.Sound_NumChannels == nil, "off during the mix: the two wait, the rest is back")
    ffCloseBar(); assert(world.cvars.Sound_MusicVolume == "1", "(Forever Fishing puts back what it found)")
    lt("restore settings"); assert(world.cvars.Sound_MusicVolume == "0.4" and world.cvars.Sound_AmbienceVolume == "0.6" and st("settings") == nil and LittleTurtleDB.account.cvars == nil and #errors == 0, "and after it: back")
    newVersion = nil
  end
  do
    -- The first run -------------------------------------------------------------------------------
    -- The owner, 2026-12-02: "on first run of littleturtle we definitely should trample the other
    -- addon's settings with our own since the users may have already installed some of the addons
    -- we're including". A player who had every one of these addons before LittleTurtle, each set
    -- their own way and every question answered, ends up with LittleTurtle's setup, not a mix:
    -- what they had is saved first, and the switch gives every bit of it back. After that first
    -- run nothing changes: a later login writes nothing, and a hand change is left.
    -- `o.share`: OpenMap's "Share where you are" answered yes (true) or no (false), or never
    -- asked (nil). `o.consent`: QuestieTrace's question, the same three.
    local own = { quest = 16, objective = 14, header = 18, padding = 2, play = true, width = 0.30, height = 0.80 }
    local function tk(short) return "qtk."..trackerKeys[short] end
    local page = function() return helpPage("Other addons' setup") end
    local function used(o)
      o = o or {}
      fresh(); LittleTurtleDB = copy(only); LittleTurtleDB.enabled.OtherAddons = false
      login("Aly")                          -- without LittleTurtle's setup: the addons ask, and the player answers
      questieChoose("questie")              -- Questie's own objectives: the game's are switched off with it
      for short, name in pairs(trackerKeys) do world.questie[name] = own[short] end
      QuestieTrace.settings.dataCollectionConsent = o.consent
      openTheMap(); openMapChoose(true)     -- OpenMap's "Classic" map
      if o.share ~= nil then openTheMap(); openMapAnswer(o.share) end
      ForeverFishing.db.soundFocusVolumes = { Sound_MusicVolume = 0.5, Sound_AmbienceVolume = 0.05, Sound_DialogVolume = 1 }
      if o.quiet then world.spf.whatsNew = false end   -- (a setting that already says what LittleTurtle says)
      logout(); login("Aly")
      assert(world.ofa.welcomeSeen == "6.0.0" and world.spoken.global.Welcomed == true and world.cvars.questPOI == "0" and world.questie.iconTheme == "questie", "(the player has seen and answered everything)")
      local was = saved()
      LittleTurtleDB = copy(only)           -- and now LittleTurtle is installed: it has no record of anything
      return was
    end
    local parts = { "ofa", "questie", "questieGlobal", "trace", "openmap", "spoken", "profile", "spf", "ff", "poi" }

    -- never asked about sharing, never answered QuestieTrace
    local was = used()
    login("Aly")
    identical(LittleTurtleDB.firstRun, { account = true, ["Aly-Realm"] = true }, "an account LittleTurtle has no record of: its first run")
    identical(shown, { traceLine = 1 }, "nothing is asked")
    -- Questie: LittleTurtle's answer over the player's, and its tracker over the player's sizes
    assert(world.questie.iconTheme == "blizzard" and world.questie.enableObjectives == false and world.cvars.questPOI == "1" and world.questieGlobal.tutorialObjectiveTypeChosen == true, "Questie's chooser: LittleTurtle's answer, over the player's")
    identical(tracker(), trackerSet, "the tracker: LittleTurtle's values, over the player's sizes")
    -- QuestieTrace: no; OpenMap: sharing on (never asked), its map question as answered; Shortest Path; Forever Fishing; Spoken
    assert(QuestieTrace.settings.dataCollectionConsent == false and map().friendsShare == true and map().shareAsked == true and map().presetAsked == true and openMapSends(), "QuestieTrace: no. OpenMap: sharing, which the player was never asked about")
    assert(world.spf.whatsNew == false and me.spoken.Contribute.HideFeedback == true, "Shortest Path's notice, Spoken's invitation")
    identical(levels(), { Sound_MusicVolume = 0.2, Sound_AmbienceVolume = 0.2, Sound_DialogVolume = 0.2 }, "Forever Fishing: LittleTurtle's levels over the player's")
    -- every previous value is in the backup; what was LittleTurtle's answer already has none
    local backup = { ["q.iconTheme"] = { was = "questie" }, ["q.enableObjectives"] = { was = true }, ["q.questPOI"] = { was = "0" }, ["qt.consent"] = {},
      ["om.friendsShare"] = { was = false }, ["om.shareAsked"] = {}, ["sp.whatsNew"] = { was = true },
      ["ff.Sound_MusicVolume"] = { was = 0.5 }, ["ff.Sound_AmbienceVolume"] = { was = 0.05 }, ["ff.Sound_DialogVolume"] = { was = 1 } }
    for short in pairs(trackerKeys) do backup[tk(short)] = { was = own[short] } end
    identical(account(), backup, "every value the player had is saved first")
    identical(st("addons").backup, { ["spoken.HideFeedback"] = { was = false } })
    -- and every value is in the ledger: the ones written, and the ones found in place
    local ledger = { ["ofa.welcomeSeen"] = "6.0.0", ["q.chosen"] = true, ["q.iconTheme"] = "blizzard", ["q.enableObjectives"] = false, ["q.questPOI"] = "1", ["qt.consent"] = false,
      ["om.presetAsked"] = true, ["om.friendsShare"] = true, ["om.shareAsked"] = true, ["om.newsSeen"] = "v0.8.15", ["spoken.Welcomed"] = true, ["sp.whatsNew"] = false,
      ["ff.Sound_MusicVolume"] = 0.2, ["ff.Sound_AmbienceVolume"] = 0.2, ["ff.Sound_DialogVolume"] = 0.2 }
    for short in pairs(trackerKeys) do ledger[tk(short)] = trackerSet[short] end
    identical(mine(), ledger, "the ledger: what was written, and what was found in place"); assert(theirs() == nil)
    -- no extra chat line, and no list of what was replaced: the one line of the feature, then the help window
    assert(#chat == 2 and chat[1]:find("set up for you: Questie, QuestieTrace, OpenMap, Spoken, Shortest Path and Forever Fishing. OpenMap now shares where you are", 1, true) and chat[2]:find("this character is set up", 1, true), table.concat(chat, " | "))
    assert(not page():find("as you had it", 1, true) and not page():find("Left as you have it", 1, true) and page():find("\nOpenMap shares your position", 1, true), page())
    -- a later login changes nothing
    local after, saves = saved(), plain(LittleTurtleDB)
    logout(); login("Aly"); assert(#chat == 0 and #errors == 0, "a later login says nothing: "..table.concat(chat, " | "))
    identical(saved(), after, "and writes nothing"); identical(plain(LittleTurtleDB), saves, "nor in its own record")
    -- a hand change after the first run is left, also of a thing the first run had found in place
    world.questie.trackerFontSizeQuest = 20; map().friendsShare = false; levels().Sound_MusicVolume = 0.7; world.cvars.questPOI = "0"
    logout(); login("Aly")
    assert(world.questie.trackerFontSizeQuest == 20 and map().friendsShare == false and levels().Sound_MusicVolume == 0.7 and world.cvars.questPOI == "0" and #chat == 0, "hand changes after the first run are left")
    identical(account(), backup, "and the backup is still what was there before LittleTurtle")
    -- a second character: the account's things are done, and what the player changed stays
    login("Bo"); assert(world.questie.trackerFontSizeQuest == 20 and map().friendsShare == false and levels().Sound_MusicVolume == 0.7 and me.spoken.Contribute.HideFeedback == true, "a second character: only its own things")
    identical(account(), backup); assert(LittleTurtleDB.firstRun["Bo-Realm"] == true)
    -- switched off: every previous value is back, also where the player has changed it back by hand... the
    -- feature only puts back what still holds LittleTurtle's value, so the four hand changes stay
    login("Aly"); world.questie.trackerFontSizeQuest = 12; map().friendsShare = true; levels().Sound_MusicVolume = 0.2; world.cvars.questPOI = "1"   -- (as LittleTurtle had them)
    lt("disable addons")
    local now = saved()
    for _, part in ipairs(parts) do identical(now[part], was[part], "switched off: the player's own "..part.." is back") end
    assert(account() == nil and mine() == nil and st("addons") == nil, "and nothing of LittleTurtle's is left")
    -- off and on again: a first run again, with the same result and the same backup
    lt("enable addons")
    identical(tracker(), trackerSet, "on again: everything is LittleTurtle's again"); assert(world.questie.iconTheme == "blizzard" and map().friendsShare == true and world.spf.whatsNew == false and levels().Sound_AmbienceVolume == 0.2)
    identical(account(), backup, "and what the player had is saved again")
    lt("disable addons"); now = saved()
    for _, part in ipairs(parts) do identical(now[part], was[part], "off again: the player's own "..part) end

    -- /lt defaults is a first run again, also for what the player changed after LittleTurtle: a
    -- question's answer they changed since is set again (/lt addons leaves a question alone)
    used(); login("Aly"); world.questie.iconTheme, world.cvars.questPOI = "questie", "0"
    logout(); login("Aly"); lt("addons"); assert(world.questie.iconTheme == "questie" and world.cvars.questPOI == "0", "(/lt addons never answers a question again)")
    lt("defaults"); assert(world.questie.iconTheme == "blizzard" and world.cvars.questPOI == "1" and theirs() == nil, "/lt defaults answers it again")
    assert(account()["q.iconTheme"].was == "questie" and account()["q.questPOI"].was == "0", "and the backup is what was there before LittleTurtle")
    -- Forever Fishing's levels follow the player's own sound levels, so another target for a level
    -- the player set themselves is no update that is waiting
    used(); login("Aly"); levels().Sound_MusicVolume = 0.7; logout()
    newVersion = function(ns) ns.otherAddons.oneForAll.quietNews = nil end   -- (something else changes: the pass looks at the feature)
    login("Aly"); assert(theirs()["ff.Sound_MusicVolume"] == true and levels().Sound_MusicVolume == 0.7)
    world.cvars.Sound_MusicVolume = "0.1"; logout(); newVersion = nil; login("Aly")   -- (their own music is quieter now: the level LittleTurtle would write is 10%)
    assert(levels().Sound_MusicVolume == 0.7 and LittleTurtleDB.account.missed == nil and status("addons") == "applied" and not said("waiting"), "no update is claimed for a level that only follows the player's own: "..table.concat(chat, " | "))

    -- A value that already says what LittleTurtle says: nothing is saved for it, and it is in
    -- the ledger all the same, so that a change the player makes later is theirs. (Without
    -- that, the next login would take the changed value for one nobody had set, and set it.)
    used({ quiet = true }); login("Aly")
    assert(world.spf.whatsNew == false and account()["sp.whatsNew"] == nil and mine()["sp.whatsNew"] == false, "found in place: written down, nothing saved")
    world.spf.whatsNew = true; logout(); login("Aly")
    assert(world.spf.whatsNew == true and theirs()["sp.whatsNew"] == true and #chat == 0, "changed by hand later: left, and the player's")
    lt("disable addons"); assert(world.spf.whatsNew == true, "and the switch has nothing to put back for it")

    -- The sharing exception (the assistant's rule, pending the owner's word: ns.keepEarlierNo).
    -- The first run never switches sharing or data collection on over a "no" the player gave.
    -- OpenMap's "Share where you are", the three states:
    --   never asked: on (above). Said yes: stays on, nothing saved.
    was = used({ share = true }); login("Aly")
    assert(map().friendsShare == true and map().shareAsked == true and account()["om.friendsShare"] == nil and mine()["om.friendsShare"] == true and not page():find("as you had it", 1, true), "said yes before: stays on")
    assert(chat[1]:find("set up for you", 1, true) and not chat[1]:find("OpenMap now shares", 1, true), "(and the line does not claim to have switched it on): "..chat[1])
    --   Said no: stays off, at the first run, at later logins, at /lt addons and at /lt defaults.
    was = used({ share = false }); login("Aly")
    assert(map().friendsShare == false and map().shareAsked == true and not openMapSends() and account()["om.friendsShare"] == nil and mine()["om.friendsShare"] == nil, "said no before: sharing stays off, and nothing is written or recorded for it")
    identical(tracker(), trackerSet, "(everything else is LittleTurtle's)"); assert(not said("OpenMap now shares"), "and the line does not say it shares")
    assert(page():find("\n\nLeft as you have it:\n- Location sharing: left off, as you had it", 1, true) and not page():find("OpenMap shares your position", 1, true), page())
    lt("help"); pagesFit("the sharing exception on the page")
    logout(); login("Aly"); assert(map().friendsShare == false and #chat == 0, "nor at a later login")
    lt("addons"); assert(map().friendsShare == false, "nor by /lt addons")
    chat = {}; lt("defaults"); assert(map().friendsShare == false and not openMapSends(), "nor by /lt defaults")
    assert(#chat == 1 and chat[1] == "|cff4fc37aLittleTurtle|r: back on LittleTurtle's setup: Other addons' setup. No reload is needed.", "one line, and no reload where none is wanted: "..table.concat(chat, " | "))
    assert(not ns:Redoing(), "(and the command is over)")
    -- (the exception is one switch: without it, the first-run rule sets this like everything else)
    ns.keepEarlierNo = false; lt("defaults"); assert(map().friendsShare == true and account()["om.friendsShare"].was == false, "ns.keepEarlierNo is the whole exception")
    lt("disable addons"); assert(map().friendsShare == false and map().shareAsked == true)
    -- QuestieTrace's consent, the three states: never answered: "no" is written (above).
    --   Said yes: their data, their yes. It stays, and LittleTurtle only ever writes "no".
    was = used({ consent = true }); login("Aly")
    assert(QuestieTrace.settings.dataCollectionConsent == true and shown.traceCollects == 1 and account()["qt.consent"] == nil and mine()["qt.consent"] == nil, "said yes before: left")
    assert(page():find("\n\nLeft as you have it:\n- QuestieTrace: left on, as you had it", 1, true) and not page():find("QuestieTrace: no data collection", 1, true), page())
    lt("defaults"); assert(QuestieTrace.settings.dataCollectionConsent == true, "nor does /lt defaults write it")
    --   Said no: it is LittleTurtle's answer already.
    was = used({ consent = false }); login("Aly")
    assert(QuestieTrace.settings.dataCollectionConsent == false and account()["qt.consent"] == nil and mine()["qt.consent"] == false and page():find("- QuestieTrace: no data collection", 1, true), "said no before: nothing to do")

    -- The same player on an account an earlier version set up (v1, v2 or a beta): as before this
    -- rule. What they answered and what they set is left, and nothing is recorded for it.
    was = used({ share = false, consent = true }); older("Aly"); login("Aly")
    local kept = saved()
    for _, part in ipairs({ "ofa", "questieGlobal", "trace", "openmap", "poi" }) do identical(kept[part], was[part], "an earlier version's account: the player's own "..part) end
    local theirOwn = copy(own); theirOwn.play = false   -- (the play buttons were on Questie's default: that one is LittleTurtle's to set, as before)
    identical(tracker(), theirOwn, "and their tracker"); assert(world.questie.iconTheme == "questie" and levels().Sound_MusicVolume == 0.5 and levels().Sound_AmbienceVolume == 0.05, "their theme and their levels")
    assert(mine()["q.chosen"] == nil and mine()[tk("quest")] == nil and account()[tk("quest")] == nil and account()[tk("play")].was == true and not page():find("as you had it", 1, true), "nothing claimed, nothing saved, no line about sharing")

    -- An update that is waiting for a value of a prompt (the tracker of a Questie without
    -- profiles): changed by the player, and given another value by a later version. Said once,
    -- and /lt reconcile takes it; another hand change, whose value stays the same, is left.
    used(); login("Aly")
    world.questie.trackerHeightRatio, world.questie.trackerFontSizeQuest = 0.9, 20
    logout(); newVersion = function(ns) ns.otherAddons.questieTracker.trackerHeightRatio = 0.55 end
    login("Aly")
    assert(world.questie.trackerHeightRatio == 0.9 and #chat == 1 and chat[1]:find("Other addons' setup has an update waiting for what you changed. /lt reconcile takes LittleTurtle's version.", 1, true), table.concat(chat, " | "))
    identical(LittleTurtleDB.account.missed, { addons = { [tk("height")] = "told" } }); assert(status("addons") == "update")
    logout(); login("Aly"); assert(#chat == 0, "once")
    chat = {}; lt("reconcile")
    assert(world.questie.trackerHeightRatio == 0.55 and world.questie.trackerFontSizeQuest == 20 and LittleTurtleDB.account.missed == nil and account()[tk("height")].was == 0.80, "/lt reconcile: that value; the other hand change and the backup stay")
    identical(theirs(), { [tk("quest")] = true }); assert(chat[1]:find("took LittleTurtle's version: Other addons' setup.", 1, true), chat[1])
    -- (the sharing exception holds for /lt reconcile too: it only ever sets what an update is waiting for)
    newVersion = nil
    -- a value that was the player's already when a later version changes it: noticed too
    used(); login("Aly"); world.questie.trackerHeightRatio = 0.9
    logout(); login("Aly"); assert(#chat == 0 and theirs()[tk("height")] == true and LittleTurtleDB.account.missed == nil, "(the player's own from here on; nothing waits)")
    logout(); newVersion = function(ns) ns.otherAddons.questieTracker.trackerHeightRatio = 0.55 end
    login("Aly"); assert(#chat == 1 and chat[1]:find("Other addons' setup has an update waiting for what you changed.", 1, true) and LittleTurtleDB.account.missed.addons[tk("height")] == "told", table.concat(chat, " | "))
    newVersion = nil

    -- The marks themselves. Saved data of an earlier version has none: at its first load with
    -- this one the account, and each character that has a record, is marked as set up before the
    -- rule; a character that is new to LittleTurtle is on its first run for its own things only.
    used({ share = false, consent = true }); older("Aly"); login("Aly"); LittleTurtleDB.firstRun = nil   -- (as an earlier version saved it: a record, and no marks)
    login("Aly"); identical(LittleTurtleDB.firstRun, { account = false, ["Aly-Realm"] = false }, "an account with a record of an earlier version")
    identical(tracker(), { quest = 16, objective = 14, header = 18, padding = 2, play = false, width = 0.30, height = 0.80 }, "and it stays as it is at that login")
    login("Bo"); identical(LittleTurtleDB.firstRun, { account = false, ["Aly-Realm"] = false, ["Bo-Realm"] = true }, "a character new to LittleTurtle on that account")
    assert(world.questie.trackerFontSizeQuest == 16 and world.questie.iconTheme == "questie" and map().friendsShare == false and mine()[tk("quest")] == nil, "the account's things are not taken over from a new character")
    -- (a record with nothing kept for the account, and something kept for the account with no record: both are an earlier setup)
    fresh(); LittleTurtleDB = { chars = { ["Cy-Realm"] = { features = { layout = { status = "failed", reason = "no Edit Mode" } } } } }; login("Aly")
    assert(LittleTurtleDB.firstRun.account == false and LittleTurtleDB.firstRun["Aly-Realm"] == true, "a character's record alone marks the account")
    fresh(); LittleTurtleDB = { enabled = { OtherAddons = false, Layout = false, Keybinds = false, GameSettings = false, OneForAllSetup = false, MapMarks = false }, account = { cvars = { statusTextDisplay = "NONE" } } }; login("Aly")
    assert(LittleTurtleDB.firstRun.account == false, "and so does something kept for the account")
    fresh(); LittleTurtleDB = { enabled = { OtherAddons = false }, modules = { Keybinds = { modifiers = { bar1 = "NONE" } } } }; login("Aly")
    assert(LittleTurtleDB.firstRun.account == true, "options alone are no setup: a first run")
  end
  say("ADDONS OK")
end
''')

# ---------------------------------------------------------------------------------------------
# Minimap buttons: the turtle button on the rim, and the other addons' minimap buttons in its bar
lua.execute(r'''
do
  local lib, C, turtle, bar, quest, made, home
  local questie, spoken, fishing, openMap, ofa
  local TURTLE, QUESTION = "Interface\\AddOns\\LittleTurtle\\Media\\LogoRound", "Interface\\GossipFrame\\ActiveQuestIcon"
  -- a frame's anchors as a text, and everything the collector may change about it
  local function at(b)
    local out = {}
    for i = 1, b:GetNumPoints() do
      local point, to, toPoint, x, y = b:GetPoint(i)
      out[i] = ("%s %s %s %g %g"):format(point, to and to._name or "nothing", toPoint, x, y)
    end
    return table.concat(out, "; ")
  end
  local function state(b)
    return { parent = b._parent and b._parent._name or "none", at = at(b), scale = b:GetScale(), strata = b:GetFrameStrata(), level = b:GetFrameLevel(),
      alpha = b:GetAlpha(), fixedStrata = b:HasFixedFrameStrata(), fixedLevel = b:HasFixedFrameLevel(), shown = b:IsShown(),
      dragStart = b:GetScript("OnDragStart") or false, dragStop = b:GetScript("OnDragStop") or false }
  end
  -- where a rim button of LittleTurtle's sits at an angle
  local function rim(angle) return ("CENTER Minimap CENTER %g %g"):format(math.cos(math.rad(angle)) * 75, math.sin(math.rad(angle)) * 75) end
  local function add(name, parent, o)
    if type(o) == "number" then o = { width = o, height = o } end
    local b = minimapButton(name, parent, o); made[#made+1] = b; return b
  end
  local function keep(b) made[#made+1] = b; return b end
  -- LittleTurtle's own setup: Questie, Spoken and Forever Fishing through LibDBIcon, OpenMap's and
  -- OneForAll's own buttons; the game's minimap parts; pins and arrows; frames that are no buttons
  local function standard()
    made = {}
    MinimapCluster = CreateFrame("Frame", "MinimapCluster")
    MinimapBackdrop = CreateFrame("Frame", "MinimapBackdrop", MinimapCluster)
    lib = iconLibrary()
    questie, spoken, fishing = keep(lib:Register("Questie", { pos = 10 })), keep(lib:Register("Spoken", { pos = 20 })), keep(lib:Register("ForeverFishing", { pos = 30 }))
    openMap, ofa = add("OpenMapMinimapButton"), add("OneForAllMinimapButton")
    add("MiniMapTrackingButton", MinimapBackdrop); add("MiniMapMailFrame"); add("GameTimeFrame", MinimapCluster, 40); add("MinimapZoomIn"); add("MinimapZoomOut")
    add("MinimapZoneTextButton", MinimapCluster, { width = 140, height = 12 }); add("AddonCompartmentFrame", MinimapCluster); add("ExpansionLandingPageMinimapButton", MinimapBackdrop, 36)
    add("QuestieFrame12", nil, 24); add("HandyNotesPin4", nil, 24); add("TomTomMinimapWaypoint3", nil, 24); add("ShortestPathForeverMinimapArrow", nil, 32); add("GatherMatePin9", nil, 20)
    add(nil); add("AddonPanelOnMinimap", nil, { kind = "Frame" }); add("AddonBigButton", nil, 80); add("AddonDot", nil, 12); add("AddonWideBar", nil, { width = 44, height = 20 })
    add("AddonButtonElsewhere", UIParent)
    home = {}
    for _, b in ipairs(made) do home[b] = state(b) end
  end
  local function start(name, o)
    login(name or "Aly", o)
    C, turtle, bar, quest = ns.modules.MinimapButtons, frames.LittleTurtleMinimapButton, frames.LittleTurtleMinimapBar, frames.LittleTurtlePartyQuestButton
  end
  -- nothing went wrong: no error trapped in the module, none at the game's handler, nothing the game refused
  local function calm() assert(C.lastError == nil, tostring(C.lastError)); assert(#errors == 0, tostring(errors[1])); assert(#blocked == 0, tostring(blocked[1])) end
  -- every button of the other addons is exactly as it was before LittleTurtle loaded
  local function asBefore(except)
    for b, was in pairs(home) do if not (except and except[b]) then identical(state(b), was, tostring(b._name).." is not as it was") end end
  end
  -- a button in the bar's slot i: the bar's child, in the middle of its square, in front of the bar, solid, not draggable
  local function inSlot(b, i)
    local column, row = (i - 1) % 6, math.floor((i - 1) / 6)
    local expected = ("CENTER LittleTurtleMinimapBar TOPLEFT %g %g"):format(6 + (column + 0.5) * 34, -(6 + (row + 0.5) * 34))
    assert(b._parent == bar and at(b) == expected, b._name.." is at "..at(b).." under "..tostring(b._parent and b._parent._name)..", expected "..expected)
    assert(b:GetFrameStrata() == "HIGH" and b:GetFrameLevel() == bar:GetFrameLevel() + 3 and not b:HasFixedFrameStrata() and not b:HasFixedFrameLevel(), b._name.." is not in front of the bar")
    assert(b:GetScale() == 1 and b:GetAlpha() == 1 and b:GetScript("OnDragStart") == nil and b:GetScript("OnDragStop") == nil, b._name.." is not as the bar needs it")
  end
  -- the bar holds exactly these buttons, in this order, with no gaps
  local function holds(names, what)
    identical(C:Held(), names, what or "what the bar holds")
    for i, name in ipairs(names) do inSlot(frames[name], i) end
    local columns, rows = math.max(1, math.min(#names, 6)), math.max(1, math.ceil(#names / 6))
    assert(bar._width == 12 + columns * 34 and bar._height == 12 + rows * 34, "the bar is "..tostring(bar._width).." by "..tostring(bar._height))
  end
  local function click(which) turtle._scripts.OnClick(turtle, which or "LeftButton") end
  local function tip() turtle._scripts.OnEnter(turtle) local lines = copy(GameTooltip.lines) turtle._scripts.OnLeave(turtle) return lines end
  local function pass(seconds) bar._scripts.OnUpdate(bar, seconds) end
  local six = { "LibDBIcon10_ForeverFishing", "LittleTurtlePartyQuestButton", "OneForAllMinimapButton", "OpenMapMinimapButton", "LibDBIcon10_Questie", "LibDBIcon10_Spoken" }
  local function without(names, name) local out = {} for _, n in ipairs(names) do if n ~= name then out[#out+1] = n end end return out end

  -- What is collected, and what is not ----------------------------------------------------------
  newWorld(); minimapSetup = standard; start()
  assert(C.enabled and C.db.button == true and LittleTurtleDB.enabled.MinimapButtons == true, "on by default")
  -- the turtle: on the rim where the old button was by default, with the turtle art; the bar: closed
  assert(turtle and turtle._shown and turtle._parent == Minimap and at(turtle) == rim(247) and turtle.icon._texture == TURTLE and turtle._width == 31, "the turtle button is on the rim")
  assert(bar and not bar._shown and bar._parent == UIParent and bar._clamped == true and bar:GetFrameStrata() == "HIGH", "the bar is closed, and the game keeps it on the screen")
  -- the six of LittleTurtle's own setup, sorted by name (LibDBIcon's prefix left out), one row
  holds(six, "LittleTurtle's own setup")
  assert(bar._width == 216 and bar._height == 46, "one row of six")
  assert(quest.icon._texture == QUESTION and quest.icon._width == 16, "the party quest button wears the game's yellow question mark")
  -- the game's parts, the pins and arrows, the unnamed frame, the frames that are no buttons, a
  -- button that is not on the minimap: all as they were. The turtle and the bar are not held either.
  asBefore({ [questie] = true, [spoken] = true, [fishing] = true, [openMap] = true, [ofa] = true })
  for _, b in ipairs(made) do
    local heldOne = b == questie or b == spoken or b == fishing or b == openMap or b == ofa
    assert((b._parent == bar) == heldOne, tostring(b._name).." is "..(heldOne and "not " or "").."in the bar")
  end
  calm()
  -- each skip rule by itself: the same frame is collected under a name that is no part of the game and no pin
  for _, case in ipairs({
    { "PlainAddonButton", nil, nil, true }, { "AnotherOne", "MinimapBackdrop", nil, true }, { "ThirdOne", "MinimapCluster", nil, true },
    { "AddonButtonAt20", nil, 20, true }, { "AddonButtonAt44", nil, 44, true }, { "AddonNearlySquare", nil, { width = 36, height = 30 }, true },
    { "MiniMapWorldMapButton" }, { "MinimapZoomIn" }, { "MinimapToggleButton" }, { "GameTimeFrame" }, { "TimeManagerClockButton" }, { "QueueStatusButton" },
    { "AddonCompartmentFrame" }, { "ExpansionLandingPageMinimapButton" }, { "HybridMinimapThing" },
    { "SomePin" }, { "SomeArrowButton" }, { "AddonWaypoint2" }, { "QuestieFrame3" }, { "HandyNotesThing" }, { "GatherMateThing" }, { "TomTomThing" }, { "ShortestPathThing" }, { "MapNode7" }, { "MinimapPing2" }, { "PlayerBlip" }, { "AreaPOI3" },
    { "AddonButtonAt19", nil, 19 }, { "AddonButtonAt45", nil, 45 },
    { "AddonTooNarrow", nil, { width = 18, height = 22 } }, { "AddonTooLow", nil, { width = 22, height = 18 } }, { "AddonTooWide", nil, { width = 46, height = 42 } }, { "AddonTooHigh", nil, { width = 42, height = 46 } }, { "AddonOblong", nil, { width = 38, height = 30 } }, { "AddonFrame", nil, { kind = "Frame" } },
    { "AddonButtonOnUIParent", "UIParent" },
    { "LibDBIcon10_Questie2", nil, 12, true },   -- LibDBIcon's own name: an addon button whatever its size and whatever the pin words say
  }) do
    local b = minimapButton(case[1], _G[case[2] or "Minimap"], type(case[3]) == "number" and { width = case[3], height = case[3] } or case[3])
    local was = state(b)
    C:Scan()
    assert((b._parent == bar) == (case[4] == true), case[1].." is "..(case[4] and "not collected" or "collected"))
    if not case[4] then identical(state(b), was, case[1]) end
  end
  calm()

  -- Layout and order ----------------------------------------------------------------------------
  -- more than six: a second row; the order is by name whatever the order they were made in
  newWorld(); minimapSetup = function() standard() add("ZebraButton") add("aardvarkButton") add("MiddleButton", MinimapBackdrop) end; start()
  holds({ "aardvarkButton", "LibDBIcon10_ForeverFishing", "LittleTurtlePartyQuestButton", "MiddleButton", "OneForAllMinimapButton", "OpenMapMinimapButton",
    "LibDBIcon10_Questie", "LibDBIcon10_Spoken", "ZebraButton" }, "nine buttons")
  assert(bar._width == 216 and bar._height == 80 and at(frames.LibDBIcon10_Questie) == "CENTER LittleTurtleMinimapBar TOPLEFT 23 -57", "two rows; the seventh starts the second")
  -- a button with a scale of its own is 1 in the bar and gets its scale back
  local scaled = minimapButton("ScaledButton"); scaled:SetScale(0.8); C:Scan()
  assert(scaled._parent == bar and scaled:GetScale() == 1)
  -- a button held by another corner than its middle
  local corner = minimapButton("CornerButton"); corner:ClearAllPoints(); corner:SetPoint("TOPRIGHT", Minimap, "TOPRIGHT", -3, -3); C:Scan(); assert(corner._parent == bar)
  -- the hooks on a button are made once, however often it is taken
  local hook = rawget(scaled, "SetPoint"); assert(hook)
  tick("LittleTurtle_MinimapButtons_enabled", false); assert(scaled:GetScale() == 0.8 and scaled._parent == Minimap and at(corner) == "TOPRIGHT Minimap TOPRIGHT -3 -3", at(corner)); calm()
  tick("LittleTurtle_MinimapButtons_enabled", true); tick("LittleTurtle_MinimapButtons_enabled", false); tick("LittleTurtle_MinimapButtons_enabled", true)
  assert(rawget(scaled, "SetPoint") == hook and scaled._parent == bar, "hooked once"); calm()

  -- Open, close, auto-close ----------------------------------------------------------------------
  newWorld(); minimapSetup = standard; start()
  identical(tip(), { "LittleTurtle", "Holds 6 addon buttons", "Left-click: show them", "Right-click: options", "Drag: move the button" }, "the tooltip, closed")
  opened = 0; click()
  assert(bar._shown and C:BarShown() and opened == 0, "a left-click opens the bar")
  -- the minimap is in the top right unless it was moved: the bar opens to the left of the turtle, downwards
  assert(at(bar) == "TOPRIGHT LittleTurtleMinimapButton TOPLEFT -2 0", at(bar))
  identical(tip(), { "LittleTurtle", "Holds 6 addon buttons", "Left-click: hide them", "Right-click: options", "Drag: move the button" }, "the tooltip, open")
  holds(six)
  -- the tooltip that is up while it is clicked follows
  turtle._scripts.OnEnter(turtle); click(); assert(not bar._shown and GameTooltip.lines[3] == "Left-click: show them", "a second click closes it")
  click(); assert(bar._shown and GameTooltip.lines[3] == "Left-click: hide them"); turtle._scripts.OnLeave(turtle)
  -- Escape: the game hides the frames named in UISpecialFrames
  local special = false
  for _, name in ipairs(UISpecialFrames) do if name == "LittleTurtleMinimapBar" then special = true end end
  assert(special, "Escape closes the bar the game's way")
  frames.LittleTurtleMinimapBar:Hide(); assert(not C:BarShown()); click(); assert(bar._shown, "and it opens again afterwards")
  -- towards the middle of the screen from wherever the turtle sits (the screen is 1024 by 768)
  for _, case in ipairs({ { 900, 700, "TOPRIGHT", "TOPLEFT", -2 }, { 100, 700, "TOPLEFT", "TOPRIGHT", 2 }, { 900, 60, "BOTTOMRIGHT", "BOTTOMLEFT", -2 }, { 100, 60, "BOTTOMLEFT", "BOTTOMRIGHT", 2 } }) do
    click(); turtle._center = { case[1], case[2] }; click()
    assert(bar._shown and at(bar) == ("%s LittleTurtleMinimapButton %s %g 0"):format(case[3], case[4], case[5]), "with the turtle at "..case[1]..","..case[2].." the bar is at "..at(bar))
    assert(bar._scale == 1 and bar._clamped == true)
  end
  -- a minimap that is scaled: the turtle's place is measured on the screen, and the bar takes the scale
  click(); turtle._center, turtle._effective = { 500, 200 }, 1.5; click()
  assert(at(bar) == "BOTTOMRIGHT LittleTurtleMinimapButton BOTTOMLEFT -2 0" and bar._scale == 1.5, "750,300 on the screen: right of the middle, below it. "..at(bar))
  turtle._center, turtle._effective = nil, nil
  -- auto-close: five seconds without the mouse over the bar or the turtle
  assert(ns.minimapButtons.autoClose == 5)
  pass(3); assert(bar._shown); pass(1.9); assert(bar._shown, "4.9 seconds: still open")
  bar._mouseOver = true; pass(3); assert(bar._shown, "the mouse is over the bar"); bar._mouseOver = nil
  pass(4.9); assert(bar._shown, "and the count starts again when it leaves")
  turtle._mouseOver = true; pass(3); assert(bar._shown, "the mouse is over the turtle"); turtle._mouseOver = nil
  pass(4); assert(bar._shown); pass(1); assert(not bar._shown, "closed after five seconds")
  click(); pass(4); click(); click(); pass(4); assert(bar._shown, "opened again: the count starts at nothing"); pass(1); assert(not bar._shown)
  ns.minimapButtons.autoClose = 0; click(); pass(600); assert(bar._shown, "0: it stays open"); click(); assert(not bar._shown)
  holds(six); calm()

  -- Right-click: LittleTurtle's options, what /lt opens ------------------------------------------
  opened = 0; click("RightButton"); assert(opened == 1 and not bar._shown, "a right-click opens the options, and not the bar")
  click(); click("RightButton"); assert(opened == 2 and bar._shown, "the bar stays as it is"); click()
  opened = 0; lt(""); assert(opened == 1, "the same panel /lt opens")

  -- Switched off: every button exactly where it was ----------------------------------------------
  newWorld(); minimapSetup = standard; start()
  click(); assert(bar._shown)
  chat = {}; tick("LittleTurtle_MinimapButtons_enabled", false)
  assert(not C.enabled and LittleTurtleDB.enabled.MinimapButtons == false and not bar._shown, "off, and the bar is closed")
  asBefore(); identical(C:Held(), {}, "nothing held")
  -- LittleTurtle's own party quest button is on the rim, beside the turtle, and can be dragged again
  assert(quest._parent == Minimap and at(quest) == rim(203) and quest:GetFrameStrata() == "MEDIUM" and quest:GetFrameLevel() == 8 and quest:GetScript("OnDragStart") ~= nil, at(quest))
  -- the turtle stays, and both clicks open the options
  assert(turtle._shown and at(turtle) == rim(247))
  identical(tip(), { "LittleTurtle", "Click: options", "Drag: move the button" }, "the tooltip while it is off")
  opened = 0; click(); assert(opened == 1 and not bar._shown); click("RightButton"); assert(opened == 2)
  -- nothing is collected while it is off: not at an addon's load, not by a timer, not by a new LibDBIcon button
  local late = lib:Register("LateOne"); fire("ADDON_LOADED", "SomeAddon"); runTimers(); C:Scan()
  assert(late._parent == Minimap and #timers == 0); asBefore(); calm()
  assert(ns.commands.buttons == nil, "its command goes with it")
  -- on again: collected again, the late one too
  tick("LittleTurtle_MinimapButtons_enabled", true)
  holds({ "LibDBIcon10_ForeverFishing", "LibDBIcon10_LateOne", "LittleTurtlePartyQuestButton", "OneForAllMinimapButton", "OpenMapMinimapButton", "LibDBIcon10_Questie", "LibDBIcon10_Spoken" })
  -- /lt disable does the same, and the next login finds it off: nothing is touched at all
  lt("disable minimapbuttons"); asBefore(); assert(late._parent == Minimap)
  start(); assert(not C.enabled and turtle._shown and not bar._shown); asBefore(); assert(quest._parent == Minimap and at(quest) == rim(203)); calm()
  lt("enable minimapbuttons"); holds(six)
  -- "Turtle button on the minimap" unticked: no turtle, so nothing is collected; ticked: both back
  tick("LittleTurtle_MinimapButtons_button", false)
  assert(not turtle._shown and C.enabled and not bar._shown, "the turtle is hidden, the switch stays on"); asBefore(); assert(quest._parent == Minimap)
  assert(select(1, C:Standing()) == "hidden")
  tick("LittleTurtle_MinimapButtons_button", true); assert(turtle._shown); holds(six)
  -- unticked before a login: no turtle and no bar are made, and nothing is collected
  LittleTurtleDB.modules.MinimapButtons.button = false; start()
  assert(turtle == nil and bar == nil and C.enabled); asBefore(); assert(quest._parent == Minimap); calm()
  tick("LittleTurtle_MinimapButtons_button", true); turtle, bar = frames.LittleTurtleMinimapButton, frames.LittleTurtleMinimapBar
  assert(turtle and turtle._shown); holds(six)

  -- Pull-backs ----------------------------------------------------------------------------------
  -- LibDBIcon anchors a button on the rim again (at start-up, when its addon's options change):
  -- it stays in its slot, and the new place is where it goes when it is let go
  newWorld(); minimapSetup = standard; start()
  questie.db.minimapPos = 77; lib:Refresh("Questie"); holds(six, "after LibDBIcon's refresh")
  -- an addon that parents its button to the minimap again and anchors it without clearing first
  openMap:SetParent(Minimap); openMap:SetPoint("TOPLEFT", Minimap, "TOPLEFT", 3, -4); holds(six, "after OpenMap put its button back")
  ofa:SetParent(MinimapBackdrop); ofa:ClearAllPoints(); holds(six, "cleared by its addon: still in its slot")
  ofa:SetPoint("LEFT", 9, 9); holds(six, "after a move to another part of the minimap")
  -- strata, level and scale set by the addon: kept for later, the button stays in front of the bar
  spoken:SetFrameStrata("LOW"); spoken:SetFrameLevel(2); spoken:SetScale(1.3); holds(six, "after Spoken set strata, level and scale")
  -- fixed again by its addon: found at the next look, which the open bar takes twice a second
  click(); fishing:SetFixedFrameStrata(true); fishing:SetFixedFrameLevel(true); fishing._strata, fishing._level = "MEDIUM", 8
  pass(0.4); assert(fishing:HasFixedFrameStrata(), "not yet"); pass(0.1); holds(six, "after a look at the held buttons")
  -- one that was not fixed before and is fixed by its addon while held: fixed when it is let go
  openMap:SetFixedFrameStrata(true); openMap:SetFixedFrameLevel(true); pass(0.5); holds(six)
  tick("LittleTurtle_MinimapButtons_enabled", false)
  assert(questie._parent == Minimap and at(questie) == "CENTER Minimap CENTER 77 -77", "Questie's button is where LibDBIcon last put it: "..at(questie))
  assert(openMap._parent == Minimap and at(openMap) == "CENTER Minimap CENTER 52 -52; TOPLEFT Minimap TOPLEFT 3 -4", at(openMap))
  assert(openMap:HasFixedFrameStrata() and openMap:HasFixedFrameLevel() and openMap:GetFrameStrata() == "MEDIUM", "fixed, as its addon made it meanwhile")
  assert(ofa._parent == MinimapBackdrop and at(ofa) == "LEFT MinimapBackdrop LEFT 9 9", at(ofa))
  assert(spoken:GetFrameStrata() == "LOW" and spoken:GetFrameLevel() == 2 and spoken:GetScale() == 1.3 and spoken:HasFixedFrameStrata() and spoken:HasFixedFrameLevel())
  assert(fishing:HasFixedFrameStrata() and fishing:HasFixedFrameLevel() and fishing:GetFrameStrata() == "MEDIUM" and fishing:GetFrameLevel() == 8)
  identical(state(fishing), home[fishing], "Forever Fishing's button"); calm()
  -- at start-up: a button that pulls itself back two seconds after login
  newWorld(); minimapSetup = function() standard() C_Timer.After(2, function() spoken:SetParent(Minimap); spoken.db.minimapPos = 21; lib:Refresh("Spoken") end) end
  start(); holds(six, "after a pull-back at start-up")
  tick("LittleTurtle_MinimapButtons_enabled", false); assert(at(spoken) == "CENTER Minimap CENTER 21 -21"); calm()
  -- dragging in the bar: the drag scripts are off, so LibDBIcon writes no rim position; they are back afterwards
  newWorld(); minimapSetup = standard; start()
  assert(questie:GetScript("OnDragStart") == nil and questie.db.minimapPos == 10 and home[questie].dragStart ~= false)
  tick("LittleTurtle_MinimapButtons_enabled", false); assert(questie:GetScript("OnDragStart") == home[questie].dragStart and questie:GetScript("OnDragStop") == home[questie].dragStop)
  questie:GetScript("OnDragStart")(questie); assert(questie.db.minimapPos == 11 and at(questie) == "CENTER Minimap CENTER 11 -11", "on the rim it drags as before")
  -- a drag script its addon sets while it is held is the addon's: it stays when the button is let go,
  -- and a drag through it moves nothing in the bar
  tick("LittleTurtle_MinimapButtons_enabled", true)
  local theirs = function(self) self.db.minimapPos = 99; lib:Refresh("Questie") end
  questie:SetScript("OnDragStart", theirs); theirs(questie)
  assert(questie._parent == bar and at(questie) == "CENTER LittleTurtleMinimapBar TOPLEFT 159 -23" and questie.db.minimapPos == 99, "after a drag in the bar: "..at(questie))
  click(); assert(questie:GetScript("OnDragStart") == nil, "and it is taken off at the next look"); holds(six); click()
  tick("LittleTurtle_MinimapButtons_enabled", false); assert(questie:GetScript("OnDragStart") == theirs and at(questie) == "CENTER Minimap CENTER 99 -99", "the script its addon set last comes back"); calm()
  -- one set and not yet taken off when the button is let go stays as its addon set it
  tick("LittleTurtle_MinimapButtons_enabled", true); local newer = function() end; questie:SetScript("OnDragStart", newer)
  tick("LittleTurtle_MinimapButtons_enabled", false); assert(questie:GetScript("OnDragStart") == newer); calm()
  -- moved to another frame by its addon, or to none: it is let go, with everything else it had, and the others close up
  newWorld(); minimapSetup = standard; start()
  local elsewhere = CreateFrame("Frame", "SomeAddonsOwnBar", UIParent)
  openMap:SetParent(elsewhere)
  assert(openMap._parent == elsewhere and openMap:GetFrameStrata() == "MEDIUM" and openMap:GetFrameLevel() == 8 and openMap:GetScale() == 1 and at(openMap) == home[openMap].at, "let go: "..at(openMap))
  holds(without(six, "OpenMapMinimapButton"), "without OpenMap's")
  openMap:ClearAllPoints(); openMap:SetPoint("LEFT", elsewhere, "LEFT", 1, 1); C:Scan(); click(); pass(1); click()
  assert(openMap._parent == elsewhere and at(openMap) == "LEFT SomeAddonsOwnBar LEFT 1 1", "and left alone from then on")
  local backdrop = MinimapBackdrop; MinimapBackdrop = nil   -- (also on a client without one of the minimap's parts)
  ofa:SetParent(nil); MinimapBackdrop = backdrop; assert(ofa._parent == nil and ofa:GetFrameLevel() == 8); holds(without(without(six, "OpenMapMinimapButton"), "OneForAllMinimapButton"))
  -- back on the minimap later: an addon button again
  openMap:SetParent(Minimap); C:Scan(); holds(without(six, "OneForAllMinimapButton")); calm()

  -- Fixed strata and level ------------------------------------------------------------------------
  newWorld(); minimapSetup = standard; start()
  assert(home[questie].fixedStrata and home[questie].fixedLevel and home[questie].strata == "MEDIUM" and home[questie].level == 8, "LibDBIcon fixes both")
  inSlot(questie, 5); assert(questie:GetFrameStrata() == bar:GetFrameStrata() and questie:GetFrameLevel() > bar:GetFrameLevel(), "in front of the bar all the same")

  -- Faded to nothing: a "show on mouseover" button ---------------------------------------------
  local fader
  newWorld(); minimapSetup = function() standard() fader = keep(lib:Register("Fader", { mouseover = true })) home[fader] = state(fader) end; start()
  assert(home[fader].alpha == 0 and fader:GetAlpha() == 1 and fader.fadeOut.stopped > 0, "solid in the bar, its fade stopped")
  holds({ "LibDBIcon10_Fader", "LibDBIcon10_ForeverFishing", "LittleTurtlePartyQuestButton", "OneForAllMinimapButton", "OpenMapMinimapButton", "LibDBIcon10_Questie", "LibDBIcon10_Spoken" })
  fader:SetAlpha(0); assert(fader:GetAlpha() == 1, "its addon fading it again changes nothing")
  local stops = fader.fadeOut.stopped
  fader._alpha = 0.2; click(); pass(0.5); assert(fader:GetAlpha() == 1 and fader.fadeOut.stopped > stops, "an animation that fades it is undone at the next look"); click()
  fader._alpha = 0; fader:Hide(); fader:Show(); assert(fader:GetAlpha() == 1, "and when its addon shows it")
  tick("LittleTurtle_MinimapButtons_enabled", false); identical(state(fader), home[fader], "faded again beside the minimap"); calm()
  fader:Hide(); fader:Show(); assert(fader:GetAlpha() == 0 and fader._parent == Minimap, "let go: its fading is its addon's business again")
  tick("LittleTurtle_MinimapButtons_enabled", true); fader:SetAlpha(0.5)
  tick("LittleTurtle_MinimapButtons_enabled", false); assert(fader:GetAlpha() == 0.5, "what its addon last set is what it gets back")
  -- one that is made later is solid from the moment it is taken
  tick("LittleTurtle_MinimapButtons_enabled", true); runTimers()
  local fader2 = lib:Register("Fader2", { mouseover = true }); runTimers(); assert(fader2._parent == bar and fader2:GetAlpha() == 1); calm()
  -- a LibDBIcon button is an addon button whatever it is called
  local odd = lib:Register("Odd", { frame = "OddMinimapPin" }); runTimers(); assert(odd._parent == bar, "LibDBIcon says it is a button")

  -- Buttons that come later ----------------------------------------------------------------------
  newWorld(); minimapSetup = standard; start()
  -- LibDBIcon makes one (an addon that loads on demand, a button switched on in an addon's options): its callback
  assert(#lib.listeners == 1 and lib.listeners[1].target == C, "one callback, registered once")
  local newIcon = lib:Register("Atlas"); assert(newIcon._parent == Minimap and #timers == 1 and timers[1].delay == 0, "picked up right after it is made")
  runTimers(); holds({ "LibDBIcon10_Atlas", "LibDBIcon10_ForeverFishing", "LittleTurtlePartyQuestButton", "OneForAllMinimapButton", "OpenMapMinimapButton", "LibDBIcon10_Questie", "LibDBIcon10_Spoken" })
  C:Scan(); C:Scan(); assert(#lib.listeners == 1)
  -- another addon loads and makes its own: two seconds later, and one timer however many load
  local own = minimapButton("BagAddonMinimapButton")
  fire("ADDON_LOADED", "BagAddon"); fire("ADDON_LOADED", "BagAddon_Config"); fire("ADDON_LOADED", "Other")
  assert(own._parent == Minimap and #timers == 1 and timers[1].delay == 2); runTimers()
  assert(own._parent == bar and C:Held()[2] == "BagAddonMinimapButton" and #timers == 0)
  fire("ADDON_LOADED", "More"); assert(#timers == 1, "and again for the next"); runTimers()
  -- one that nothing announced: found when the bar is opened, and when the mouse comes over the turtle
  local quiet = minimapButton("CalendarAddonButton"); click(); assert(quiet._parent == bar and bar._shown and bar._height == 80, "found as the bar opens"); click()
  local quiet2 = minimapButton("DiceAddonButton"); assert(tip()[2] == "Holds 10 addon buttons" and quiet2._parent == bar, "the tooltip counts what is there now")
  calm()
  -- after login: at once, and after 1, 5 and 15 seconds
  newWorld(); minimapSetup = standard; start("Aly", { wait = false })
  holds(six, "at login, before any timer")
  local delays = {}
  for _, t in ipairs(timers) do delays[t.delay] = (delays[t.delay] or 0) + 1 end
  assert(delays[1] and delays[5] and delays[15] == 1, "three looks after login")
  local slow = minimapButton("SlowAddonButton"); runTimers(0.5); assert(slow._parent == Minimap); runTimers(1); assert(slow._parent == bar, "at one second")
  local slower = minimapButton("SlowerAddonButton"); runTimers(5); assert(slower._parent == bar, "at five")
  local slowest = minimapButton("SlowestAddonButton"); runTimers(15); assert(slowest._parent == bar, "at fifteen"); calm()
  -- switched on in mid-session: the same three looks
  lt("disable minimapbuttons"); runTimers(); lt("enable minimapbuttons")
  delays = {}; for _, t in ipairs(timers) do delays[t.delay] = (delays[t.delay] or 0) + 1 end
  assert(delays[1] == 1 and delays[5] == 1 and delays[15] == 1, "and three after it is switched on")
  -- a timer that is still waiting when the module is switched off does nothing
  lt("disable minimapbuttons"); runTimers(); asBefore(); assert(slow._parent == Minimap); calm()

  -- Hidden by its owner: no gap --------------------------------------------------------------------
  local hidden
  newWorld(); minimapSetup = function() standard() hidden = keep(lib:Register("Hidden", { hide = true })) home[hidden] = state(hidden) end; start()
  assert(hidden._parent == bar and not hidden._shown, "a hidden button is held, so that it shows up in the bar and not on the rim")
  holds(six, "but it has no slot")
  identical(tip(), { "LittleTurtle", "Holds 6 addon buttons", "Left-click: show them", "Right-click: options", "Drag: move the button" })
  hidden:Show(); holds({ "LibDBIcon10_ForeverFishing", "LibDBIcon10_Hidden", "LittleTurtlePartyQuestButton", "OneForAllMinimapButton", "OpenMapMinimapButton", "LibDBIcon10_Questie", "LibDBIcon10_Spoken" }, "shown by its addon: in its place by name")
  assert(hidden._shown, "showing and hiding stays its addon's business")
  questie:Hide(); hidden:Hide(); holds(without(six, "LibDBIcon10_Questie"), "two hidden: the others close up")
  assert(not questie._shown and questie._parent == bar)
  -- hidden while the bar is open, down to nothing: the bar closes rather than stand empty
  click(); assert(bar._shown)
  for _, name in ipairs(six) do frames[name]:Hide() end
  assert(not bar._shown and #C:Held() == 0, "an empty bar closes")
  chat = {}; click(); assert(not bar._shown and #chat == 1 and chat[1]:find("no addon buttons to show.", 1, true), "and a click says that there is nothing to show: "..tostring(chat[1]))
  identical(tip(), { "LittleTurtle", "Holds no addon buttons", "Right-click: options", "Drag: move the button" })
  spoken:Show(); assert(tip()[2] == "Holds 1 addon button"); click(); assert(bar._shown and bar._width == 46); click()
  -- let go while hidden: still hidden, where it was
  tick("LittleTurtle_MinimapButtons_enabled", false); identical(state(hidden), home[hidden], "the hidden button"); assert(not questie._shown and questie._parent == Minimap); calm()

  -- Protected frames, and combat ------------------------------------------------------------------
  -- a protected button is never collected: it would make the whole bar protected, and the game
  -- would then refuse to open or close the bar in combat
  local guarded
  newWorld(); minimapSetup = function() standard() guarded = add("SecureAddonButton"); guarded._protected = true; home[guarded] = state(guarded) end; start()
  holds(six); identical(state(guarded), home[guarded], "the protected button"); calm()
  click(); combat = true; click(); click(); pass(6); assert(not bar._shown, "so the bar opens and closes in combat"); calm()
  -- collecting and letting go in combat is fine for ordinary buttons
  local inFight = minimapButton("FightAddonButton"); C:Scan(); assert(inFight._parent == bar)
  tick("LittleTurtle_MinimapButtons_enabled", false); asBefore(); assert(inFight._parent == Minimap); calm()
  tick("LittleTurtle_MinimapButtons_enabled", true); combat = false
  -- a login in combat
  start("Aly", { combat = true }); holds(six); identical(state(guarded), home[guarded]); calm(); combat = false
  -- a held button that becomes protected in combat: nothing is moved until combat ends, then it is let go
  start(); click(); assert(bar._shown)
  combat = true; openMap._protected = true
  pass(0.5); secure = true; openMap:SetPoint("CENTER", Minimap, "CENTER", 1, 2); secure = false; C:Scan()   -- (its own secure code may move it)
  assert(at(openMap) == "CENTER Minimap CENTER 1 2", "not put back in its slot while that can't be done: "..at(openMap))
  assert(openMap._parent == bar and #blocked == 0, "nothing tried on it in combat: "..tostring(blocked[1]))
  click(); assert(bar._shown and #blocked == 0, "the bar, now protected through its child, is not closed in combat")
  pass(10); assert(bar._shown and #blocked == 0, "not by the timer either")
  -- switching off in combat: the others go back at once, the protected one waits
  tick("LittleTurtle_MinimapButtons_enabled", false)
  assert(questie._parent == Minimap and ofa._parent == Minimap and openMap._parent == bar and #blocked == 0)
  asBefore({ [openMap] = true })
  combat = false; fire("PLAYER_REGEN_ENABLED")
  assert(openMap._parent == Minimap and at(openMap) == "CENTER Minimap CENTER 1 2" and not bar._shown and #C:Held() == 0, "after combat it is back, where its addon last put it")
  asBefore({ [openMap] = true }); calm()
  -- out of combat it is let go at the next look, and the others close up
  openMap._protected = nil; lt("enable minimapbuttons"); holds(six); click()
  openMap._protected = true; pass(0.5); assert(openMap._parent == Minimap and bar._shown); holds(without(six, "OpenMapMinimapButton"), "let go at a look"); click(); calm()
  lt("disable minimapbuttons")
  -- with the module on: let go after combat and never taken again, the rest stays
  openMap._protected = nil; lt("enable minimapbuttons"); holds(six)
  combat = true; openMap._protected = true; C:Scan()
  chat = {}; click(); assert(not bar._shown and #chat == 1 and chat[1]:find("can't be opened in combat right now", 1, true) and #blocked == 0, "the bar is not opened in combat while it holds a protected button: "..tostring(chat[1]))
  combat = false; fire("PLAYER_REGEN_ENABLED")
  assert(openMap._parent == Minimap); holds(without(six, "OpenMapMinimapButton"), "after combat"); click(); assert(bar._shown); click(); calm()

  -- Another collector ------------------------------------------------------------------------------
  -- OneForAll's own collector, switched on by the player (the bundled profile has it off): LittleTurtle stands back
  local function ofaCollects()
    newWorld(); minimapSetup = standard
    world.ofa.profiles.Default.qol.mmCollect = true
    LittleTurtleDB = { enabled = { OneForAllSetup = false } }   -- (LittleTurtle's own profile is not applied: it would switch the collector off)
  end
  ofaCollects(); start()
  assert(OneForAllDB.qol.mmCollect == true and C.enabled and C:OtherCollector() == "OneForAll")
  asBefore(); assert(quest._parent == Minimap and #C:Held() == 0 and turtle._shown and not bar._shown, "nothing is collected")
  identical({ C:Standing() }, { "other", "OneForAll" })
  identical(tip(), { "LittleTurtle", "Minimap buttons: left to OneForAll", "Click: options", "Drag: move the button" })
  opened = 0; click(); assert(opened == 1 and not bar._shown, "a left-click opens the options")
  reads(helpPage("Minimap buttons"), { "|cffffd100Left to OneForAll.|r", "- OneForAll collects the minimap buttons, so LittleTurtle leaves them alone.",
    "- Switch its collector off to use LittleTurtle's.", "- Right-click the turtle button to open the options." }, "the page says why")
  assert(helpPage("LittleTurtle"):find("\n- Minimap buttons: |cffffd100Left to OneForAll|r\n", 1, true), "and the first page")
  assert(helpPage("Party quest sharing"):find("\n- It is on the minimap.", 1, true))
  chat = {}; lt("buttons"); assert(#chat == 1 and chat[1]:find("left to OneForAll.", 1, true))
  fire("ADDON_LOADED", "X"); runTimers(); lib:Register("Later"); runTimers(); asBefore(); calm()
  -- the player switches OneForAll's collector off: LittleTurtle's takes over at the next click
  OneForAllDB.qol.mmCollect = false; click(); assert(bar._shown and frames.LibDBIcon10_Later._parent == bar and #C:Held() == 7)
  -- and on again, while the bar is open: every button goes back at the next look
  OneForAllDB.qol.mmCollect = true; pass(0.5); assert(not bar._shown and #C:Held() == 0); asBefore()
  -- with the bar closed: when the mouse next comes over the turtle
  OneForAllDB.qol.mmCollect = false; C:Scan(); assert(#C:Held() == 7)
  OneForAllDB.qol.mmCollect = true; assert(tip()[2] == "Minimap buttons: left to OneForAll"); asBefore(); calm()
  -- its collector button on screen says the same, whatever the setting reads
  newWorld(); minimapSetup = function() standard() OneForAllMinimapCollector = CreateFrame("Button", "OneForAllMinimapCollector", UIParent) end; start()
  assert(C:OtherCollector() == "OneForAll" and #C:Held() == 0); asBefore()
  OneForAllMinimapCollector:Hide(); C:Scan(); assert(C:OtherCollector() == nil); holds(six); calm()
  -- LittleTurtle's own profile switches OneForAll's collector off: on a first login the buttons are LittleTurtle's once that is applied
  newWorld(); minimapSetup = standard; world.ofa.profiles.Default.qol.mmCollect = true; start()
  assert(OneForAllDB.qol.mmCollect == false and C:OtherCollector() == nil); holds(six); calm()
  -- a collector addon that is loaded
  for _, addon in ipairs({ "MinimapButtonBag", "MBB", "MinimapButtonButton", "MinimapButtonFrame", "HidingBar" }) do
    newWorld(); minimapSetup = standard; world.addons[addon] = true; start()
    assert(C:OtherCollector() == addon and #C:Held() == 0, addon); asBefore(); assert(quest._parent == Minimap)
    reads(helpPage("Minimap buttons"), { "|cffffd100Left to "..addon..".|r", "- "..addon.." collects the minimap buttons, so LittleTurtle leaves them alone.",
      "- Disable it to use LittleTurtle's.", "- Right-click the turtle button to open the options." }, addon)
    calm()
  end
  -- an addon in which collecting is a setting: only while the setting is on
  newWorld(); minimapSetup = standard; world.addons.Leatrix_Plus = true; LeaPlusDB = { CombineAddonButtons = "On" }; start()
  assert(C:OtherCollector() == "Leatrix Plus" and #C:Held() == 0); asBefore()
  LeaPlusDB.CombineAddonButtons = "Off"; C:Scan(); holds(six)
  world.addons.Leatrix_Plus = nil; LeaPlusDB.CombineAddonButtons = "On"; C:Scan(); holds(six, "its saved table without the addon means nothing"); calm()

  -- Buttons that misbehave: no error leaves LittleTurtle ---------------------------------------------
  local broken = {}
  newWorld(); minimapSetup = function()
    standard()
    for _, method in ipairs({ "GetPoint", "GetNumPoints", "GetParent", "GetName", "IsProtected", "IsObjectType", "GetWidth", "SetParent" }) do
      local b = minimapButton("Broken"..method.."Button")
      rawset(b, method, function() error(method.." exploded") end)
      broken[method] = b
    end
    -- one that cannot be re-parented without saying so, and one that raises errors once it is held
    broken.stubborn = minimapButton("StubbornButton"); rawset(broken.stubborn, "SetParent", function() end)
    broken.later = minimapButton("TouchyButton")
    broken.noAlpha = minimapButton("NoAlphaButton"); rawset(broken.noAlpha, "SetAlpha", false)   -- a frame without a method the others have
    -- a part of the minimap that can't be asked for its children
    rawset(MinimapBackdrop, "GetChildren", function() error("GetChildren exploded") end)
  end
  start()
  holds({ "LibDBIcon10_ForeverFishing", "LittleTurtlePartyQuestButton", "NoAlphaButton", "OneForAllMinimapButton", "OpenMapMinimapButton", "LibDBIcon10_Questie", "LibDBIcon10_Spoken", "TouchyButton" },
    "a button that cannot be read or moved is left alone")
  for _, key in ipairs({ "GetPoint", "GetNumPoints", "GetParent", "GetName", "IsProtected", "IsObjectType", "GetWidth", "SetParent", "stubborn" }) do
    local b = broken[key]
    assert(b._parent == Minimap and b:GetFrameStrata() == "MEDIUM" and b:GetFrameLevel() == 8 and b:GetScale() == 1 and b._points[1][2] == Minimap and #b._points == 1, key..": left as it was")
  end
  assert(#errors == 0 and C.lastError == nil)
  for _, method in ipairs({ "SetPoint", "ClearAllPoints", "SetAlpha", "SetFrameStrata", "SetScale", "IsShown", "GetAlpha", "HasFixedFrameStrata", "GetScript", "SetScript" }) do
    rawset(broken.later, method, function() error(method.." exploded") end)
  end
  click(); pass(1); click(); C:Scan(); tick("LittleTurtle_MinimapButtons_enabled", false); tick("LittleTurtle_MinimapButtons_enabled", true)
  assert(#errors == 0 and C.lastError == nil, "a held button that raises errors: "..tostring(C.lastError or errors[1]))
  holds({ "LibDBIcon10_ForeverFishing", "LittleTurtlePartyQuestButton", "NoAlphaButton", "OneForAllMinimapButton", "OpenMapMinimapButton", "LibDBIcon10_Questie", "LibDBIcon10_Spoken" }, "the others are unharmed")
  -- the game's own list of loaded addons missing or raising an error: no other collector is assumed
  local realAddOns = C_AddOns
  C_AddOns = { IsAddOnLoaded = function() error("IsAddOnLoaded exploded") end }; C:Scan(); assert(C:OtherCollector() == nil and #C:Held() == 7 and C.lastError == nil, tostring(C.lastError))
  C_AddOns = nil; C:Scan(); assert(C:OtherCollector() == nil and #C:Held() == 7 and C.lastError == nil); C_AddOns = realAddOns
  -- LibDBIcon missing, raising an error, or without the functions asked for: the buttons are found by their look and name
  for what, breakIt in pairs({
    ["no LibStub"] = function() LibStub = nil end,
    ["a LibStub that raises an error"] = function() LibStub = function() error("LibStub exploded") end end,
    ["a LibStub that is not one"] = function() LibStub = 5 end,
    ["no LibDBIcon"] = function() LibStub = function() return nil end end,
    ["a LibDBIcon without its list"] = function() lib.GetButtonList = nil end,
    ["a list that raises an error"] = function() lib.GetButtonList = function() error("GetButtonList exploded") end end,
    ["a list that is no list"] = function() lib.GetButtonList = function() return "broken" end end,
    ["no button for a name"] = function() lib.GetMinimapButton = function() error("GetMinimapButton exploded") end end,
    ["no callbacks"] = function() lib.RegisterCallback = nil end,
    ["callbacks that raise an error"] = function() lib.RegisterCallback = function() error("RegisterCallback exploded") end end,
  }) do
    newWorld(); minimapSetup = function() standard() breakIt() end; start()
    holds(six, what); click(); assert(bar._shown, what); click(); tick("LittleTurtle_MinimapButtons_enabled", false); asBefore(); calm()
  end
  -- a client without hooksecurefunc: what an addon does to a held button is found at the next look
  local realHook = hooksecurefunc
  newWorld(); minimapSetup = standard; hooksecurefunc = nil; start()
  holds(six); spoken:SetParent(Minimap); lib:Refresh("Spoken"); questie:SetAlpha(0); lib:Refresh("ForeverFishing")
  assert(spoken._parent == Minimap); click(); holds(six, "found as the bar opens")
  lib:Refresh("Questie"); spoken:SetParent(Minimap); assert(at(questie) == "CENTER Minimap CENTER 10 -10"); pass(0.5); holds(six, "and at a look while it is open"); click(); calm()
  hooksecurefunc = realHook
  -- without timers: looked for at once instead
  local realTimer = C_Timer
  newWorld(); minimapSetup = function() standard() C_Timer = nil end; start("Aly", { wait = false }); C_Timer = realTimer; runTimers()
  holds(six); C_Timer = nil
  local untimed = minimapButton("UntimedAddonButton"); fire("ADDON_LOADED", "Untimed"); assert(untimed._parent == bar); C_Timer = realTimer; calm()
  -- without a tooltip, a Minimap, UISpecialFrames or the backdrop template
  newWorld(); minimapSetup = function() standard() UISpecialFrames = nil failTemplates.BackdropTemplate = true end; start()
  holds(six); local realTip = GameTooltip; GameTooltip = nil; turtle._scripts.OnEnter(turtle); turtle._scripts.OnLeave(turtle); click(); click(); GameTooltip = realTip; calm()
  newWorld(); minimapSetup = function() Minimap = nil end; start()
  assert(turtle == nil and bar == nil and quest == nil and C.enabled and select(1, C:Standing()) == "hidden"); lt("buttons"); lt("disable minimapbuttons"); lt("enable minimapbuttons"); calm()

  -- The turtle on the rim: dragging, and what is remembered -------------------------------------------
  newWorld(); minimapSetup = standard; start()
  Minimap._center, cursor = { 500, 500 }, { 500, 600 }
  turtle._scripts.OnDragStart(turtle); turtle._scripts.OnUpdate(turtle)
  assert(C.db.angle == 90 and LittleTurtleDB.modules.MinimapButtons.angle == 90 and at(turtle) == rim(90), "dragged to the top: "..at(turtle))
  cursor = { 400, 500 }; turtle._scripts.OnUpdate(turtle); assert(C.db.angle == 180 and at(turtle) == rim(180))
  turtle._scripts.OnDragStop(turtle); assert(turtle._scripts.OnUpdate == nil)
  holds(six, "the held buttons stay in the bar while the turtle moves")
  -- the party quest button's first place follows the turtle until it has been dragged itself
  tick("LittleTurtle_MinimapButtons_enabled", false); assert(at(quest) == rim(203), "placed when it was made, beside the turtle as it was then")
  cursor = { 500, 400 }; quest._scripts.OnDragStart(quest); quest._scripts.OnUpdate(quest); quest._scripts.OnDragStop(quest)
  assert(LittleTurtleDB.modules.PartyQuests.buttonAngle == -90 and at(quest) == rim(-90) and C.db.angle == 180, "its own place, kept by its own module")
  -- the next login: both where they were left, the question mark in the bar again and back on its place when let go
  tick("LittleTurtle_MinimapButtons_enabled", true); start()
  assert(at(turtle) == rim(180) and quest._parent == bar); holds(six)
  tick("LittleTurtle_MinimapButtons_enabled", false); assert(at(quest) == rim(-90))
  LittleTurtleDB.modules.PartyQuests.buttonAngle = nil; start(); assert(at(quest) == rim(136), "never dragged: 44 degrees from the turtle, wherever that is")
  -- nothing but plain settings is saved
  identical(LittleTurtleDB.modules.MinimapButtons, { button = true, angle = 180 }, "what the module saves"); calm()

  -- Existing players ---------------------------------------------------------------------------------
  -- Until now LittleTurtle had one minimap button, the turtle, which belonged to Party quest sharing
  -- and kept its place there (minimapAngle). The turtle keeps that place; it is the collector's now.
  local function existing(sharing, enabled)
    newWorld(); minimapSetup = standard
    LittleTurtleDB = { version = 2, enabled = { PartyQuests = enabled ~= false }, modules = { PartyQuests = sharing } }
  end
  existing({ active = true, minimap = true, minimapAngle = 40 }); start()
  assert(LittleTurtleDB.modules.MinimapButtons.angle == 40 and LittleTurtleDB.modules.PartyQuests.minimapAngle == nil and LittleTurtleDB.version == 2, "the saved angle went to the turtle")
  assert(at(turtle) == rim(40) and turtle._shown and C.enabled and C.db.button == true, "the turtle is where the player had it, and the collector is on")
  holds(six); assert(ns.modules.PartyQuests.enabled and ns.modules.PartyQuests.db.active == true and ns.modules.PartyQuests.db.minimap == true, "sharing is as it was")
  tick("LittleTurtle_MinimapButtons_enabled", false); assert(at(quest) == rim(-4), "the question mark's first place is beside it")
  start(); assert(LittleTurtleDB.modules.MinimapButtons.angle == 40 and at(turtle) == rim(40), "and it stays there")
  -- a player who had hidden the button and switched sharing off: both stay so; the turtle is new and shown
  existing({ active = false, minimap = false, minimapAngle = -120 }, false); start()
  assert(quest == nil and not ns.modules.PartyQuests.enabled and ns.modules.PartyQuests.db.active == false and ns.modules.PartyQuests.db.minimap == false, "no question mark button, sharing off")
  assert(turtle._shown and at(turtle) == rim(-120) and C.enabled, "the turtle button is a new part, on by default")
  holds(without(six, "LittleTurtlePartyQuestButton"))
  -- no saved angle (the button was never dragged): the default place; a saved table without the module's part
  existing({ active = true, minimap = true }); start(); assert(at(turtle) == rim(247) and LittleTurtleDB.modules.MinimapButtons.angle == nil)
  existing(nil); start(); assert(at(turtle) == rim(247))
  -- an angle of the turtle's own is not overwritten by a leftover old one, and a broken one is dropped
  existing({ active = true, minimap = true, minimapAngle = 40 }); LittleTurtleDB.modules.MinimapButtons = { angle = 300 }; start()
  assert(at(turtle) == rim(300) and LittleTurtleDB.modules.PartyQuests.minimapAngle == nil)
  existing({ active = true, minimap = true, minimapAngle = "north" }); start(); assert(at(turtle) == rim(247) and LittleTurtleDB.modules.PartyQuests.minimapAngle == nil and LittleTurtleDB.modules.MinimapButtons.angle == nil); calm()

  -- The default place is the bottom left of the minimap (the owner, 2026-12-01: "the minimap
  -- button should also be in the bottom left corner of the minimap"), in the rim's own measure:
  -- 0 is right, 90 is up, so 225 is the corner. The corner itself is the game's: its Group Finder
  -- eye (45 wide, at -68, -68 from the minimap's centre, where the bundled layout leaves it) shows
  -- there while the player is queued. So the turtle is just below it and the question mark's
  -- first place just left of it, and neither touches it on the game's minimap (198 wide).
  existing(nil); start()
  local default = C:Angle()
  assert(default == 247 and LittleTurtleDB.modules.MinimapButtons.angle == nil, "the default is not saved")
  assert(default > 180 and default < 270 and math.abs(default - 225) <= 25, "bottom left")
  assert(ns.layoutString:find(" 27 -1 1 4 4 Minimap -68.0 -68.0 ", 1, true), "the bundled layout has the Group Finder eye in its default place")
  local function apart(angle, x, y, size)   -- room between a rim button at this angle and a square part of the game's
    local r = 198 / 2 + 5
    local bx, by = math.cos(math.rad(angle)) * r, math.sin(math.rad(angle)) * r
    return math.sqrt((bx - x) ^ 2 + (by - y) ^ 2) - (31 + size) / 2
  end
  assert(apart(default, -68, -68, 45) >= 0 and apart(default - 44, -68, -68, 45) >= 0, "neither button touches the Group Finder eye")
  assert(apart(225, -68, -68, 45) < 0 and apart(215, -68, -68, 45) < 0 and apart(default - 2, -68, -68, 45) < 0, "(the corner itself, the old default and two degrees nearer would)")
  assert(apart(default, 88, -68, 17) > 0 and apart(default, 72, -84, 17) > 0, "nor the zoom buttons, which are at the bottom right")
  tick("LittleTurtle_MinimapButtons_enabled", false); assert(at(quest) == rim(203), "the question mark's first place: the other side of the corner"); tick("LittleTurtle_MinimapButtons_enabled", true)
  -- A saved angle that is exactly the old default was never dragged there: it moves with the
  -- default. That holds for the turtle's own, and for the one carried over from the old button.
  existing(nil); LittleTurtleDB.modules = { MinimapButtons = { angle = 215 } }; start()
  assert(at(turtle) == rim(247) and LittleTurtleDB.modules.MinimapButtons.angle == nil, "a saved old default follows the new one")
  existing({ active = true, minimap = true, minimapAngle = 215 }); start()
  assert(at(turtle) == rim(247) and LittleTurtleDB.modules.MinimapButtons.angle == nil and LittleTurtleDB.modules.PartyQuests.minimapAngle == nil, "and so does the old button's")
  -- a dragged turtle stays, however near the old default, over any number of logins
  for _, angle in ipairs({ 214.99, 215.5, 40, -120, 225, 247 }) do
    existing(nil); LittleTurtleDB.modules = { MinimapButtons = { angle = angle } }; start(); start()
    assert(at(turtle) == rim(angle) and LittleTurtleDB.modules.MinimapButtons.angle == angle, "a turtle dragged to "..angle.." stays")
  end
  -- dragged after the update, to the old default's place or anywhere: kept
  existing(nil); start(); Minimap._center, cursor = { 500, 500 }, { 400, 600 }; turtle._scripts.OnDragStart(turtle); turtle._scripts.OnUpdate(turtle); turtle._scripts.OnDragStop(turtle)
  local dragged = LittleTurtleDB.modules.MinimapButtons.angle; assert(type(dragged) == "number" and dragged ~= 247)
  assert(dragged == 135); start(); assert(LittleTurtleDB.modules.MinimapButtons.angle == dragged and at(turtle) == rim(dragged)); calm()

  -- The party quest button, in the bar and on the rim --------------------------------------------------
  newWorld(); minimapSetup = standard; start()
  local P = ns.modules.PartyQuests
  local function questClick(which) quest._scripts.OnClick(quest, which) end
  local function dimmed() return quest.icon._desaturated == true and quest.icon._colour[1] < 1 end
  local function bright() return quest.icon._desaturated == false and quest.icon._colour[1] == 1 end
  for _, where in ipairs({ "bar", "rim" }) do
    if where == "rim" then tick("LittleTurtle_MinimapButtons_enabled", false) end
    assert((quest._parent == bar) == (where == "bar") and quest._shown and bright() and P.enabled, where)
    -- its tooltip, its right-click and its left-click are the same in both places
    quest._scripts.OnEnter(quest)
    identical(GameTooltip.lines, { "LittleTurtle", "Party quest sharing: |cff40ff40On|r", "Left-click: offer this area's quests", "Right-click: switch sharing off", "Drag: move the button" }, where)
    opened = 0; chat = {}; questClick("RightButton")
    assert(not P.enabled and dimmed() and quest._shown and opened == 0 and chat[1]:find("switched off.", 1, true) and GameTooltip.lines[2] == "Party quest sharing: |cff999999Off|r", where..": off, dimmed, still there")
    quest._scripts.OnLeave(quest)
    local sharedBefore = #pushed
    chat = {}; questClick("LeftButton"); assert(#pushed == sharedBefore and chat[1]:find("sharing is off. Right-click the question mark button to switch it on.", 1, true), where..": "..tostring(chat[1]))
    assert(helpPage("Party quest sharing"):find("|cff999999Off.|r Right-click the question mark button to switch it on.", 1, true))
    assert(helpPage("Party quest sharing"):find(where == "bar" and "\n- It is with the other addon buttons, behind the turtle button." or "\n- It is on the minimap.", 1, true), where)
    intro().close:Click()
    questClick("RightButton"); assert(P.enabled and bright(), where..": on again")
    questClick("LeftButton"); local p = frames.LittleTurtleSharePrompt; assert(p._shown and p.button._text == "Share: Quest1 (+1 more)", where..": the left-click offers the quests"); p.close:Click()
    if where == "bar" then holds(six, "its clicks do not move it") else assert(at(quest) == rim(203)) end
    -- "Minimap button" hides it: no slot in the bar, gone from the rim; ticked, it is back where it was
    tick("LittleTurtle_PartyQuests_minimap", false); assert(not quest._shown)
    if where == "bar" then holds(without(six, "LittleTurtlePartyQuestButton"), "hidden: no gap") end
    tick("LittleTurtle_PartyQuests_minimap", true); assert(quest._shown and bright())
    if where == "bar" then holds(six, "shown again") else assert(quest._parent == Minimap and at(quest) == rim(203)) end
  end
  calm()
  -- made in mid-session (its checkbox ticked for the first time): the collector takes it at once
  newWorld(); minimapSetup = standard; LittleTurtleDB = { modules = { PartyQuests = { minimap = false } } }; start()
  assert(quest == nil); holds(without(six, "LittleTurtlePartyQuestButton"))
  tick("LittleTurtle_PartyQuests_minimap", true); quest = frames.LittleTurtlePartyQuestButton
  assert(quest and quest._parent == bar and #timers == 0); holds(six); calm()

  -- Options, commands, help pages, docs ----------------------------------------------------------------
  newWorld(); minimapSetup = standard; start()
  chat = {}; lt("buttons")
  identical(chat, { "|cff4fc37aLittleTurtle|r: |cffaaaaaaMinimap buttons|r - 6 addon buttons held:", "   LibDBIcon10_ForeverFishing", "   LittleTurtlePartyQuestButton", "   OneForAllMinimapButton",
    "   OpenMapMinimapButton", "   LibDBIcon10_Questie", "   LibDBIcon10_Spoken" }, "/lt buttons")
  minimapButton("YetAnotherButton"); chat = {}; lt("buttons"); assert(chat[1]:find("7 addon buttons held:", 1, true) and chat[8] == "   YetAnotherButton", "it looks first")
  chat = {}; lt("commands"); assert(said("/lt buttons - list the minimap buttons the turtle button holds") and said("/lt - open options"))
  -- the help page in each state, and the word on the first page
  local onPage = { "- The turtle button on the minimap holds the other addons' minimap buttons.", "- Left-click it to show or hide them.",
    "- Right-click it to open the options.", "- Drag it to move it around the minimap." }
  reads(helpPage("Minimap buttons"), onPage, "on"); assert(helpPage("LittleTurtle"):find("\n- Minimap buttons: |cff40ff40On|r\n- Party quest sharing: ", 1, true))
  -- an open window follows the switch
  local _, w = helpPage("Minimap buttons")
  tick("LittleTurtle_MinimapButtons_enabled", false)
  reads(w.body._text, { "|cff999999Off.|r Switch it on in the options.", "- Every addon's button is on the minimap, where it was.", "- Right-click the turtle button to open the options." }, "off")
  assert(helpPage("LittleTurtle"):find("\n- Minimap buttons: |cff999999Off|r\n", 1, true))
  chat = {}; lt("buttons"); assert(said("/lt help - ") and not said("held"), "no command while it is off")
  helpPage("Minimap buttons"); tick("LittleTurtle_MinimapButtons_enabled", true); reads(w.body._text, onPage, "an open window follows the switch back on")
  tick("LittleTurtle_MinimapButtons_button", false)
  reads(w.body._text, { "|cff999999Off.|r The turtle button is hidden. Show it in the options.", "- Every addon's button is on the minimap, where it was." }, "the turtle hidden")
  tick("LittleTurtle_MinimapButtons_button", true); reads(w.body._text, onPage, "an open window follows the checkbox")
  tick("LittleTurtle_MinimapButtons_enabled", false); tick("LittleTurtle_MinimapButtons_button", false)
  reads(helpPage("Minimap buttons"), { "|cff999999Off.|r Switch it on in the options.", "- Every addon's button is on the minimap, where it was." }, "off, and no turtle to right-click")
  tick("LittleTurtle_MinimapButtons_enabled", true); tick("LittleTurtle_MinimapButtons_button", true)
  lt("help"); pagesFit("with the minimap buttons page")
  eachPage(function(heading, text) if heading == "Minimap buttons" or heading == "Party quest sharing" then
    for line in (text.."\n"):gmatch("(.-)\n") do assert(line:sub(1, 2) == "- " and #line <= 90 and not line:find("\226\128\148", 1, true), heading..": a short line of a list: "..line) end
  end end)
  intro().close:Click()
  -- the data file: the measures and rules the module goes by
  local D = ns.minimapButtons
  assert(D.perRow == 6 and D.slot == 34 and D.autoClose == 5 and D.strata == "HIGH" and D.checkEvery == 0.5 and D.addonDelay == 2, "the bar's measures are data")
  identical(D.scanDelays, { 1, 5, 15 }); identical(D.parents, { "Minimap", "MinimapBackdrop", "MinimapCluster" })
  assert(D.skipNames.AddonCompartmentFrame and D.skipNames.GameTimeFrame and #D.skipPrefixes > 5 and #D.skipWords > 8 and #D.collectors > 4 and D.collectorSettings[1].saved == "LeaPlusDB")
  -- the docs: what players read outside the game
  for _, words in ipairs({
    "The turtle button on the minimap keeps the other addons' minimap buttons",                                 -- what it is
    "Left-click it to show or hide them", "Right-click it to open LittleTurtle's options",
    "Switching it off puts every button back exactly where it was",                                              -- how it is undone
    "It never touches the game's own minimap buttons",                                                           -- what is left alone
    "another addon collects the minimap buttons",                                                                -- when it stands back
    "`/lt buttons`",
    "the yellow question mark",                                                                                  -- the party quest button
  }) do assert(readme:find(words, 1, true), "the README does not say: "..words) end
  for _, words in ipairs({ "Minimap buttons", "turtle button", "Left-click it to show them", "Right-click it for LittleTurtle's options", "yellow question mark" }) do
    assert(curseforge:find(words, 1, true), "the CurseForge description does not say: "..words)
  end
  -- the first run, and the two commands of 2026-12-02
  for _, words in ipairs({ "On the first run you get LittleTurtle's setup, also over settings you had made in them", "Location sharing you had declined stays off",
    "| `/lt defaults` | Set everything back to LittleTurtle's setup |", "| `/lt reconcile` | Take LittleTurtle's update for something you changed, and nothing else |",
    "If an update has a new value for something you changed, it says so once, and `/lt reconcile` takes it" }) do
    assert(curseforge:find(words, 1, true), "the CurseForge description does not say: "..words)
  end
  local aboutAt, last = curseforge:find("\n## About this addon", 1, true), 0
  for at in curseforge:gmatch("()\n## ") do last = at end
  assert(aboutAt and aboutAt == last, "the CurseForge description's About section stays last")
  assert(toc:find("Core\\RimButton.lua", 1, true) and toc:find("Modules\\MinimapButtonsData.lua\nModules\\MinimapButtons.lua", 1, true), "the new files are in the manifest, the data first")
  say("BUTTONS OK")
end
''')

# ---------------------------------------------------------------------------------------------
# Party quest sharing: a Share button for each accepted quest, and the minimap button, whose
# right-click switches sharing on or off
lua.execute(r'''
newWorld(); login("Aly")
local P = ns.modules.PartyQuests
local mm = frames.LittleTurtlePartyQuestButton; assert(mm and mm._shown)
local function click(button) mm._scripts.OnClick(mm, button) end
local function dimmed() return mm.icon._desaturated == true and mm.icon._colour[1] < 1 end
local function bright() return mm.icon._desaturated == false and mm.icon._colour[1] == 1 end
-- what the tooltip says when the mouse is on the button
local function tip() mm._scripts.OnEnter(mm) local lines = copy(GameTooltip.lines) mm._scripts.OnLeave(mm) return lines end
assert(P.enabled and bright(), "on by default, and the button shows it")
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
click("LeftButton"); assert(p._shown and p.button._text=="Share: Quest1 (+1 more)" and #pushed==2)
click("LeftButton"); assert(pushed[3]==1 and p.button._text=="Share: Quest7")
p.close:Click(); assert(not p._shown)
assert(ns.commands.party==nil)
-- /lt share does what the left-click does when nothing waits
SlashCmdList.LITTLETURTLE("share"); assert(p._shown and p.button._text=="Share: Quest1 (+1 more)")
inGroup=false; fire("GROUP_ROSTER_UPDATE"); assert(not p._shown)
fire("QUEST_ACCEPTED", 12); assert(not p._shown, "solo: nothing queued")
inGroup=true; inRaid=true; fire("QUEST_ACCEPTED", 12); assert(not p._shown); inRaid=false
fire("QUEST_ACCEPTED", 12); assert(p._shown); clock = 500; p.button:Click(); assert(#pushed==3 and not p._shown, "stale dropped")
clock = 100

-- The tooltip: the state and the two clicks
identical(tip(), { "LittleTurtle", "Party quest sharing: |cff40ff40On|r", "Left-click: offer this area's quests", "Right-click: switch sharing off", "Drag: move the button" })

-- Right-click switches sharing off (the owner, 2026-12-01). It is the module's own switch, the
-- one behind "Enable" on the options panel: the same saved value, one for the account.
local enable = box("LittleTurtle_PartyQuests_enabled").setting
assert(enable.tbl == LittleTurtleDB.enabled and enable.key == "PartyQuests" and enable.tbl[enable.key] == true)
fire("QUEST_ACCEPTED", 1); assert(p._shown, "a quest is waiting")
opened = 0; chat = {}; click("RightButton")
assert(not P.enabled and LittleTurtleDB.enabled.PartyQuests == false and enable.tbl[enable.key] == false and enable.shown == false, "off, and the checkbox on the options panel agrees")
assert(opened == 0, "it no longer opens the options")
assert(#chat == 1 and chat[1] == "|cff4fc37aLittleTurtle|r: |cffaaaaaaParty quest sharing|r - switched off.", "one short line with the new state: "..tostring(chat[1]))
assert(mm._shown and dimmed(), "the button stays on the minimap, dimmed")
assert(not p._shown and not registered.QUEST_ACCEPTED and not registered.GROUP_ROSTER_UPDATE, "the quest that was waiting is dropped, and no new ones are noticed")
identical(tip(), { "LittleTurtle", "Party quest sharing: |cff999999Off|r", "Right-click: switch sharing on", "Drag: move the button" })
-- while it is off: no Share button for an accepted quest, and a left-click shares nothing and says why
fire("QUEST_ACCEPTED", 13); assert(not p._shown, "no Share button while sharing is off")
local before = #pushed; chat = {}; click("LeftButton")
assert(#pushed == before and not p._shown and #chat == 1 and chat[1]:find("sharing is off. Right-click the question mark button to switch it on.", 1, true), "a left-click only says that it is off: "..tostring(chat[1]))
chat = {}; SlashCmdList.LITTLETURTLE("share"); assert(#pushed == before and not p._shown and #chat == 1 and chat[1]:find("sharing is off.", 1, true), "/lt share too")
assert(ns.commands.share ~= nil, "the command stays while sharing is off")
-- right-click again: on, with one line, and everything works as before
chat = {}; click("RightButton")
assert(P.enabled and LittleTurtleDB.enabled.PartyQuests == true and enable.shown == true and bright() and mm._shown)
assert(#chat == 1 and chat[1] == "|cff4fc37aLittleTurtle|r: |cffaaaaaaParty quest sharing|r - switched on.", tostring(chat[1]))
fire("QUEST_ACCEPTED", 13); assert(p._shown and p.button._text == "Share: Quest13")
click("LeftButton"); assert(pushed[#pushed] == 13 and not p._shown, "the left-click shares again")
-- a tooltip that is up while the button is clicked follows
mm._scripts.OnEnter(mm); click("RightButton"); assert(GameTooltip.lines[2] == "Party quest sharing: |cff999999Off|r" and GameTooltip.lines[3] == "Right-click: switch sharing on")
click("RightButton"); assert(GameTooltip.lines[2] == "Party quest sharing: |cff40ff40On|r"); mm._scripts.OnLeave(mm)
click("RightButton"); assert(#GameTooltip.lines == 0, "and none is put up when the mouse is not on the button"); click("RightButton")

-- The checkbox on the options panel, and /lt toggle, are the same switch: the button follows them
tick("LittleTurtle_PartyQuests_enabled", false); assert(not P.enabled and mm._shown and dimmed(), "unticked: off, the button dimmed")
click("RightButton"); assert(P.enabled and enable.tbl[enable.key] == true and enable.shown == true and bright(), "and the right-click ticks it again")
SlashCmdList.LITTLETURTLE("disable partyquests"); assert(not P.enabled and mm._shown and dimmed() and not registered.QUEST_ACCEPTED)
SlashCmdList.LITTLETURTLE("toggle partyquests"); assert(P.enabled and bright() and registered.QUEST_ACCEPTED ~= nil)

-- All of that was with the button where it is by default: in the turtle button's bar, with the
-- other addons' minimap buttons (here it is the only one). The clicks went straight to it.
local bar = frames.LittleTurtleMinimapBar
assert(mm._parent == bar and ns.modules.MinimapButtons:Held()[1] == "LittleTurtlePartyQuestButton" and mm.icon._texture == "Interface\\GossipFrame\\ActiveQuestIcon", "in the bar, with the yellow question mark")
-- and on the minimap's rim, with the collector switched off: the same
tick("LittleTurtle_MinimapButtons_enabled", false); assert(mm._parent == Minimap and mm._shown and bright())
click("RightButton"); assert(not P.enabled and dimmed() and mm._shown and mm._parent == Minimap); click("RightButton"); assert(P.enabled and bright())
fire("QUEST_ACCEPTED", 13); click("LeftButton"); assert(pushed[#pushed] == 13 and not p._shown)
tick("LittleTurtle_MinimapButtons_enabled", true); assert(mm._parent == bar and bright())

-- "Minimap button" hides the button itself, whether sharing is on or off; remembered like the other choices
assert(P.db.minimap == true and P.db == LittleTurtleDB.modules.PartyQuests, "on by default")
tick("LittleTurtle_PartyQuests_minimap", false); assert(not mm._shown and P.enabled, "hidden; sharing stays on")
fire("QUEST_ACCEPTED", 14); assert(p._shown, "and still works without the button"); p.close:Click()
SlashCmdList.LITTLETURTLE("disable partyquests"); assert(not mm._shown, "and it stays hidden when sharing goes off")
chat = {}; SlashCmdList.LITTLETURTLE("share"); assert(chat[1]:find("sharing is off. Switch it on in the options (/lt).", 1, true), "with no button to right-click, the options are named: "..tostring(chat[1]))
tick("LittleTurtle_PartyQuests_minimap", true); assert(mm._shown and dimmed(), "shown again, dimmed while sharing is off")
SlashCmdList.LITTLETURTLE("enable partyquests"); assert(bright())

-- "Share button when you accept a quest" unticked: sharing is still on, by the minimap button and /lt share only
tick("LittleTurtle_PartyQuests_active", false)
assert(P.enabled and bright() and mm._shown, "sharing is on, and the button is not dimmed for it")
tick("LittleTurtle_PartyQuests_minimap", false); tick("LittleTurtle_PartyQuests_minimap", true); assert(bright(), "nor when it is shown afresh")
fire("QUEST_ACCEPTED", 15); assert(not p._shown, "no Share button on accepting a quest")
click("LeftButton"); assert(p._shown and p.button._text == "Share: Quest1 (+1 more)", "the left-click still offers the quests"); p.close:Click()
tick("LittleTurtle_PartyQuests_active", true)

-- Switched off, it stays off at the next login, for every character: the button is there, dimmed,
-- and a right-click switches sharing on again
click("RightButton"); assert(not P.enabled)
login("Bo")
P, mm, p = ns.modules.PartyQuests, frames.LittleTurtlePartyQuestButton, nil
assert(not P.enabled and LittleTurtleDB.enabled.PartyQuests == false and mm and mm._shown and dimmed() and not registered.QUEST_ACCEPTED, "off for the account, with the button there")
fire("QUEST_ACCEPTED", 1); assert(frames.LittleTurtleSharePrompt == nil)
chat = {}; click("LeftButton"); assert(#chat == 1 and chat[1]:find("sharing is off", 1, true) and frames.LittleTurtleSharePrompt == nil)
click("RightButton"); assert(P.enabled and bright() and registered.QUEST_ACCEPTED ~= nil)
fire("QUEST_ACCEPTED", 1); assert(frames.LittleTurtleSharePrompt._shown)
login("Aly"); assert(ns.modules.PartyQuests.enabled and frames.LittleTurtlePartyQuestButton._shown, "and on again for the account")
-- with the button unticked, none is made at login, on or off
LittleTurtleDB.modules.PartyQuests.minimap = false; login("Aly"); assert(frames.LittleTurtlePartyQuestButton == nil and ns.modules.PartyQuests.enabled)
LittleTurtleDB.enabled.PartyQuests = false; login("Aly"); assert(frames.LittleTurtlePartyQuestButton == nil and not ns.modules.PartyQuests.enabled)
tick("LittleTurtle_PartyQuests_minimap", true); assert(frames.LittleTurtlePartyQuestButton._shown, "ticked: there it is")
-- The art beside a help page's title: the turtle, but for Party quest sharing the game's yellow
-- question mark (the owner, 2026-12-01: "our icon in the box for the quest sharing's title
-- should be something about quest sharing not littleturtle"). The turtle is used nowhere else in
-- this module: its minimap button already wears the question mark, and the Share box is the
-- game's own button with no art.
do
  local LOGO, QUESTION = "Interface\\AddOns\\LittleTurtle\\Media\\Logo", "Interface\\GossipFrame\\ActiveQuestIcon"
  local seen = {}
  SlashCmdList.LITTLETURTLE("help")
  eachPage(function(heading, _, w) seen[heading] = w.icon._texture; assert(w.icon._atlas == nil) end)
  for heading, texture in pairs(seen) do
    assert(texture == (heading == "Party quest sharing" and QUESTION or LOGO), heading.." has "..tostring(texture).." beside its title")
  end
  assert(seen["Party quest sharing"] and seen["LittleTurtle"] == LOGO and seen["Minimap buttons"] == LOGO and count(seen) == 9)
  -- paging back from it: the turtle again
  local w = intro(); while w.back._shown do w.back:Click() end; assert(w.icon._texture == LOGO)
  -- a client that has the larger question mark of the map: that one, and only on this page
  C_Texture = { GetAtlasInfo = function(name) return name == "QuestTurnin" and { width = 32 } or nil end }
  seen = {}
  eachPage(function(heading, _, w) seen[heading] = w.icon._atlas; assert(w.icon._texture == (heading == "Party quest sharing" and QUESTION or LOGO)) end)
  assert(seen["Party quest sharing"] == "QuestTurnin" and count(seen) == 1, "the atlas on its page, cleared on the others")
  -- one that does not have it, or whose lookup raises: the file
  for _, lookup in ipairs({ function() return nil end, function() error("no atlases") end }) do
    C_Texture = { GetAtlasInfo = lookup }; seen = {}
    eachPage(function(heading, _, w) seen[heading] = w.icon._atlas; if heading == "Party quest sharing" then assert(w.icon._texture == QUESTION) end end)
    assert(count(seen) == 0 and #errors == 0)
  end
  C_Texture = nil; intro().close:Click()
  assert(frames.LittleTurtlePartyQuestButton.icon._texture == QUESTION)
end
-- Only the quests for this area (the owner, 2026-12-01: "lets also make the quest sharing
-- limited to the current area too"). The question mark's left-click and /lt share offer the
-- quests that the log files under the zone the player is in, and those the game puts on the
-- map the player is on; "Only quests for this area" unticked offers them all, as before.
do
  local realLog, realZone, realZoneText, realMap = C_QuestLog, GetRealZoneText, GetZoneText, C_Map
  local log, zone, here, maps, asked
  -- the quest log: headers with the quests under them; quest 5 can never be shared (see the mock)
  local function setLog(entries)
    log = {}
    for _, group in ipairs(entries) do
      log[#log + 1] = { isHeader = true, title = group[1] }
      for i = 2, #group do log[#log + 1] = { questID = group[i] } end
    end
  end
  local function standard() setLog({ { "Darkshore", 11, 12, 5 }, { "Teldrassil", 21 }, { "Warrior", 31 }, { "Deadmines", 41 }, { "Professions", 51 } }) end
  local function world_(o)
    zone, here, maps, asked = o.zone, o.here, o.maps, {}
    C_QuestLog = setmetatable({ GetNumQuestLogEntries = function() return #log end, GetInfo = function(i) return log[i] end }, { __index = realLog })
    if o.here ~= nil or o.onMap then C_QuestLog.GetQuestsOnMap = o.onMap or function(id)
      asked[#asked + 1] = id
      local list = {} for _, quest in ipairs(here[id] or {}) do list[#list + 1] = { questID = quest, mapID = id, x = 0.5, y = 0.5 } end
      if #list > 0 then return list end   -- (nothing at all for a map without quests)
    end end
    GetRealZoneText, GetZoneText = o.zone and function() return zone end or nil, o.zone and function() return zone end or nil
    C_Map = o.maps and { GetBestMapForUnit = function(unit) assert(unit == "player") return o.best end, GetMapInfo = function(id) return maps[id] end } or nil
  end
  local P, p
  local function waiting() local ids = {} local n = 0 while frames.LittleTurtleSharePrompt and frames.LittleTurtleSharePrompt._shown and n < 20 do n = n + 1 frames.LittleTurtleSharePrompt.button:Click() ids[#ids + 1] = pushed[#pushed] end table.sort(ids) return table.concat(ids, " ") end
  -- offers, and returns the quests that were queued (each shared with a click) and the chat line
  local function offer(how)
    chat = {}; pushed = {}
    if how == "command" then SlashCmdList.LITTLETURTLE("share") else frames.LittleTurtlePartyQuestButton._scripts.OnClick(frames.LittleTurtlePartyQuestButton, "LeftButton") end
    assert(#chat == 1, "one line in chat: "..table.concat(chat, " | "))
    local said_ = chat[1]:gsub("^.- %- ", "")
    return waiting(), said_
  end
  local function expect(what, ids, words, how)
    local got, said_ = offer(how)
    assert(got == ids, what..": offered "..got..", expected "..ids)
    assert(said_ == words, what..": said "..said_)
    assert(#errors == 0)
  end
  newWorld(); LittleTurtleDB = { modules = { PartyQuests = { active = true, minimap = true } } }; login("Aly")
  P = ns.modules.PartyQuests
  assert(P.db.area == true and LittleTurtleDB.modules.PartyQuests.area == true and P.options[2].key == "area" and P.options[2].default == true, "on by default, also for a player who had the module before")
  assert(box("LittleTurtle_PartyQuests_area").parent == box("LittleTurtle_PartyQuests_enabled") and box("LittleTurtle_PartyQuests_area").setting.tbl == P.db, "a child of the sharing switch, saved with the module's other options")
  onQuest = {}; standard()
  local two, one = "2 quests for this area ready. Click the Share button once for each.", "1 quest for this area ready. Click the Share button once for each."

  -- by the log's headers: the zone the player is in, also in one of its sub-zones (the game's
  -- zone text is the zone's, "Auberdine" is the sub-zone's). Quest 5 can't be shared.
  world_({ zone = "Darkshore" })
  expect("in Darkshore", "11 12", two); expect("/lt share the same", "11 12", two, "command")
  zone = "DARKSHORE"; expect("whatever the case", "11 12", two)
  zone = "Teldrassil"; expect("in Teldrassil", "21", one)
  -- class and profession quests are filed under no zone: never for an area by their header
  zone = "Warrior"; setLog({ { "Darkshore", 11 }, { "Warrior", 31 } }); expect("(a zone that is called like a category would match: names are all there is)", "31", one); standard()
  -- a dungeon's quests, inside it, where its name is the header's
  zone = "Deadmines"; expect("in the dungeon", "41", one)
  -- nothing for this area: a line says so, nothing is queued, and no Share button comes up
  zone = "Durotar"; expect("in Durotar", "", "none of your quests are for this area.")
  assert(not (frames.LittleTurtleSharePrompt and frames.LittleTurtleSharePrompt._shown))
  -- the area's quests, all of which the party has or which can't be shared
  zone = "Darkshore"; onQuest[11], onQuest[12] = true, true
  expect("the party has them", "", "nothing to share: your party already has every quest for this area that you can share."); onQuest = {}

  -- by the map: what the game puts on the map the player is on counts too, whatever its header
  local zoneMaps = { [62] = { name = "Darkshore", mapType = 3, parentMapID = 12 }, [12] = { name = "Kalimdor", mapType = 2, parentMapID = 947 }, [947] = { name = "Azeroth", mapType = 1, parentMapID = 0 } }
  world_({ zone = "Darkshore", maps = zoneMaps, best = 62, here = { [62] = { 21, 31 }, [12] = { 41, 51 } } })
  expect("with the map", "11 12 21 31", "4 quests for this area ready. Click the Share button once for each.")
  identical(asked, { 62 }, "the zone's map is asked, the continent's is not")
  -- the map alone, on a client without the zone text
  world_({ maps = zoneMaps, best = 62, here = { [62] = { 21 } } }); expect("the map and its name", "11 12 21", "3 quests for this area ready. Click the Share button once for each.")
  -- a city inside a zone, and a cave inside a zone: the zone above counts
  local city = { [89] = { name = "Darnassus", mapType = 3, parentMapID = 57 }, [57] = { name = "Teldrassil", mapType = 3, parentMapID = 12 }, [12] = zoneMaps[12] }
  world_({ zone = "Darnassus", maps = city, best = 89, here = { [89] = { 51 } } })
  expect("in a city", "21 51", two); identical(asked, { 89, 57 })
  local cave = { [300] = { name = "Ban'ethil Barrow Den", mapType = 5, parentMapID = 57 }, [57] = city[57], [12] = zoneMaps[12] }
  world_({ zone = "Ban'ethil Barrow Den", maps = cave, best = 300, here = {} }); expect("in a cave", "21", one)
  -- standing on the continent's own map (no zone map): that map only
  world_({ zone = "The Great Sea", maps = zoneMaps, best = 12, here = { [12] = { 41 } } }); expect("on the continent's map", "41", one); identical(asked, { 12 })
  -- a map chain that never ends is not followed for ever
  local loop = { [1] = { name = "A", mapType = 3, parentMapID = 2 }, [2] = { name = "B", mapType = 3, parentMapID = 1 } }
  world_({ maps = loop, best = 1, here = {} }); setLog({ { "B", 11 } }); expect("a looping map", "11", one); assert(#asked == 6); standard()

  -- the option off: every quest that can be shared, as before, and the tooltip and the page say so
  world_({ zone = "Darkshore" })
  local all = "6 quests ready. Click the Share button once for each."
  local function tipLine() local b = frames.LittleTurtlePartyQuestButton b._scripts.OnEnter(b) local l = GameTooltip.lines[3] b._scripts.OnLeave(b) return l end
  assert(tipLine() == "Left-click: offer this area's quests" and helpPage("Party quest sharing"):find("- Left-click the yellow question mark button to offer the quests for the area you are in.", 1, true))
  tick("LittleTurtle_PartyQuests_area", false); assert(P.db.area == false)
  expect("the option off", "11 12 21 31 41 51", all); expect("/lt share with the option off", "11 12 21 31 41 51", all, "command")
  assert(tipLine() == "Left-click: offer all your quests" and helpPage("Party quest sharing"):find("- Left-click the yellow question mark button to offer all your quests.", 1, true))
  tick("LittleTurtle_PartyQuests_minimap", false); assert(helpPage("Party quest sharing"):find("- /lt share offers all your quests.", 1, true))
  tick("LittleTurtle_PartyQuests_area", true); assert(helpPage("Party quest sharing"):find("- /lt share offers the quests for the area you are in.", 1, true))
  tick("LittleTurtle_PartyQuests_minimap", true); intro().close:Click()
  -- the option stays over a relog
  tick("LittleTurtle_PartyQuests_area", false); login("Aly"); P = ns.modules.PartyQuests; assert(P.db.area == false); tick("LittleTurtle_PartyQuests_area", true)

  -- the Share button for a quest that was just accepted is not limited to the area
  world_({ zone = "Durotar" }); fire("QUEST_ACCEPTED", 21)
  p = frames.LittleTurtleSharePrompt; assert(p._shown and p.button._text == "Share: Quest21")
  -- and with one waiting, a left-click shares it (the click the game needs), whatever the area
  pushed = {}; frames.LittleTurtlePartyQuestButton._scripts.OnClick(frames.LittleTurtlePartyQuestButton, "LeftButton"); assert(pushed[1] == 21 and not p._shown)
  -- /lt share with one waiting and nothing for the area: the one that waits stays, and is counted
  fire("QUEST_ACCEPTED", 21); chat = {}; SlashCmdList.LITTLETURTLE("share"); assert(p._shown and chat[1]:find("1 quest for this area ready.", 1, true), chat[1]); p.close:Click()

  -- A client that can't say where the player is or where a quest belongs: every quest is
  -- offered, as before, and nothing is raised.
  world_({}); expect("no zone text and no map", "11 12 21 31 41 51", all)
  world_({ zone = "" }); expect("an empty zone text", "11 12 21 31 41 51", all)
  world_({ zone = "Darkshore" }); for _, entry in ipairs(log) do entry.title = nil end; expect("headers without a title", "11 12 21 31 41 51", all); standard()
  world_({ zone = "Darkshore" }); log = { { questID = 11 }, { questID = 21 } }; expect("a log without headers", "11 21", "2 quests ready. Click the Share button once for each."); standard()
  world_({ zone = "Darkshore" }); GetRealZoneText = function() error("no zone") end; GetZoneText = function() return 7 end; expect("zone functions that fail", "11 12 21 31 41 51", all)
  -- pieces missing or failing, with enough left to tell: what is left is used
  world_({ zone = "Darkshore", onMap = function() error("no quests on maps") end, maps = zoneMaps, best = 62 }); expect("a lookup of the map's quests that raises", "11 12", two)
  world_({ zone = "Darkshore", maps = zoneMaps, here = {} }); expect("no map for the player", "11 12", two); assert(#asked == 0)
  world_({ zone = "Darkshore", maps = {}, best = 62, here = { [62] = { 21 } } }); expect("a map without details", "11 12 21", "3 quests for this area ready. Click the Share button once for each.")
  world_({ zone = "Darkshore", maps = zoneMaps, best = 62, onMap = function() return "nonsense" end }); expect("a lookup that returns something else", "11 12", two)
  world_({ zone = "Darkshore", maps = zoneMaps, best = 62, onMap = function() return { "x", { questID = "y" }, { questID = 21 } } end }); expect("a list with odd entries", "11 12 21", "3 quests for this area ready. Click the Share button once for each.")
  C_Map.GetBestMapForUnit = function() error("no map") end; C_Map.GetMapInfo = nil; expect("map functions that fail", "11 12", two)
  -- an empty log, and not in a party: as before
  world_({ zone = "Darkshore" }); log = {}; expect("an empty log", "", "nothing to share: your party already has every quest you can share."); standard()
  inGroup = false; expect("solo", "", "you are not in a party."); inGroup = true
  -- while sharing is off the left-click only says so
  frames.LittleTurtlePartyQuestButton._scripts.OnClick(frames.LittleTurtlePartyQuestButton, "RightButton"); expect("sharing off", "", "sharing is off. Right-click the question mark button to switch it on.")
  frames.LittleTurtlePartyQuestButton._scripts.OnClick(frames.LittleTurtlePartyQuestButton, "RightButton")
  C_QuestLog, GetRealZoneText, GetZoneText, C_Map = realLog, realZone, realZoneText, realMap
  -- the docs
  assert(readme:find('"Only quests for this area" in the options', 1, true) and readme:find("Left-click offers the shareable quests for the area you are in.", 1, true) and not readme:find("every shareable quest in your log to the party", 1, true))
  assert(curseforge:find("offers your quests for the area you are in", 1, true) and not curseforge:find("all your quests", 1, true))
end
say("PARTY OK")
''')
