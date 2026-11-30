# LittleTurtle

World of Warcraft: Forever addon. CurseForge listing name: "LittleTurtle Forever" (project ID 1841425). Folder and in-game name stay `LittleTurtle`. Owner: colsephiroth. Licence: MIT.

This file is the handoff from the chat session that built the first version (2026-11-29). Read it before changing anything.

## Purpose

A better out-of-the-box experience for WoW: Forever, shared with friends through CurseForge: they install this one addon, the CurseForge app pulls in the dependencies, and it sets each character up on its first login, saving what was there before.

Tests for any new feature or dependency:

1. Would a new player be better off with this on from the first login?
2. Does it look and feel Blizzard-native?

## Rules the owner has set

- **Blizzard-native look.** No reskins (no ElvUI, EllesmereUI, Bartender, Plater-style replacements). Use the game's standard frame templates, fonts and buttons.
- **On by default, always reversible** (the owner's decision, 2026-11-30). It replaces the earlier "nothing silent" rule, under which nothing was applied until the player clicked Apply selected in a setup window. The owner's words: "rather than having a setup page let's just make sure we save off whatever was there before where applicable and just enable everything by default", and "rather than the setup window that opens, we have a help/intro window (open with /help or in the options page) that explains what has been setup". What follows from it:
  - The four setup features (Edit Mode layout, keybindings, game settings with action bars 2 and 3, OneForAll profile) are on by default and apply themselves once per character, shortly after its first login, out of combat.
  - Before a feature changes anything it saves what was there, once. A later apply never overwrites that backup: otherwise "before" would become LittleTurtle's own setup.
  - Each feature's module switch is the feature. Off puts the saved state back and drops the backup; on takes a fresh backup and applies.
  - Applied once. Nothing is set again at later logins, so what the player changes by hand stays. `/lt layout`, `/lt keybinds`, `/lt settings` and `/lt oneforall` are "apply this again now".
  - One exception, approved by the owner on 2026-11-30 and kept: while the keybinding feature is on, the Keybinds module re-points the "extra bar" keys at the bar the character's class uses (pet, stance or totem) at each login, with override bindings that are never saved. A key can hold only one binding, and this is what lets one set of keys work on every character. Switching the feature off clears them.
  - A failure is recorded and shown, never retried by itself, and never stops the other features.
  - The help window is `/lt help` and a button on the options page. `/help` is the game's own command and is not registered.
- **No duplication.** Do not reimplement what a dependency already does. The first example module (auto-sell and repair) was removed for this reason.
- **No release without the owner's say-so.** Pushing a `v*` tag publishes to CurseForge. Do not tag unprompted.
- Minimap button does not toggle anything; toggles live in the options panel.

## Status: NOT yet verified in the live client

Everything passes the stubbed harness in `tests/`. Almost nothing has been confirmed in game. The owner's AddOns copy had stale files until the very end of the first session, so earlier in-game observations do not count; the one thing seen since is how the action bar keys sit on screen (below). The on-by-default flow (2026-11-30) has only ever run in the harness. First job in the new session: have the owner restart the client (files were added and renamed, so `/reload` is not enough), log in on a character, read chat and the help window, switch each step off and on in the options, and fix what breaks.

Least certain parts, most likely to need fixes:

- `Core/Setup.lua` (new 2026-11-30, harness only):
  - **Auto-apply timing at login.** The pass runs 3 seconds after the first `PLAYER_ENTERING_WORLD`, or at `PLAYER_REGEN_ENABLED` when that moment is in combat. Whether bindings, CVars, the action bar settings and Edit Mode all take changes that early, and from a timer rather than a click, is untested. For Edit Mode it also waits, up to 10 more seconds, for `EDIT_MODE_LAYOUTS_UPDATED` (or for `EditModeManagerFrame.layoutInfo` / `.accountSettings` to exist), because saving the layout list before it has arrived could lose the player's layouts. If the event does not exist on Forever nothing waits; if it exists but does not fire at login or after `/reload`, the layout step ends as "Edit Mode had not loaded its layouts yet" and needs `/lt layout`.
  - **The restore paths.** None has run in game. Layout: `C_EditMode.SetActiveLayout(index)` alone, the earlier layout found again by name. Keybindings: `SetBinding(key, oldCommand)` for every backed-up key and then `SaveBindings`, with `GetBindingAction(key)` as the source of the old command ("" for none) and `GetModifiedClick("SELFCAST")` for the self-cast modifier. Settings: `SetCVar` with the saved text, and `Settings.SetValue("PROXY_SHOW_ACTIONBAR_n", false)` to hide a bar again. OneForAll: its tables written back (see Dependencies).
  - **Per-character state.** `LittleTurtleDB.chars["Name-Realm"]`, from `UnitName("player")` and `GetNormalizedRealmName()` at `PLAYER_LOGIN`. What the game shares between characters is backed up in `LittleTurtleDB.account` instead. That split rests on `GetCurrentBindingSet()` (1 the account's bindings, 2 the character's own), on the fourth value of `C_CVar.GetCVarInfo(name)` (true when a CVar is kept per character), and on the assumption that the active Edit Mode layout and OneForAll's `profile` are per character. Where one of these is wrong, a second character saves the first one's result as "before", or puts back the wrong value.
  - A backup is in SavedVariables, which the game writes at logout or `/reload`. If the client crashes after the first apply and before either, the new bindings are saved but the backup is not, and the next login saves LittleTurtle's own keys as "before". The help window offers the reload.
  - Errors: `xpcall` with a handler that calls `geterrorhandler()`. Untested that the game's error popup shows them with a usable stack.
- `Core/IntroWindow.lua` (the help window; was `Core/SetupWindow.lua`): appearance (template `BasicFrameTemplateWithInset`, spacing, five buttons in the bottom row at 480 wide), the height fitted to the longest page from `FontString:GetStringHeight()` after `SetWidth` (text fit), the title bar's `CloseButton`, and the secure reload button, which is only made when a reload is first wanted. With that button on it the window is assumed to count as protected in combat: it then refuses to open, and Close waits for combat to end. Escape in combat is not handled.
- `Core/Settings.lua`: `Settings.RegisterAddOnSetting` signature (category, variable, key, table, type, name, default). The section headers (added 2026-11-30, harness only): `CreateSettingsListSectionHeaderInitializer(name)` added with `layout:AddInitializer(...)`, where the layout is the second value `Settings.RegisterVerticalLayoutCategory` returns, and the assumption that `Settings.CreateCheckbox` adds its row to that same layout, so headers and controls show in the order the code adds them. Without the function or the layout the panel is built as a flat list; a function that exists but draws nothing or errors is not caught.
  - **The dropdowns and the button** (2026-11-30, harness only): `Settings.RegisterProxySetting(category, variable, Settings.VarType.String, name, default, getValue, setValue)` (the argument order since 11.0.2), `Settings.CreateControlTextContainer()` with `:Add(value, label)` and `:GetData()`, `Settings.CreateDropdown(category, setting, optionsFunction, tooltip)`, and `CreateSettingsButtonInitializer(name, buttonText, onClick, tooltip, addSearchTags)` added with `layout:AddInitializer`. Each is only checked for existence: a missing one leaves the dropdowns or the button out (`/lt keybinds bar1=...` and `/lt help` remain), a different signature is not caught. After a swap the other dropdown is told with `setting:NotifyUpdate()`, or `SetValue` with the value it has; whether an open panel redraws from that is untested. The switches' checkboxes are not refreshed when a command flips one while the panel is open.
- `Modules/Layout.lua`: Edit Mode calls (`C_EditMode.ConvertStringToLayoutInfo`, `GetLayouts`, `SaveLayouts`, `SetActiveLayout`), written from the retail API. Active layout index is assumed to be preset count + position in the saved list, and `GetLayouts().activeLayout` to be this character's.
- `Modules/GameSettings.lua`: showing action bars 2 and 3 through `Settings.SetValue("PROXY_SHOW_ACTIONBAR_n", true)` (and `Settings.GetValue` to know whether one was shown), with a CVar fallback. Some CVar names may not exist on Forever; `C_CVar.GetCVar` is expected to return nil for those, and the feature's note lists them. `xpBarText` (the numbers on the experience bar, added 2026-11-30 at the owner's request) is the retail name and has not been checked on Forever.
- `Modules/OneForAllSetup.lua`: writes OneForAll's saved data directly, both ways (see below).
- `Modules/PartyQuests.lua`: `QUEST_ACCEPTED` argument shape, minimap button placement and texture.
- `Modules/Keybinds.lua` (reworked 2026-11-30, harness only):
  - The binding command names on Forever: `INTERACTTARGET`, `STRAFELEFT`, `STRAFERIGHT`, `REPLY`, `TOGGLECHARACTER0`, `SITORSTAND`, `NAMEPLATES`, `TOGGLEUI`, `TARGETLASTHOSTILE`, `ACTIONPAGEn`, `PREVIOUSACTIONPAGE`, `NEXTACTIONPAGE`, `SHAPESHIFTBUTTONn`, `BONUSACTIONBUTTONn` (pet bar), `MULTICASTACTIONBUTTONn` (totem bar, probably absent). `SetBinding` may accept a name the client doesn't know, so check each key in the game's Key Bindings panel.
  - The override bindings: `SetOverrideBinding(owner, false, key, command)` with an ordinary binding command, set at `PLAYER_LOGIN` while the feature is applied on the character (deferred to `PLAYER_REGEN_ENABLED` in combat), and whether they win over the keys' defaults.
  - Totem detection walks `GetNumBindings()`/`GetBinding(i)` looking for `MULTICASTACTIONBUTTON1`.
  - The key order of the action bars depends on the bundled layout (see "Where the bundled data came from").

