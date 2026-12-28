-- LittleTurtle setup feature: the other addons' first-time questions are answered for the player,
-- Forever Fishing keeps the other sounds audible while fishing, and Questie's tracker gets the
-- text sizes of the game's own tracker and no play buttons. What the answers are is in
-- OtherAddonsData.lua (the owner's decisions, 2026-12-01); how each addon asks, and where that
-- was read in its source, is in docs\notes\first-run-windows.md.
--
-- A new player was met by a row of windows from the addons LittleTurtle installs: OneForAll's
-- setup, Questie's objective chooser, QuestieTrace's consent, Spoken's welcome, two questions on
-- OpenMap's map. This feature writes the answer into each addon's saved settings before the
-- addon decides whether to ask. The "a newer version is available" notices are left alone.
-- Baganator gets a profile (the owner, 2026-12-02: "i do want pre-set baganator"); that part is
-- Modules\OtherAddonsBaganator.lua (ns.bags), called from here, and its welcome window still
-- opens once on a new install.
-- Questie gets one too (the owner's list of the same day: "create LittleTurtle profile and
-- switch to it"): Modules\OtherAddonsQuestie.lua (ns.questieSetup), called from here. With it,
-- the prompts for Questie's tracker below ("q.tracker", "q.play") find nothing to set: their
-- values are the profile's. They are still here for what the v3 betas wrote, which they put
-- back when the feature is switched off, and for a Questie whose settings have no profiles.
-- Spoken's settings from that list are prompts like the others ("spoken.questPlayback" to
-- "spoken.subtitle").
--
-- Every question or setting is a "prompt" below. Each names the moment it has to be answered at:
--   "loaded"  LittleTurtle's ADDON_LOADED: the addon decides in its PLAYER_LOGIN handler
--   "login"   PLAYER_LOGIN: it decides later than that (Questie at the end of its start-up,
--             Spoken when the world has loaded; Questie's tracker is first drawn during that
--             start-up)
--   "pass"    the normal pass after login (Core\Setup.lua): Forever Fishing, whose settings are
--             only built at its own login and would be wiped if written earlier
-- The first two are the feature's `early` (Core\Setup.lua); the pass runs every prompt again, so
-- that switching the feature on in the middle of a session answers what is still open.
--
-- The rules, for every thing a prompt writes:
--   On a first run, everything (the owner, 2026-12-02: "on first run of littleturtle we
--   definitely should trample the other addon's settings with our own since the users may have
--   already installed some of the addons we're including"). While ns:FirstRun says so
--   (Core\Setup.lua: an account, or a character, that this version set up first, and /lt
--   defaults), a thing LittleTurtle has no record of is saved and set whatever it holds, also
--   a question the player had answered and a setting off its addon's default. One that holds
--   LittleTurtle's value already is written down as LittleTurtle's (nothing is saved for it),
--   so that a hand change after the first run is told apart and left. Not written even then
--   (a thing's `hold`): the sharing exception (ns.keepEarlierNo: OpenMap's sharing after the
--   player's "no", QuestieTrace's consent once answered), OneForAll's window while it is not
--   due, and a value of another kind than LittleTurtle's (a later version of the addon).
--   Otherwise (an account that v1, v2 or a v3 beta set up), only while it is open. A question
--   is open while the addon's own flag says it was not answered; a setting while LittleTurtle
--   has not set it and it is on the addon's default (Forever Fishing's levels: while none is
--   saved). What the player, or an earlier install, answered is left, and nothing is recorded
--   for it.
--   Recorded first. What the thing held goes into the backup (first write wins, nil included):
--   LittleTurtleDB.account.addons[id] = { was = ... } for what the account shares, the
--   character's record (backup[id]) for Spoken's invitation, which Spoken keeps per profile.
--   What LittleTurtle wrote goes into the feature's ledger ("ofa.welcomeSeen", "q.iconTheme",
--   "om.friendsShare", "ff.Sound_MusicVolume", ...), like every other feature's.
--   Changed by the player since: left, and remembered as theirs.
--   Switched off: a thing gets back what it held, but only where it still holds what
--   LittleTurtle wrote. The keys of one answer go back together or not at all.
--   /lt addons sets the settings again (the sound levels, Spoken's invitation and its four
--   settings, the notices, the values of Questie's profile), also over the player's own. A
--   question the player answered is never answered again, and subtitles the player has dragged
--   are not moved. /lt defaults does both (Core\Setup.lua), but for the sharing exception.
--
-- Nothing here may break another addon, or raise an error because one changed: every table is
-- looked at before it is used, every prompt runs in an error trap, and a prompt whose addon,
-- table or function is not there does nothing and says so on the help page.
local _, ns = ...

local KEY = "addons"
local NEWS_QUIET = 10 -- seconds after login in which OneForAll's news do not open (it asks for them after 6)

local M = ns:NewModule("OtherAddons", {
    title = "Other addons' setup", -- until 2026-12-01 "Other addons"; the key, the module and /lt addons keep their names
    desc = "Answers the other addons' first-time questions for you. OpenMap then shares where you are with guild and friends. Off: they are as you had them before.",
    defaultEnabled = true,
})

local function InCombat()
    return InCombatLockdown and InCombatLockdown()
end

local function AddOnLoaded(name)
    if not (C_AddOns and C_AddOns.IsAddOnLoaded) then return true end -- can't ask: its globals decide
    local ok, loaded = pcall(C_AddOns.IsAddOnLoaded, name)
    return not ok or loaded == true
end

-- A game setting as text, or nil when this client has none of that name.
local function GetVar(name)
    local getter = (C_CVar and C_CVar.GetCVar) or GetCVar
    if not getter then return nil end
    local ok, value = pcall(getter, name)
    if ok and value ~= nil then return tostring(value) end
end

local function SetVar(name, value)
    local setter = (C_CVar and C_CVar.SetCVar) or SetCVar
    if not setter then return false end
    local ok, result = pcall(setter, name, value)
    return ok and result ~= false
end

-- What the data file says for one addon, read each time: a later version says something else.
local function Data(group)
    local data = ns.otherAddons
    local lines = type(data) == "table" and data[group]
    return type(lines) == "table" and lines or {}
end

-- A line of the data file as a thing's target: whether there is such a line, and its value.
local function Line(group, name)
    local value = Data(group)[name]
    return value ~= nil, value
end

-- True while the data file has anything for the addon.
local function Has(group)
    return next(Data(group)) ~= nil
end

-- An addon that could not be told about a change shows it after a reload; the help window then
-- offers one.
local function WantReload()
    ns.reloadNeeded = true
end

------------------------------------------------------------------------------------------------
-- OneForAll: its setup window, and its news
--
-- The setup window opens 4 seconds after login while OneForAllDB.welcomeSeen is not the id of
-- the current window; OneForAll.WelcomeDue() says whether it is due. Marked as seen with that
-- id, and checked with its own function: if a later OneForAll has another window, the write is
-- taken back and the window shows itself.
--
-- The news ("Noteworthy changes") have no setting. At its PLAYER_LOGIN OneForAll hands
-- OneForAll.ShowNews to a 6 second timer when there are news the player has not seen. So while
-- the feature is on, that function is replaced at every load by one that does nothing, and put
-- back NEWS_QUIET seconds after login: the timer finds the quiet one, and /ofa news, which
-- looks the function up when it is typed, finds OneForAll's own again. Nothing of OneForAll's
-- is saved or changed by this, so the news are simply waiting when the feature is switched off.

local function OneForAllSaved()
    if type(OneForAllDB) == "table" and type(OneForAll) == "table" then return OneForAllDB end
end

local function WelcomeDue()
    local ok, due = pcall(OneForAll.WelcomeDue)
    return ok and due == true
end

local news -- this session's stand-in for OneForAll.ShowNews: { original, quiet, stand }

local function QuietNews()
    if news or Data("oneForAll").quietNews ~= true then return end
    local addon = OneForAll
    if type(addon) ~= "table" or type(addon.ShowNews) ~= "function" then return end
    local original = addon.ShowNews
    local wrap = { original = original, quiet = true }
    wrap.stand = function(...)
        if wrap.quiet then return end -- asked for by OneForAll itself, after login
        return original(...)
    end
    news = wrap
    addon.ShowNews = wrap.stand
end

-- Ends the quiet time. OneForAll's own function is put back where the stand-in still is; where
-- another addon has put its own on top, the stand-in stays and passes every call on.
local function LoudNews()
    if not (news and news.quiet) then return end
    news.quiet = false
    local addon = OneForAll
    if type(addon) == "table" and addon.ShowNews == news.stand then addon.ShowNews = news.original end
end

------------------------------------------------------------------------------------------------
-- Questie: its objective chooser
--
-- "Welcome to Questie" is shown at the end of Questie's start-up (which begins at PLAYER_LOGIN
-- and runs over many frames) while Questie.db.global.tutorialObjectiveTypeChosen is false and
-- the game has the setting questPOI. The "Blizzard Objectives" button sets the icon theme,
-- switches Questie's own objective icons off and the game's objectives on, and redraws
-- (QuestieOptionsUtils.ExecuteTheme(nil, "blizzard")). Written at PLAYER_LOGIN, Questie reads all
-- of it as it starts and nothing has to be redrawn. Written once Questie has started (the
-- feature switched on in the middle of a session), its own function does the redrawing. Written
-- while it is still starting, half of Questie would have read the old values: that waits for
-- the next login.

