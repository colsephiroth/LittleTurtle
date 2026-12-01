-- LittleTurtle setup feature: the keybinding scheme (the data is in KeybindData.lua).
--
-- Applied once (Core\Setup.lua), and always in the same three steps (the owner's decision,
-- 2026-11-30: "save off the current keybinds, reset everything to the default then apply our
-- keybinds"):
--   1. the first time only, every keybinding the player has is saved: the snapshot;
--   2. the keybindings are reset to the game's defaults, which also clears keys the player bound
--      in other addons;
--   3. LittleTurtle's keys are bound on top, and the result is saved.
-- Switching the feature off resets to the defaults once more and then makes the keybindings equal
-- to the snapshot, key by key. The modifier each bar uses is chosen on the options panel or with
-- /lt keybinds bar1=none bar2=ctrl bar3=shift extra=alt.
--
-- One part runs at every login while the feature is on, with the owner's approval (2026-11-30):
-- a key can hold one binding, so the "extra" section's keys are pointed at the bar the
-- character's class uses (pet, stance or totem) with override bindings. Those are never saved,
-- and are cleared when the feature is switched off.
local _, ns = ...

local M = ns:NewModule("Keybinds", {
    title = "Keybindings",
    desc = "The LittleTurtle keybindings: the same keys on every action bar, with a modifier per bar. Your keybindings are saved first and then reset to the game's defaults before LittleTurtle's are applied. Switching it off puts back the keybindings you had before, including keys bound in other addons.",
    defaultEnabled = true,
    section = "Setup",
    order = 20,
    optionsSection = "Keybinding modifiers",
})

local data = ns.keybindData
local extraKeys -- the extra section's keys, one per button of the pet, stance or totem bar
for _, section in ipairs(data.sections) do
    if section.extra then extraKeys = section.keys end
end
local owner -- the frame that owns the override bindings, created on first use
local unsaved -- the binding set being changed: from the first change until it has been saved

local ACCOUNT_BINDINGS = 1 -- GetCurrentBindingSet(): 1 the account's bindings, 2 this character's own

local function InCombat()
    return InCombatLockdown and InCombatLockdown()
end

-- "Q" with no modifier, otherwise "CTRL-Q", "SHIFT-Q", "ALT-Q".
local function KeyFor(modifier, key)
    if modifier == "NONE" then return key end
    return modifier .. "-" .. key
end

------------------------------------------------------------------------------------------------
-- The modifier each section uses

local function Defaults()
    local modifiers = {}
    for _, section in ipairs(data.sections) do
        modifiers[section.key] = section.default
    end
    return modifiers
end

-- True when every section has a known modifier and no two sections share one.
local function IsValid(modifiers)
    if type(modifiers) ~= "table" then return false end
    local used = {}
    for _, section in ipairs(data.sections) do
        local modifier = modifiers[section.key]
        if not data.modifierNames[modifier] or used[modifier] then return false end
        used[modifier] = true
    end
    return true
end

local function Copy(modifiers)
    local copy = {}
    for _, section in ipairs(data.sections) do
        copy[section.key] = modifiers[section.key]
    end
    return copy
end

-- "NONE CTRL SHIFT ALT": the modifiers in section order, to tell one choice from another.
local function Signature(modifiers)
    local parts = {}
    for i, section in ipairs(data.sections) do
        parts[i] = modifiers[section.key]
    end
    return table.concat(parts, " ")
end

-- Gives a section a modifier. Each modifier belongs to one section, so the section that had it
-- takes this section's old one. Returns false when nothing changes.
local function Swap(modifiers, sectionKey, modifier)
    local old = modifiers[sectionKey]
    if not old or not data.modifierNames[modifier] or old == modifier then return false end
    for key, value in pairs(modifiers) do
        if value == modifier then modifiers[key] = old end
    end
    modifiers[sectionKey] = modifier
    return true
end

-- The saved choice (modifiers[sectionKey] = "NONE" | "CTRL" | "SHIFT" | "ALT"), or the defaults.
function M:Modifiers()
    if IsValid(self.db.modifiers) then return Copy(self.db.modifiers) end
    return Defaults()
end

-- A dropdown on the options panel was changed. With the feature on, the keys are bound again
-- right away (or when combat ends), the way every apply goes: the defaults, then the scheme.
function M:SetModifier(sectionKey, modifier)
    local modifiers = self:Modifiers()
    if not Swap(modifiers, sectionKey, modifier) then return false end
    self.db.modifiers = modifiers
    ns:RefreshOptions() -- the section it swapped with shows its new modifier
    if self.enabled and ns:FeatureState("keybinds") then
        ns:SyncFeature(self.feature, "again")
    else
        ns:RefreshIntro()
    end
    return true
end

-- /lt keybinds bar1=none bar2=ctrl bar3=shift extra=alt: any of the four, in any order. Saves
-- the choice; the command then applies it. Returns false, changing nothing, when it can't be read.
function M:Arguments(text)
    local modifiers, used = self:Modifiers(), {}
    for word in text:gmatch("%S+") do
        local key, value = word:match("^(%w+)=(%w+)$")
        key, value = key and key:lower(), value and value:upper()
        if not key or modifiers[key] == nil or not data.modifierNames[value] or used[value] then
            self:Print("usage: /lt keybinds bar1=none bar2=ctrl bar3=shift extra=alt (any of the four; each modifier once). Nothing was changed.")
            return false
        end
        used[value] = true
        Swap(modifiers, key, value)
    end
    self.db.modifiers = modifiers
    ns:RefreshOptions()
    return true
end

-- One dropdown per section on the options panel, under "Keybinding modifiers".
do
    local choices = {}
    for i, modifier in ipairs(data.modifiers) do
        choices[i] = { modifier, data.modifierNames[modifier] }
    end
    for _, section in ipairs(data.sections) do
        M.options[#M.options + 1] = {
            key = section.key, name = section.label, default = section.default, choices = choices,
            tooltip = "The modifier held with this bar's keys. Each modifier is used by one bar, so picking one that is taken swaps the two. While Keybindings is on, the keys are bound again straight away: reset to the game's defaults, then LittleTurtle's keys with the new modifiers.",
            get = function() return M:Modifiers()[section.key] end,
            set = function(value) M:SetModifier(section.key, value) end,
        }
    end
end

------------------------------------------------------------------------------------------------
-- The extra bar, which follows the class

local function CommandExists(command)
    if not (GetNumBindings and GetBinding) then return false end
    for i = 1, GetNumBindings() do
        if GetBinding(i) == command then return true end
    end
    return false
end

-- The bar the extra section's keys go to on this character.
function M:ExtraBar()
    local class = UnitClass and select(2, UnitClass("player"))
    local bar = data.extraBars[data.classExtraBar[class] or data.defaultExtraBar]
    if bar.fallback and not CommandExists(bar.command:format(1)) then
        bar = data.extraBars[bar.fallback]
    end
    return bar
end

-- "Alt with 1 2 3 4 Q E R F", or "1 2 3 4 Q E R F with no modifier".
local function ExtraKeysText(modifier)
    local keys = table.concat(extraKeys, " ")
    if modifier == "NONE" then return keys .. " with no modifier" end
    return data.modifierNames[modifier] .. " with " .. keys
end

-- Points the extra section's keys at this character's bar, or clears them when the feature is
-- off or not applied here. Bindings can't be changed in combat, so it waits.
function M:SyncOverrides()
    if InCombat() then
        ns:RegisterEvent(self, "PLAYER_REGEN_ENABLED", "SyncOverrides")
        return false
    end
    ns:UnregisterEvent(self, "PLAYER_REGEN_ENABLED")

    if owner and ClearOverrideBindings then ClearOverrideBindings(owner) end
    local state = ns:FeatureState("keybinds")
    if not (self.enabled and state and state.status == "applied" and SetOverrideBinding) then return true end

    owner = owner or CreateFrame("Frame")
    local bar = self:ExtraBar()
    local modifier = self:Modifiers().extra
    for i = 1, math.min(bar.count, #extraKeys) do
        SetOverrideBinding(owner, false, KeyFor(modifier, extraKeys[i]), bar.command:format(i))
    end
    return true
end

------------------------------------------------------------------------------------------------
-- Apply and restore

local function BindingSet()
    return (GetCurrentBindingSet and GetCurrentBindingSet()) or ACCOUNT_BINDINGS
end

-- The game's own default bindings, as LoadBindings names them: the modern enum where the client
-- has it, the older constant otherwise. Both are 0.
local function DefaultSet()
    local sets = Enum and Enum.BindingSet
    if type(sets) == "table" and sets.Default ~= nil then return sets.Default end
    if DEFAULT_BINDINGS ~= nil then return DEFAULT_BINDINGS end
    return 0
end

-- The name of a function the feature can't do without and this client lacks, or nil.
local function MissingFunction()
    for _, name in ipairs({ "SetBinding", "SaveBindings", "LoadBindings", "GetBindingAction", "GetNumBindings", "GetBinding" }) do
        if type(_G[name]) ~= "function" then return name end
    end
end

-- Where the bindings of `set` are backed up. The account's bindings are shared by every
-- character that uses them, so their backup is kept with the account: a second character must
-- not save the first one's LittleTurtle keys as "what was there before". A character with its
-- own bindings keeps its own backup. It holds:
--   snapshot[key] = action   every keybinding there was before the feature first changed
--                            anything. It is complete: a key that is not in it was not bound.
--   clicks[action] = the modifier-click setting before (self-cast)
--   modifiers = the signature of the choice the keys were last bound and saved with
-- A backup made before 2026-11-30 has `keys` where this one has `snapshot`: keys[key] = the
-- command the key had before LittleTurtle first bound or unbound it ("" for none), and only
-- the keys LittleTurtle touched. That is not a snapshot and is never read as one: it is put
-- back the way it was made (PutBackOld).
local function Store(state, set, create)
    if set ~= ACCOUNT_BINDINGS then return state.backup end
    local account = ns.db.account
    if create and type(account.keybinds) ~= "table" then account.keybinds = {} end
    return account.keybinds
end

local function HasBackup(store)
    return store ~= nil and (store.snapshot ~= nil or store.keys ~= nil)
end

-- Every keybinding in force, as key -> action. Two sources, because neither has everything:
--   the game's list of binding commands, each with all of its keys, whatever those keys are;
--   the keys in the data file, each asked for by name, which is the only way to find a key
--   bound to something that is not a command (a spell, a macro, an item, another addon's button).
-- What is written down for a key is always what GetBindingAction says it does.
local function Capture()
    local map = {}
    local function Look(key)
        if type(key) ~= "string" or key == "" or map[key] then return end
        local action = GetBindingAction(key)
        if type(action) == "string" and action ~= "" then map[key] = action end
    end
    -- GetBinding gives the command, its category, then its keys. Everything after the command is
    -- tried as a key, so the category (which no key is called) does no harm, and neither would a
    -- client that leaves it out.
    local function Keys(command, ...)
        for i = 1, select("#", ...) do
            Look((select(i, ...)))
        end
        return command
    end
    for i = 1, GetNumBindings() do
        local command = Keys(GetBinding(i))
        if GetBindingKey and type(command) == "string" then
            Keys(command, GetBindingKey(command))
        end
    end
    for _, prefix in ipairs(data.snapshotModifiers) do
        for _, key in ipairs(data.snapshotKeys) do
            Look(prefix .. key)
        end
    end
    return map
end

-- The modifier-click settings the feature sets (self-cast), as they are now. Only those that can
-- be read, and so put back.
local function Clicks()
    local clicks = {}
    if SetModifiedClick and GetModifiedClick then
        for _, entry in ipairs(ns.modifiedClicks or {}) do
            clicks[entry[1]] = GetModifiedClick(entry[1])
        end
    end
    return clicks
end

local function PutBackClicks(store)
    if not SetModifiedClick then return end
    for action, modifier in pairs(store.clicks or {}) do
        SetModifiedClick(action, modifier)
    end
end

-- Makes the keybindings in force equal to the snapshot: a key that is bound and is not in the
-- snapshot is unbound (after a reset, the default keys the player had cleared), and every key in
-- it gets its action. Returns the keys that still differ afterwards, sorted; none when it worked.
local function Match(snapshot)
    local current = Capture()
    for key in pairs(current) do
        if snapshot[key] == nil then SetBinding(key) end
    end
    for key, action in pairs(snapshot) do
        if current[key] ~= action then SetBinding(key, action) end
    end

    local wrong = {}
    for key, action in pairs(snapshot) do
        if GetBindingAction(key) ~= action then wrong[#wrong + 1] = key end
    end
    for key in pairs(Capture()) do
        if snapshot[key] == nil then wrong[#wrong + 1] = key end
    end
    table.sort(wrong)
    return wrong
end

-- A backup from before 2026-11-30 (see Store): binds every key in it to the command it had.
-- This is how that version put its keys back, and how it has to be done for such a backup: the
-- keys it does not list were never changed, so they are left alone.
local function PutBackOld(store)
    local count = 0
    for key, command in pairs(store.keys or {}) do
        if command ~= "" then SetBinding(key, command) else SetBinding(key) end
        count = count + 1
    end
    PutBackClicks(store)
    return count
end

local function Count(map)
    local count = 0
    for _ in pairs(map) do count = count + 1 end
    return count
end

function M:Apply(state, again)
    local missing = MissingFunction()
    if missing then
        return false, ("this client has no %s, which is needed to save the keybindings and reset them, so nothing was changed"):format(missing)
    end
    local set = BindingSet()
    local modifiers = self:Modifiers()
    local signature = Signature(modifiers)
    local store = Store(state, set, true)
    state.set = set

    if HasBackup(store) and set == ACCOUNT_BINDINGS and not again and store.modifiers == signature then
        -- Every character shares these bindings, and they are LittleTurtle's already. Bound
        -- once: whatever the player changed since stays.
        return true, ("the account's keybindings were already set up from another character. %s drives the %s on this one."):format(
            ExtraKeysText(modifiers.extra), self:ExtraBar().label)
    end

    unsaved = set -- from here to SaveBindings; see Changed

    -- 1. The snapshot, once. A later apply must not replace it: by then the keybindings in force
    -- are LittleTurtle's own.
    local kept
    if not store.snapshot then
        -- A backup from before 2026-11-30 is put back first, in the keybindings in force, so that
        -- what is saved now is what was there before LittleTurtle and not its own keys.
        if store.keys then PutBackOld(store) end
        local snapshot = Capture()
        store.snapshot, store.clicks, store.keys = snapshot, Clicks(), nil
        kept = Count(snapshot)
    end

    -- 2. The game's defaults. This clears every key the player changed, in the game or in
    -- another addon; they are all in the snapshot.
    LoadBindings(DefaultSet())

    -- 3. LittleTurtle's keys on top.
    local applied, failed = 0, 0
    local function Bind(key, command)
        local ok
        if command then
            ok = SetBinding(key, command)
        else
            ok = SetBinding(key)
        end
        if not ok then
            failed = failed + 1
            ns:Debug("binding failed:", key, tostring(command))
        elseif command then
            applied = applied + 1
        end
    end

    -- First, so that none of the keys written below is unbound again afterwards: the commands
    -- listed in the data, and the ones about to be given their new keys.
    if GetBindingKey then
        local function Unbind(command)
            for _, key in ipairs({ GetBindingKey(command) }) do
                Bind(key, false)
            end
        end
        for _, command in ipairs(data.unbindCommands) do
            Unbind(command)
        end
        for _, entry in ipairs(data.extraTail) do
            Unbind(entry[2])
        end
    end

    local taken = {} -- keys the extra layer's other bindings must leave alone
    for _, entry in ipairs(data.fixed) do
        Bind(entry[1], entry[2])
        taken[entry[1]] = true
    end

    for _, section in ipairs(data.sections) do
        local modifier = modifiers[section.key]
        if section.extra then
            -- The bar's keys are left unbound: an override binding takes them (SyncOverrides),
            -- and nothing stale should sit underneath it.
            for _, barKey in ipairs(section.keys) do
                local key = KeyFor(modifier, barKey)
                Bind(key, false)
                taken[key] = true
            end
            for _, entry in ipairs(data.extraTail) do
                local key = KeyFor(modifier, entry[1])
                if not taken[key] then
                    Bind(key, entry[2])
                end
            end
        else
            for i, key in ipairs(section.keys) do
                Bind(KeyFor(modifier, key), section.command:format(i))
            end
        end
    end

    -- Modifier-click settings (self-cast), only where the old one was read and so can be put back.
    if SetModifiedClick then
        for _, entry in ipairs(ns.modifiedClicks or {}) do
            if (store.clicks or {})[entry[1]] ~= nil then
                SetModifiedClick(entry[1], entry[2])
            end
        end
    end

    -- Into the set this character uses (the account's or its own); unsaved bindings are lost.
    SaveBindings(set)
    unsaved = nil
    store.modifiers = signature

    local message = ("%s reset to the game's defaults and %d LittleTurtle keybindings applied and saved. %s drives the %s on this character."):format(
        kept and ("the %d keybindings you had are saved; switching Keybindings off puts them back. All keys were then"):format(kept) or "the keys were",
        applied, ExtraKeysText(modifiers.extra), self:ExtraBar().label)
    if failed > 0 then
        return true, message .. (" %d could not be bound; /lt debug and /lt keybinds show which."):format(failed),
            ("%d keys could not be bound"):format(failed)
    end
    return true, message
end

function M:Restore(state)
    -- Only the backup that belongs to the bindings in use now is put back, into those bindings.
    local set = BindingSet()
    local store = Store(state, set)
    if not HasBackup(store) then
        if state.set and state.set ~= set then
            return true, "this character has changed between the account's key bindings and its own since, so the ones in use now are left as they are."
        end
        return true -- nothing of ours to undo: never bound, or put back from another character
    end

    if not store.snapshot then
        -- A backup from before 2026-11-30: only the keys LittleTurtle touched, each back on what
        -- it had. No reset: that would clear keys this backup does not hold.
        unsaved = set
        local count = PutBackOld(store)
        SaveBindings(set)
        unsaved = nil
        if set == ACCOUNT_BINDINGS then ns.db.account.keybinds = nil end
        return true, ("%d keys are back on what they were bound to before."):format(count)
    end

    local missing = MissingFunction()
    if missing then
        return false, ("this client has no %s, which is needed to put the saved keybindings back. They are kept"):format(missing)
    end

    -- The defaults first, then every difference from the snapshot: the keys in it bound to what
    -- they had, and the default keys that are not in it unbound again.
    unsaved = set
    LoadBindings(DefaultSet())
    local wrong = Match(store.snapshot)
    PutBackClicks(store)
    SaveBindings(set)
    unsaved = nil

    if #wrong > 0 then
        -- Not what was there before, so the snapshot stays, for /lt restore keybinds.
        local shown = {}
        for i = 1, math.min(#wrong, 8) do shown[i] = wrong[i] end
        local more = #wrong > #shown and (" and %d more"):format(#wrong - #shown) or ""
        return false, ("%s (%s%s). Everything else is back and saved, and the keybindings saved from before are kept"):format(
            #wrong == 1 and "1 key would not take what it had before" or ("%d keys would not take what they had before"):format(#wrong),
            table.concat(shown, ", "), more)
    end

    local count = Count(store.snapshot)
    if set == ACCOUNT_BINDINGS then ns.db.account.keybinds = nil end
    return true, ("the %d keybindings from before are back as they were, and saved."):format(count)
end

-- True when this character's bindings are no longer the ones the feature would bind now: the
-- modifiers were changed from a character with other bindings, or the account's bindings were
-- put back from one. They are bound again at login then.
function M:Outdated(state)
    local store = state.set and Store(state, state.set)
    return not HasBackup(store) or store.modifiers ~= Signature(self:Modifiers())
end

-- After every apply and restore, also one that failed.
function M:Changed()
    if unsaved then
        -- It stopped half-way, on an error. The saved keybindings are loaded again, as the
        -- game's own Cancel button does, so that neither the defaults nor half a scheme stay in
        -- force until the next reload. What was saved first is untouched.
        local set = unsaved
        unsaved = nil
        if LoadBindings then pcall(LoadBindings, set) end
    end
    self:SyncOverrides()
end

------------------------------------------------------------------------------------------------
-- The help window's page

local function Capital(text)
    return text:sub(1, 1):upper() .. text:sub(2)
end

function M:Describe()
    local modifiers = self:Modifiers()
    local names = data.modifierNames
    local barKeys = data.sections[1].keys
    local function Row(first) -- four keys, from the button they start at
        return table.concat(barKeys, " ", first, first + 3)
    end

    local lines = {
        ("Every action bar uses the same twelve keys, each bar with its own modifier. With the LittleTurtle layout a bar is four buttons wide and three rows tall, and the keys sit on it like on the keyboard: %s on the top row, %s in the middle, %s on the bottom."):format(Row(9), Row(5), Row(1)),
        "",
    }
    for _, section in ipairs(data.sections) do
        local modifier = modifiers[section.key]
        if section.extra then
            lines[#lines + 1] = ("%s (this character's extra bar): %s"):format(Capital(self:ExtraBar().label), ExtraKeysText(modifier))
        else
            lines[#lines + 1] = ("%s: %s"):format(section.label, modifier == "NONE" and "no modifier" or names[modifier])
        end
    end

    lines[#lines + 1] = ""
    lines[#lines + 1] = "Also: G interacts with your target, A and D strafe, and 5 to =, the keys that flip action bar pages and the default pet bar keys are unbound. Self-cast on a modifier key is off, so every modifier is free for a bar."

    -- What the bar keys used to do, on the extra bar's layer; the same keys are skipped as in
    -- Apply (with no modifier there, bare G interacts).
    local taken, moved = {}, {}
    for _, entry in ipairs(data.fixed) do
        taken[entry[1]] = true
    end
    for _, barKey in ipairs(extraKeys) do
        taken[KeyFor(modifiers.extra, barKey)] = true
    end
    for _, entry in ipairs(data.extraTail) do
        local key = KeyFor(modifiers.extra, entry[1])
        if not taken[key] then
            local shown = modifiers.extra == "NONE" and key or (names[modifiers.extra] .. "-" .. entry[1])
            moved[#moved + 1] = shown .. " " .. entry[3]:match("^[^;]+")
        end
    end
    lines[#lines + 1] = ""
    lines[#lines + 1] = "What those keys did before is on the extra bar's layer: " .. table.concat(moved, ", ") .. "."

    lines[#lines + 1] = ""
    lines[#lines + 1] = "Change the modifiers under Keybinding modifiers in the options, or with /lt keybinds bar1=none bar2=ctrl bar3=shift extra=alt."
    lines[#lines + 1] = ""
    lines[#lines + 1] = "Before these keys are applied, all keybindings are reset to the game's defaults, so keys you had bound yourself are cleared, also the ones bound in other addons. The keybindings you had are saved first: switching Keybindings off puts every one of them back, including keys bound in other addons. A modifier change or /lt keybinds resets and applies again, so a key you bind by hand afterwards lasts until then."
    return table.concat(lines, "\n")
end

------------------------------------------------------------------------------------------------
-- Lifecycle

ns:RegisterFeature({
    key = "keybinds", order = 2,
    module = M,
    title = M.title,
    help = "[bar1=none bar2=ctrl bar3=shift extra=alt] reset the keybindings to the game's defaults and bind the LittleTurtle keys again, with these modifiers if given",
    reload = false,
    apply = function(state, again) return M:Apply(state, again) end,
    restore = function(state) return M:Restore(state) end,
    outdated = function(state) return M:Outdated(state) end,
    changed = function() M:Changed() end,
    arguments = function(text) return M:Arguments(text) end,
    describe = function() return M:Describe() end,
})

function M:OnEnable()
    self:SyncOverrides()
end

function M:OnDisable()
    self:SyncOverrides() -- clears them, now or when combat ends
end
