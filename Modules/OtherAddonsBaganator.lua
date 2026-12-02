-- LittleTurtle, Other addons' setup: Baganator on the bundled profile (OtherAddonsBaganatorData.lua).
-- A part of the Other addons feature (Modules\OtherAddons.lua calls the functions of ns.bags from
-- its early phase, apply, restore, surroundings and help page). It is not a prompt of that file:
-- it answers no question and writes no single setting. It gives Baganator a profile.
--
-- The owner (2026-12-02), who set the profile up by hand: "i do want pre-set baganator". None of
-- Baganator's code is here or anywhere in LittleTurtle. This file writes two of Baganator's saved
-- variables and calls one function of its public API. What was read in its source (871), and
-- where, is in docs\notes\baganator-auctionator.md.
--
-- What Baganator keeps:
--   BAGANATOR_CONFIG.Profiles[name]   the profiles, one table each, for the account
--   BAGANATOR_CURRENT_PROFILE         the profile this character is on, a name. Baganator reads it
--                                     once, when it loads; an unknown name becomes "DEFAULT"
--   Baganator.API.ImportString(text, name)   makes the profile `name` from an export text (or
--                                     replaces one of that name) and switches to it at once.
--                                     It raises an error when it can't
--
-- What this does, once per character, at the pass after login (never in combat: Core\Setup.lua):
--   The account has no profile of the bundled name: it is made through ImportString, from a JSON
--   text built here, and Baganator switches to it live. Baganator says thanks in chat.
--   The account has one (a second character, or the player's own profile of that name): it is
--   not imported over. The character is pointed at it, which shows after a reload.
--   Except on a first run (Core\Setup.lua), where a profile of that name that LittleTurtle did
--   not make is imported over, like everything else of the player's: it is saved whole first
--   (LittleTurtleDB.account.addons["bg.replaced"]) and put back by the switch.
--   The character is on it already: nothing.
--   The name of the profile the character was on is saved first (backup["bg.profile"]).
-- Switched off: a character that is still on the profile is pointed back at the one it was on
-- ("DEFAULT" when that is gone), which shows after a reload. Baganator's public API has no
-- "switch to this profile", so there is no live way back. The profile stays in Baganator's list.
--
-- The profile is the player's once it is made. A later LittleTurtle with other values in its
-- data file changes nothing in it: Baganator rewrites parts of a profile by itself (its
-- migrations, the plugins other addons register), so "still as LittleTurtle wrote it" can't be
-- told from outside, and a value written behind Baganator's back only shows after a reload.
-- /lt addons imports the bundled profile again, over the player's changes.
--
-- The one exception is Baganator's welcome window. On a new install it opens before the pass,
-- and a click on one of its "Choose" buttons sets both view types of the profile in use, which
-- by then is this one. When the import arrived behind the open window, the next login looks
-- once: if the two view types are not the bundled ones and every other bundled value is
-- untouched, they are set back.
--
-- The ledger (Core\Setup.lua): for the account, "bg.profile" (LittleTurtle made the profile)
-- and "bg.welcome" (look at the view types at the next login); for the character, "bg.on" (it
-- was put on the profile).
local _, ns = ...

local KEY = "addons"
local VIEWS = { "bag_view_type", "bank_view_type" } -- what the welcome window's buttons write
local FALLBACK = "DEFAULT" -- Baganator's name for the profile of a character that has picked none

local B = {}
ns.bags = B

local function Name()
    local name = ns.baganatorProfileName
    if type(name) == "string" and name ~= "" then return name end
end

local function Bundle()
    local data = ns.baganatorProfile
    if type(data) == "table" and next(data) ~= nil then return data end
end

-- True when the game says Baganator is loaded; when the game can't be asked, its global decides.
local function Loaded()
    if C_AddOns and C_AddOns.IsAddOnLoaded then
        local ok, loaded = pcall(C_AddOns.IsAddOnLoaded, "Baganator")
        if ok then return loaded == true end
    end
    return type(Baganator) == "table"
end

-- Baganator's profiles and its API; or nil and "absent" (not loaded, or the data file has no
-- profile for it) or "unknown" (loaded, but not what this file was written against).
local function Find()
    if not Loaded() or not Name() or not Bundle() then return nil, "absent" end
    local config = BAGANATOR_CONFIG
    local api = type(Baganator) == "table" and Baganator.API
    if type(config) ~= "table" or type(config.Profiles) ~= "table"
        or type(api) ~= "table" or type(api.ImportString) ~= "function" then
        return nil, "unknown"
    end
    return config.Profiles, api
end

-- The stored profile of the bundled name, read afresh: an import replaces the table.
local function Stored()
    local config = BAGANATOR_CONFIG
    local profile = type(config) == "table" and type(config.Profiles) == "table" and config.Profiles[Name()]
    return type(profile) == "table" and profile or nil
end

local function On()
    return Stored() ~= nil and BAGANATOR_CURRENT_PROFILE == Name()
end

local function Copy(value)
    if type(value) ~= "table" then return value end
    local out = {}
    for k, v in pairs(value) do out[k] = Copy(v) end
    return out