## Platform facts (WoW: Forever)

- Client 1.60.1, `## Interface: 16001`, Lua 5.1. Game type "forever" (internal name Camelot). Install folder `_forever_`.
- Uses the modern Mainline (Midnight-era, 12.1.5) addon API, not the Classic API. Secret values apply: no logic on combat state, no combat log for addons, no addon comms in instances.
- `WOW_PROJECT_ID` is reported as both 1 and 18 by different sources. Check in game: `/dump WOW_PROJECT_ID`, `/dump select(4, GetBuildInfo())`.
- **`ReloadUI()` is protected.** Addons cannot call it. Use a `SecureActionButtonTemplate` button with `type=macro`, `macrotext=/reload`, anchored to the parent frame (a secure button cannot be anchored to an ordinary region). See `Core/IntroWindow.lua`.
- **`QuestLogPushQuest()` only works straight from a mouse click, and not in combat.** From an event or timer it raises ADDON_ACTION_BLOCKED. This is why quest sharing is one click per quest. Do not work around it by piggybacking on unrelated clicks; the owner was told this option exists and it was left out on purpose.
- Bindings and action bar toggles are blocked in combat. `Core/Setup.lua` checks `InCombatLockdown()` before every apply and restore, and runs them when combat ends instead.
- New files in an addon load only after a full client restart. Edits to existing files need only `/reload`.
- Addon textures must be TGA or BLP (PNG is not usable in game).