-- Questie's settings: the account's and the one profile every character shares. Before
-- Questie's own ADDON_LOADED its db is a placeholder without these.
local function QuestieSaved()
    local questie = Questie
    if type(questie) ~= "table" then return nil, "absent" end
    local db = questie.db
    local global, profile = type(db) == "table" and db.global, type(db) == "table" and db.profile
    if type(global) ~= "table" or type(profile) ~= "table" then return nil, "unknown" end
    return { global = global, profile = profile }
end

local function LegacyQuestieSaved()
    if not ns.questieSetup.Available() then return QuestieSaved() end
end

local function QuestieModule(name)
    local loader = QuestieLoader
    if type(loader) ~= "table" or type(loader.ImportModule) ~= "function" then return nil end
    local ok, module = pcall(loader.ImportModule, loader, name)
    return ok and type(module) == "table" and module or nil
end

-- Questie's own way of applying an icon theme, which is not a public function. False when it
-- could not be run: the change then shows after a reload.
local function QuestieTheme(theme)
    local utils = QuestieModule("QuestieOptionsUtils")
    if not utils or type(utils.ExecuteTheme) ~= "function" then return false end
    return (pcall(utils.ExecuteTheme, nil, theme))
end

-- Its own way of drawing every quest mark again, for values that were put back.
local function QuestieRedraw()
    local quest = QuestieModule("QuestieQuest")
    if not quest or type(quest.SmoothReset) ~= "function" then return false end
    return (pcall(quest.SmoothReset, quest))
end

------------------------------------------------------------------------------------------------
-- Questie: its tracker
--
-- Questie's tracker replaces the game's. It already uses the game's typeface and shadow; only
-- the sizes differ. The owner (2026-12-01): "font size/style wise can we make the sizing more
-- like the default tracker?", and of the play button Questie puts before each quest title
-- while Spoken is loaded: "yeah i want that spoken button on the quests gone". And, after
-- trying that in game, of its width: "it's too wide or the text doesn't wrap soon enough".
-- And then: "width looks good! lets make the height similar too". So seven values of
-- Questie's one profile are set (OtherAddonsData.lua): four sizes, the play buttons, and how
-- wide and how tall the tracker may get. Nothing else of the tracker is.
--
-- They are settings, not answers. Each is LittleTurtle's to set while it is on Questie's own
-- default and LittleTurtle has not set it before; a value the player chose is left. The
-- tracker is first drawn during Questie's start-up, which begins at PLAYER_LOGIN and runs over
-- many frames: written at PLAYER_LOGIN, the values are simply what it draws with. Written
-- later, Questie is told through the function its own sliders call, QuestieTracker:Update().
-- That is not called while Questie is still starting or in combat (it would do nothing), and
-- it may be missing or fail: the values are read at Questie's next redraw anyway, so nothing
-- is said and no reload is asked for.

local function QuestieTrackerRedraw()
    if type(Questie) ~= "table" or Questie.started ~= true or InCombat() then return end
    local tracker = QuestieModule("QuestieTracker")
    if tracker and type(tracker.Update) == "function" then pcall(tracker.Update, tracker) end
end

-- One value of Questie's profile that the tracker draws with. `default` is Questie's own
-- (QuestieOptionsDefaults.lua, 12.16.0 and 12.17.0).
local function TrackerThing(name, default)
    return { id = "qtk." .. name,
        read = function(found) return found.profile[name] end,
        write = function(found, value) found.profile[name] = value end,
        target = function(found)
            if found.profile[name] == nil then return false end -- a Questie without the setting
            return Line("questieTracker", name)
        end,
        open = function(_, live, claimed) return not claimed and live == default end }
end

------------------------------------------------------------------------------------------------
-- OpenMap: its two questions on the map, and its news
--
-- One table of settings for the account (OpenMapDB.worldmap). "Choose your map" is asked the
-- first time the map opens on a new install: presetAsked is nil until OpenMap's PLAYER_LOGIN,
-- which makes it false on a new install (its module's `fresh`) and true on any other. "Share
-- where you are" is asked 0.2 seconds after a map opening while neither shareAsked nor
-- friendsShare is set. Its sender looks at friendsShare every 2 seconds, so the value alone
-- starts and stops the sharing. After an update it says so in chat and pulses its button while
-- newsSeen is a version other than its newest notes'.

local function OpenMapSaved()
    local saved = OpenMapDB
    local db = type(saved) == "table" and saved.worldmap
    if type(db) == "table" and AddOnLoaded("OpenMap") then return db end
end

local function OpenMapModule()
    local addon = OpenMap
    if type(addon) ~= "table" or type(addon.GetModule) ~= "function" then return nil end
    local ok, module = pcall(addon.GetModule, addon, "worldmap")
    return ok and type(module) == "table" and module or nil
end

-- The version of OpenMap's newest notes, as it writes it into newsSeen.
local function OpenMapNewest()
    local addon = OpenMap
    local log = type(addon) == "table" and addon.MapChangelog
    local first = type(log) == "table" and log[1]
    local version = type(first) == "table" and first.version
    if type(version) == "string" and version ~= "" then return version end
end

------------------------------------------------------------------------------------------------
-- Spoken: its welcome, and its invitation in chat
--
-- Spoken's settings are reached through the environment its files run in (the global
-- SpokenEnv): SpokenEnv.Addon.db, an AceDB object made at its own ADDON_LOADED. The welcome is
-- decided at the first PLAYER_ENTERING_WORLD (global.Welcomed, one for the account); the
-- invitation is read 10 seconds after that (profile.Contribute.HideFeedback, in the profile in
-- use, which is the character's own unless the player chose a shared one).

local function SpokenSaved()
    local env = SpokenEnv
    if type(env) ~= "table" then return nil, "absent" end
    local addon = rawget(env, "Addon")
    local db = type(addon) == "table" and addon.db
    if type(db) ~= "table" or type(db.global) ~= "table" or type(db.profile) ~= "table" then return nil, "unknown" end
    return db
end

-- Two windows Spoken opens by itself since 3.17.0 (2026-12-26), each until a mark in a table of
-- its own under db.global (the account's: Spoken's move to full character names, also 3.17.0,
-- copies profiles and leaves global alone).
--   global.SuggestedOptions.barks   "NPC Greetings in Spoken's Voices", asked once, 4 seconds after
--                                   login or after a voice pack that has them (UI/Welcome.lua,
--                                   OptionOffer; Spoken_Quests/Barks.lua). The mark only says that
--                                   it was asked: the greetings are the profile's Audio.Barks in
--                                   Spoken Quests, off by default, and are not touched
--   global.SlowReload.hide          the warning about large voice packs, after two slow reloads in
--                                   a row (SlowReload.lua). The mark is its "Don't Show Again"
-- Spoken makes both tables when it first needs them, so a missing one is no sign of an older
-- Spoken. Its own part (a table in its environment) is: a Spoken before 3.17.0 has none, and
-- nothing is written for it. The table keeps what else Spoken has in it.
local function SpokenWindow(prompt, part, group, name, line)
    local function Marks(global)
        return type(global[group]) == "table" and global[group] or nil
    end
    local function Read(global)
        local marks = Marks(global)
        return marks and marks[name] and true or nil
    end
    prompt.addon, prompt.at, prompt.shared = "Spoken", "login", true
    prompt.find = function()
        -- (settings that can't be read are the welcome's "not in this version": said once there)
        local db = SpokenSaved()
        if not db or type(rawget(SpokenEnv, part)) ~= "table" then return nil, "absent" end
        if db.global[group] ~= nil and not Marks(db.global) then return nil, "absent" end
        return db.global
    end
    prompt.open = function(global) return not Read(global) end
    prompt.things = {
        { id = "spoken." .. line,
          read = Read,
          write = function(global, value)
              if value and not Marks(global) then global[group] = {} end
              local marks = Marks(global)
              if marks then marks[name] = value end
          end,
          target = function() return Line("spoken", line) end },
    }
    return prompt
end

-- Spoken's settings from the owner's list of 2026-12-02 (spokenPlayback in the data file):
--   quest lines read once per account    Spoken Quests' own settings object (the global
--                                        VoiceOver, its Addon.db.global): the account's
--   the story panel beside the map, places found before, books that stop when closed
--                                        its modules' tables in Spoken's profile
--                                        (profile.Modules.Places and .Readables), which are
--                                        only there while those modules are loaded
--   the narrator's lock                  profile.Frame.LockFrame
--   where the subtitles sit              global.Layout.Subtitle = { top, x }: the account's
-- The profile is the character's own unless the player chose a shared one, so those are set per
-- character, like the invitation. All are written at PLAYER_LOGIN: Spoken and its modules made
-- their tables when they loaded, and its frames are built later. Where Spoken has a setter of
-- its own it is called as well (not public functions: in an error trap, and a setter that
-- fails leaves the setting as it was).

