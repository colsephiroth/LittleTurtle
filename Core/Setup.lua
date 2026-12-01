-- LittleTurtle: the setup features. On by default, always reversible (the owner's rule, 2026-11-30).
--
-- A setup feature is a module that changes something the game keeps: the Edit Mode layout, the
-- keybindings, game settings, OneForAll's profile, who draws the marks on the map. The module's
-- on/off switch is the feature:
--   on   it is applied, once. On each character that happens by itself shortly after the first
--        login, and what was there before is saved first.
--   off  what was there before is put back, and that backup is dropped.
-- Nothing is applied again at later logins, so what the player changes by hand afterwards stays.
-- Nothing is changed in combat: it waits for combat to end.
--
-- A module adds its feature when its file loads:
--   ns:RegisterFeature({
--       key = "layout",                -- also its command: /lt layout applies it again now
--       order = 1,                     -- features are applied in this order
--       module = M,                    -- the module whose switch this is
--       title = "Interface layout",
--       help = "what /lt layout does, for the command list",
--       reload = true,                 -- applying it or putting it back wants a /reload
--       apply = function(state, again) return true, "for the chat window", "a short remark" end,
--       restore = function(state) return true, "for the chat window" end,
--       describe = function(state) return "text for its page in the help window" end,
--       -- optional:
--       ready = function() return true end,           -- false while the game can't take it yet:
--       notReady = "why, and what to do then",        --   the pass after login waits a little for it
--       outdated = function(state) return false end,  -- true when it has to be applied again
--       needs = function() return nil end,            -- words ("needs Questie") while something
--                                                     --   it can't do without is missing, such
--                                                     --   as another addon. Until that is there
--                                                     --   nothing is applied and nothing is
--                                                     --   recorded, so it is applied at the
--                                                     --   first login that has it
--       changed = function() end,                     -- called after every apply and restore,
--                                                     --   also one that failed
--       arguments = function(text) return true end,   -- /lt layout <text>; false stops the command
--   })
--
-- `state` is this character's record of the feature, in LittleTurtleDB.chars["Name-Realm"]:
--   state.status   "applied" or "failed"
--   state.reason   why it failed
--   state.note     a remark that goes with "applied"
--   state.backup   what was there before. It belongs to the feature, which writes each thing
--                  into it before changing that thing, and only if it is not in there yet: a
--                  later apply must not replace it with LittleTurtle's own setup.
-- What every character shares is backed up in LittleTurtleDB.account instead, by the features
-- that have such things, so that a second character does not back up the first one's result.
--
-- `again` is false for the first apply on a character, which only adds what is missing, and true
-- when the player asked for it (/lt layout) or it is being redone.
-- apply and restore return false and a reason when they can't. An error counts the same, and
-- still reaches the game's error handler. Neither is tried again by itself.
-- A feature made of several parts runs each through ns.Trap(fn, ...), so that one part's error is
-- reported the same way and does not stop the others.
local _, ns = ...

ns.features = {}       -- by key
ns.featureOrder = {}   -- lowest `order` first
ns.reloadNeeded = false -- true once something was applied or put back that wants a /reload

local LOGIN_DELAY = 3  -- seconds after the world has loaded, so the loading screen is gone
local READY_TRIES = 10 -- how often, a second apart, the first pass waits for a feature's `ready`

local pending = {}     -- pending[key] = true | "switch" | "again": waiting for combat to end
local watcher = {}     -- owns this file's events
local tries = 0

local function InCombat()
    return InCombatLockdown and InCombatLockdown()
end

------------------------------------------------------------------------------------------------
-- Registry and per-character state

function ns:RegisterFeature(feature)
    self.features[feature.key] = feature
    feature.module.feature = feature
    local order = self.featureOrder
    order[#order + 1] = feature
    table.sort(order, function(a, b) return a.order < b.order end)
    self:RegisterCommand(feature.key, function(text) ns:ApplyFeatureNow(feature, text) end, feature.help)
end

-- A feature by its key ("settings") or its module's name ("GameSettings"), in any case.
function ns:FindFeature(name)
    name = (name or ""):lower()
    for _, feature in ipairs(self.featureOrder) do
        if feature.key == name or feature.module.name:lower() == name then return feature end
    end
end

-- Several of the things the features change are kept per character by the game, so the record
-- of what was done is too.
function ns:CharKey()
    local name = (UnitName and UnitName("player")) or "Unknown"
    local realm = (GetNormalizedRealmName and GetNormalizedRealmName()) or (GetRealmName and GetRealmName()) or ""
    return name .. "-" .. realm
end

function ns:CharState()
    local chars = self.db.chars
    local key = self:CharKey()
    if type(chars[key]) ~= "table" then chars[key] = {} end
    local char = chars[key]
    if type(char.features) ~= "table" then char.features = {} end
    return char
end

function ns:FeatureState(key)
    return self:CharState().features[key]
end

------------------------------------------------------------------------------------------------
-- Apply and restore, with errors trapped

-- Runs fn so that an error in one feature stops neither the others nor the login. The error
-- still goes to the game's error handler, where the player sees it like any other.
local function Trap(fn, ...)
    local args, count = { ... }, select("#", ...)
    return xpcall(function() return fn(unpack(args, 1, count)) end, function(err)
        err = tostring(err)
        local report = geterrorhandler and geterrorhandler()
        if report then pcall(report, err) end
        return (err:gsub("^.-:%d+: ", "")) -- the reason, without the file and line
    end)
end
ns.Trap = Trap -- true and what fn returned, or false and the reason

local function Finish(feature)
    if feature.changed then Trap(feature.changed) end
    ns:RefreshIntro()
end

-- This character's record of the feature, made if there is none. The second value is true when
-- there was one already.
local function Record(feature)
    local features = ns:CharState().features
    local state = features[feature.key]
    local existed = state ~= nil
    if not existed then
        state = {}
        features[feature.key] = state
    end
    if type(state.backup) ~= "table" then state.backup = {} end
    state.status, state.reason, state.note, state.restoreError = nil, nil, nil, nil
    return state, existed
end

-- Recorded, so that it is shown in the help window and not tried again at every login.
local function Fail(feature, state, reason)
    state.status, state.reason = "failed", tostring(reason or "no reason given")
    feature.module:Print("couldn't apply: " .. state.reason)
    Finish(feature)
end

local function Apply(feature, again)
    local state, existed = Record(feature)
    local ok, done, message, note = Trap(feature.apply, state, again or existed)
    if not (ok and done) then
        return Fail(feature, state, (ok and message) or (not ok and done))
    end
    state.status, state.note = "applied", note
    if feature.reload then ns.reloadNeeded = true end
    if message then feature.module:Print(message) end
    Finish(feature)
end

local function Restore(feature)
    local features = ns:CharState().features
    local state = features[feature.key]
    if not state then return end

    local ok, done, message = Trap(feature.restore, state)
    if ok and done then
        features[feature.key] = nil -- the backup has done its job
        if feature.reload then ns.reloadNeeded = true end
        if message then feature.module:Print(message) end
    else
        -- The backup stays, for another try with /lt restore.
        state.restoreError = tostring((ok and message) or (not ok and done) or "no reason given")
        feature.module:Print("couldn't put back what was there before: " .. state.restoreError)
    end
    Finish(feature)
end

------------------------------------------------------------------------------------------------
-- Keeping a feature in line with its switch

-- What the feature can't do without and does not have (its `needs`), in words; nil when nothing
-- is missing.
local function Missing(feature)
    if not feature.needs then return nil end
    local ok, missing = pcall(feature.needs)
    return ok and missing or nil
end

-- What a feature needs right now: "apply", "restore" or nothing. `how` is nil when LittleTurtle
-- is checking by itself, "switch" when the player flipped the switch, "again" when they asked for
-- it to be applied again. When it would be applied but something it can't do without is missing,
-- that is nothing, and the second value says what is missing.
local function Needs(feature, how)
    local state = ns:FeatureState(feature.key)
    if feature.module.enabled then
        -- Never applied here; or the player wants it again; or it was only half put back; or it
        -- has to be redone.
        local apply = not state or how == "again" or state.restoreError
            or (state.status == "applied" and feature.outdated and feature.outdated(state))
        -- Otherwise: applied, and left as it is whatever the player has changed since; or failed,
        -- and not tried again.
        if apply then
            local missing = Missing(feature)
            if missing then return nil, missing end
            return "apply"
        end
    elseif state and (how or not state.restoreError) then
        return "restore"
    end
end

-- Returns what was done: "apply", "restore", "wait" (in combat; it runs when combat ends) or nil.
function ns:SyncFeature(feature, how)
    local need, missing = Needs(feature, how)
    if not need then
        pending[feature.key] = nil
        if missing and how then
            -- The player asked for it. By itself LittleTurtle says nothing and waits for a login
            -- that has what is missing.
            feature.module:Print(missing .. ". Nothing was changed; it is applied at the first login that has what it needs.")
            self:RefreshIntro()
        end
        return nil
    end
    if InCombat() then
        pending[feature.key] = how or true
        self:RegisterEvent(watcher, "PLAYER_REGEN_ENABLED", function() ns:RunSetup() end)
        if how then
            feature.module:Print(need == "apply" and "you're in combat. It will be applied when combat ends."
                or "you're in combat. What was there before will be put back when combat ends.")
        end
        self:RefreshIntro()
        return "wait"
    end
    pending[feature.key] = nil
    if need == "apply" then
        Apply(feature, how == "again")
    else
        Restore(feature)
    end
    return need
end

-- Every feature, in order. Runs shortly after login and whenever combat ends with something
-- waiting. The first time it applies anything on a character, the help window opens.
function ns:RunSetup()
    local order = self.featureOrder
    if InCombat() then
        local waiting = false
        for _, feature in ipairs(order) do
            if pending[feature.key] or (Needs(feature)) then
                pending[feature.key] = pending[feature.key] or true
                waiting = true
            end
        end
        if waiting then
            self:RegisterEvent(watcher, "PLAYER_REGEN_ENABLED", function() ns:RunSetup() end)
            self:Print("you're in combat. Setting up continues when it ends.")
            self:RefreshIntro()
        end
        return
    end
    self:UnregisterEvent(watcher, "PLAYER_REGEN_ENABLED")

    -- A feature that LittleTurtle is about to apply by itself may have to wait for the game
    -- (Edit Mode's layouts arrive during login). The others wait with it, to keep the order, but
    -- not for long: after that it counts as failed, and the player can still ask for it.
    local function NotReady(feature)
        return feature.ready and pending[feature.key] ~= "again" and pending[feature.key] ~= "switch"
            and Needs(feature) == "apply" and not feature.ready()
    end
    if tries < READY_TRIES and C_Timer and C_Timer.After then
        for _, feature in ipairs(order) do
            if NotReady(feature) then
                tries = tries + 1
                C_Timer.After(1, function() ns:RunSetup() end)
                return
            end
        end
    end

    local applied = 0
    for _, feature in ipairs(order) do
        local how = pending[feature.key]
        if NotReady(feature) then
            pending[feature.key] = nil
            Fail(feature, Record(feature), feature.notReady or "the game was not ready for it")
            applied = applied + 1
        elseif self:SyncFeature(feature, how ~= true and how or nil) == "apply" then
            applied = applied + 1
        end
    end

    local char = self:CharState()
    if applied > 0 and not char.introShown then
        char.introShown = true
        self:Print("this character is set up. /lt help shows what changed and how to undo it.")
        self:ShowIntro()
    end
end

-- Called at PLAYER_LOGIN. The first pass waits until the world has loaded.
function ns:StartSetup()
    self:RegisterEvent(watcher, "PLAYER_ENTERING_WORLD", function()
        ns:UnregisterEvent(watcher, "PLAYER_ENTERING_WORLD")
        if C_Timer and C_Timer.After then
            C_Timer.After(LOGIN_DELAY, function() ns:RunSetup() end)
        else
            ns:RunSetup()
        end
    end)
end

------------------------------------------------------------------------------------------------
-- Commands and status

-- /lt <feature>: apply it again now, switching it on first if it was off.
function ns:ApplyFeatureNow(feature, text)
    if feature.arguments and text and text ~= "" and not feature.arguments(text) then return end
    local module = feature.module
    if not module.enabled then
        self.db.enabled[module.name] = true
        self:EnableModule(module)
    end
    self:SyncFeature(feature, "again")
end

-- /lt restore <feature|all>: the command form of switching a feature off.
ns:RegisterCommand("restore", function(text)
    local name = (text or ""):lower()
    local list = name == "all" and ns.featureOrder or { ns:FindFeature(name) }
    if #list == 0 then
        local keys = {}
        for _, feature in ipairs(ns.featureOrder) do keys[#keys + 1] = feature.key end
        ns:Print("usage: /lt restore <" .. table.concat(keys, "|") .. "|all>")
        return
    end
    for _, feature in ipairs(list) do
        if feature.module.enabled or ns:FeatureState(feature.key) then
            ns:SetModuleEnabled(feature.module, false)
        else
            feature.module:Print("is already switched off.")
        end
    end
end, "<feature|all>: switch a setup feature off and put back what was there before")

-- Where a feature stands on this character: a kind ("applied", "off", "waiting", "failed",
-- "needs" or "notyet") and the words for it.
function ns:FeatureStatus(feature)
    local state = self:FeatureState(feature.key)
    if pending[feature.key] then
        return "waiting", "Waiting for combat to end"
    end
    if not feature.module.enabled then
        if state and state.restoreError then
            return "failed", "Switched off, but what was there before couldn't be put back: " .. state.restoreError
        end
        return "off", "Switched off"
    end
    if not state then
        local missing = Missing(feature)
        if missing then
            return "needs", (missing:gsub("^%l", string.upper))
        end
        return "notyet", "Not applied yet"
    end
    if state.status ~= "applied" then
        return "failed", "Couldn't apply: " .. tostring(state.reason)
    end
    if state.note then
        return "applied", "Applied (" .. state.note .. ")"
    end
    return "applied", "Applied"
end
