-- LittleTurtle setup feature: the keybinding scheme (the data is in KeybindData.lua).
--
-- Applied in full the first time and whenever the player asks, always the same way; kept up to
-- date key by key in between (Core\Setup.lua, and Update below). The owner's decision, 2026-11-30: "for
-- the keybinds rather than full default just worry about things which are set by default (that
-- way it won't conflict with other addons or other keybinds the user has set)". So:
--   1. the first time only, every keybinding the player has is saved: the snapshot;
--   2. the keys an earlier apply changed go back to what the snapshot has for them;
--   3. every key the game binds by default is put back on its default action, and nothing else
--      is cleared: a key the player or another addon bound elsewhere stays as it is;
--   4. LittleTurtle's keys are bound on top;
--   5. the keys that 3 and 4 changed are written down beside the snapshot (`touched`), and the
--      result is saved.
-- Switching the feature off gives every touched key what the snapshot has for it, and leaves
-- every other key as it is at that moment. The modifier each bar uses is chosen on the options
-- panel or with /lt keybinds bar1=none bar2=ctrl bar3=shift extra=alt.
--
-- The game has no function that returns its default keybindings. They are looked up once per
-- build of the game by loading them, reading them, and loading the player's own again at once,
-- with nothing saved in between (Probe), and kept in LittleTurtleDB.modules.Keybinds.defaultKeys.
-- The keybindings in force are never the result of loading the default set and leaving it loaded.
--
-- Kept up to date (the owner, 2026-12-01). The feature's ledger holds, for every key LittleTurtle
-- sets, what the key held right after the last apply (false: nothing). When the scheme in the
-- data file changes, or the modifiers were changed from another character, the pass after login
-- judges each key on its own: one that still holds that gets what the scheme has for it now, one
-- the player has bound to something else since is left as it is, a key the scheme no longer
-- uses gets back what the snapshot has for it. The defaults are not looked up again for that:
-- the ones kept from the last lookup are used, whatever build of the game they are from.
--
-- One part runs at every login while the feature is on, with the owner's approval (2026-11-30):
-- a key can hold one binding, so the "extra" section's keys are pointed at the bar the
-- character's class uses (pet, stance or totem) with override bindings. Those are never saved,
-- and are cleared when the feature is switched off.
local _, ns = ...

local M = ns:NewModule("Keybinds", {
    title = "Keybindings",
    desc = "The same keys on every action bar: 1 2 3 4, Q E R F, Z X C V. Off: the keys LittleTurtle changed go back to what you had before.",
    defaultEnabled = true,
})

local KEY = "keybinds"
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

-- True when every section has a known modifier and no two sections share one. `scheme` is the
-- scheme whose sections are meant: the data file's, unless another is given.
local function IsValid(modifiers, scheme)
    if type(modifiers) ~= "table" then return false end
    local used = {}
    for _, section in ipairs((scheme or data).sections) do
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

-- A dropdown on the options' Keybindings page was changed. With the feature on, the keys are bound again
-- right away (or when combat ends), the way every apply goes: the keys of the old modifiers back
-- to what they were, the default keys on their defaults, then the scheme.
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

-- One dropdown per section, on the options' Keybindings page (Core\Settings.lua). What a
-- dropdown reads comes from the help data: the sections' own labels are inside the feature's
-- signature, and a change of wording must not look like a new setup.
do
    local choices = {}
    for i, modifier in ipairs(data.modifiers) do
        choices[i] = { modifier, data.modifierNames[modifier] }
    end
    for _, section in ipairs(data.sections) do
        local name = data.help.sections[section.key] or section.label
        if section.extra then name = name .. " bar" end
        M.options[#M.options + 1] = {
            key = section.key, name = name, default = section.default, choices = choices,
            tooltip = "The key you hold with this bar's keys. Picking one that another bar uses swaps the two.",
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

-- What an apply can't do without, and what putting the keys back needs.
local APPLY_FUNCTIONS = { "SetBinding", "SaveBindings", "LoadBindings", "GetBindingAction", "GetNumBindings", "GetBinding" }
local RESTORE_FUNCTIONS = { "SetBinding", "SaveBindings", "GetBindingAction" }

-- The name of a function in the list that this client lacks, or nil.
local function MissingFunction(names)
    for _, name in ipairs(names) do
        if type(_G[name]) ~= "function" then return name end
    end
end

-- Where the bindings of `set` are backed up. The account's bindings are shared by every
-- character that uses them, so their backup is kept with the account: a second character must
-- not save the first one's LittleTurtle keys as "what was there before". A character with its
-- own bindings keeps its own backup. It holds:
--   snapshot[key] = action   every keybinding there was before the feature first changed
--                            anything. It is complete: a key that is not in it was not bound.
--   touched[key] = true      the keys LittleTurtle has changed since, and which do not hold what
--                            the snapshot has for them. These, and no others, are put back.
--   clicks[action] = the modifier-click setting before (self-cast)
--   modifiers = the signature of the choice the keys were last bound and saved with
-- Two older kinds of backup are still read:
--   One made before 2026-11-30 has `keys` where this one has `snapshot`: keys[key] = the command
--   the key had before LittleTurtle first bound or unbound it ("" for none), and only the keys
--   LittleTurtle touched. That is not a snapshot and is never read as one: it is put back the
--   way it was made (PutBackOld).
--   One made on 2026-11-30 by the version that reset every key to the game's defaults has a
--   snapshot and no `touched`. What that version changed is worked out (TouchedByReset).
local function Store(state, set, create)
    if set ~= ACCOUNT_BINDINGS then return state.backup end
    local account = ns.db.account
    if create and type(account.keybinds) ~= "table" then account.keybinds = {} end
    return account.keybinds
end

-- The account's backup has done its job: it goes, and with it the account's ledger (what
-- LittleTurtle set in those bindings). A character's own go with its record.
local function DropAccount()
    ns.db.account.keybinds = nil
    ns:Forget(KEY)
end

local function HasBackup(store)
    return store ~= nil and (store.snapshot ~= nil or store.keys ~= nil)
end

-- What a key does now, as GetBindingAction says it; nil when it is not bound.
local function ActionOf(key)
    local action = GetBindingAction(key)
    if type(action) == "string" and action ~= "" then return action end
    return nil
end

-- Every keybinding in force, as key -> action. Two sources, because neither has everything:
--   the game's list of binding commands, each with all of its keys, whatever those keys are;
--   the keys in the data file, each asked for by name, which is the only way to find a key
--   bound to something that is not a command (a spell, a macro, an item, another addon's button).
-- What is written down for a key is always what GetBindingAction says it does.
-- `also` is a table whose keys are asked for by name as well: for the snapshot, the keys the game
-- binds by default, so that whatever LittleTurtle is about to overwrite on one of them is in it,
-- also a macro on a gamepad button.
local function Capture(also)
    local map = {}
    local function Look(key)
        if type(key) ~= "string" or key == "" or map[key] then return end
        map[key] = ActionOf(key)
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
    for key in pairs(also or {}) do
        Look(key)
    end
    return map
end

-- The keys two maps of key -> action disagree on, sorted.
local function Differences(a, b)
    local keys = {}
    for key, action in pairs(a) do
        if b[key] ~= action then keys[#keys + 1] = key end
    end
    for key in pairs(b) do
        if a[key] == nil then keys[#keys + 1] = key end
    end
    table.sort(keys)
    return keys
end

-- "CTRL-F5, H" or, for a long list, the first eight "and 3 more".
local function Named(keys)
    local shown = {}
    for i = 1, math.min(#keys, 8) do shown[i] = keys[i] end
    local more = #keys > #shown and (" and %d more"):format(#keys - #shown) or ""
    return table.concat(shown, ", ") .. more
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

------------------------------------------------------------------------------------------------
-- The game's default keybindings

-- This build of the game ("1.60.1.58238"). The default keys are kept under it, so that a patch,
-- which may change them, has them looked up again. Nil when the game does not say.
local function Build()
    if type(GetBuildInfo) ~= "function" then return nil end
    local version, build = GetBuildInfo()
    if version == nil then return nil end
    return tostring(version) .. "." .. tostring(build)
end

-- An error's text without the file and line in front of it.
local function Reason(err)
    return (tostring(err):gsub("^.-:%d+: ", ""))
end

-- Looks up the game's default keybindings, as key -> action. No function returns them: the only
-- way is to load them, read them, and load the player's own set again, all at once and with
-- nothing saved in between, so that none of it lasts. Afterwards the keybindings in force have to
-- be what they were before. When they are not, or anything on the way goes wrong, this stops with
-- an error: the player's saved keybindings are in force again, and no key is bound on top of
-- something that is not understood. The error is trapped and reported by Core\Setup.lua.
local function Probe(set)
    local before, clicks = Capture(), Clicks()
    local read, found = pcall(function()
        LoadBindings(DefaultSet())
        return Capture()
    end)
    -- The player's own set again, at once, whatever the lines above did.
    local back, why = pcall(LoadBindings, set)
    if not back then
        error(("your keybindings could not be loaded again after the game's defaults were looked up (%s). Nothing was saved, so /reload brings them back"):format(Reason(why)), 0)
    end
    PutBackClicks({ clicks = clicks }) -- loading the defaults may have reset the self-cast modifier
    if not read then
        error(("the game's default keybindings could not be looked up (%s). Your saved keybindings were loaded again and nothing was changed"):format(Reason(found)), 0)
    end
    local differ = Differences(Capture(), before)
    if #differ > 0 then
        error(("after the game's default keybindings were looked up, %s not as before (%s). Your saved keybindings are loaded and nothing was changed or saved; a key that was bound without being saved is gone until the next /reload. /lt keybinds tries again"):format(
            #differ == 1 and "1 key was" or ("%d keys were"):format(#differ), Named(differ)), 0)
    end
    if next(found) == nil then
        error("the game's default keybindings came back empty, which can't be right, so nothing was changed", 0)
    end
    return found
end

-- The game's default keybindings: the ones saved for this build of the game, or else looked up
-- now and saved. Looking them up loads the player's saved keybindings again, so it has to happen
-- before anything is changed that is not saved yet.
function M:DefaultKeys(set)
    local build, saved = Build(), self.db.defaultKeys
    if build and type(saved) == "table" and saved.build == build and type(saved.keys) == "table" and next(saved.keys) ~= nil then
        return saved.keys
    end
    local keys = Probe(set)
    self.db.defaultKeys = { build = build, keys = keys }
    return keys
end

------------------------------------------------------------------------------------------------
-- The scheme, and backups of the two earlier kinds

-- LittleTurtle's keys with these modifiers, written through `set(key, command)`; a command of
-- false means "unbind this key". `keysOf(command)` returns the keys a command is on; without it
-- nothing can be unbound by command. Apply runs this on the keybindings in force, and
-- TouchedByReset on a table. `scheme` is the scheme to write: the data file's, unless another is
-- given (the one v2 had, for a setup that v1 or v2 made: see Baseline). `byDefault(key)` says
-- whether the game binds the key by default; without it no movement key is cleared (the end of
-- this function).
local function WriteScheme(modifiers, set, keysOf, scheme, byDefault)
    local data = scheme or data
    local write, written = set, {}
    set = function(key, command)
        if command then written[key] = true end
        return write(key, command)
    end
    -- First, so that none of the keys written below is unbound again afterwards: the commands
    -- listed in the data, and the ones about to be given their new keys.
    if keysOf then
        local function Unbind(command)
            for _, key in ipairs({ keysOf(command) }) do
                set(key, false)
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
        set(entry[1], entry[2])
        taken[entry[1]] = true
    end

    for _, section in ipairs(data.sections) do
        local modifier = modifiers[section.key]
        if section.extra then
            -- The bar's keys are left unbound: an override binding takes them (SyncOverrides),
            -- and nothing stale should sit underneath it.
            for _, barKey in ipairs(section.keys) do
                local key = KeyFor(modifier, barKey)
                set(key, false)
                taken[key] = true
            end
            for _, entry in ipairs(data.extraTail) do
                local key = KeyFor(modifier, entry[1])
                if not taken[key] then
                    set(key, entry[2])
                end
            end
        else
            for i, key in ipairs(section.keys) do
                set(KeyFor(modifier, key), section.command:format(i))
            end
        end
    end

    -- Last, the movement keys with each modifier a section uses (data.moveKeys): what the game
    -- binds there by default is unbound, so that a bar's modifier held while moving does not
    -- set it off (Ctrl-S, the game's sound toggle, beside Ctrl-Z X C V). The game then falls
    -- back to the bare key, and the character keeps moving. Only a key of the default set: one
    -- that the player or another addon bound there is theirs and stays. Never a bare key (a
    -- section with no modifier), and never a key the scheme itself has just bound.
    if byDefault then
        for _, section in ipairs(data.sections) do
            local modifier = modifiers[section.key]
            if modifier and modifier ~= "NONE" then
                for _, moveKey in ipairs(data.moveKeys or {}) do
                    local key = KeyFor(modifier, moveKey)
                    if key ~= moveKey and not written[key] and byDefault(key) then set(key, false) end
                end
            end
        end
    end
end

-- "NONE CTRL SHIFT ALT" back into modifiers[sectionKey]; nil when it is not a choice. For the
-- sections of `scheme`, or the data file's.
local function FromSignature(signature, scheme)
    local modifiers, index = {}, 0
    for word in tostring(signature):gmatch("%S+") do
        index = index + 1
        local section = (scheme or data).sections[index]
        if section then modifiers[section.key] = word end
    end
    return IsValid(modifiers, scheme) and modifiers or nil
end

-- For a backup made on 2026-11-30 by the version that reset every key (a snapshot, no
-- `touched`): the keys that version changed. Its result was always the game's defaults with the
-- scheme on top, so those are the keys on which that and the snapshot differ. A key bound by
-- hand since is not among them, and so is left alone like any other key LittleTurtle did not
-- change. `modifiers` is only set once the keys were saved: without it nothing was changed.
local function TouchedByReset(store, defaults)
    local touched = {}
    if not store.modifiers then return touched end
    local result = {}
    for key, action in pairs(defaults) do result[key] = action end
    -- (the scheme of that version, which is the one v2 had: not the data file's, which may have
    -- moved on since)
    local scheme = ns.baseline.keybindData
    WriteScheme(FromSignature(store.modifiers, scheme) or Defaults(),
        function(key, command) result[key] = command or nil end,
        GetBindingKey and function(command)
            local keys = {}
            for key, action in pairs(result) do
                if action == command then keys[#keys + 1] = key end
            end
            return unpack(keys)
        end, scheme)
    for _, key in ipairs(Differences(store.snapshot, result)) do
        touched[key] = true
    end
    return touched
end

-- Every key LittleTurtle sets, with the action it gets (false: none): the scheme with these
-- modifiers, on top of the game's default keys. Without `defaults` it is the scheme alone, which
-- is all that the first version (a backup with `keys`) ever set; `earlier` is then that backup's
-- list of what its keys had before, so that the keys it took from a command the scheme unbinds
-- count as LittleTurtle's too. `scheme` as in WriteScheme.
local function Targets(modifiers, defaults, earlier, scheme)
    local result = {}
    for key, action in pairs(defaults or {}) do result[key] = action end
    WriteScheme(modifiers,
        function(key, command) result[key] = command or false end,
        GetBindingKey and function(command)
            local keys = {}
            for key, action in pairs(result) do
                if action == command then keys[#keys + 1] = key end
            end
            for key, action in pairs(earlier or {}) do
                if action == command and result[key] == nil then keys[#keys + 1] = key end
            end
            return unpack(keys)
        end, scheme, defaults and function(key) return defaults[key] ~= nil end or nil)
    return result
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

function M:Apply(state, force)
    local missing = MissingFunction(APPLY_FUNCTIONS)
    if missing then
        return false, ("this client has no %s, which is needed to save the keybindings and to look up the game's defaults, so nothing was changed"):format(missing)
    end
    local set = BindingSet()
    local modifiers = self:Modifiers()
    local signature = Signature(modifiers)
    local store = Store(state, set)
    state.set = set

    if HasBackup(store) and store.modifiers ~= nil and not force then
        -- These bindings are LittleTurtle's already: set up from another character that shares
        -- them, or on this one before. They are not bound again as a whole. Each key is brought
        -- up to date on its own, and whatever the player changed since stays.
        return self:Update(set, store, modifiers, signature)
    end

    -- The game's default keys, before anything is changed. Looking them up loads the saved
    -- keybindings again, which would undo a change that is not saved yet; and when it fails,
    -- nothing has been touched.
    local defaults = self:DefaultKeys(set)

    unsaved = set -- from here to SaveBindings; see Changed
    store = Store(state, set, true)

    -- 1. The snapshot, once. A later apply must not replace it: by then the keybindings in force
    -- are LittleTurtle's own.
    local kept
    if not store.snapshot then
        local touched = {}
        if store.keys then
            -- A backup from before 2026-11-30 is put back first, in the keybindings in force, so
            -- that what is saved now is what was there before LittleTurtle and not its own keys.
            -- In the saved keybindings those keys are still LittleTurtle's until this apply is
            -- saved, which is what `touched` has to say if it stops before that.
            for key in pairs(store.keys) do touched[key] = true end
            PutBackOld(store)
        end
        local snapshot = Capture(defaults)
        store.snapshot, store.clicks, store.keys, store.touched = snapshot, Clicks(), nil, touched
        kept = Count(snapshot)
    elseif not store.touched then
        store.touched = TouchedByReset(store, defaults)
    end
    local snapshot = store.snapshot

    -- Gives a key an action (none: unbinds it), unless that is what it does already. Every key
    -- this changes is noted. Returns false when the game would not take it. Both are read from
    -- the key afterwards, not from what SetBinding returns: the list of changed keys is what
    -- switching off goes by, and must not hang on a return value.
    local changed = {}
    local function Set(key, action)
        action = action or nil
        local was = ActionOf(key)
        if was == action then return true end
        if action then
            SetBinding(key, action)
        else
            SetBinding(key)
        end
        local now = ActionOf(key)
        if now ~= was then changed[key] = true end
        if now ~= action then
            ns:Debug("binding failed:", key, tostring(action))
            return false
        end
        return true
    end

    -- 2. What an earlier apply changed goes back to what the snapshot has for it. There is no
    -- reset of everything any more, so this is what keeps a change of modifiers clean: the keys
    -- of the layer a bar has left do not keep its buttons.
    for key in pairs(store.touched) do
        Set(key, snapshot[key])
    end

    -- 3. Every key the game binds by default, on its default action. Nothing else is cleared: a
    -- key that the player or another addon bound elsewhere stays, unless step 4 uses that key.
    local applied, failed = 0, 0
    for key, action in pairs(defaults) do
        if not Set(key, action) then failed = failed + 1 end
    end

    -- 4. LittleTurtle's keys on top, and the game's default keys on the movement keys with a
    -- bar's modifier unbound (the end of WriteScheme).
    WriteScheme(modifiers, function(key, command)
        if not Set(key, command) then
            failed = failed + 1
        elseif command then
            applied = applied + 1
        end
    end, GetBindingKey, nil, function(key) return defaults[key] ~= nil end)

    -- Modifier-click settings (self-cast), only where the old one was read and so can be put back.
    if SetModifiedClick then
        for _, entry in ipairs(ns.modifiedClicks or {}) do
            if (store.clicks or {})[entry[1]] ~= nil then
                SetModifiedClick(entry[1], entry[2])
            end
        end
    end

    -- 5. What is LittleTurtle's doing from now on: every key changed above or by an earlier
    -- apply, as long as it does not hold what the snapshot has for it. A key that is back on
    -- that is the player's again: what they bind it to later is not undone by switching off.
    local touched = {}
    for key in pairs(store.touched) do touched[key] = true end
    for key in pairs(changed) do touched[key] = true end
    for key in pairs(touched) do
        if ActionOf(key) == snapshot[key] then touched[key] = nil end
    end

    -- Into the set this character uses (the account's or its own); unsaved bindings are lost.
    -- Only then is the new list kept: until the keys are saved, the old one is what is true of
    -- the saved keybindings, which come back if this stops on an error.
    SaveBindings(set)
    unsaved = nil
    store.modifiers, store.touched = signature, touched

    -- What is LittleTurtle's from now on, for keeping it up to date later: every key it sets,
    -- with what the key holds now. Written down like the list above: only once the keys are saved.
    local ledger = ns:Ledger(KEY, set == ACCOUNT_BINDINGS)
    ledger:Reset()
    for key in pairs(Targets(modifiers, defaults)) do
        ledger:Settle(key, "same", ActionOf(key) or false)
    end
    if SetModifiedClick and GetModifiedClick then
        for _, entry in ipairs(ns.modifiedClicks or {}) do
            if (store.clicks or {})[entry[1]] ~= nil then
                ledger:Settle("click:" .. entry[1], "same", GetModifiedClick(entry[1]))
            end
        end
    end

    local message = ("%s %d LittleTurtle keybindings are applied and saved. Keys bound elsewhere were left alone. %s drives the %s on this character."):format(
        kept and ("the %d keybindings you had are saved; switching Keybindings off puts back the keys LittleTurtle changed. The keys the game binds by default are back on their defaults and"):format(kept)
            or "the keys the game binds by default are back on their defaults and",
        applied, ExtraKeysText(modifiers.extra), self:ExtraBar().label)
    if failed > 0 then
        return true, message .. (" %d could not be bound; /lt debug and /lt keybinds show which."):format(failed),
            failed == 1 and "1 key could not be bound" or ("%d keys could not be bound"):format(failed)
    end
    return true, message
end

-- The game's default keys as they were last looked up, whatever build that was for; nil when
-- they never were. Keeping the keys up to date uses these, so that it never loads a binding set
-- by itself: a patch that changed the defaults is picked up by the next apply the player asks for.
function M:KnownDefaults()
    local saved = self.db.defaultKeys
    if type(saved) == "table" and type(saved.keys) == "table" and next(saved.keys) ~= nil then
        return saved.keys
    end
end

-- Brings keybindings that are LittleTurtle's already up to date, key by key (Core\Setup.lua):
--   a key that has what the scheme wants        nothing to do
--   a key that holds what LittleTurtle left it   gets what the scheme wants now
--   with after its last apply
--   a key the player has bound to something      left alone, and remembered as theirs
--   else since
--   a key that is new to the scheme              what it holds is saved for when the feature is
--                                                switched off, then it gets its action
--   a key the scheme no longer uses              back to what the snapshot has for it, if it
--                                                still holds what LittleTurtle left it with
-- The snapshot and the list of changed keys stay true: nothing is written down before the keys
-- are saved, and a key ends in `touched` exactly when it differs from the snapshot through
-- LittleTurtle's doing. A backup of the first version (`keys`) is kept its own way: the scheme
-- alone, with no default key put back, and each key's earlier command written into `keys` the
-- first time it is changed. A snapshot of the full-reset version is left as it is until the
-- player asks: what that version changed is only worked out then.
function M:Update(set, store, modifiers, signature)
    local message = ("the account's keybindings were already set up from another character. %s drives the %s on this one."):format(
        ExtraKeysText(modifiers.extra), self:ExtraBar().label)
    if store.snapshot and not store.touched then
        return true, message
    end

    local old = store.keys ~= nil
    local targets = Targets(modifiers, not old and (self:KnownDefaults() or self:DefaultKeys(set)) or nil, store.keys)
    local snapshot, touched = store.snapshot, store.touched
    local ledger = ns:Ledger(KEY, set == ACCOUNT_BINDINGS)
    local how = ledger:How(false, true)

    -- Judged first.
    local plan, gone, clicks = {}, {}, {}
    for key, target in pairs(targets) do
        local live = ActionOf(key) or false
        -- (a key v2 set is one LittleTurtle has had before, also where there is no ledger yet)
        plan[#plan + 1] = { key = key, target = target, live = live, known = ledger:Known(key) or ledger:Before(key) ~= nil,
            verdict = ledger:Judge(how, key, live, target) }
    end
    for _, id in ipairs(ledger:Ids()) do
        if targets[id] == nil and not id:find("^click:") then
            local live = ActionOf(id) or false
            local verdict = ledger:Judge(false, id, live, nil)
            -- What the key gets again: its command from before in a backup of the first version
            -- ("" for none), what the snapshot has for it otherwise.
            local had
            if old then
                had = store.keys[id]
                if had == "" then had = false end
            else
                had = snapshot[id] or false
            end
            if verdict == "back" and (had == nil or had == live) then verdict = "drop" end
            gone[#gone + 1] = { key = id, verdict = verdict, had = had }
        end
    end
    if SetModifiedClick and GetModifiedClick then
        local wanted = {}
        for _, entry in ipairs(ns.modifiedClicks or {}) do
            local action, target = entry[1], entry[2]
            wanted["click:" .. action] = true
            local live = GetModifiedClick(action)
            if live ~= nil then
                clicks[#clicks + 1] = { action = action, live = live, target = target, verdict = ledger:Judge(how, "click:" .. action, live, target) }
            end
        end
        for _, id in ipairs(ledger:Ids()) do
            local action = id:match("^click:(.+)$")
            if action and not wanted[id] then
                local live, had = GetModifiedClick(action), (store.clicks or {})[action]
                local verdict = ledger:Judge(false, id, live, nil)
                if verdict == "back" and (had == nil or had == live) then verdict = "drop" end
                clicks[#clicks + 1] = { action = action, live = live, had = had, verdict = verdict, gone = true }
            end
        end
    end

    -- Then the keys. From the first change until they are saved, an error brings the saved
    -- keybindings back (Changed).
    local wrote, failed = false, 0
    local function Bind(key, action)
        if not wrote then unsaved, wrote = set, true end
        if action then SetBinding(key, action) else SetBinding(key) end
        if (ActionOf(key) or false) == (action or false) then return true end
        ns:Debug("binding failed:", key, tostring(action))
        failed = failed + 1
        return false
    end
    for _, item in ipairs(plan) do
        if item.verdict == "set" then item.done = Bind(item.key, item.target) end
    end
    for _, item in ipairs(gone) do
        if item.verdict == "back" then item.done = Bind(item.key, item.had) end
    end
    for _, click in ipairs(clicks) do
        if click.verdict == "set" or click.verdict == "back" then
            if not wrote then unsaved, wrote = set, true end
            SetModifiedClick(click.action, click.verdict == "set" and click.target or click.had)
        end
    end
    if wrote then
        SaveBindings(set)
        unsaved = nil
    end

    -- Only now is any of it written down: until the keys are saved, what was written down
    -- before is what is true of the saved keybindings.
    for _, item in ipairs(plan) do
        local key = item.key
        if item.verdict ~= "set" then
            ledger:Settle(key, item.verdict, item.target)
        elseif item.done then
            if old then
                if store.keys[key] == nil then store.keys[key] = item.live or "" end
            else
                -- A key LittleTurtle has not had before: what it held is the player's, and is
                -- what it gets again when the feature is switched off.
                if not item.known and not touched[key] then snapshot[key] = item.live or nil end
                touched[key] = (ActionOf(key) ~= snapshot[key]) or nil
            end
            ledger:Settle(key, "set", item.target)
        end -- a key the game would not take stays as it is, and is tried again the next time
    end
    for _, item in ipairs(gone) do
        local key = item.key
        if item.verdict == "drop" or item.done then
            -- Back on what it had, or the player's by now: no longer LittleTurtle's either way.
            if old then
                store.keys[key] = nil
            else
                touched[key] = (item.verdict == "back" and ActionOf(key) ~= snapshot[key]) or nil
            end
            ledger:Settle(key, item.verdict)
        end
    end
    for _, click in ipairs(clicks) do
        local id = "click:" .. click.action
        if click.gone then
            if store.clicks then store.clicks[click.action] = nil end
            ledger:Settle(id, click.verdict)
        else
            if click.verdict == "set" then
                store.clicks = store.clicks or {}
                if store.clicks[click.action] == nil then store.clicks[click.action] = click.live end
            end
            ledger:Settle(id, click.verdict, click.target)
        end
    end
    store.modifiers = signature

    if failed > 0 then
        return true, message, failed == 1 and "1 key could not be bound" or ("%d keys could not be bound"):format(failed)
    end
    return true, message
end

-- What the release v2 left on each key it set (Core\Setup.lua), for the account's bindings or
-- the character's own: v2's scheme with the modifiers the keys were last saved with, on top of
-- the game's default keys as they were last looked up. For a backup of the first version (`keys`)
-- the scheme alone, which is all that version set. Nil when it can't be worked out: every key
-- that differs from what the scheme wants now then counts as the player's.
function M:Baseline(shared)
    local state = ns:FeatureState(KEY)
    local store = state and state.backup
    if shared then store = ns.db.account.keybinds end
    if not HasBackup(store) or store.modifiers == nil then return nil end
    local scheme = ns.baseline.keybindData
    local modifiers = FromSignature(store.modifiers, scheme)
    if not modifiers then return nil end
    local old = store.keys ~= nil
    local defaults = not old and self:KnownDefaults() or nil
    if not old and not defaults then return nil end
    local values = Targets(modifiers, defaults, store.keys, scheme)
    for _, entry in ipairs(ns.baseline.modifiedClicks) do
        if (store.clicks or {})[entry[1]] ~= nil then values["click:" .. entry[1]] = entry[2] end
    end
    return values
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
        -- it had.
        unsaved = set
        local count = PutBackOld(store)
        SaveBindings(set)
        unsaved = nil
        if set == ACCOUNT_BINDINGS then DropAccount() end
        return true, ("%d keys are back on what they were bound to before."):format(count)
    end

    local missing = MissingFunction(RESTORE_FUNCTIONS)
    if not missing and not store.touched then
        -- A backup of the version that reset every key: what it changed has to be worked out
        -- from the game's defaults, before anything is changed here (see DefaultKeys).
        missing = MissingFunction(APPLY_FUNCTIONS)
        if not missing then store.touched = TouchedByReset(store, self:DefaultKeys(set)) end
    end
    if missing then
        return false, ("this client has no %s, which is needed to put the saved keybindings back. They are kept"):format(missing)
    end

    -- Every key LittleTurtle changed, back on what the snapshot has for it: bound to what it
    -- had, or unbound when it had nothing. Every other key stays as it is now, also the ones the
    -- player or another addon has bound since.
    local snapshot, touched = store.snapshot, store.touched
    unsaved = set
    for key in pairs(touched) do
        local action = snapshot[key]
        if ActionOf(key) ~= action then
            if action then SetBinding(key, action) else SetBinding(key) end
        end
    end
    PutBackClicks(store)
    SaveBindings(set)
    unsaved = nil

    local wrong, left = {}, {}
    for key in pairs(touched) do
        if ActionOf(key) ~= snapshot[key] then
            wrong[#wrong + 1] = key
            left[key] = true
        end
    end
    if #wrong > 0 then
        -- Not what was there before, so the snapshot stays, for /lt restore keybinds. The keys
        -- that are back are no longer LittleTurtle's.
        table.sort(wrong)
        store.touched = left
        return false, ("%s (%s). The other keys LittleTurtle had changed are back and saved, and the keybindings saved from before are kept"):format(
            #wrong == 1 and "1 key would not take what it had before" or ("%d keys would not take what they had before"):format(#wrong),
            Named(wrong))
    end

    local count = Count(touched)
    if set == ACCOUNT_BINDINGS then DropAccount() end
    if count == 0 then
        return true, "LittleTurtle had changed none of your keys, so there was nothing to put back."
    end
    return true, ("%s, and saved. Every other key is as you have it now."):format(
        count == 1 and "the 1 key LittleTurtle had changed is back on what it did before"
            or ("the %d keys LittleTurtle had changed are back on what they did before"):format(count))
end

-- What the keybindings on this character rest on: the binding set the feature was applied to,
-- whether the backup for that set is still there, and the function an apply lacks, if any. When
-- the backup is gone (the account's bindings were put back from another character), or the
-- function has come, the pass after login looks at the feature again. The modifiers are part of
-- the feature's signature, so a choice changed from a character with other bindings is followed
-- here at the next login.
function M:Surroundings()
    local state = ns:FeatureState(KEY)
    local set = (state and state.set) or BindingSet()
    return ("set %s%s%s"):format(tostring(set), HasBackup(state and Store(state, set)) and ", saved" or "",
        MissingFunction(APPLY_FUNCTIONS) and (", no " .. MissingFunction(APPLY_FUNCTIONS)) or "")
end

-- After every apply and restore, also one that failed.
function M:Changed()
    if unsaved then
        -- It stopped half-way, on an error. The saved keybindings are loaded again, as the
        -- game's own Cancel button does, so that half a scheme does not stay in force until the
        -- next reload. What was saved first is untouched.
        local set = unsaved
        unsaved = nil
        if LoadBindings then pcall(LoadBindings, set) end
    end
    self:SyncOverrides()
end

------------------------------------------------------------------------------------------------
-- The help window's page

-- Its page (how the pages are written: Core\IntroWindow.lua). The modifiers are the player's
-- choice, so every line that names one follows it.
function M:Describe(state)
    local modifiers = self:Modifiers()
    local names, help = data.modifierNames, data.help
    local barKeys = data.sections[1].keys
    local function Row(first) -- four keys, from the button they start at
        return "    " .. table.concat(barKeys, " ", first, first + 3)
    end
    -- "Alt-Z", or "Z" with no modifier
    local function Shown(modifier, key)
        return modifier == "NONE" and key or (names[modifier] .. "-" .. key)
    end

    -- The keys as they sit on a bar of the LittleTurtle layout: the top row first.
    local lines = { "Every action bar uses the same keys, laid out like your keyboard:", Row(9), Row(5), Row(1), "Modifiers:" }
    for _, section in ipairs(data.sections) do
        local modifier = modifiers[section.key]
        local label = help.sections[section.key] or section.label
        if section.extra then
            local keys = table.concat(extraKeys, " ")
            lines[#lines + 1] = ("- %s: %s"):format(label, modifier == "NONE" and keys or (names[modifier] .. " + " .. keys))
        else
            lines[#lines + 1] = ("- %s: %s"):format(label, modifier == "NONE" and "none" or names[modifier])
        end
    end

    -- The keys that are not on a bar: the fixed ones (keys that do the same thing share a line),
    -- then what the bar keys used to do, on the extra bar's layer. The same keys are skipped as
    -- in WriteScheme (with no modifier there, bare G interacts).
    lines[#lines + 1] = "Other keys:"
    local taken, last = {}, nil
    for _, entry in ipairs(data.fixed) do
        taken[entry[1]] = true
        local what = entry[2] and (help.commands[entry[2]] or entry[2])
        local key = help.keys and help.keys[entry[1]] or entry[1] -- (a mouse button by its name)
        if what and last and last.what == what then
            last.keys = last.keys .. " / " .. key
            lines[last.at] = ("- %s: %s"):format(last.keys, what)
        elseif what then
            lines[#lines + 1] = ("- %s: %s"):format(key, what)
            last = { what = what, keys = key, at = #lines }
        end
    end
    for _, barKey in ipairs(extraKeys) do
        taken[KeyFor(modifiers.extra, barKey)] = true
    end
    for _, entry in ipairs(data.extraTail) do
        if not taken[KeyFor(modifiers.extra, entry[1])] then
            lines[#lines + 1] = ("- %s: %s"):format(Shown(modifiers.extra, entry[1]), help.commands[entry[2]] or entry[3]:match("^[^;]+"))
        end
    end
    -- (one line: until 2026-12-02 it read "... Your old keys come back when you switch this off.",
    -- two lines, and with the ping key's line the longest page no longer fitted its window)
    lines[#lines + 1] = "Change the modifiers in the options. Off: your old keys come back."
    local blocks = { table.concat(lines, "\n") }

    -- Keys the game would not take at the last apply.
    if state and state.status == "applied" and state.note then
        blocks[#blocks + 1] = ns.Listed("Not bound:", { state.note:gsub("^%l", string.upper) .. ". /lt keybinds tries again." })
    end
    -- The keys kept as the player has bound them since, in the bindings this character uses.
    -- There can be many, and this page is the longest: one line of them.
    local keys = {}
    for id in pairs(ns:Kept(KEY, BindingSet() == ACCOUNT_BINDINGS)) do
        if not id:find("^click:") then keys[#keys + 1] = id end
    end
    table.sort(keys)
    if #keys > 0 then
        blocks[#blocks + 1] = ns.Listed("Left as you have it:", { ns.Some(keys, 40) })
    end
    return table.concat(blocks, "\n\n")
end

------------------------------------------------------------------------------------------------
-- Lifecycle

ns:RegisterFeature({
    key = "keybinds", order = 2,
    module = M,
    title = M.title,
    help = "[bar1=none bar2=ctrl bar3=shift extra=alt] bind the keys again, with these modifiers if given",
    reload = false,
    revision = 1,
    -- The modifiers the player chose are part of what the keys are, so they are in the signature.
    targets = function() return data.sections, data.fixed, data.extraTail, data.unbindCommands, ns.modifiedClicks, Signature(M:Modifiers()), data.moveKeys end,
    baseline = function(shared) return M:Baseline(shared) end,
    surroundings = function() return M:Surroundings() end,
    apply = function(state, force) return M:Apply(state, force) end,
    restore = function(state) return M:Restore(state) end,
    changed = function() M:Changed() end,
    arguments = function(text) return M:Arguments(text) end,
    describe = function(state) return M:Describe(state) end,
})

function M:OnEnable()
    self:SyncOverrides()
end

function M:OnDisable()
    self:SyncOverrides() -- clears them, now or when combat ends
end