-- One of its modules' tables in the profile in use; nil and why when it is not there.
local function SpokenModule(name)
    local db, why = SpokenSaved()
    if not db then return nil, why end
    local modules = db.profile.Modules
    local settings = type(modules) == "table" and modules[name]
    if type(settings) == "table" then return settings end
    return nil, "absent"
end

-- One of those settings. `default` is Spoken's own; it is LittleTurtle's to set while it is
-- on that (or nothing is saved for it) and LittleTurtle has not set it before. `apply(value)`
-- is Spoken's own setter for it, where it has one.
local function SpokenSetting(name, default, apply)
    return { id = "spoken." .. name,
        read = function(settings) return settings[name] end,
        write = function(settings, value)
            if apply and apply(value) == false then return false end
            settings[name] = value
        end,
        target = function() return Line("spokenPlayback", name) end,
        open = function(_, live, claimed) return not claimed and (live == nil or live == default) end }
end

------------------------------------------------------------------------------------------------
-- Forever Fishing: the other sounds while fishing
--
-- While its fishing bar is open, Forever Fishing sets music, ambience and dialogue to the level
-- saved in ForeverFishingDB.soundFocusVolumes[<the game's variable>] (0 to 1), or to nothing
-- when none is saved. It reads the levels each time the bar opens, so saving one is all it
-- takes. Its settings are built at its own PLAYER_LOGIN, and a table that exists before that
-- looks like an old save and is reset: nothing is written before the pass, and only into a
-- table that its login has been through (uiSchemaVersion). The same reset empties the levels
-- whenever its author changes the settings' format: a level that is gone is written again.
--
-- The level is the data file's, or the player's own where that is lower, so that nobody's music
-- gets louder while fishing. While Forever Fishing's own mix is in force the game's variables
-- hold its values, not the player's: then its record of what to put back (soundRestore, `old`)
-- is used, and where that does not have the channel, the level waits for the next login.

local function ForeverFishingSaved()
    local addon = ForeverFishing
    if type(addon) ~= "table" then return nil, "absent" end
    local db = addon.db
    if type(db) ~= "table" or db ~= ForeverFishingDB or type(db.uiSchemaVersion) ~= "number" then return nil, "unknown" end
    return db
end

-- True while Forever Fishing has changed a sound variable and not put it back.
local function FishingMix(db)
    local record = db.soundRestore
    if type(record) == "table" and next(record) ~= nil then return true end
    local addon = ForeverFishing
    return type(addon) == "table" and addon.soundFocusSession and true or false
end

function ns:IsFishingMixActive()
    local db = ForeverFishingSaved()
    return db ~= nil and FishingMix(db)
end

local function Level(value)
    value = tonumber(value)
    if value and value >= 0 and value <= 1 then return value end
end

-- The player's own level of a channel, 0 to 1; nil when it can't be told right now.
local function PlayerLevel(db, name)
    if FishingMix(db) then
        local record = db.soundRestore
        local entry = type(record) == "table" and record[name]
        return type(entry) == "table" and Level(entry.old) or nil
    end
    return Level(GetVar(name))
end

-- What a channel gets: the data file's level, or the player's own where that is lower, in
-- whole percent and never rounded up.
local function FishingLevel(db, name)
    local wanted = Level(Data("foreverFishing").level)
    if not wanted then return false end
    local own = PlayerLevel(db, name)
    if not own then return true, nil end
    return true, math.floor(math.min(wanted, own) * 100 + 0.0001) / 100
end

local function FishingChannels()
    local channels = Data("foreverFishing").channels
    return type(channels) == "table" and channels or {}
end

------------------------------------------------------------------------------------------------
-- The prompts
--
-- A prompt:
--   key, addon, label, said   its name in the surroundings, the addon as players are told of
--                             it, what the help page calls it, and how the page says it was
--                             answered
--   at                        "loaded", "login" or "pass", see the header
--   shared                    true for what the account shares, false for the character's
--   find()                    the addon's table, or nil and "absent" (not installed) or
--                             "unknown" (installed, but what the prompt needs is not there)
--   open(found)               true while the question is unanswered
--   things                    what is written (a list, or a function that returns one):
--       id                    its name in the ledger and in the backup
--       read(found)           what it holds now
--       write(found, value)   sets it; false when that failed
--       target(found)         whether the data file has a line for it, and the value it gets
--                             (nil when that can't be worked out right now)
--       open(found, live, claimed)  for a setting: true while it is LittleTurtle's to set
--       hold(found, live)     true while it is not to be written although this is a first run
--                             or /lt defaults (see the rules above)
--   setting                   not a question: /lt addons sets it again over the player's own
--   together                  its things are one answer: put back together or not at all
--   quiet                     housekeeping at every load: not said in chat
--   can(found, moment, plan)  false while it can't be written now: it waits for the next login
--   check(found)              false when the addon did not take the answer: the write is undone
--   after(found, moment)      tells the addon (moment "restore": the values were put back)
--   shown(where)              the state the help page shows for it (see StateOf)

local PROMPTS = {
    {
        key = "ofa.welcome", addon = "OneForAll", label = "OneForAll's setup window", said = "setup window skipped",
        at = "loaded", shared = true,
        find = function()
            local db = OneForAllSaved()
            if not db then return nil, "absent" end
            if type(OneForAll.WelcomeDue) ~= "function" then return nil, "unknown" end
            return db
        end,
        open = function() return WelcomeDue() end,
        check = function() return not WelcomeDue() end,
        things = {
            { id = "ofa.welcomeSeen",
              read = function(db) return db.welcomeSeen end,
              write = function(db, value) db.welcomeSeen = value end,
              target = function() return Line("oneForAll", "welcomeSeen") end,
              -- (a window that is not due has nothing to answer: another id there is OneForAll's
              -- own note of a window the player saw, and writing ours would make it due again)
              hold = function() return not WelcomeDue() end },
        },
    },
    {
        -- (nothing is written for this one: see QuietNews)
        key = "ofa.news", addon = "OneForAll", label = "OneForAll's news popup", said = "news popup off",
        at = "loaded", shared = true, quiet = true, things = {},
        find = function()
            if not OneForAllSaved() or Data("oneForAll").quietNews ~= true then return nil, "absent" end
            if not news and type(OneForAll.ShowNews) ~= "function" then return nil, "unknown" end
            return true
        end,
        shown = function() return "ours" end,
    },
    {
        key = "questie", addon = "Questie", label = "Questie's objective question",
        said = function() return ns.questieSetup.Available() and "Blizzard and Questie objectives" or "Blizzard objectives" end,
        at = "login", shared = true, together = true,
        find = QuestieSaved,
        -- (Questie only asks on a client that has the game's own quest objectives)
        open = function(found) return not found.global.tutorialObjectiveTypeChosen and GetVar("questPOI") ~= nil end,
        can = function(_, moment, plan)
            if moment == "pass" and Questie.started ~= true then return false end -- still starting
            for _, step in ipairs(plan) do
                -- a game setting is not changed in combat
                if step.thing.id == "q.questPOI" and step.verdict == "set" and InCombat() then return false end
            end
            return true
        end,
        after = function(found, moment)
            if Questie.started ~= true then return end -- it reads these as it starts
            local told
            if moment == "restore" or ns.questieSetup.Available() then
                told = QuestieRedraw()
            else
                told = QuestieTheme(found.profile.iconTheme)
            end
            if not told then WantReload() end
        end,
        things = {
            { id = "q.chosen",
              read = function(found) return found.global.tutorialObjectiveTypeChosen and true or false end,
              write = function(found, value) found.global.tutorialObjectiveTypeChosen = value end,
              target = function() return Has("questie"), true end },
            { id = "q.iconTheme",
              read = function(found) return found.profile.iconTheme end,
              write = function(found, value) found.profile.iconTheme = value end,
              -- (with Questie's profile the profile has this value: no line here any more,
              -- and what a beta wrote into the player's profile goes back)
              target = function()
                  if ns.questieSetup.Available() then return false end
                  return Line("questie", "iconTheme")
              end },
            { id = "q.enableObjectives",
              read = function(found) return found.profile.enableObjectives ~= false end,
              write = function(found, value) found.profile.enableObjectives = value end,
              target = function()
                  if ns.questieSetup.Available() then return false end
                  return Line("questie", "enableObjectives")
              end },
            { id = "q.questPOI",
              read = function() return GetVar("questPOI") end,
              write = function(_, value) return SetVar("questPOI", value) end,
              target = function() return Line("questie", "questPOI") end },
        },
    },
    {
        -- Questie 12.22.0 (2026-12-22, Modules/Journey/JourneyHints.lua): a bubble that says the
        -- Journey has been rebuilt, at Questie's minimap button at the end of its start-up, or at
        -- its Journey button when the world map opens (where the minimap button is not on the
        -- screen: in the turtle's bar, say). It comes back until it is clicked away or the Journey
        -- was opened: global.journeyHintsSeen.entry, one for the account. Only that first hint is
        -- marked as seen. The ones after it point at things inside the Journey, and only show
        -- there. A Questie before 12.22.0 has no such table: nothing to hide.
        key = "q.journey", addon = "Questie", label = "Questie's Journey bubble", said = "Journey bubble skipped",
        at = "login", shared = true,
        find = function()
            -- (settings that can't be read are the chooser's "not in this version": said once there)
            local found = QuestieSaved()
            local seen = found and found.global.journeyHintsSeen
            if type(seen) ~= "table" then return nil, "absent" end
            return seen
        end,
        open = function(seen) return not seen.entry end,
        things = {
            { id = "q.journeyEntry",
              read = function(seen) return seen.entry and true or false end,
              write = function(seen, value)
                  -- (a bubble that is up already: Questie's own way of ending it, which has to come
                  -- before the mark. Not a public function; without it the bubble stays until clicked)
                  if value and Questie.started == true then
                      local hints = QuestieModule("JourneyHints")
                      if hints and type(hints.Acknowledge) == "function" then pcall(hints.Acknowledge, "entry") end
                  end
                  seen.entry = value or nil
              end,
              target = function() return Line("questie", "journeyHint") end },
        },
    },
    {
        key = "q.tracker", addon = "Questie", label = "Questie's tracker text", said = "tracker text sized like the game's",
        at = "login", shared = true, setting = true,
        find = LegacyQuestieSaved,
        after = QuestieTrackerRedraw,
        things = {
            TrackerThing("trackerFontSizeQuest", 10),
            TrackerThing("trackerFontSizeObjective", 10),
            TrackerThing("trackerFontSizeHeader", 12),
            TrackerThing("trackerQuestPadding", 4),
            -- (how wide the tracker may get before a line wraps, as a share of the screen width)
            TrackerThing("trackerWidthRatio", 0.20),
            -- (how tall it may get before it scrolls, as a share of the screen height)
            TrackerThing("trackerHeightRatio", 0.50),
        },
    },
    {
        key = "q.play", addon = "Questie", label = "Questie's play buttons", said = "no play buttons",
        at = "login", shared = true, setting = true,
        find = LegacyQuestieSaved,
        after = QuestieTrackerRedraw,
        things = { TrackerThing("trackerShowPlayButtons", true) },
    },
    {
        -- QuestieTrace asks in its PLAYER_LOGIN handler while its consent is nil. Its saved
        -- table is the global QuestieTrace, which does not exist on a new install; the handler
        -- keeps the consent of a table it finds (EnsureSavedVariables in its QuestieTrace.lua).
        key = "trace", addon = "QuestieTrace", label = "QuestieTrace's question", said = "no data collection",
        at = "loaded", shared = true,
        find = function()
            -- (QuestieTraceCore is its code's own table: there once its files have run)
            if type(QuestieTraceCore) ~= "table" or not AddOnLoaded("QuestieTrace") then return nil, "absent" end
            return true
        end,
        open = function()
            local saved = QuestieTrace
            local settings = type(saved) == "table" and saved.settings
            return not (type(settings) == "table" and settings.dataCollectionConsent ~= nil)
        end,
        things = {
            { id = "qt.consent",
              read = function()
                  local saved = QuestieTrace
                  local settings = type(saved) == "table" and saved.settings
                  if type(settings) == "table" then return settings.dataCollectionConsent end
              end,
              write = function(_, value)
                  if type(QuestieTrace) ~= "table" then
                      if value == nil then return end
                      QuestieTrace = {}
                  end
                  if type(QuestieTrace.settings) ~= "table" then
                      if value == nil then return end
                      QuestieTrace.settings = {}
                  end
                  QuestieTrace.settings.dataCollectionConsent = value
              end,
              target = function() return Line("questieTrace", "consent") end,
              -- (the sharing exception: an answer the player gave is theirs, also a "yes")
              hold = function(_, live) return ns.keepEarlierNo and live ~= nil end },
        },
    },
    {
        key = "om.preset", addon = "OpenMap", label = "OpenMap's map question", said = "its own map style",
        at = "loaded", shared = true,
        find = function()
            local db = OpenMapSaved()
            if not db then return nil, "absent" end
            return db
        end,
        open = function(db)
            if db.presetAsked == false then return true end
            local module = OpenMapModule()
            return db.presetAsked == nil and module ~= nil and module.fresh == true
        end,
        things = {
            { id = "om.presetAsked",
              -- (on a new install it is nil until OpenMap's login makes it false: "not asked
              -- yet" is what it stands for, and what it gets back)
              read = function(db)
                  if db.presetAsked == nil then
                      local module = OpenMapModule()
                      if module and module.fresh == true then return false end
                  end
                  return db.presetAsked
              end,
              write = function(db, value) db.presetAsked = value end,
              target = function() return Line("openMap", "presetAsked") end,
              -- (nothing there, and not known to be a new install: OpenMap decides at its login)
              hold = function(_, live) return live == nil end },
        },
    },
    {
        key = "om.share", addon = "OpenMap", label = "OpenMap's sharing question", said = "sharing on",
        at = "loaded", shared = true, together = true,
        find = function()
            local db = OpenMapSaved()
            if not db then return nil, "absent" end
            if db.friendsShare == nil then return nil, "unknown" end -- a version without sharing
            return db
        end,
        open = function(db) return not db.shareAsked and not db.friendsShare end,
        things = {
            { id = "om.friendsShare",
              read = function(db) return db.friendsShare end,
              write = function(db, value) db.friendsShare = value end,
              target = function() return Line("openMap", "friendsShare") end,
              -- (the sharing exception: OpenMap has asked, and the player is not sharing)
              hold = function(db) return ns.keepEarlierNo and db.shareAsked and not db.friendsShare end },
            { id = "om.shareAsked",
              read = function(db) return db.shareAsked end,
              write = function(db, value) db.shareAsked = value end,
              target = function() return Data("openMap").friendsShare ~= nil, true end },
        },
    },
    {
        key = "om.news", addon = "OpenMap", label = "OpenMap's what's new", said = "what's new quiet",
        at = "loaded", shared = true, setting = true, quiet = true,
        find = function()
            local db = OpenMapSaved()
            if not db or Data("openMap").quietNews ~= true then return nil, "absent" end
            if db.newsSeen == nil or not OpenMapNewest() then return nil, "unknown" end
            return db
        end,
        -- (with nothing to tell right now it is kept quiet all the same)
        shown = function(where) return where == "own" and "ours" or where end,
        things = {
            { id = "om.newsSeen",
              read = function(db) return db.newsSeen end,
              write = function(db, value) db.newsSeen = value end,
              target = function() return true, OpenMapNewest() end,
              -- (false is a new install: OpenMap sets the version itself and says nothing)
              open = function(_, live) return live ~= false end,
              hold = function(_, live) return live == false end },
        },
    },
    {
        key = "spoken.welcome", addon = "Spoken", label = "Spoken's welcome", said = "welcome skipped",
        at = "login", shared = true,
        find = SpokenSaved,
        open = function(db) return not db.global.Welcomed end,
        things = {
            { id = "spoken.Welcomed",
              read = function(db) return db.global.Welcomed end,
              write = function(db, value) db.global.Welcomed = value end,
              target = function() return Line("spoken", "welcomed") end },
        },
    },
    {
        key = "spoken.feedback", addon = "Spoken", label = "Spoken's feedback invitation", said = "feedback invitation hidden",
        at = "login", shared = false, setting = true,
        find = function()
            local db, why = SpokenSaved()
            if not db then return nil, why end
            if type(db.profile.Contribute) ~= "table" then return nil, "unknown" end
            return db.profile.Contribute
        end,
        things = {
            { id = "spoken.HideFeedback",
              read = function(contribute) return contribute.HideFeedback and true or false end,
              write = function(contribute, value) contribute.HideFeedback = value end,
              target = function() return Line("spoken", "hideFeedback") end,
              open = function(_, live, claimed) return not claimed and live == false end },
        },
    },
    {
        -- Spoken 3.15.0 (2026-12-17, PackUpdates.lua): a line in chat when someone in the guild,
        -- the party or the raid has a newer version of a voice pack, unless
        -- profile.Contribute.HidePackUpdates ("Hide Voice Pack Update Notices" on its Contribute
        -- page). Read each time the line would be printed, in the profile in use. A Spoken before
        -- 3.15.0 has no such line and no such setting (its defaults lack the key): nothing to hide.
        key = "spoken.packUpdates", addon = "Spoken", label = "Spoken's voice pack notices", said = "voice pack notices hidden",
        at = "login", shared = false, setting = true,
        find = function()
            local db, why = SpokenSaved()
            if not db then return nil, why end
            -- (no Contribute table at all is the invitation's "not in this version": said once there)
            local contribute = db.profile.Contribute
            if type(contribute) ~= "table" or contribute.HidePackUpdates == nil then return nil, "absent" end
            return contribute
        end,
        things = {
            { id = "spoken.HidePackUpdates",
              read = function(contribute) return contribute.HidePackUpdates and true or false end,
              write = function(contribute, value) contribute.HidePackUpdates = value end,
              target = function() return Line("spoken", "hidePackUpdates") end,
              open = function(_, live, claimed) return not claimed and live == false end },
        },
    },
    SpokenWindow({ key = "spoken.greeting", label = "Spoken's greeting question", said = "greeting question skipped" },
        "OptionOffer", "SuggestedOptions", "barks", "greetingAsked"),
    SpokenWindow({ key = "spoken.slowReload", label = "Spoken's slow reload warning", said = "slow reload warning hidden" },
        "SlowReload", "SlowReload", "hide", "hideSlowReload"),
    {
        -- Shortest Path fills in its defaults at its own ADDON_LOADED and decides at its
        -- PLAYER_LOGIN whether to say what is new.
        key = "sp.news", addon = "Shortest Path", label = "Shortest Path's what's new", said = "what's new off",
        at = "loaded", shared = true, setting = true,
        find = function()
            local db = ShortestPathForeverDB
            if type(db) ~= "table" or not AddOnLoaded("ShortestPathForever") then return nil, "absent" end
            if db.whatsNew == nil then return nil, "unknown" end -- a version without the setting
            return db
        end,
        things = {
            { id = "sp.whatsNew",
              read = function(db) return db.whatsNew end,
              write = function(db, value) db.whatsNew = value end,
              target = function() return Line("shortestPath", "whatsNew") end,
              open = function(_, live, claimed) return not claimed and live == true end },
        },
    },
    {
        key = "spoken.questPlayback", addon = "Spoken", label = "Spoken quest playback",
        at = "login", setting = true, shared = true,
        find = function()
            local addon = type(VoiceOver) == "table" and VoiceOver.Addon
            local db = type(addon) == "table" and addon.db
            if type(db) == "table" and type(db.global) == "table" then return db.global end
            return nil, "absent"
        end,
        things = { SpokenSetting("SkipHeardQuestLines", nil, function(value)
            local addon = VoiceOver.Addon
            if type(addon.SetSkipsHeardQuestLines) == "function" then
                return pcall(addon.SetSkipsHeardQuestLines, addon, value == true)
            end
        end) },
    },
    {
        key = "spoken.places", addon = "Spoken", label = "Spoken places",
        at = "login", setting = true,
        find = function() return SpokenModule("Places") end,
        things = {
            SpokenSetting("showMapPanel", true, function(value)
                local places = type(SpokenEnv) == "table" and rawget(SpokenEnv, "SpokenPlaces") or SpokenPlaces
                if type(places) == "table" and type(places.SetMapPanelShown) == "function" then
                    return pcall(places.SetMapPanelShown, places, value)
                end
            end),
            SpokenSetting("autoplayExplored", true),
        },
    },
    {
        key = "spoken.readables", addon = "Spoken", label = "Spoken book playback",
        at = "login", setting = true,
        find = function() return SpokenModule("Readables") end,
        things = { SpokenSetting("stopOnClose", false) },
    },
    {
        key = "spoken.lock", addon = "Spoken", label = "Spoken narrator lock",
        at = "login", setting = true,
        find = function()
            local db, why = SpokenSaved()
            if db and type(db.profile.Frame) == "table" then return db.profile.Frame end
            return nil, why or "absent"
        end,
        things = { SpokenSetting("LockFrame", false) },
    },
    {
        key = "spoken.subtitle", addon = "Spoken", label = "Spoken subtitles", said = "subtitles just above the cast bar",
        at = "login", shared = true,
        find = function()
            local db, why = SpokenSaved()
            if db and type(SpokenEnv.Subtitle) == "table" then return db.global end
            return nil, why or "absent"
        end,
        things = {
            { id = "spoken.Subtitle",
              read = function(global) return type(global.Layout) == "table" and global.Layout.Subtitle or nil end,
              write = function(global, value)
                  if type(global.Layout) ~= "table" then global.Layout = {} end
                  global.Layout.Subtitle = value and { top = value.top, x = value.x } or nil
              end,
              target = function() return Line("spokenPlayback", "Subtitle") end,
              open = function(_, live, claimed) return live == nil and not claimed end },
        },
        after = function()
            local subtitle = SpokenEnv and SpokenEnv.Subtitle
            if subtitle and subtitle.frame and type(subtitle.Place) == "function" then pcall(subtitle.Place, subtitle) end
        end,
    },
    {
        key = "ff", addon = "Forever Fishing", label = "Forever Fishing's sound levels",
        at = "pass", shared = true, setting = true,
        find = ForeverFishingSaved,
        -- "other sounds at 20% while fishing, not muted", or each channel where they differ
        said = function(db)
            local levels, same = {}, true
            for i, name in ipairs(FishingChannels()) do
                local saved = type(db.soundFocusVolumes) == "table" and Level(db.soundFocusVolumes[name])
                if not saved then
                    local _, target = FishingLevel(db, name)
                    saved = target or Level(Data("foreverFishing").level) or 0
                end
                levels[i] = math.floor(saved * 100 + 0.5)
                if levels[i] ~= levels[1] then same = false end
            end
            if same then return ("other sounds at %d%% while fishing, not muted"):format(levels[1] or 0) end
            local words = {}
            for i, name in ipairs(FishingChannels()) do
                words[i] = ("%s %d%%"):format((name:match("^Sound_(%a-)Volume$") or name):lower():gsub("^dialog$", "dialogue"), levels[i])
            end
            return table.concat(words, ", ") .. " while fishing"
        end,
        -- One thing per channel of the data file, and one for each that an earlier version set
        -- and this one no longer names: those are given back.
        things = function()
            local things, listed = {}, {}
            local function Thing(name, wanted)
                listed["ff." .. name] = true
                things[#things + 1] = { id = "ff." .. name,
                    read = function(db)
                        return type(db.soundFocusVolumes) == "table" and Level(db.soundFocusVolumes[name]) or nil
                    end,
                    write = function(db, value)
                        if type(db.soundFocusVolumes) ~= "table" then
                            if value == nil then return end
                            db.soundFocusVolumes = {}
                        end
                        db.soundFocusVolumes[name] = value
                        if next(db.soundFocusVolumes) == nil then db.soundFocusVolumes = nil end
                    end,
                    target = function(db)
                        if not wanted then return false end
                        return FishingLevel(db, name)
                    end,
                    -- (no level saved: its default, which mutes, or its reset of the settings)
                    open = function(_, live) return live == nil end,
                    derived = true } -- (its target follows the player's own sound levels)
            end
            for _, name in ipairs(FishingChannels()) do
                if type(name) == "string" and not listed["ff." .. name] then Thing(name, true) end
            end
            local store = ns.db.account.addons
            for _, known in ipairs({ type(store) == "table" and store or {}, ns:Ours(KEY, true), ns:Kept(KEY, true) }) do
                for id in pairs(known) do
                    local name = type(id) == "string" and id:match("^ff%.(.+)$")
                    if name and not listed[id] then Thing(name, false) end
                end
            end
            table.sort(things, function(a, b) return a.id < b.id end)
            return things
        end,
    },
}

local ADDONS = { "OneForAll", "Questie", "QuestieTrace", "OpenMap", "Spoken", "Shortest Path", "Forever Fishing", "Baganator" } -- the order of the help page

------------------------------------------------------------------------------------------------
-- Judging and answering

local fresh = {}  -- fresh[prompt key] = { ids = { [id] = value }, early = true }: answered in this session
local broken = {} -- broken[prompt key] = true: it raised an error, or its addon did not take the answer

local function Things(prompt)
    if type(prompt.things) == "function" then return prompt.things() end
    return prompt.things
end

-- Two values of a setting are the same; numbers within half a thousandth (a sound level that
-- went through the game's variables and came back).
local function Same(a, b)
    if type(a) == "number" and type(b) == "number" then return math.abs(a - b) < 0.0005 end
    if type(a) == "table" and type(b) == "table" then return ns.Fingerprint(a) == ns.Fingerprint(b) end
    return a == b
end

-- What LittleTurtle set and what the player has taken over, for the account or the character,
-- to read. (The account's are read before the character is known.)
local function View(shared)
    return ns:Ours(KEY, shared), ns:Kept(KEY, shared)
end

-- The backup: for the account, or in this character's record. `create` makes it (for the
-- character, the record too: see ns:EarlyState).
local function Store(shared, create, state)
    if shared then
        local account = ns.db.account
        if create and type(account.addons) ~= "table" then account.addons = {} end
        return type(account.addons) == "table" and account.addons or nil
    end
    state = state or ns:FeatureState(KEY) or (create and ns:EarlyState(KEY)) or nil
    if not state then return nil end
    if type(state.backup) ~= "table" then
        if not create then return nil end
        state.backup = {}
    end
    return state.backup
end

local function Tidy()
    local account = ns.db.account
    if type(account.addons) == "table" and next(account.addons) == nil then account.addons = nil end
end

-- The feature's ledger (Core\Setup.lua). The character's needs its record, which the pass has
-- not made yet at PLAYER_LOGIN.
local function Ledger(shared)
    if not shared and not ns:FeatureState(KEY) then ns:EarlyState(KEY) end
    return ns:Ledger(KEY, shared)
end

-- What is to be done with each thing of a prompt. Nothing is written by this. Returns a list of
-- { thing, live, target, verdict }:
--   "set"      write the target: the question is open, or the setting is LittleTurtle's to
--              set, or it still holds what LittleTurtle wrote and the data file says another
--              value by now, or the player asked for the settings again (`force`)
--   "same"     it holds the target, and LittleTurtle has written it before
--   "keep"     LittleTurtle wrote it and the player changed it since: left
--   "own"      answered or set before LittleTurtle got to it: left, and nothing recorded
--   "wait"     what to write can't be worked out right now
--   "release"  the data file no longer has a line for it, and LittleTurtle had written it
--   "none"     the data file has no line for it
local function Judge(prompt, found, ours, theirs, store, force)
    local plan = {}
    local open = prompt.open ~= nil and prompt.open(found) and true or false
    -- The first run (Core\Setup.lua): a thing LittleTurtle has no record of is set whatever it
    -- holds, and one that has the answer already is written down as LittleTurtle's, so that a
    -- later hand change is told apart. /lt defaults (`redo`) also sets what the player changed
    -- after LittleTurtle. Not where the thing holds back (`hold`: the sharing exception, and
    -- what is no choice of the player's).
    local first = ns:FirstRun(prompt.shared and true or false)
    local redo = force and ns:Redoing()
    local waiting = ns:Reconciling() and ns:Missed(KEY, prompt.shared and true or false) or {}
    for _, thing in ipairs(Things(prompt)) do
        local id = thing.id
        local live = thing.read(found)
        local wanted, target = thing.target(found)
        local mine = ours[id]
        local claimed = mine ~= nil or theirs[id] ~= nil or store[id] ~= nil
        local held = thing.hold ~= nil and thing.hold(found, live) and true or false
        -- (a value of another kind than the one LittleTurtle writes is a later version of the
        -- addon: never written over just because this is a first run)
        local alike = live == nil or type(live) == type(target)
        local verdict
        if not wanted then
            verdict = claimed and "release" or "none"
        elseif target == nil then
            verdict = "wait"
        elseif Same(live, target) then
            verdict = (claimed or first) and "same" or "own"
        elseif held then
            verdict = claimed and "keep" or "own"
        elseif open or (thing.open ~= nil and thing.open(found, live, claimed)) or (force and prompt.setting) or (redo and alike) then
            verdict = "set"
        elseif mine ~= nil and Same(ns.Fingerprint(live), mine) then
            verdict = "set"
        elseif claimed then
            -- (/lt reconcile takes LittleTurtle's value where an update is waiting for it)
            verdict = (waiting[id] and alike) and "set" or "keep"
        elseif first and alike then
            verdict = "set"
        else
            verdict = "own"
        end
        plan[#plan + 1] = { thing = thing, live = live, target = target, verdict = verdict, held = held }
    end
    return plan
end

-- Answers one prompt: judges its things, writes what is to be written (what it held saved
-- first), and writes down in the ledger how each was left. Returns "answered" when something
-- was written, "later" when it has to wait for the next login, "failed" when the addon did not
-- take it (everything this call wrote is then undone), the reason when the addon is not there,
-- and nil when there was nothing to do.
local function Answer(prompt, moment, force, state)
    local found, why = prompt.find()
    if not found then return why or "absent" end
    local shared = prompt.shared
    local ours, theirs = View(shared)
    local plan = Judge(prompt, found, ours, theirs, Store(shared, false, state) or {}, force)

    local writes, notes = false, false
    for _, step in ipairs(plan) do
        local verdict, mine = step.verdict, ours[step.thing.id]
        if verdict == "set" or verdict == "release" then
            writes = true
        elseif verdict == "keep" and (mine ~= nil or (not step.thing.derived and ns:Passed(KEY, shared, step.thing.id, step.target))) then
            notes = true -- newly the player's, or LittleTurtle has another value for it than last time
        elseif verdict == "same" and (mine == nil or not Same(mine, ns.Fingerprint(step.target))) then
            notes = true -- LittleTurtle's again
        end
    end
    if not (writes or notes) then return nil end
    if writes and prompt.can and not prompt.can(found, moment, plan) then return "later" end

    local ledger = Ledger(shared)
    local store = Store(shared, true, state)
    local done, made, failed = {}, {}, false
    for _, step in ipairs(plan) do
        if step.verdict == "set" then
            local id = step.thing.id
            if store[id] == nil then
                store[id] = { was = step.live } -- first write wins
                made[id] = true
            end
            done[#done + 1] = step
            if step.thing.write(found, step.target) == false then failed = true break end
        end
    end
    if not failed and #done > 0 and prompt.check and not prompt.check(found) then failed = true end
    if failed then
        for _, step in ipairs(done) do step.thing.write(found, step.live) end
        for id in pairs(made) do store[id] = nil end
        Tidy()
        return "failed"
    end

    -- What the data file no longer names goes back to what it was, if it is still as
    -- LittleTurtle left it; the things of one answer together or not at all.
    local function Untouched(step)
        local mine = ours[step.thing.id]
        return store[step.thing.id] ~= nil and mine ~= nil and Same(ns.Fingerprint(step.live), mine)
    end
    local together = true
    for _, step in ipairs(plan) do
        if step.verdict == "release" and prompt.together and not Untouched(step) then together = false end
    end

    local changed = #done > 0
    for _, step in ipairs(plan) do
        local id, verdict = step.thing.id, step.verdict
        if verdict == "set" or verdict == "same" then
            ledger:Settle(id, verdict, step.target)
        elseif verdict == "keep" then
            -- (with the value it was judged against, so that an update that is waiting for it
            -- is noticed; not for a value that is worked out from the player's own, the
            -- fishing levels)
            if step.thing.derived then ledger:Settle(id, "keep") else ledger:Settle(id, "keep", step.target) end
        elseif verdict == "release" then
            if together and Untouched(step) then
                step.thing.write(found, store[id].was)
                ledger:Settle(id, "back")
                changed = true
            else
                ledger:Settle(id, "drop")
            end
            store[id] = nil
        end
    end
    Tidy()
    if changed and prompt.after then prompt.after(found, moment) end
    if #done == 0 then return nil end

    if not prompt.quiet then
        local told = fresh[prompt.key]
        if not told or told.told then
            told = { ids = {}, early = moment ~= "pass" }
            fresh[prompt.key] = told
        end
        for _, step in ipairs(done) do told.ids[step.thing.id] = step.target end
    end
    return "answered"
end

-- Answers a prompt with its errors trapped: an addon that has changed makes its prompt do
-- nothing, and never raises an error at login.
local function Run(prompt, moment, force, state)
    local ok, result = pcall(Answer, prompt, moment, force, state)
    if not ok then
        broken[prompt.key] = true
        ns:Debug("Other addons:", prompt.key, tostring(result))
        return "failed"
    end
    if result == "failed" then broken[prompt.key] = true end
    return result
end

-- Where a prompt stands, without writing anything; the second value is what `find` gave.
--   "absent"   its addon is not installed
--   "unknown"  the addon is there, but not what the prompt needs
--   "open"     it would be answered now
--   "later"    it waits: what to write can't be worked out right now
--   "ours"     answered by LittleTurtle, and still so
--   "theirs"   answered by LittleTurtle and changed by the player since
--   "own"      answered before LittleTurtle got to it
local function StateOf(prompt, state)
    local ok, where, found = pcall(function()
        local found, why = prompt.find()
        if not found then return why or "absent" end
        if broken[prompt.key] then return "unknown", found end
        local ours, theirs = View(prompt.shared)
        local plan = Judge(prompt, found, ours, theirs, Store(prompt.shared, false, state) or {}, false)
        local has = {}
        for _, step in ipairs(plan) do
            has[step.verdict] = true
            -- (a thing that was held back, the sharing exception say, is not "answered by
            -- LittleTurtle" because the flag beside it holds LittleTurtle's value)
            if step.held and step.verdict == "own" then has.spared = true end
        end
        local where = has.keep and "theirs" or has.set and "open" or has.wait and "later" or (has.same and not has.spared) and "ours" or "own"
        if prompt.shown then where = prompt.shown(where) end
        return where, found
    end)
    if not ok then return "unknown" end
    return where, found
end

------------------------------------------------------------------------------------------------
-- The feature

-- The early phase (Core\Setup.lua): before the other addons decide what to show.
function M:Early(moment)
    if moment == "loaded" then QuietNews() end
    for _, prompt in ipairs(PROMPTS) do
        if prompt.at == moment then Run(prompt, moment) end
    end
    if moment == "login" then
        if news and news.quiet then
            if C_Timer and C_Timer.After then C_Timer.After(NEWS_QUIET, LoudNews) else LoudNews() end
        end
        -- What is set for the account is put back by the character's record being there when
        -- the feature is switched off, so there has to be one from now on.
        if Store(true) then ns:EarlyState(KEY) end
    end
    pcall(ns.bags.Early) -- Baganator's two view types, once, after its welcome window
end

-- "a", "a and b", "a, b and c"
local function Join(words)
    if #words < 2 then return words[1] or "nothing" end
    return table.concat(words, ", ", 1, #words - 1) .. " and " .. words[#words]
end

-- Questie's profile can only be switched once Questie has started, which is well after the
-- pass on a new install (it builds its database first). An apply that found it still starting
-- leaves the profile for later (ns.questieSetup.Waiting) and this looks every QUESTIE_WAIT
-- seconds, for QUESTIE_TRIES tries. The feature's surroundings say "starting" for as long, so
-- the look that finds Questie started brings the feature up to date like any other change
-- around it; a session that ends before that is picked up by the next login the same way.
-- That second look is not said in chat when this session's apply already said something of the
-- feature: one line per login.
local QUESTIE_WAIT, QUESTIE_TRIES = 2, 300
local questieWaiting, questieChecks, spoken = false, 0, false
local function WatchQuestie()
    if questieWaiting or questieChecks >= QUESTIE_TRIES or not C_Timer or not C_Timer.After then return end
    questieWaiting, questieChecks = true, questieChecks + 1
    C_Timer.After(QUESTIE_WAIT, function()
        questieWaiting = false
        if not M.enabled or not ns.questieSetup.Waiting() then return end
        if not ns.questieSetup.Ready() then return WatchQuestie() end
        local summary = { updated = {}, failed = {}, kept = 0 }
        local did = ns:SyncFeature(M.feature, nil, summary)
        if did == "update" and #summary.updated > 0 and not spoken then
            spoken = true
            M:Print("Questie is on its LittleTurtle profile now. /lt help shows the details.")
        elseif not spoken and ns:TellWaiting() then
            -- (an update that is waiting in Questie's profile; where this session has said a
            -- line of the feature already, it is said at the next login instead)
            spoken = true
        end
    end)
end

function M:Apply(state, force)
    for _, prompt in ipairs(PROMPTS) do Run(prompt, "pass", force, state) end
    -- Baganator's profile (Modules\OtherAddonsBaganator.lua): "imported", "pointed" or nothing
    local okBags, bags = pcall(ns.bags.Apply, state, force)
    if not okBags then ns:Debug("Other addons: Baganator", tostring(bags)) end
    bags = okBags and (bags == "imported" or bags == "pointed") and bags or nil
    local profileChanged, profileIssue = ns.questieSetup.Apply(state, force)
    if ns.questieSetup.Waiting() then WatchQuestie() end

    -- What this session answered and has not said yet, by addon. What was answered before the
    -- pass is counted for it here, so that a pass that brings the feature up to date says so.
    local names, seen, sharing = {}, {}, false
    for _, prompt in ipairs(PROMPTS) do
        local told = fresh[prompt.key]
        if told and not told.told then
            told.told = true
            if not seen[prompt.addon] then
                seen[prompt.addon] = true
                names[#names + 1] = prompt.addon
            end
            if told.ids["om.friendsShare"] == true then sharing = true end
            if told.early then
                local ledger = Ledger(prompt.shared)
                for id, value in pairs(told.ids) do
                    if ledger:Value(id) == ns.Fingerprint(value) then ledger:Settle(id, "set", value) end
                end
            end
        end
    end
    if bags then names[#names + 1] = "Baganator" end
    if profileChanged and not seen.Questie then names[#names + 1] = "Questie" end
    if #names == 0 then return true, nil, profileIssue end
    spoken = true
    local message = ("set up for you: %s."):format(Join(names))
    if bags == "pointed" then message = message .. " Baganator shows its bags that way after a /reload." end
    if sharing then
        message = message .. " OpenMap now shares where you are with your guild and friends; /lt help says how to switch that off."
    end
    return true, message, profileIssue
end

-- Puts back what the feature wrote, where the thing still holds it. Returns false and why when
-- an addon whose things are waiting to go back is not loaded: its backup then stays.
function M:Restore(state)
    LoudNews()
    local stuck = {}
    local profileRestored, profileIssue = ns.questieSetup.Restore(state)
    if not profileRestored then stuck[#stuck + 1] = profileIssue end
    for _, prompt in ipairs(PROMPTS) do
        local ok, why = pcall(function()
            local shared = prompt.shared
            local store = Store(shared, false, state)
            if not store then return end
            local things, any = Things(prompt), false
            for _, thing in ipairs(things) do
                if store[thing.id] ~= nil then any = true end
            end
            if not any then return end
            local found = (prompt.key == "q.tracker" or prompt.key == "q.play") and QuestieSaved() or prompt.find()
            if not found then return "it is not loaded" end

            local ours, theirs = View(shared)
            local steps, all = {}, true
            for _, thing in ipairs(things) do
                local entry = store[thing.id]
                if entry ~= nil then
                    local live, mine = thing.read(found), ours[thing.id]
                    local _, target = thing.target(found)
                    -- still what LittleTurtle wrote: as the ledger has it, or, for a thing the
                    -- player had changed and has changed back, the value the data file names
                    local still = (mine ~= nil and Same(ns.Fingerprint(live), mine))
                        or (mine == nil and theirs[thing.id] and target ~= nil and Same(live, target))
                    if not still then all = false end
                    steps[#steps + 1] = { thing = thing, entry = entry, still = still and true or false }
                end
            end
            local ledger, changed = Ledger(shared), false
            for _, step in ipairs(steps) do
                if step.still and (all or not prompt.together) then
                    if step.thing.write(found, step.entry.was) == false then return "the game did not take it" end
                    changed = true
                end
                store[step.thing.id] = nil
                ledger:Settle(step.thing.id, "drop")
            end
            if changed and prompt.after then prompt.after(found, "restore") end
        end)
        if not ok or why then
            stuck[#stuck + 1] = ("%s (%s)"):format(prompt.label, ok and why or "an error")
        end
    end
    local okBags, whyBags = pcall(ns.bags.Restore, state)
    if not okBags or whyBags then
        stuck[#stuck + 1] = ("Baganator's profile (%s)"):format(okBags and whyBags or "an error")
    end
    fresh, broken = {}, {}
    Tidy()
    if #stuck > 0 then
        return false, "these could not be set back: " .. table.concat(stuck, ", ")
    end
    ns:Forget(KEY) -- the account's answers are no longer LittleTurtle's
    return true, "the other addons have back what LittleTurtle had answered for you."
end

-- What the feature works with that can come and go: which prompts find their addon, and for
-- Forever Fishing whether a level is waiting to be written and whether its own mix is in force
-- (a level that could not be worked out for that is written at the next login that finds it
-- released). The pass after login looks at the feature again when this is not what it was.
function M:Surroundings()
    local around = {}
    -- Questie's profile: "starting" while an apply of this session is waiting for Questie to
    -- start (see WatchQuestie). Not at every login: Questie is still starting at every pass.
    if ns.questieSetup.Available() then
        local waiting = ns.questieSetup.Waiting() and not ns.questieSetup.Ready()
        around[#around + 1] = waiting and "questie-profiles:starting" or "questie-profiles"
    end
    for _, prompt in ipairs(PROMPTS) do
        local ok, found = pcall(prompt.find)
        if ok and found then
            local token = prompt.key
            if prompt.key == "ff" then
                local okThings, things = pcall(Things, prompt)
                for _, thing in ipairs(okThings and things or {}) do
                    local okRead, live = pcall(thing.read, found)
                    if okRead and live == nil and thing.target(found) then token = "ff:unset" break end
                end
                if token == "ff:unset" then
                    local okMix, mix = pcall(FishingMix, found)
                    if okMix and mix then token = token .. ":mix" end
                end
            end
            around[#around + 1] = token
        end
    end
    local okBags, bags = pcall(ns.bags.Around)
    if okBags and bags then around[#around + 1] = bags end
    return table.concat(around, " ")
end

-- Its page in the help window (how the pages are written: Core\IntroWindow.lua): what was
-- answered, addon by addon; that OpenMap shares the player's position, and where to switch
-- that off; what is left to the player; then what could not be set, what waits, and what the
-- player has changed since. What each answer writes is in the README.
function M:Describe(state)
    local applied = state ~= nil and state.status == "applied" and self.enabled
    local phrases, unset, later, own, ownSeen, spared = {}, {}, {}, {}, {}, {}
    local shares = false
    for _, prompt in ipairs(PROMPTS) do
        local where, found = StateOf(prompt, state)
        -- Applied, something still open was not answerable now: it follows. Otherwise it is
        -- what the feature answers when it is switched on.
        local waits = where == "later" or (where == "open" and applied)
        if where == "ours" or ((where == "open" or where == "later") and not applied) then
            local said = prompt.said
            if type(said) == "function" then
                local ok, words = pcall(said, found)
                said = ok and words or nil
            end
            if said then
                phrases[prompt.addon] = phrases[prompt.addon] or {}
                table.insert(phrases[prompt.addon], said)
            end
        elseif waits then
            later[#later + 1] = prompt.label
        elseif where == "unknown" then
            unset[#unset + 1] = prompt.label .. ": not in this version of it."
        elseif where == "theirs" and not ownSeen[prompt.addon] then
            ownSeen[prompt.addon] = true
            own[#own + 1] = prompt.addon
        end
        if prompt.key == "om.share" and (where == "open" or where == "later") then shares = "then" end
        -- The sharing exception (ns.keepEarlierNo, Core\Setup.lua), where the first run would
        -- have set it otherwise: said in one line.
        if where == "own" and ns.keepEarlierNo and ns:FirstRun(true) then
            local okHeld, held = pcall(function()
                if prompt.key == "om.share" then return found.shareAsked and not found.friendsShare and "Location sharing: left off, as you had it" end
                if prompt.key == "trace" then
                    local settings = type(QuestieTrace) == "table" and QuestieTrace.settings
                    return type(settings) == "table" and settings.dataCollectionConsent == true and "QuestieTrace: left on, as you had it"
                end
            end)
            if okHeld and held then spared[#spared + 1] = held end
        end
    end
    -- Baganator's profile (Modules\OtherAddonsBaganator.lua)
    local okBags, bags, welcome = pcall(ns.bags.State, applied)
    if not okBags then bags = "unknown" end
    if bags == "ours" or bags == "new" then
        phrases.Baganator = { "categories, sorted when opened" }
    elseif bags == "unknown" then
        unset[#unset + 1] = "Baganator's bags: not in this version of it."
    elseif bags == "undone" then
        unset[#unset + 1] = "Baganator's bags: /lt addons tries again."
    elseif bags == "theirs" then
        own[#own + 1] = "Baganator"
    end
    local map = OpenMapSaved()
    local okShare, sharing = pcall(function() return map ~= nil and map.friendsShare == true end)
    if okShare and sharing then shares = "now" end

    -- Questie's profile (Modules\OtherAddonsQuestie.lua): said while the character is on it, and
    -- while this session is still waiting for Questie to start.
    local okProfile, profile = pcall(function()
        return ns.questieSetup.OnProfile() and "its LittleTurtle profile"
            or ns.questieSetup.Waiting() and "its LittleTurtle profile once it has started" or nil
    end)
    if applied and okProfile and profile then
        phrases.Questie = phrases.Questie or {}
        table.insert(phrases.Questie, profile)
    end
    local lines = { applied and "Set for you in the other addons, so they don't ask:" or "Sets these in the other addons, so they don't ask:" }
    for _, addon in ipairs(ADDONS) do
        if phrases[addon] then lines[#lines + 1] = ("- %s: %s"):format(addon, table.concat(phrases[addon], ", ")) end
    end
    if #lines == 1 then
        lines[2] = applied and "- Nothing was waiting for an answer." or "- Nothing is waiting for an answer."
    end
    local blocks = { table.concat(lines, "\n") }

    -- The one answer that sends something to other players: said in full, with the way out.
    if shares then
        blocks[#blocks + 1] = (shares == "now" and "OpenMap shares" or "With this on, OpenMap shares")
            .. " your position, class and level with your guild and with friends who use OpenMap.\n"
            .. "- Switch it off: OpenMap's menu > More > Sharing > \"Share where you are\"."
    end
    if welcome then
        -- (its welcome window was open when the profile was made: a view picked in it holds
        -- for this session)
        blocks[#blocks + 1] = "Left to you:\n- Baganator's welcome window: close it. A view picked there lasts until your next login."
    end
    blocks[#blocks + 1] = ns.Listed("Not set:", unset)
    blocks[#blocks + 1] = ns.Listed("Follows at your next login:", later)
    local left = {}
    if #own > 0 then left[1] = "Your changes in " .. Join(own) .. "." end
    for _, line in ipairs(spared) do left[#left + 1] = line end
    blocks[#blocks + 1] = ns.Listed("Left as you have it:", left)
    return table.concat(blocks, "\n\n")
end

ns:RegisterFeature({
    key = KEY, order = 6,
    module = M,
    title = M.title,
    help = "answer the other addons' first-time questions that are still open, and set their settings again",
    revision = 1,
    -- (Baganator's bundled profile with it: a character on a profile of its own is told when
    -- that one changes, Core\Setup.lua, "Updates that were missed")
    targets = function() return ns.otherAddons, ns.baganatorProfile end,
    baseline = function() return {} end, -- the release v2 had no such feature: it set none of this
    surroundings = function() return M:Surroundings() end,
    early = function(moment) M:Early(moment) end,
    apply = function(state, force) return M:Apply(state, force) end,
    restore = function(state) return M:Restore(state) end,
    describe = function(state) return M:Describe(state) end,
    reconciles = function(missed)
        if missed["qp.active"] or missed["bg.on"] then return "puts this character on LittleTurtle's profile, with its new values" end
    end,
})