## Layout of the repo

```
LittleTurtle.toc          manifest; load order matters (Core, then Modules, then Core\Boot.lua last)
Core/Init.lua             namespace `ns`, Print/Debug, ApplyDefaults, global `LittleTurtle`
Core/Events.lua           one frame, ns:RegisterEvent(owner, event, handler)
Core/Database.lua         LittleTurtleDB (account-wide), defaults, migrations hook
Core/OneForAll.lua        ns:OneForAllHandles(key): true when OneForAllDB.qol[key] is on
Core/Modules.lua          ns:NewModule(name, info), enable/disable, per-module db and options (checkboxes, dropdowns), `section`/`optionsSection`/`order` for the options panel
Core/Settings.lua         options panel generated from modules (Options > AddOns > LittleTurtle): the help button, sections under the game's section headers, dropdowns
Core/Slash.lua            /lt and /littleturtle; ns:RegisterCommand(name, fn, help)
Core/Setup.lua            the setup features: ns:RegisterFeature{key, order, module, title, apply, restore, describe, ...}, per-character state, the pass after login, waiting for combat, error trapping, /lt restore
Core/IntroWindow.lua      the help window (/lt help): an overview, a page per feature with where it stands, ns:RegisterIntroPage for other pages; Options, Reload UI and Close buttons
Core/Boot.lua             ADDON_LOADED: db, modules, settings. PLAYER_LOGIN: enable modules, start the setup pass
Modules/Layout*.lua       the layout feature and /lt layout; bundled Edit Mode layout string (LayoutData.lua)
Modules/Keybind*.lua      the keybinding feature and /lt keybinds, the modifier dropdowns, class-following extra bar keys; the scheme is in KeybindData.lua
Modules/GameSettings*.lua the game settings feature and /lt settings; bundled CVars and action bars
Modules/OneForAll*.lua    the OneForAll feature and /lt oneforall; bundled OneForAll profile (OneForAllData.lua)
Modules/PartyQuests.lua   quest share prompt, minimap button, /lt share
Media/                    Logo.tga (128), LogoRound.tga (64, minimap), Logo.png (not packaged)
docs/                     CurseForge description, logo sources
tests/harness.py          stubbed load and behaviour test
.pkgmeta, .github/        packaging and release workflow
```