end

-- The feature's ledger. The character's needs its record, which is there during apply and
-- restore.
local function Ledger(shared)
    return ns:Ledger(KEY, shared)
end

------------------------------------------------------------------------------------------------
-- The export text
--
-- ImportString takes the JSON form of Baganator's own profile export: an object with
-- "addon":"Baganator", a "version" above 2, "kind":"profile", and the profile's settings beside
-- them. The text is written here and not by the game's serialiser: it is the same on every
-- client, and it is what the harness reads. Lists (1..n) become arrays, every other table an
-- object with its keys in order.

local ESCAPES = { ['"'] = '\\"', ["\\"] = "\\\\", ["\n"] = "\\n", ["\r"] = "\\r", ["\t"] = "\\t" }

local function Escape(char)
    return ESCAPES[char] or ("\\u%04x"):format(char:byte())
end

local function Encode(value, out)
    local kind = type(value)
    if kind == "table" then
        if #value > 0 then
            out[#out + 1] = "["
            for i = 1, #value do
                if i > 1 then out[#out + 1] = "," end
                Encode(value[i], out)
            end
            out[#out + 1] = "]"
        else
            local keys = {}
            for key in pairs(value) do
                if type(key) ~= "string" then error("the Baganator profile has a key that is no text") end
                keys[#keys + 1] = key
            end
            table.sort(keys)
            out[#out + 1] = "{"
            for i, key in ipairs(keys) do
                if i > 1 then out[#out + 1] = "," end
                Encode(key, out)
                out[#out + 1] = ":"
                Encode(value[key], out)
            end
            out[#out + 1] = "}"
        end
    elseif kind == "string" then
        out[#out + 1] = '"' .. value:gsub('[%c"\\]', Escape) .. '"'
    elseif kind == "number" then
        out[#out + 1] = ("%.14g"):format(value)
    elseif kind == "boolean" then
        out[#out + 1] = value and "true" or "false"
    else
        error("the Baganator profile holds a " .. kind)
    end
end

-- The bundled profile as the text ImportString takes.
function B.Text()
    local export = {}
    for key, value in pairs(Bundle() or {}) do export[key] = value end
    export.addon, export.version, export.kind = "Baganator", 3, "profile"
    local out = {}
    Encode(export, out)
    return table.concat(out)
end

------------------------------------------------------------------------------------------------
-- Apply, restore, the welcome window

-- True while Baganator's welcome window is on the screen.
local function WelcomeOpen()
    local frame = Baganator_WelcomeFrame
    if type(frame) ~= "table" or type(frame.IsShown) ~= "function" then return false end
    local ok, shown = pcall(frame.IsShown, frame)
    return ok and shown and true or false
end

-- Puts this character on the profile. Returns "imported" (made, or made again, and switched to
-- live), "pointed" (the profile was there: the character's pointer, and a reload wanted),
-- "failed" (Baganator did not take the import: nothing is recorded), or nil when there was
-- nothing to do.
function B.Apply(state, force)
    local found, api = Find()
    if not found then return nil end
    local name = Name()
    local have, on = Stored() ~= nil, On()
    local account, mine = Ledger(true), Ledger(false)

    -- (for a character on a profile of the player's own: a bundled profile that changes is an
    -- update that is waiting for it, and /lt reconcile imports it again, as /lt addons would)
    local bundle = ns.Signature(Bundle())
    local waiting = ns:Reconciling() and ns:Missed(KEY, false)["bg.on"]
    local verdict = mine:Judge(mine:How(force), "bg.on", on, true)
    if verdict == "keep" then
        mine:Settle("bg.on", "keep", true, bundle) -- the player has moved the character to another profile
        return nil
    end
    if waiting then force = true end
    -- A profile of that name that LittleTurtle has no note of having made. On a first run
    -- (Core\Setup.lua) it is the player's own, or what an earlier install left behind: the
    -- bundled one is imported over it, also when the character is on it already, and the whole
    -- profile is saved first (the account's backup, "bg.replaced"), so that the switch puts it
    -- back. On an account an earlier version set up, and for a second character, it is not
    -- imported over.
    local takeover = have and account:Value("bg.profile") == nil and ns:FirstRun(true)
    if on and not force and not takeover then
        mine:Settle("bg.on", "same", true, bundle)
        return nil
    end

    -- The profile the character is on, saved once.
    if type(state.backup) ~= "table" then state.backup = {} end
    local store, made = state.backup, false
    if not on and store["bg.profile"] == nil then
        local previous = BAGANATOR_CURRENT_PROFILE
        store["bg.profile"] = { was = type(previous) == "string" and previous or nil }
        made = true
    end

    if have and not force and not takeover then
        -- Not imported over: it is the player's, or another character's by now.
        BAGANATOR_CURRENT_PROFILE = name
        ns.reloadNeeded = true
        mine:Settle("bg.on", "set", true, bundle)
        return "pointed"
    end
    local replaced = false
    if takeover then
        local saved = ns.db.account
        if type(saved.addons) ~= "table" then saved.addons = {} end
        if saved.addons["bg.replaced"] == nil then
            saved.addons["bg.replaced"] = { was = Copy(Stored()) }
            replaced = true
        end
    end

    local behind = WelcomeOpen()
    local okText, text = pcall(B.Text)
    local clean = okText and (pcall(api.ImportString, text, name)) or false
    -- Baganator's word is not taken for it: the profile has to be there, with the character on
    -- it. An import that raised an error and still got that far has switched Baganator's saved
    -- data, and a reload finishes it; one that raised an error on a character that was on the
    -- profile already can't be told from one that did nothing.
    if not On() or (not clean and on) then
        if made then store["bg.profile"] = nil end
        if replaced then
            ns.db.account.addons["bg.replaced"] = nil
            if next(ns.db.account.addons) == nil then ns.db.account.addons = nil end
        end
        return "failed"
    end
    if not clean then ns.reloadNeeded = true end
    account:Settle("bg.profile", "set", Bundle())
    account:Settle("bg.welcome", behind and "set" or "drop", true)
    mine:Settle("bg.on", "set", true, bundle)
    return "imported"
end

-- Points a character that is still on the profile back at the one it was on. Returns why not,
-- when Baganator is not loaded: the backup then stays.
function B.Restore(state)
    local store = type(state.backup) == "table" and state.backup or nil
    local entry = store and store["bg.profile"]
    local config = BAGANATOR_CONFIG
    local there = Loaded() and type(config) == "table" and type(config.Profiles) == "table"
    -- The profile a first run imported over (see Apply) comes back whole, once, from whichever
    -- character switches the feature off first. Baganator keeps working with the table it has
    -- until the next load, so this shows after a reload, like the pointer below.
    local account = ns.db.account
    local replaced = nil
    if type(account.addons) == "table" then replaced = account.addons["bg.replaced"] end
    if replaced ~= nil then
        if not there or not Name() then return "it is not loaded" end
        if type(replaced) == "table" and type(replaced.was) == "table" then
            config.Profiles[Name()] = Copy(replaced.was)
            ns.reloadNeeded = true
        end
        account.addons["bg.replaced"] = nil
    end
    if entry == nil then return nil end -- it was not moved by LittleTurtle
    if not there then return "it is not loaded" end
    if On() then
        local previous = type(entry) == "table" and entry.was or nil
        if type(previous) ~= "string" or type(config.Profiles[previous]) ~= "table" then previous = FALLBACK end
        BAGANATOR_CURRENT_PROFILE = previous
        ns.reloadNeeded = true
    end
    store["bg.profile"] = nil
    Ledger(false):Settle("bg.on", "drop")
    return nil
end

local function Same(a, b)
    if type(a) ~= "table" or type(b) ~= "table" then return a == b end
    for key, value in pairs(a) do
        if not Same(value, b[key]) then return false end
    end
    for key in pairs(b) do
        if a[key] == nil then return false end
    end
    return true
end

-- The look after an import behind Baganator's welcome window (see the header), at the next
-- load. Baganator's settings are a plain table then and no bag window is built yet, so the two
-- values are simply what it starts with. Called at both early moments; the first that finds
-- Baganator's settings looks, and the mark goes.
function B.Early()
    if ns:Ours(KEY, true)["bg.welcome"] == nil then return end
    local bundle = Bundle()
    if not Loaded() or type(BAGANATOR_CONFIG) ~= "table" or not Name() or not bundle then return end
    local profile = Stored()
    if profile then
        local picked, untouched = false, true
        local view = {}
        for _, key in ipairs(VIEWS) do
            view[key] = true
            if profile[key] ~= bundle[key] then picked = true end
        end
        for key, value in pairs(bundle) do
            if not view[key] and not Same(profile[key], value) then untouched = false end
        end
        if picked and untouched then
            for _, key in ipairs(VIEWS) do profile[key] = bundle[key] end
        end
    end
    ns:Ledger(KEY, true):Settle("bg.welcome", "drop")
end

------------------------------------------------------------------------------------------------
-- For the feature's surroundings and its help page

-- "bg" while Baganator is there to be set up: the pass looks at the feature again when it comes
-- or goes.
function B.Around()
    return Find() and "bg" or nil
end

-- Where the part stands on this character, for the help page:
--   "absent"   Baganator is not loaded: nothing is said
--   "unknown"  it is, but not what this file needs
--   "new"      the feature is not applied here: what it would do
--   "ours"     the character is on the profile; the second value is true while Baganator's
--              welcome window was open when the profile was made, in this session
--   "theirs"   LittleTurtle put it there and the player has moved it since
--   "undone"   it should be on the profile and is not: the import did not go through
function B.State(applied)
    local found, why = Find()
    if not found then return why end
    if not applied then return "new" end
    if On() then return "ours", ns:Ours(KEY, true)["bg.welcome"] ~= nil end
    if ns:Kept(KEY, false)["bg.on"] or ns:Ours(KEY, false)["bg.on"] ~= nil then return "theirs" end
    return "undone"
end