No libraries (no Ace3). A feature is one file in `Modules\` plus a line in the `.toc`; the template is in the header of `Core/Modules.lua`. Modules register commands in `OnEnable` and remove them in `OnDisable`. A setup feature also calls `ns:RegisterFeature` when its file loads (template in the header of `Core/Setup.lua`); its command stays while it is switched off, because `/lt layout` also switches it on.

The options panel (2026-11-30): a "Show" button that opens the help window, then the sections "Setup" (Interface layout, Keybindings, Game settings, OneForAll settings: the four switches), "Keybinding modifiers" (a dropdown each for action bar 1, 2, 3 and the extra bars: None, Ctrl, Shift, Alt), "Party quest sharing" (Enable, Share quests while in a party, Minimap button), "Advanced" (Debug messages). A module names its section with `section` in its `NewModule` info and its place with `order`; with no `section` it gets one of its own, headed by its title, where its checkbox reads "Enable" and its options drop the "Title: " prefix. `optionsSection` gives a module's options a header of their own (the modifier dropdowns). The `.toc` order only breaks ties: modules with the same number, or with no `order` (those come last).

## How the setup features work

`Core/Setup.lua` keeps each feature in line with its module's switch, for the character that is logged in. Its record is `LittleTurtleDB.chars["Name-Realm"].features[key]`: no record and switched on means apply; a record and switched off means restore, then drop the record. A record holds `status` ("applied" or "failed"), `reason`, `note`, `backup`, and `restoreError` after a restore that failed. The pass that runs after login never retries a failure; only the player does (`/lt <feature>`, `/lt restore <feature>`, or the switch). `introShown` beside `features` is what opens the help window once per character. In combat the feature is marked as waiting and the pass runs again at `PLAYER_REGEN_ENABLED`.

What is saved, and where:

| Feature | With the character (`...features[key].backup`) | With the account (`LittleTurtleDB.account`) |
| --- | --- | --- |
| layout | `index`, `name`, `layoutType` of the layout that was active | nothing; the installed layout stays |
| keybinds | `keys`, `clicks`, `modifiers`, when the character has its own bindings | `keybinds = { keys, clicks, modifiers }` for the account's bindings |
| settings | `cvars` for per-character CVars; `bars[n] = false` for a bar that was hidden | `cvars` for the others |
| oneforall | `profile` (its name) and `live` (the live settings at the time, used if that profile is gone) | nothing; the stored profile stays |

A keybinding record also has `set` beside `backup`: the binding set (1 or 2) it was applied to.

Easy to break:

- First write wins. `keys[key]` is written the first time a key is bound or unbound (also the keys unbound "by command"), and never again.
- Binding again (a modifier change, `/lt keybinds`) first binds every backed-up key back, keeping the backup, then binds the scheme. So the backup keeps the keys from before LittleTurtle, and nothing lingers from the old modifiers.
- The first, automatic apply on another character only adds what is missing: it activates an installed layout and a stored profile instead of replacing them (they may hold the player's tweaks), and leaves the account's bindings and CVars alone when another character has already set them. `again` (the command, or a redo) replaces and sets.
- A setting that already has the bundled value is neither saved nor put back.
- Restore leaves alone what the player has moved on from: another active layout, another OneForAll profile, another binding set.
- The modifier choice is one for the account. A character with its own bindings binds again at its next login when the choice was changed elsewhere (the feature's `outdated`).
- The switches are for the account, the records per character: a character that is not logged in puts its things back at its next login.
- Upgrading from the setup-window version (`LittleTurtleDB.version` 1 to 2, `Core/Database.lua`): `setupShown` and `modules.Keybinds.applied` are dropped, the chosen modifiers and switched-off modules are kept, every character counts as not set up, and the flow runs once on each. For someone who had applied LittleTurtle by hand before (the owner), what gets saved as "before" is LittleTurtle's earlier setup, so switching a step off returns to that and not to the game's defaults.

## Commands

`/lt` options, `/lt help` the help window (also opens once per character after its first setup), `/lt restore <layout|keybinds|settings|oneforall|all>`, `/lt layout`, `/lt keybinds [bar1=none bar2=ctrl bar3=shift extra=alt]`, `/lt settings`, `/lt oneforall` (each applies its feature again now and switches it on), `/lt share`, `/lt list`, `/lt enable|disable|toggle <module>`, `/lt commands`, `/lt debug`. There is no `/lt setup` any more. `/help` is the game's and is not registered.

## Dependencies

- `.toc`: `## Dependencies: OneForAll, SpokenAll`. Open question: drop `SpokenAll` from the `.toc` (LittleTurtle uses no Spoken code); the owner has not decided.
- `.pkgmeta` `required-dependencies`: `oneforall-forever`, `spoken-english`, `auctionator`, `questie`, `questiedb`, `baganator`, `shortest-path-forever`. This, not the `.toc`, is what makes the CurseForge app install them. A wrong slug makes the packager's CurseForge upload fail, and with it the whole release.
- **OneForAll** (GPL-3.0, by Smoergi). Do not copy its code into this MIT project. It has no documented API, but its namespace is reachable: 6.5.0 exposes the whole addon as the global table `OneForAll` (`_G[ADDON] = FLT` in its `Data.lua`), for example `OneForAll:ToggleUI()`, `OneForAll:OpenPanel(key)` and the global function `OneForAll_Binding("window")`. None of it is versioned, so anything that leans on it needs rechecking when OneForAll updates. OneForAll keeps one set of live tables: it copies the character's profile into them when it loads (`P.Load` at `ADDON_LOADED`) and copies them back into that profile at `PLAYER_LOGOUT`, which a `/reload` fires too (`P.Save`). `Modules/OneForAllSetup.lua` mirrors what its own profile switch does (`UI/Profiles.lua`, functions `snapshot`, `apply`, `P.Save` and `P.Switch`): save the live tables into the profile being left, store `OneForAllDB.profiles[name]`, set `OneForAllCharDB.profile`, and set the live tables (`qol`, the SCALARS list, `dungeonBrowse`, `window.alpha`, char `tabs`/`tabOrder`) so its logout save writes the same thing. Switching the feature off does the same in the other direction, with the profile the character was on before as OneForAll has it stored now; if that profile has been deleted since, with the live settings saved at the time. Checked against 6.4.0 and 6.5.0 (that part of `UI/Profiles.lua` is the same in both). Recheck that file when OneForAll's major version changes.
- **OneForAll's look is left alone** (the owner's decision, 2026-11-30). LittleTurtle does not restyle OneForAll in any way: no runtime skin module, no fork or relicensing to GPL to build its code in, and no theming through OneForAll's own appearance settings (background colour, text colour). The owner: "i'm not interested in doing our own theming, being blizzlike is an explicit goal". Its window stays as its author ships it, and the bundled profile is not changed for looks. The only acceptable route to a native look is the author adding one (he takes requests on his Discord; he removed skins on purpose in 5.7.3), and asking him is the owner's call.
- **Questie** (CurseForge project 334372, slug `questie`) and **QuestieDB** (project 1696795, slug `questiedb`; data only, global `LibQuestieDB`; Questie's `.toc` lists it as optional, but Questie stops with a message without it). Both have only release files for 1.60.x; read at Questie 12.16.0 and QuestieDB 1.1.7 on 2026-11-30. Added 2026-11-30 as CurseForge dependencies only, not in the `.toc`. GPLv3 by intent: depend on them, never copy their code or icons. **LittleTurtle writes none of their settings.** Owner's decision (2026-11-30): Questie and Baganator stay on their own defaults for now; the owner will configure them by hand in game and have the settings copied out of `WTF\...\SavedVariables` later, to be bundled the way the OneForAll profile is. Facts for that later step, from reading the source, not seen in game:
  - Settings: AceDB in `QuestieConfig`. `Questie.db.profile.*` is one "Default" profile shared by every character, `Questie.db.char.*` is per character, `Questie.db.global.*` is account-wide. Before Questie's own ADDON_LOADED, `Questie.db` is a placeholder.
  - Tracker: on Forever, Questie hides the game's whole `ObjectiveTrackerFrame` and shows its own (`trackerEnabled`, default true). False gives the stock tracker back and keeps map icons, tooltips and nameplate icons. Written after login it needs a reload; written during our ADDON_LOADED (with Questie in `OptionalDeps`) it does not.
  - First-login popups: a "Welcome to Questie" chooser for how objectives show (`Questie.db.global.tutorialObjectiveTypeChosen`; "Blizzard" keeps the CVar `questPOI` at 1 and turns Questie's objective icons off, the other answers set it to 0), and a consent prompt from QuestieTrace, a data-collection addon that ships inside the Questie zip (`QuestieTrace.settings.dataCollectionConsent`).
  - Overlap with OneForAll: OneForAll hides its world-map quest icons and its NPC-tooltip quests while Questie is loaded. Two overlaps nobody handles: nameplate quest marks (`qol.questMarks` is on in our bundled OneForAll profile and Questie's `nameplateEnabled` is on by default, so both show), and flight masters on the world map.
- **Baganator** (CurseForge project 914482, slug `baganator`; 46 release files tagged 1.60.x on 2026-11-30). Added 2026-11-30 as a CurseForge dependency only, not in the `.toc`. It replaces the stock bag window when installed; OneForAll lists it as its one optional dependency and draws its upgrade arrows and junk coins on its item buttons. The owner likes its category view. LittleTurtle sets nothing in it (same decision as for Questie), and its settings have not been researched.
- **Shortest Path Forever** (CurseForge project 1708599, slug `shortest-path-forever`, by cjber; GPL-3.0-or-later, source at github.com/cjber/shortest-path-forever; read at 1.51.2 on 2026-11-30). Added 2026-11-30 at the owner's request as a CurseForge dependency only, not in the `.toc`; LittleTurtle writes none of its settings. It plans journeys (walking, flights, boats, lifts, tram, portals) and its "Nearby services" finder reads installed QuestieDB. Depend on it, never copy its code or art. Facts from reading the source, not seen in game:
  - Weight: 25.5 MB zip, 37.5 MiB installed, about 91% prebuilt walking maps that all load at login (the author measured about 29 MiB of memory). Route searches are time-sliced and wait out combat.
  - Look: its journey steps go in its own column (`ForeverTrackerCompanion`, from its embedded ForeverCore library) built from the game's objective-tracker templates and fonts and placed under the quest tracker. It does not need the game's tracker to be shown: it detects Questie's tracker by the frame `Questie_BaseFrame` and sits under that. Options are in the game's Settings panel; map and minimap icons are mostly the game's own art.
  - Settings: one flat account-wide table, `ShortestPathForeverDB`, no profiles. Every option is also a game Setting named `ShortestPathForever_<key>`, so `Settings.SetValue` should apply a change live (unverified). Its code runs at PLAYER_LOGIN, not ADDON_LOADED, and its defaults only fill missing keys.
  - Defaults worth knowing: no first-login popup; three bindings with no default keys; Shift-click on the map plans a journey; near docks it shows boat alerts (raid-warning text, a sound, a taskbar flash; setting `alerts`); it defines a global `TomTom` stand-in (setting `tomtom`), which makes Questie's Ctrl-click on an icon start a journey; flights are only planned once the character has opened a flight master's map.
  - Risks: about 2.9 releases a day with no beta channel, and CurseForge dependencies cannot be pinned, so every player gets the newest build. Open reports on 2026-11-30: a hang on character load (#1431), route calculation taking minutes (#1330), blocked target marking blamed on it (#1257).
- **Map and minimap marks** (owner's rule, 2026-11-30: consolidate on one addon, ideally one LittleTurtle's apply step can fully manage). No single addon covers everything: only Questie draws quest marks, only Shortest Path draws routes and the arrow, only OneForAll draws dungeon entrances. At defaults flight masters are drawn by all three on the world map, and boats and zeppelins by Shortest Path and OneForAll. Smallest split proposed, not applied and not yet decided by the owner: Questie owns quest marks (givers, turn-ins, objectives); Shortest Path owns travel and town-service marks, routes and the arrow; OneForAll keeps only what nobody else draws (dungeon entrances, zone transitions, library books, guild dots). Settings for that: OneForAll `qol.lmFlight = false`, `qol.lmTransport = false`; Questie `townsfolkConfig["Flight Master"]`, `["Innkeeper"]`, `["Mailbox"]` = false, plus `global.tutorialObjectiveTypeChosen = true` so its chooser cannot undo them; Shortest Path `townServices = "important"`. Cost: no addon-drawn flight master icon on the minimap. How manageable each is: OneForAll fully (we apply its whole profile; `OneForAll.QoL.Set(key, value)` applies live); Shortest Path cleanly (see above); Questie with care (no public setter, a first-run chooser and migrations that write settings).
  - The owner liked the split (2026-11-30) and asked about the remaining town marks (class and profession trainers, vendors, repair, bank, auction house, stables). They belong to Shortest Path's town-services layer, which is off by default, as are Questie's pins for the same kinds, so nothing shows them today. OneForAll draws none of them (its windows only drop a temporary pin on request).
  - Shortest Path's layer: `ShortestPathForeverDB.townServices` is `"off"` (default), `"capitals"` (only NPCs inside the six capitals), `"important"` (capitals, plus trainers, innkeepers, banks, mailboxes elsewhere; repair, stables and the auction house stay capital-only) or `"all"`. It draws on zone and city maps and on the minimap (`minimapPins`, one switch for the whole minimap layer). Kinds have switches `townService<Kind>` (on by default: Innkeeper, Stable, Bank, Mailbox, Transmog, Auction, Battlemaster, Weapon, Class, Professions; off: Repair and the vendor kinds), overridden by `townServiceKinds[<group>]`. Only `townServices` and `onlyMyProfessions` are game Settings: write the kind switches first, then set `townServices` with `Settings.SetValue("ShortestPathForever_townServices", value)`, whose callback repaints. All of it needs QuestieDB. Class trainers are the player's own class (not hunter pet or warlock demon trainers); profession trainers are all thirteen, no riding; stable masters are shown to every class; everything is faction-filtered. Flight masters are separate (`mapFlightMasters`, world map only).
  - Proposed settings for "town marks from Shortest Path only": `townServiceRepair = true`, `townServiceBattlemaster = false`, `townServiceTransmog = false`, `townServiceStable = false`, then `townServices = "all"` (or `"important"` for a quieter map). In Questie only three keys change to false: `townsfolkConfig["Flight Master"]`, `["Innkeeper"]`, `["Mailbox"]`; its other townsfolk keys are already off and nothing turns them on by itself. `["Meeting Stones"]` is on by default but draws nothing on Forever.
  - Lost under that rule, because only Questie can draw them: flight masters on the minimap, riding trainers, hunter pet and warlock demon trainers, spirit healers, profession stations (anvil, forge, alchemy lab).
- **Auctionator** (CurseForge project 6124, slug `auctionator`; it has release files tagged 1.60.x). Added 2026-11-30 at the owner's request, as a CurseForge dependency only: it is not in the `.toc`, because LittleTurtle uses none of its code and should still load if a player disables it. It was picked over TradeSkillMaster because it stays close to the stock auction house and needs no desktop app. OneForAll 6.5.0 reads auction prices from it (its "Auction prices from" option, Auto by default) and sends shopping lists to it.
- **Spoken** is not configured by LittleTurtle. Its settings are per character (AceDB style) and it is unknown which differ from defaults. The owner was asked and has not answered.

## Where the bundled data came from

- Layout: the owner's "cole layout" from `WTF\Account\<acct>\edit-mode-cache-account.txt`, converted to an export string (`5 <type> 59 <systems>`).
- Keybindings: originally the owner's `WTF\Account\<acct>\bindings-cache.wtf` (only differences from defaults: Q E R F Z X C V on the main bar, Ctrl and Shift layers for the two bottom bars, 5 to = unbound), plus self-cast modifier NONE. Reworked on 2026-11-30 into a scheme, with the owner's decisions:
  - The same twelve keys on every action bar, and a modifier per section that the player picks on the options panel or with `/lt keybinds` (defaults: bar 1 none, bar 2 Ctrl, bar 3 Shift, extra bars Alt). The choice is saved in `LittleTurtleDB.modules.Keybinds.modifiers`, one for the account.
  - Key order, per section (`keys` in the data file; changed 2026-11-30 after the owner saw it in game). The three action bars: buttons 1-4 on `Z X C V`, 5-8 on `Q E R F`, 9-12 on `1 2 3 4`. The bundled layout draws each action bar 4 wide and 3 rows tall and the game fills them from the bottom row up (button 1 bottom left), so this is what makes a bar read like the keyboard, `1 2 3 4` on top and `Z X C V` at the bottom. It depends on that layout's 4x3 bars and the bottom-up fill, and is unverified beyond the owner's screenshot. With keys in plain button order the rows read upside down, which is what the owner reported.
  - The extra bars (pet, stance, totem) are single rows, so their buttons 1-8 stay on `1 2 3 4 Q E R F` (the extra section's `keys` list; the owner may raise it to 10 buttons). The rest of that layer carries the displaced defaults as real saved bindings on the extra section's modifier, so they move with it: Z hide UI, X sit, C character window, V nameplates, G target last hostile, T reply. With no modifier on that section, bare `G` stays Interact. Sheathe weapon is left unbound.
  - `G` interact, `A`/`D` strafe, `5` to `=` unbound.
  - Action bar paging, the default pet bar keys and any old keys of the six displaced commands are unbound by command before the new ones are written.
  - Ideas the owner tried and dropped the same day: the displaced defaults on `5`/`6`/`7`, and on Alt with letters outside the bar keys (`Alt-T/G/B/H/N/U/L`).
- Game settings: chosen from `config-cache.wtf` (account and character), plus `xpBarText = 1` (experience bar text always shown), which the owner asked for on 2026-11-30. Left out on purpose: graphics, sound, frame rate, profanity filter, Lua error display, and anything OneForAll manages (camera zoom, soft-target interact, loot outline).
- OneForAll profile: the owner's `OFAP1:` export string, converted to a Lua table. One deliberate change: `qol.bagSlots = false`, because the owner prefers the game's own free-slot count (`displayFreeBagSlots = 1`) and the two overlap.
- The layout and the OneForAll profile carry pixel positions from the owner's screen; they may sit differently on other resolutions.

## Testing

```
pip install lupa
python3 tests/harness.py .
```

It loads the addon under Lua 5.1 against a mocked game. The mock keeps a world between sessions: saved bindings (the account's and a character's own), CVars per account and per character, Edit Mode layouts, OneForAll's data, and LittleTurtle's saved variables, which go through a plain-data copy as they would through their file. `login(name, options)` starts a new session on a character, which is how "the next login" and "a second character" are tested. The blocks:

- `OPTIONS OK`: the options panel in the order added (help button, sections, the modifier dropdowns), the flat fallback, and the panel without the dropdown or button functions.
- `KEYS OK`: the key scheme, the dropdowns and `/lt keybinds bar1=...` (swap, binding again, the backup still holding the original keys), the class-following overrides, a second character on the account's bindings.
- `AUTO OK`: the first login (waiting for the world, the order, a backup per feature), a second apply leaving the backups alone, nothing at later logins, combat, a feature that errors or can't apply, waiting for Edit Mode, a second character, a character with its own bindings, the upgrade from version 1.
- `RESTORE OK`: each switch putting back the exact earlier values, fresh backups, combat, `/lt restore`, another character restoring at login, a restore that fails.
- `INTRO OK`: the help window opening once per character, each page, each status, the Reload button only when needed, `/lt help`, the options button.
- `PARTY OK`: party quest sharing. It stays the last line.

It is a mock: it proves logic and syntax, not that the real API behaves the same. Extend it when adding modules. When the on-by-default flow was written, 91 rules were broken on purpose, one at a time in a scratch copy (a backup overwritten, an apply in combat, a retry at login, a missing guard, ...), to confirm that the harness fails for each.

CI: `.github/workflows/tests.yml` runs the harness on every pull request and on pushes to `main`. At the owner's request (2026-11-30) a pull request into `main` from a branch of this repository is merged automatically (rebase, branch deleted) once the harness passes. Open it as a draft to hold it back; that includes pull requests that change the workflows themselves, which merge the same way. Merging is not releasing: a release is still a `v*` tag, on the owner's say-so.

## Owner's machine (Windows)

- Game: `C:\Program Files (x86)\World of Warcraft\_forever_\`
- Installed copy: `...\_forever_\Interface\AddOns\LittleTurtle` (a plain folder, not a git checkout; matched GitHub `main` at the end of the chat session). Suggested: develop in a git clone and make this folder the clone, a junction to it, or a copy step, so the two cannot drift.
- Saved variables: `...\_forever_\WTF\Account\<acct>\SavedVariables\LittleTurtle.lua`. It still has a harmless leftover `Vendor` entry from the removed module.
- Other addons installed: OneForAll, Forever Fishing, the Spoken family. BugSack was uninstalled; errors show in the game's own popup (`scriptErrors` is on).

## Release

- GitHub: https://github.com/colsephiroth/LittleTurtle (public, `main`).
- `.github/workflows/release.yml`: on a `v*` tag, BigWigsMods/packager builds the zip, replaces `@project-version@` in the `.toc`, and uploads to GitHub Releases and CurseForge. Repo secret `CF_API_KEY` is set. `## X-Curse-Project-ID: 1841425` is in the `.toc`.
- Released: `v0.1.0-beta1` (2026-11-30), the first beta, published at the owner's request before any in-game test so the CurseForge install path can be tried. It is the setup-window version: the on-by-default rework and the new key order are not in it. The packager (v2.7.0) detects Forever from `## Interface: 16001` on its own and uploaded it as a 1.60.1 beta; a tag containing "beta" uploads as a beta, "alpha" as an alpha, anything else as a full release. The CurseForge app only offers beta files when the addon's release type is set to Beta.
- CurseForge page text: `docs/curseforge-description.md`. Logo: `docs/logo-400.png`.

## Open items

1. In-game test of the first login, each switch off and on again, a second character, the help window and the party quest sharing; fix what breaks.
2. Decide whether `SpokenAll` stays in the `.toc`.
3. Spoken configuration (needs the owner's list of changed settings).
4. Later betas as in-game fixes land (`v0.1.0-beta2`, ...), then a full `v0.1.0`. Each tag still needs the owner's say-so.
5. Candidate dependencies, ranked by worth adding (Auctionator, Questie, QuestieDB, Baganator and Shortest Path Forever were added on 2026-11-30; Shortest Path covers the waypoint arrow): boss alerts (DBM/BigWigs), mail helper (could be a small module here), map (Leatrix Maps), rare alerts. Reskins and nameplate addons are ruled out by the native-look rule.
6. Map and minimap marks: the owner still has to accept or change the proposed split (see Dependencies); then switch the duplicates off through the apply step.
7. Questie and Baganator settings: wait for the owner's hand-made configuration (copied from SavedVariables), then bundle it as on/off features with save-and-restore, like the OneForAll profile.
